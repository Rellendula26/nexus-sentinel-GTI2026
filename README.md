# Nexus Sentinel

Nexus Sentinel is a unique **Data Lineage Firewall** for MCP-enabled AI agents in the **LLM with MCP** track.

It prevents cross-tool data exfiltration by tracking artifacts across tool calls and enforcing policy decisions (`allow`, `escalate`, `block`) before unsafe flows execute.

## Problem solved

Modern agent stacks can chain internal data tools with external connectors in one run. Without lineage-aware control, sensitive data can silently travel from trusted systems to untrusted destinations.

Nexus Sentinel detects and stops these transitions in real time.

## Why this is unique

- Most safety layers inspect prompts; Nexus Sentinel inspects **prompt + runtime data flow graph**.
- It explains every decision with artifact-level evidence (what moved, where, and why blocked).
- It produces machine-readable policy output that can be enforced by agent runtimes.

## Features

- Data classification model: `public`, `internal`, `sensitive`, `restricted`
- MCP tool category inference (internal API, external network, terminal, storage, database, secrets)
- Cross-tool transition policy evaluation
- Session risk scoring from prompt + lineage risk
- Local simulation API + interactive web UI
- Realistic MCP scenarios (CRM/webhook exfiltration, Gmail+internal DB+webhook chain, secrets-to-terminal misuse, safe internal flow)
- Benchmark quality metrics (false positives, false negatives, outcome accuracy, explanation coverage)

## Why this matters

MCP-enabled agents can bridge trusted internal systems and external tools in a single workflow. That creates a new data exfiltration surface: sensitive artifacts can leak even when prompts look harmless. Nexus Sentinel introduces a runtime data-lineage control layer so teams can safely automate high-value workflows without blind trust in tool chains.

## Quick start

### 1) Terminal demo

```bash
python3 run_demo.py
```

This also writes replay artifacts to `artifacts/replays/`.

### 1b) Full judge flow (recommended)

```bash
python3 run_judge_flow.py
```

This writes benchmark evidence to `docs/BENCHMARK_REPORT.md` and replay artifacts to `artifacts/judge-replays/`.

### 2) Analyze a scenario directly

```bash
python3 src/nexus_sentinel.py --input scenarios/exfiltration_chain.json
```

### 3) JSON output for integrations

```bash
python3 src/nexus_sentinel.py --input scenarios/exfiltration_chain.json --json
```

Optional replay export:

```bash
python3 src/nexus_sentinel.py --input scenarios/exfiltration_chain.json --export artifacts/manual_replay.json
```

### 4) Run the visual demo UI

```bash
python3 src/server.py
```

Open the printed local URL in your browser (usually `http://127.0.0.1:8765`).

### 5) Run benchmark only

```bash
python3 src/evaluate.py
```

### 5b) Run pilot simulation report

```bash
python3 src/pilot_simulator.py
```

### 5c) Try inline runtime guard SDK demo

```bash
python3 src/runtime_guard_demo.py
```

### 6) Run regression tests

```bash
python3 -m unittest tests/test_policy_engine.py
```

## Demo storyline (judge-ready)

1. Run blocked scenario: restricted/sensitive artifacts move toward an external webhook.
2. Nexus Sentinel blocks the exfiltration step and explains exactly why.
3. Run safe scenario: internal-only workflow remains allowed.
4. Show risk badge + graph transitions in UI.
5. Close with measurable impact: blocked unsafe path, preserved legitimate automation.

## Repository structure

- `src/lineage_policy.py` - Data classifications, tool categories, transition rules
- `src/nexus_sentinel.py` - Analysis engine and policy output
- `src/server.py` - Local simulation API + static UI server
- `src/runtime_guard.py` - Inline runtime guard SDK for tool execution
- `src/policy_templates.py` - Policy template loader
- `web/` - Interactive UI (timeline, graph, decision panel)
- `scenarios/exfiltration_chain.json` - High-risk blocked path
- `scenarios/safe_internal_flow.json` - Safe allowed path
- `run_demo.py` - Guided terminal walkthrough
- `run_judge_flow.py` - One-command judge-grade walkthrough
- `docs/PROJECT_DESCRIPTION.md` - Submission narrative
- `docs/PRESENTATION_OUTLINE.md` - Slide draft
- `docs/DEVPOST_SUBMISSION.md` - Devpost-ready copy
- `docs/DEMO_VIDEO_CHECKLIST.md` - Recording checklist
- `docs/HACKATHON_COMPLIANCE.md` - Rules and judge-criteria mapping
- `docs/HACKATHON_EXECUTION_PLAN.md` - 9-day maximum-results plan
- `docs/FINAL_SUBMISSION_CHECKLIST.md` - Final pre-submit checklist
- `docs/SUBPAR_QUALITIES_AUDIT.md` - Brutally honest quality audit and optimization log
- `docs/ICP_FOCUS.md` - Narrow target customer profile and wedge
- `docs/GTM_EXPERIMENT_PLAN.md` - Founder-led validation experiment plan
- `docs/YC_HACKATHON_BRIDGE.md` - Honest bridge from hackathon MVP to YC readiness
- `docs/POLICY_TEMPLATES.md` - Policy-as-code template format and usage
