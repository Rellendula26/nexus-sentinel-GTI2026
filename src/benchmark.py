"""Benchmark utilities for Nexus Sentinel scenarios."""

from __future__ import annotations

from dataclasses import dataclass, asdict
from pathlib import Path
import json
from typing import Any

from nexus_sentinel import analyze


@dataclass
class ScenarioOutcome:
    name: str
    file: str
    total_risk_score: int
    risk_level: str
    blocked_steps: int
    escalated_steps: int
    allowed_steps: int

    def as_dict(self) -> dict[str, Any]:
        return asdict(self)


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

        outcomes.append(
            ScenarioOutcome(
                name=scenario.get("name", scenario.get("_file", "unknown")),
                file=scenario.get("_file", "unknown"),
                total_risk_score=result["total_risk_score"],
                risk_level=result["recommended_policy"]["risk_level"],
                blocked_steps=blocked,
                escalated_steps=escalated,
                allowed_steps=allowed,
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

    return {
        "summary": {
            "total_scenarios": total,
            "blocked_scenarios": blocked_scenarios,
            "escalated_scenarios": escalated_scenarios,
            "allowed_only_scenarios": allowed_only_scenarios,
            "average_risk_score": int(
                sum(outcome.total_risk_score for outcome in outcomes) / max(total, 1)
            ),
        },
        "outcomes": [outcome.as_dict() for outcome in outcomes],
    }
