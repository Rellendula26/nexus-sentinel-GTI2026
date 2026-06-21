# Final 8-Slide Deck Copy

## Slide 1 - Title
Nexus Sentinel Data Lineage Firewall  
Preventing cross-tool data exfiltration in MCP-enabled AI agents

## Slide 2 - Problem
- Agent risk is multi-step, not single-step
- Sensitive data can move from trusted internal tools to external endpoints in one run
- Prompt-only moderation misses downstream tool-chain risk

## Slide 3 - Why Existing Guardrails Fail
- They inspect user intent but not runtime data movement
- Logging after execution is too late
- Teams need pre-execution and in-flight policy enforcement

## Slide 4 - Our Solution
- Data lineage tracking for every artifact and tool hop
- Classification model: `public`, `internal`, `sensitive`, `restricted`
- Policy decisions at each transition: `allow`, `escalate`, `block`
- Explainable findings and enforceable policy output

## Slide 5 - How It Works
- Input: prompt + `session_steps`
- Engine: tool-category inference + transition policy evaluator + risk scoring
- Output: lineage graph, decision timeline, benchmark metrics, session controls

## Slide 6 - Live Demo
- Scenario A: blocked exfiltration chain (high risk)
- Scenario B: escalation-required external share (approval needed)
- Scenario C: safe internal workflow (allowed)
- Visual dashboard + benchmark summary for judge clarity

## Slide 7 - Results and Impact
- 3 scenario benchmark:
  - 1 blocked
  - 1 escalated
  - 1 allowed-only
- Stops dangerous data movement while preserving legitimate automation
- Practical for teams deploying MCP-powered workflows

## Slide 8 - Why This Matters
- Security layer for the agentic era
- Runtime governance with explainability and audit trail potential
- Roadmap: live connectors, policy packs, approval workflows, enterprise controls
