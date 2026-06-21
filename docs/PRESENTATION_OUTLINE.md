# Presentation Outline (8-10 Slides)

## Slide 1 - Title
- Nexus Sentinel Data Lineage Firewall
- "Stop cross-tool data exfiltration in MCP agent workflows"

## Slide 2 - The Core Problem
- Agents can move sensitive data across many tools in seconds
- Biggest risk is not a single prompt, but a multi-step tool chain

## Slide 3 - Why Current Guardrails Miss It
- Prompt filters do not track downstream tool hops
- Logging after execution is too late to prevent leaks

## Slide 4 - Product Innovation
- Runtime lineage graph of artifact movement between tools
- Policy firewall decides allow / escalate / block per transition

## Slide 5 - Architecture
- Inputs: prompt + `session_steps` (MCP workflow)
- Engine: classification + tool-category inference + transition policy
- Outputs: findings, risk score, blocked steps, enforcement controls

## Slide 6 - Live Demo (Part 1: Attack Path)
- Scenario: CRM export -> transform -> external webhook
- Show artifact labels (`restricted` -> `sensitive`)
- Firewall blocks outbound step and explains reason

## Slide 7 - Live Demo (Part 2: Safe Path)
- Scenario: internal metrics report pipeline
- Show all steps allowed with low risk
- Highlight reduced alert noise and preserved productivity

## Slide 8 - Judge Metrics
- Innovation: lineage-aware MCP governance
- Technical complexity: graph + policy + explainability + API + UI
- Practicality: can integrate into real agent runtime controls

## Slide 9 - Go-to-Production Roadmap
- Real MCP manifest ingestion
- Team-level policy packs and role-based controls
- Audit exports for compliance and incident review

## Slide 10 - Closing
- "Build autonomous systems that are powerful and safe by design."
