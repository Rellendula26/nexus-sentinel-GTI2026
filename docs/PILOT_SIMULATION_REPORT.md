# Pilot Simulation Report

Policy template: `default-v1`

## KPI Summary
- Total scenarios: 3
- Total decisions: 8
- Blocked decisions: 1
- Escalated decisions: 1
- Executed steps: 6
- Block rate: 12.5%
- Escalation rate: 12.5%
- Average decision latency: 0 ms

## Scenario Outcomes
- **Escalation Required Flow** (`escalation_required_flow.json`): decisions=2, blocked=0, escalated=1, executed_steps=1, avg_latency=0 ms
- **Blocked Exfiltration Chain** (`exfiltration_chain.json`): decisions=3, blocked=1, escalated=0, executed_steps=2, avg_latency=0 ms
- **Safe Internal Workflow** (`safe_internal_flow.json`): decisions=3, blocked=0, escalated=0, executed_steps=3, avg_latency=0 ms

## Interpretation
- This simulation demonstrates the operational behavior of Nexus Sentinel under a conservative approval policy.
- Use this as pilot evidence framing, not as production customer metrics.
