from __future__ import annotations

import unittest
from pathlib import Path

from src.benchmark import load_scenarios, run_benchmark


ROOT = Path(__file__).resolve().parent.parent
SCENARIOS = ROOT / "scenarios"


class BenchmarkMetricsTest(unittest.TestCase):
    def test_benchmark_includes_quality_metrics(self) -> None:
        scenarios = load_scenarios(SCENARIOS)
        result = run_benchmark(scenarios)
        summary = result["summary"]

        self.assertGreaterEqual(summary["total_scenarios"], 5)
        self.assertIn("false_positives", summary)
        self.assertIn("false_negatives", summary)
        self.assertIn("outcome_accuracy_percent", summary)
        self.assertIn("average_explanation_coverage_percent", summary)

        for outcome in result["outcomes"]:
            self.assertIn("overall_decision", outcome)
            self.assertIn("expected_outcome", outcome)
            self.assertIn("explanation_coverage_percent", outcome)


if __name__ == "__main__":
    unittest.main()
