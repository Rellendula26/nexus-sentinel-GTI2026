# Demo Video Checklist (2-3 Minutes)

## Recording flow

1. **Intro (15s)**
   - "Nexus Sentinel is a Data Lineage Firewall for MCP-enabled agents."
2. **Problem (20s)**
   - Explain cross-tool data exfiltration risk in agent workflows.
3. **Blocked scenario (50s)**
   - Run `python3 run_demo.py` and highlight blocked outbound step.
   - Call out evidence and policy output.
4. **Visual proof (45s)**
   - Run `python3 src/server.py`, open the printed local URL.
   - Show graph edges and red blocked transition.
5. **Safe scenario (30s)**
   - Switch scenario in UI and rerun simulation.
   - Show green internal-only flow.
6. **Impact + close (20s)**
   - "Stops dangerous flows while preserving safe automation."

## Must-show artifacts

- Prompt and tool-chain input
- Per-step decision timeline
- Block reason and recommendation
- Risk badge and policy controls
- Safe-path comparison

## Final checks before upload

- Demo links and repo are publicly accessible
- Audio is clear and text is readable
- No private credentials or real sensitive data shown
- Include project title and team details in video description
