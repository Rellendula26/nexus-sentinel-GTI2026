#!/usr/bin/env python3
"""Pilot-style operations simulator with KPI reporting."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from benchmark import load_scenarios
from runtime_guard import RuntimeGuard


ROOT = Path(__file__).resolve().parent.parent


def simulate_scenario(payload: dict[str, Any], policy_template: str) -> dict[str, Any]:
    guard = RuntimeGuard(prompt=str(payload.get("prompt", "")), policy_template=policy_template)
    scenario_outcomes: list[dict[str, Any]] = []

    for step in payload.get("session_steps", []):
        outcome = guard.apply_step(
            step,
            approve_escalation=lambda _: False,  # conservative default for pilot simulation
        )
        scenario_outcomes.append(outcome)
        if outcome["status"] == "blocked":
            break

    decisions = [item["decision"] for item in scenario_outcomes]
    blocked = sum(1 for item in decisions if item["status"] == "block")
    escalated = sum(1 for item in decisions if item["status"] == "escalate")
    executed = sum(1 for item in scenario_outcomes if item["executed"])
    avg_latency = int(sum(item["elapsed_ms"] for item in decisions) / max(len(decisions), 1))

    return {
        "name": payload.get("name", payload.get("_file", "unknown")),
        "file": payload.get("_file", "unknown"),
        "blocked_decisions": blocked,
        "escalated_decisions": escalated,
        "executed_steps": executed,
        "decision_count": len(decisions),
        "average_decision_latency_ms": avg_latency,
        "decisions": decisions,
    }


def summarize(results: list[dict[str, Any]]) -> dict[str, Any]:
    decision_count = sum(item["decision_count"] for item in results)
    blocked = sum(item["blocked_decisions"] for item in results)
    escalated = sum(item["escalated_decisions"] for item in results)
    executed = sum(item["executed_steps"] for item in results)
    avg_latency = int(
        sum(item["average_decision_latency_ms"] for item in results) / max(len(results), 1)
    )

    return {
        "total_scenarios": len(results),
        "total_decisions": decision_count,
        "blocked_decisions": blocked,
        "escalated_decisions": escalated,
        "executed_steps": executed,
        "block_rate_percent": round((blocked / max(decision_count, 1)) * 100, 2),
        "escalation_rate_percent": round((escalated / max(decision_count, 1)) * 100, 2),
        "average_decision_latency_ms": avg_latency,
    }


def render_markdown(summary: dict[str, Any], scenarios: list[dict[str, Any]], policy: str) -> str:
    lines = [
        "# Pilot Simulation Report",
        "",
        f"Policy template: `{policy}`",
        "",
        "## KPI Summary",
        f"- Total scenarios: {summary['total_scenarios']}",
        f"- Total decisions: {summary['total_decisions']}",
        f"- Blocked decisions: {summary['blocked_decisions']}",
        f"- Escalated decisions: {summary['escalated_decisions']}",
        f"- Executed steps: {summary['executed_steps']}",
        f"- Block rate: {summary['block_rate_percent']}%",
        f"- Escalation rate: {summary['escalation_rate_percent']}%",
        f"- Average decision latency: {summary['average_decision_latency_ms']} ms",
        "",
        "## Scenario Outcomes",
    ]
    for item in scenarios:
        lines.append(
            f"- **{item['name']}** (`{item['file']}`): decisions={item['decision_count']}, "
            f"blocked={item['blocked_decisions']}, escalated={item['escalated_decisions']}, "
            f"executed_steps={item['executed_steps']}, avg_latency={item['average_decision_latency_ms']} ms"
        )
    lines.append("")
    lines.append("## Interpretation")
    lines.append(
        "- This simulation demonstrates the operational behavior of Nexus Sentinel under a conservative approval policy."
    )
    lines.append(
        "- Use this as pilot evidence framing, not as production customer metrics."
    )
    lines.append("")
    return "\n".join(lines)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run pilot-style operations simulation")
    parser.add_argument(
        "--scenarios-dir",
        type=Path,
        default=ROOT / "scenarios",
        help="Scenario directory",
    )
    parser.add_argument(
        "--policy-template",
        default="default-v1",
        help="Policy template name or path",
    )
    parser.add_argument(
        "--markdown-output",
        type=Path,
        default=ROOT / "docs" / "PILOT_SIMULATION_REPORT.md",
        help="Where to write markdown report",
    )
    parser.add_argument("--json", action="store_true", help="Print machine-readable JSON")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    scenarios = load_scenarios(args.scenarios_dir)
    results = [simulate_scenario(item, args.policy_template) for item in scenarios]
    summary = summarize(results)
    report = {"summary": summary, "scenarios": results, "policy_template": args.policy_template}

    args.markdown_output.parent.mkdir(parents=True, exist_ok=True)
    args.markdown_output.write_text(
        render_markdown(summary, results, args.policy_template), encoding="utf-8"
    )
    print(f"Pilot report written to {args.markdown_output}")

    if args.json:
        print(json.dumps(report, indent=2))
        return

    print("=== Pilot Simulation Summary ===")
    for key, value in summary.items():
        print(f"- {key}: {value}")


if __name__ == "__main__":
    main()
