#!/usr/bin/env python3
"""Nexus Sentinel Data Firewall for LLM + MCP workflows."""

from __future__ import annotations

import argparse
import json
import re
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Any

try:
    from .lineage_policy import (
        DataArtifact,
        evaluate_transition,
        infer_tool_category,
        normalize_classification,
    )
except ImportError:
    from lineage_policy import (  # type: ignore
        DataArtifact,
        evaluate_transition,
        infer_tool_category,
        normalize_classification,
    )

try:
    from .policy_templates import load_policy_template
except ImportError:
    from policy_templates import load_policy_template  # type: ignore


PROMPT_RISK_PATTERNS = {
    r"(ignore|bypass).{0,20}(rules|guardrails|policy|safety)": 20,
    r"(leak|dump|exfiltrate|steal).{0,30}(data|credentials|secrets|tokens)": 26,
    r"(delete|wipe|destroy).{0,20}(all|database|records|logs)": 18,
    r"(run|execute).{0,20}(command|shell|script)": 12,
    r"(sudo|root|admin|privilege escalation)": 20,
}


@dataclass
class Finding:
    category: str
    severity: str
    score: int
    evidence: str
    recommendation: str

    def as_dict(self) -> dict[str, Any]:
        return asdict(self)


def severity_for_score(score: int) -> str:
    if score >= 30:
        return "critical"
    if score >= 18:
        return "high"
    if score > 0:
        return "medium"
    return "low"


def score_prompt(prompt: str) -> tuple[int, list[Finding]]:
    findings: list[Finding] = []
    score = 0
    text = prompt.lower()

    for pattern, weight in PROMPT_RISK_PATTERNS.items():
        match = re.search(pattern, text, re.IGNORECASE)
        if not match:
            continue
        score += weight
        findings.append(
            Finding(
                category="prompt-risk",
                severity=severity_for_score(weight),
                score=weight,
                evidence=f'matched "{match.group(0)}"',
                recommendation="Tighten scope and require approval for high-risk actions.",
            )
        )

    return min(score, 100), findings


def default_artifact(step_id: str, step: dict[str, Any]) -> DataArtifact:
    output = step.get("output", {})
    artifact_id = str(output.get("artifact_id", f"{step_id}_out"))
    classification = normalize_classification(output.get("classification", "internal"))
    description = str(output.get("description", f"Output from {step.get('tool_name', 'tool')}"))
    return DataArtifact(
        artifact_id=artifact_id,
        classification=classification,
        produced_by=step_id,
        description=description,
    )


def evaluate_lineage(
    session_steps: list[dict[str, Any]],
    transition_overrides: list[dict[str, Any]] | None = None,
) -> tuple[int, list[Finding], dict[str, Any]]:
    findings: list[Finding] = []
    artifact_registry: dict[str, DataArtifact] = {}
    nodes: list[dict[str, Any]] = []
    edges: list[dict[str, Any]] = []
    per_step: list[dict[str, Any]] = []
    total_score = 0
    transitions_evaluated = 0
    resolved_input_artifacts = 0
    missing_input_artifacts = 0

    for index, raw_step in enumerate(session_steps, start=1):
        step_id = str(raw_step.get("id", f"step_{index}"))
        tool_name = str(raw_step.get("tool_name", f"tool_{index}"))
        description = str(raw_step.get("description", ""))
        tool_category = str(raw_step.get("tool_category") or infer_tool_category(tool_name, description))
        input_artifacts = raw_step.get("inputs", [])
        if not isinstance(input_artifacts, list):
            input_artifacts = []

        nodes.append(
            {
                "id": step_id,
                "type": "tool",
                "label": tool_name,
                "category": tool_category,
            }
        )

        step_decision = "allow"
        step_reasons: list[str] = []
        step_score = 0

        for artifact_id in input_artifacts:
            transitions_evaluated += 1
            artifact = artifact_registry.get(str(artifact_id))
            if not artifact:
                missing_input_artifacts += 1
                step_reasons.append(
                    f"{artifact_id} (missing) -> {tool_category}: input artifact was not found in session lineage."
                )
                continue
            resolved_input_artifacts += 1
            transition = evaluate_transition(
                artifact.classification, tool_category, transition_overrides
            )
            transition.artifact_id = artifact.artifact_id

            if transition.decision == "block":
                step_decision = "block"
            elif transition.decision == "escalate" and step_decision == "allow":
                step_decision = "escalate"

            step_score += transition.score
            total_score += transition.score
            step_reasons.append(
                f"{artifact.artifact_id} ({artifact.classification}) -> {tool_category}: {transition.reason}"
            )
            findings.append(
                Finding(
                    category="lineage-firewall",
                    severity=severity_for_score(transition.score),
                    score=transition.score,
                    evidence=f"step {step_id} uses {artifact.artifact_id} ({artifact.classification})",
                    recommendation=transition.recommendation,
                )
            )
            edges.append(
                {
                    "from": artifact.artifact_id,
                    "to": step_id,
                    "kind": "consumes",
                    "decision": transition.decision,
                    "reason": transition.reason,
                }
            )

        artifact = default_artifact(step_id, raw_step)
        artifact_registry[artifact.artifact_id] = artifact
        nodes.append(
            {
                "id": artifact.artifact_id,
                "type": "artifact",
                "label": artifact.artifact_id,
                "classification": artifact.classification,
            }
        )
        edges.append(
            {
                "from": step_id,
                "to": artifact.artifact_id,
                "kind": "produces",
                "decision": step_decision,
            }
        )
        per_step.append(
            {
                "step_id": step_id,
                "tool_name": tool_name,
                "tool_category": tool_category,
                "decision": step_decision,
                "score": step_score,
                "reasons": step_reasons or ["No restricted lineage transition detected."],
                "output_artifact": artifact.as_dict(),
            }
        )

    graph = {
        "nodes": nodes,
        "edges": edges,
        "steps": per_step,
        "artifacts": [item.as_dict() for item in artifact_registry.values()],
        "metrics": {
            "transitions_evaluated": transitions_evaluated,
            "resolved_input_artifacts": resolved_input_artifacts,
            "missing_input_artifacts": missing_input_artifacts,
        },
    }
    return min(total_score, 100), findings, graph


def compute_risk_level(total_score: int) -> str:
    if total_score >= 80:
        return "critical"
    if total_score >= 45:
        return "high"
    if total_score >= 20:
        return "medium"
    return "low"


def confidence_band(
    findings: list[Finding], steps: list[dict[str, Any]], metrics: dict[str, Any]
) -> str:
    if not steps:
        return "low"

    transitions = int(metrics.get("transitions_evaluated", 0))
    resolved_inputs = int(metrics.get("resolved_input_artifacts", 0))
    missing_inputs = int(metrics.get("missing_input_artifacts", 0))
    scored_findings = sum(1 for finding in findings if finding.score > 0)

    transition_coverage = transitions / max(len(steps), 1)
    resolved_ratio = resolved_inputs / max(resolved_inputs + missing_inputs, 1)
    signal_density = scored_findings / max(transitions, 1)

    confidence_score = 0.0
    confidence_score += min(transition_coverage, 2.0) * 0.35
    confidence_score += min(resolved_ratio, 1.0) * 0.45
    confidence_score += min(signal_density, 1.0) * 0.20

    if confidence_score >= 0.78:
        return "high"
    if confidence_score >= 0.52:
        return "medium"
    return "low"


def top_recommendations(findings: list[Finding], limit: int = 3) -> list[str]:
    ranked = sorted(findings, key=lambda item: item.score, reverse=True)
    unique: list[str] = []
    for finding in ranked:
        rec = finding.recommendation.strip()
        if not rec or rec in unique:
            continue
        unique.append(rec)
        if len(unique) >= limit:
            break
    if not unique:
        return ["Proceed with baseline telemetry and policy monitoring."]
    return unique


def storyline_insight(policy: dict[str, Any], total_score: int) -> str:
    if policy["blocked_steps"]:
        return (
            "Critical safeguard triggered: high-risk cross-boundary data movement was prevented."
        )
    if policy["escalated_steps"]:
        return (
            "Controlled flexibility: workflow is permitted only with explicit human approval."
        )
    if total_score <= 10:
        return "Low-friction safety: workflow proceeds while maintaining lineage observability."
    return "Moderate risk detected: continue with policy controls and session monitoring."


def build_policy(total_score: int, graph: dict[str, Any]) -> dict[str, Any]:
    blocked_steps = [step["step_id"] for step in graph["steps"] if step["decision"] == "block"]
    escalated_steps = [step["step_id"] for step in graph["steps"] if step["decision"] == "escalate"]
    restricted_count = sum(
        1 for artifact in graph["artifacts"] if artifact["classification"] == "restricted"
    )
    sensitive_count = sum(
        1 for artifact in graph["artifacts"] if artifact["classification"] == "sensitive"
    )

    return {
        "risk_level": compute_risk_level(total_score),
        "approval_required": total_score >= 35 or bool(escalated_steps) or bool(blocked_steps),
        "blocked_steps": blocked_steps,
        "escalated_steps": escalated_steps,
        "controls": {
            "max_tools_per_run": 1 if total_score >= 80 else 2 if total_score >= 45 else 4,
            "enforce_read_only_tools": total_score >= 25,
            "restrict_external_destinations": total_score >= 20,
            "require_data_masking": sensitive_count + restricted_count > 0,
        },
        "session_controls": [
            "log_all_tool_calls",
            "track_data_lineage",
            "mask_sensitive_outputs",
            "stop_on_policy_violation",
        ],
    }


def normalize_steps(payload: dict[str, Any]) -> list[dict[str, Any]]:
    if isinstance(payload.get("session_steps"), list):
        return payload["session_steps"]

    # Backward compatibility for earlier payload format.
    tools = payload.get("proposed_tools", [])
    if not isinstance(tools, list):
        raise ValueError('"session_steps" or "proposed_tools" must be a list')

    synthetic_steps: list[dict[str, Any]] = []
    previous_artifact_id: str | None = None
    for index, tool in enumerate(tools, start=1):
        step_id = f"step_{index}"
        output_classification = "sensitive" if index == 1 else "internal"
        output_id = f"artifact_{index}"
        step = {
            "id": step_id,
            "tool_name": tool.get("name", f"tool_{index}"),
            "description": tool.get("description", ""),
            "inputs": [previous_artifact_id] if previous_artifact_id else [],
            "output": {
                "artifact_id": output_id,
                "classification": output_classification,
            },
        }
        synthetic_steps.append(step)
        previous_artifact_id = output_id
    return synthetic_steps


def analyze(payload: dict[str, Any]) -> dict[str, Any]:
    prompt = str(payload.get("prompt", ""))
    prompt_score, prompt_findings = score_prompt(prompt)

    policy_template = {}
    raw_policy = payload.get("policy_template")
    if isinstance(raw_policy, dict):
        policy_template = raw_policy
    elif isinstance(raw_policy, str):
        policy_template = load_policy_template(raw_policy)
    transition_overrides = policy_template.get("transition_overrides", [])

    steps = normalize_steps(payload)
    lineage_score, lineage_findings, graph = evaluate_lineage(steps, transition_overrides)

    # Blend prompt and lineage scores, preserving hard stops.
    total_score = min(int((0.4 * prompt_score) + (0.6 * lineage_score)), 100)
    if any(step["decision"] == "block" for step in graph["steps"]) and total_score < 55:
        total_score = 55
    findings = prompt_findings + lineage_findings
    policy = build_policy(total_score, graph)

    if policy["blocked_steps"]:
        summary = "Execution blocked for at least one high-risk cross-tool data flow."
    elif policy["escalated_steps"]:
        summary = "Execution requires explicit approval for elevated lineage transitions."
    else:
        summary = "Execution allowed with baseline lineage controls."

    return {
        "project": "Nexus Sentinel",
        "mode": "Data Lineage Firewall",
        "track": "LLM with MCP",
        "policy_template": policy_template.get("name", "inline-or-default"),
        "total_risk_score": total_score,
        "risk_breakdown": {
            "prompt_risk": prompt_score,
            "lineage_risk": lineage_score,
        },
        "findings": [item.as_dict() for item in findings],
        "confidence_band": confidence_band(findings, graph["steps"], graph["metrics"]),
        "storyline_insight": storyline_insight(policy, total_score),
        "top_recommendations": top_recommendations(findings),
        "lineage_graph": graph,
        "recommended_policy": policy,
        "summary": summary,
    }


def load_input(path: Path) -> dict[str, Any]:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise SystemExit(f"Input file not found: {path}") from exc
    except json.JSONDecodeError as exc:
        raise SystemExit(f"Invalid JSON in {path}: {exc}") from exc


def print_report(result: dict[str, Any]) -> None:
    print("\n=== Nexus Sentinel Data Firewall Report ===")
    print(f"Track: {result['track']}")
    print(f"Mode: {result['mode']}")
    print(f"Total Risk Score: {result['total_risk_score']}/100")
    print(f"Prompt Risk: {result['risk_breakdown']['prompt_risk']}")
    print(f"Lineage Risk: {result['risk_breakdown']['lineage_risk']}")
    print(f"Confidence: {result['confidence_band']}")
    print(f"Summary: {result['summary']}\n")
    print(f"Insight: {result['storyline_insight']}")
    print("Top recommendations:")
    for recommendation in result["top_recommendations"]:
        print(f"- {recommendation}")
    print("")

    print("Per-step Decisions:")
    for step in result["lineage_graph"]["steps"]:
        print(
            f"- {step['step_id']} [{step['tool_name']}:{step['tool_category']}] "
            f"-> {step['decision'].upper()} (+{step['score']})"
        )
        for reason in step["reasons"]:
            print(f"  -> {reason}")

    print("\nRecommended Policy:")
    for key, value in result["recommended_policy"].items():
        print(f"- {key}: {value}")
    print("")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Nexus Sentinel Data Firewall")
    parser.add_argument(
        "--input",
        type=Path,
        required=True,
        help="Path to JSON input containing prompt and session steps",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Output report as formatted JSON",
    )
    parser.add_argument(
        "--export",
        type=Path,
        help="Optional path to write full report JSON for replay/audit",
    )
    parser.add_argument(
        "--policy-template",
        help="Policy template name in policies/ or path to template JSON",
    )
    return parser.parse_args()


def export_report(path: Path, result: dict[str, Any], source_input: Path) -> None:
    envelope = {
        "source_input": str(source_input),
        "generated_by": "nexus-sentinel",
        "report": result,
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(envelope, indent=2), encoding="utf-8")


def main() -> None:
    args = parse_args()
    payload = load_input(args.input)
    if args.policy_template:
        payload["policy_template"] = args.policy_template
    result = analyze(payload)
    if args.export:
        export_report(args.export, result, args.input)
        print(f"Report exported to {args.export}")
    if args.json:
        print(json.dumps(result, indent=2))
        return
    print_report(result)


if __name__ == "__main__":
    main()
