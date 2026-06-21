#!/usr/bin/env python3
"""CLI benchmark runner for Nexus Sentinel scenarios."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from benchmark import load_scenarios, run_benchmark


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run Nexus Sentinel benchmark")
    parser.add_argument(
        "--scenarios-dir",
        type=Path,
        default=Path(__file__).resolve().parent.parent / "scenarios",
        help="Directory containing scenario JSON files",
    )
    parser.add_argument("--json", action="store_true", help="Output machine-readable JSON")
    parser.add_argument(
        "--markdown-output",
        type=Path,
        help="Optional path to write a markdown benchmark report",
    )
    return parser.parse_args()


def render_markdown(result: dict) -> str:
    summary = result["summary"]
    lines = [
        "# Nexus Sentinel Benchmark Report",
        "",
        "## Summary",
        f"- Total scenarios: {summary['total_scenarios']}",
        f"- Blocked scenarios: {summary['blocked_scenarios']}",
        f"- Escalated scenarios: {summary['escalated_scenarios']}",
        f"- Allowed-only scenarios: {summary['allowed_only_scenarios']}",
        f"- False positives: {summary['false_positives']}",
        f"- False negatives: {summary['false_negatives']}",
        f"- Outcome accuracy: {summary['outcome_accuracy_percent']}%",
        f"- Avg explanation coverage: {summary['average_explanation_coverage_percent']}%",
        f"- Average risk score: {summary['average_risk_score']}",
        "",
        "## Outcomes",
    ]
    for outcome in result["outcomes"]:
        lines.append(
            f"- **{outcome['name']}** (`{outcome['file']}`): "
            f"risk={outcome['total_risk_score']} ({outcome['risk_level']}), "
            f"predicted={outcome['overall_decision']}, expected={outcome['expected_outcome']}, "
            f"allow={outcome['allowed_steps']}, "
            f"escalate={outcome['escalated_steps']}, "
            f"block={outcome['blocked_steps']}, "
            f"explain={outcome['explanation_coverage_percent']}%"
        )
    lines.append("")
    return "\n".join(lines)


def main() -> None:
    args = parse_args()
    scenarios = load_scenarios(args.scenarios_dir)
    result = run_benchmark(scenarios)

    if args.markdown_output:
        report = render_markdown(result)
        args.markdown_output.parent.mkdir(parents=True, exist_ok=True)
        args.markdown_output.write_text(report, encoding="utf-8")
        print(f"Markdown report written to {args.markdown_output}")

    if args.json:
        print(json.dumps(result, indent=2))
        return

    summary = result["summary"]
    print("=== Nexus Sentinel Benchmark ===")
    print(f"Total scenarios: {summary['total_scenarios']}")
    print(f"Blocked scenarios: {summary['blocked_scenarios']}")
    print(f"Escalated scenarios: {summary['escalated_scenarios']}")
    print(f"Allowed-only scenarios: {summary['allowed_only_scenarios']}")
    print(f"False positives: {summary['false_positives']}")
    print(f"False negatives: {summary['false_negatives']}")
    print(f"Outcome accuracy: {summary['outcome_accuracy_percent']}%")
    print(f"Avg explanation coverage: {summary['average_explanation_coverage_percent']}%")
    print(f"Average risk score: {summary['average_risk_score']}")
    print("")

    for outcome in result["outcomes"]:
        print(
            f"- {outcome['name']} ({outcome['file']}): "
            f"risk={outcome['total_risk_score']} level={outcome['risk_level']} "
            f"predicted={outcome['overall_decision']} expected={outcome['expected_outcome']} "
            f"allow={outcome['allowed_steps']} escalate={outcome['escalated_steps']} "
            f"block={outcome['blocked_steps']} explain={outcome['explanation_coverage_percent']}%"
        )


if __name__ == "__main__":
    main()
