# Devpost Draft Copy

## Project Title
Nexus Sentinel Data Lineage Firewall

## Elevator Pitch
Nexus Sentinel prevents cross-tool data exfiltration in MCP-enabled AI agents by tracking data lineage across tool calls and enforcing transition policies in real time.

## What problem does your project solve?
Agent workflows can move sensitive data from trusted internal systems to external endpoints through multi-step tool chains. Most safety systems focus on prompt filtering and miss these downstream transitions. This creates practical security and compliance risk for real deployments.

## How does your project work?
Input:
- User prompt
- Tool-chain execution plan (`session_steps`)

Engine:
- Classifies artifacts (`public`, `internal`, `sensitive`, `restricted`)
- Infers destination tool categories (internal API, external network, terminal, storage, database, secrets)
- Evaluates each artifact-to-tool transition against firewall policy

Output:
- Per-step decision (`allow`, `escalate`, `block`)
- Explainable findings with evidence
- Combined prompt + lineage risk score
- Policy object with blocked steps and session controls
- Benchmark quality metrics (false positives, false negatives, outcome accuracy, explanation coverage)

## Built with
- Python 3
- JSON policy and lineage graph outputs
- Local HTTP simulation API
- Vanilla web UI for interactive timeline and graph visualization

## Challenges we ran into
- Designing clear policies that are strict on exfiltration but permissive on safe internal workflows
- Making decisions explainable enough for judges and non-security users
- Building a visual graph interface without heavyweight dependencies

## Accomplishments we are proud of
- Working MVP that blocks a realistic exfiltration chain
- Interactive UI showing exactly where and why a workflow is denied
- Multi-scenario demo: blocked high-risk paths, escalation-required path, and safe low-risk path
- Submission-ready docs, demo flow, and presentation structure

## What we learned
- Runtime data lineage is essential for MCP agent governance
- Explainability is critical for human trust in autonomous systems
- Security products need to reduce false positives to stay usable

## What's next for Nexus Sentinel
- Live MCP manifest ingestion and policy auto-generation
- Team-based policy profiles and role-aware approvals
- Compliance export mode (audit timeline + policy decision trace)

## Demo Instructions
1. Run terminal demo: `python3 run_demo.py`
2. Run visual demo server: `python3 src/server.py`
3. Open the printed local URL
4. Compare blocked exfiltration scenarios, escalation-required scenario, and safe internal workflow
5. Run `python3 src/evaluate.py` to show benchmark quality metrics
