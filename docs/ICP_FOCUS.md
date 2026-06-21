# ICP Focus (Hackathon Scope)

## Primary ICP

Mid-market B2B SaaS teams deploying customer-support or RevOps AI agents with tool access to:
- CRM systems
- Internal analytics/storage
- External communication endpoints (webhooks, chat, email APIs)

## Buyer and User

- **Economic buyer**: Head of Security / Engineering leadership
- **Primary user**: Platform engineer or AI infra engineer
- **Secondary user**: Compliance / trust team

## Pain Statement

"We want autonomous agents in production, but we cannot trust cross-tool data movement without enforceable runtime controls and auditable decisions."

## Wedge Use Case

Support agent flow:
1. Read customer records from CRM
2. Transform/summarize internally
3. Attempt external handoff

Nexus Sentinel blocks unsafe data egress, escalates ambiguous transfers, and allows safe internal workflows.

## Non-Goals (for now)

- Broad "security for every AI app" positioning
- Generic compliance automation without runtime enforcement
- Deep SIEM/SOAR integrations before design-partner pull
