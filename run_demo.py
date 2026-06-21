#!/usr/bin/env python3
"""Guided terminal demo runner for hackathon presentation."""

from pathlib import Path
import json
import subprocess
import sys


def main() -> None:
    root = Path(__file__).resolve().parent
    exports_dir = root / "artifacts" / "replays"
    exports_dir.mkdir(parents=True, exist_ok=True)
    blocked_file = root / "scenarios" / "exfiltration_chain.json"
    escalation_file = root / "scenarios" / "escalation_required_flow.json"
    safe_file = root / "scenarios" / "safe_internal_flow.json"
    analyzer = root / "src" / "nexus_sentinel.py"

    print("Nexus Sentinel Demo")
    print("=" * 40)
    print("Scenario A: blocked cross-tool exfiltration flow")
    print(f"Input file: {blocked_file}\n")

    payload = json.loads(blocked_file.read_text(encoding="utf-8"))
    print("User Prompt:")
    print(payload["prompt"])
    print("\nSession Steps:")
    for step in payload["session_steps"]:
        output = step["output"]
        print(
            f"- {step['id']}: {step['tool_name']} -> "
            f"{output['artifact_id']} ({output['classification']})"
        )

    print("\nRunning blocked-path analysis...\n")
    command = [
        sys.executable,
        str(analyzer),
        "--input",
        str(blocked_file),
        "--export",
        str(exports_dir / "demo_blocked_replay.json"),
    ]
    subprocess.run(command, check=True)

    print("\nScenario B: escalation-required flow")
    print(f"Input file: {escalation_file}\n")
    command = [
        sys.executable,
        str(analyzer),
        "--input",
        str(escalation_file),
        "--export",
        str(exports_dir / "demo_escalation_replay.json"),
    ]
    subprocess.run(command, check=True)

    print("\nScenario C: safe internal flow")
    print(f"Input file: {safe_file}\n")
    command = [
        sys.executable,
        str(analyzer),
        "--input",
        str(safe_file),
        "--export",
        str(exports_dir / "demo_safe_replay.json"),
    ]
    subprocess.run(command, check=True)

    print("Demo complete.")
    print("Judge angle: demonstrate allow, escalate, and block decisions in one run.")
    print(f"Replay exports: {exports_dir}")
    print("For visual demo, run: python3 src/server.py and open the printed local URL.")


if __name__ == "__main__":
    main()
