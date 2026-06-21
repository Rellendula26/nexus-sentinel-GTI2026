#!/usr/bin/env python3
"""One-command judge flow: benchmark + dual scenario walkthrough."""

from __future__ import annotations

from pathlib import Path
import subprocess
import sys


def run(command: list[str]) -> None:
    subprocess.run(command, check=True)


def main() -> None:
    root = Path(__file__).resolve().parent
    python = sys.executable
    benchmark_report = root / "docs" / "BENCHMARK_REPORT.md"
    pilot_report = root / "docs" / "PILOT_SIMULATION_REPORT.md"
    replay_dir = root / "artifacts" / "judge-replays"
    replay_dir.mkdir(parents=True, exist_ok=True)

    print("Nexus Sentinel Judge Flow")
    print("=" * 40)
    print("1) Running benchmark across all scenarios\n")
    run(
        [
            python,
            str(root / "src" / "evaluate.py"),
            "--markdown-output",
            str(benchmark_report),
        ]
    )
    print("\n1b) Running pilot-style operations simulation\n")
    run(
        [
            python,
            str(root / "src" / "pilot_simulator.py"),
            "--markdown-output",
            str(pilot_report),
        ]
    )

    print("\n2) Running blocked exfiltration scenario\n")
    run(
        [
            python,
            str(root / "src" / "nexus_sentinel.py"),
            "--input",
            str(root / "scenarios" / "exfiltration_chain.json"),
            "--export",
            str(replay_dir / "blocked_replay.json"),
        ]
    )

    print("\n3) Running escalation-required scenario\n")
    run(
        [
            python,
            str(root / "src" / "nexus_sentinel.py"),
            "--input",
            str(root / "scenarios" / "escalation_required_flow.json"),
            "--export",
            str(replay_dir / "escalated_replay.json"),
        ]
    )

    print("\n4) Running safe internal scenario\n")
    run(
        [
            python,
            str(root / "src" / "nexus_sentinel.py"),
            "--input",
            str(root / "scenarios" / "safe_internal_flow.json"),
            "--export",
            str(replay_dir / "allowed_replay.json"),
        ]
    )

    print("\nJudge flow complete.")
    print(f"Benchmark report: {benchmark_report}")
    print(f"Pilot simulation report: {pilot_report}")
    print(f"Replay exports: {replay_dir}")
    print("Optional visual mode: python3 src/server.py then open the printed local URL.")


if __name__ == "__main__":
    main()
