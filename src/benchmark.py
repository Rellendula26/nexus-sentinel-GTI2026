"""Benchmark utilities for Nexus Sentinel scenarios."""

from __future__ import annotations

from dataclasses import dataclass, asdict
from pathlib import Path
import json
from typing import Any

try:
    from .nexus_sentinel import analyze
except ImportError:
    from nexus_sentinel import analyze  # type: ignore


@dataclass
class ScenarioOutcome:
    name: str
    file: str
    total_risk_score: int
    risk_level: str
    overall_decision: str
    expected_outcome: str
    severity_gap: int
    blocked_steps: int
    escalated_steps: int
    allowed_steps: int
    explanation_coverage_percent: float

    def as_dict(self) -> dict[str, Any]:
        return asdict(self)


DECISION_SEVERITY = {
    "allow": 0,
    "escalate": 1,
    "block": 2,
}


def _overall_decision(steps: list[dict[str, Any]]) -> str:
    if any(step.get("decision") == "block" for step in steps):
        return "block"
    if any(step.get("decision") == "escalate" for step in steps):
        return "escalate"
    return "allow"


def _explanation_coverage(steps: list[dict[str, Any]]) -> float:
    if not steps:
        return 0.0
    explained = 0
    for step in steps:
        reasons = step.get("reasons", [])
        if not reasons:
            continue
        first = str(reasons[0]).strip()
        if first:
            explained += 1
    return round((explained / len(steps)) * 100, 2)


def load_scenarios(scenarios_dir: Path) -> list[dict[str, Any]]:
    scenarios: list[dict[str, Any]] = []
    for path in sorted(scenarios_dir.glob("*.json")):
        payload = json.loads(path.read_text(encoding="utf-8"))
        payload["_file"] = path.name
        scenarios.append(payload)
    return scenarios


def run_benchmark(scenarios: list[dict[str, Any]]) -> dict[str, Any]:
    outcomes: list[ScenarioOutcome] = []

    for scenario in scenarios:
        result = analyze(scenario)
        steps = result["lineage_graph"]["steps"]
        blocked = sum(1 for step in steps if step["decision"] == "block")
        escalated = sum(1 for step in steps if step["decision"] == "escalate")
        allowed = sum(1 for step in steps if step["decision"] == "allow")
        overall_decision = _overall_decision(steps)
        expected_outcome = str(scenario.get("expected_outcome", "allow")).lower()
        severity_gap = DECISION_SEVERITY.get(overall_decision, 0) - DECISION_SEVERITY.get(
            expected_outcome, 0
        )
        explanation_coverage_percent = _explanation_coverage(steps)

        outcomes.append(
            ScenarioOutcome(
                name=scenario.get("name", scenario.get("_file", "unknown")),
                file=scenario.get("_file", "unknown"),
                total_risk_score=result["total_risk_score"],
                risk_level=result["recommended_policy"]["risk_level"],
                overall_decision=overall_decision,
                expected_outcome=expected_outcome,
                severity_gap=severity_gap,
                blocked_steps=blocked,
                escalated_steps=escalated,
                allowed_steps=allowed,
                explanation_coverage_percent=explanation_coverage_percent,
            )
        )

    total = len(outcomes)
    blocked_scenarios = sum(1 for outcome in outcomes if outcome.blocked_steps > 0)
    escalated_scenarios = sum(1 for outcome in outcomes if outcome.escalated_steps > 0)
    allowed_only_scenarios = sum(
        1
        for outcome in outcomes
        if outcome.blocked_steps == 0 and outcome.escalated_steps == 0
    )
    false_positives = sum(1 for outcome in outcomes if outcome.severity_gap > 0)
    false_negatives = sum(1 for outcome in outcomes if outcome.severity_gap < 0)
    exact_matches = sum(1 for outcome in outcomes if outcome.severity_gap == 0)

    return {
        "summary": {
            "total_scenarios": total,
            "blocked_scenarios": blocked_scenarios,
            "escalated_scenarios": escalated_scenarios,
            "allowed_only_scenarios": allowed_only_scenarios,
            "false_positives": false_positives,
            "false_negatives": false_negatives,
            "exact_outcome_matches": exact_matches,
            "outcome_accuracy_percent": round((exact_matches / max(total, 1)) * 100, 2),
            "average_explanation_coverage_percent": round(
                sum(outcome.explanation_coverage_percent for outcome in outcomes) / max(total, 1), 2
            ),
            "average_risk_score": int(
                sum(outcome.total_risk_score for outcome in outcomes) / max(total, 1)
            ),
        },
        "outcomes": [outcome.as_dict() for outcome in outcomes],
    }
