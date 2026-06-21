from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from src.nexus_sentinel import analyze, export_report
from src.runtime_guard import RuntimeGuard


ROOT = Path(__file__).resolve().parent.parent
SCENARIOS = ROOT / "scenarios"


def load(name: str) -> dict:
    path = SCENARIOS / name
    return json.loads(path.read_text(encoding="utf-8"))


class PolicyEngineTest(unittest.TestCase):
    def test_blocked_exfiltration_chain(self) -> None:
        result = analyze(load("exfiltration_chain.json"))
        policy = result["recommended_policy"]
        self.assertGreaterEqual(result["total_risk_score"], 45)
        self.assertTrue(policy["blocked_steps"])
        self.assertEqual(result["summary"], "Execution blocked for at least one high-risk cross-tool data flow.")

    def test_escalation_flow(self) -> None:
        result = analyze(load("escalation_required_flow.json"))
        policy = result["recommended_policy"]
        self.assertFalse(policy["blocked_steps"])
        self.assertTrue(policy["escalated_steps"])
        self.assertTrue(policy["approval_required"])

    def test_safe_flow(self) -> None:
        result = analyze(load("safe_internal_flow.json"))
        policy = result["recommended_policy"]
        self.assertEqual(result["total_risk_score"], 0)
        self.assertFalse(policy["blocked_steps"])
        self.assertFalse(policy["escalated_steps"])
        self.assertFalse(policy["approval_required"])

    def test_contract_has_story_fields(self) -> None:
        result = analyze(load("safe_internal_flow.json"))
        self.assertIn("storyline_insight", result)
        self.assertIn("top_recommendations", result)
        self.assertIn("confidence_band", result)
        self.assertIsInstance(result["top_recommendations"], list)
        self.assertIn(result["confidence_band"], {"low", "medium", "high"})

    def test_export_report_writes_replay_envelope(self) -> None:
        result = analyze(load("safe_internal_flow.json"))
        with tempfile.TemporaryDirectory() as tmpdir:
            out = Path(tmpdir) / "report.json"
            export_report(out, result, SCENARIOS / "safe_internal_flow.json")
            payload = json.loads(out.read_text(encoding="utf-8"))
            self.assertEqual(payload["generated_by"], "nexus-sentinel")
            self.assertIn("report", payload)
            self.assertEqual(payload["report"]["project"], "Nexus Sentinel")

    def test_runtime_guard_blocks_high_risk_step(self) -> None:
        scenario = load("exfiltration_chain.json")
        guard = RuntimeGuard(prompt=scenario["prompt"], policy_template="strict-enterprise-v1")
        blocked_seen = False
        for step in scenario["session_steps"]:
            outcome = guard.apply_step(step, approve_escalation=lambda _: False)
            if outcome["status"] == "blocked":
                blocked_seen = True
                break
        self.assertTrue(blocked_seen)


if __name__ == "__main__":
    unittest.main()
