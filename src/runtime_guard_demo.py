#!/usr/bin/env python3
"""Minimal inline SDK demo for RuntimeGuard."""

from __future__ import annotations

import json
from pathlib import Path

from runtime_guard import RuntimeGuard


ROOT = Path(__file__).resolve().parent.parent
SCENARIO = ROOT / "scenarios" / "exfiltration_chain.json"


def main() -> None:
    payload = json.loads(SCENARIO.read_text(encoding="utf-8"))
    guard = RuntimeGuard(prompt=payload["prompt"], policy_template="strict-enterprise-v1")
    print("=== Runtime Guard SDK Demo ===")
    print(f"Policy template: {guard.policy_template_name}")

    for step in payload["session_steps"]:
        outcome = guard.apply_step(step, approve_escalation=lambda _: False)
        decision = outcome["decision"]
        print(
            f"- {decision['step_id']} ({decision['tool_name']}): "
            f"{decision['status'].upper()} | risk={decision['risk_score']} "
            f"| confidence={decision['confidence_band']}"
        )
        print(f"  reason: {decision['reason']}")
        if outcome["status"] == "blocked":
            print("  execution stopped due to block decision")
            break

    snapshot_path = ROOT / "artifacts" / "runtime_guard_snapshot.json"
    snapshot_path.parent.mkdir(parents=True, exist_ok=True)
    snapshot_path.write_text(json.dumps(guard.session_snapshot(), indent=2), encoding="utf-8")
    print(f"Snapshot written to {snapshot_path}")


if __name__ == "__main__":
    main()
