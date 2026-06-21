# Project Description - Nexus Sentinel Data Lineage Firewall

## Problem

MCP-enabled agents can chain many tools in one workflow. A common failure mode is **cross-tool data exfiltration**:

1. A trusted internal tool exposes customer data.
2. Another tool transforms it.
3. A later tool sends it outside the organization.

Traditional prompt moderation does not catch this full path risk. Teams need runtime-aware policy based on where data travels, not just what users type.

## Solution

Nexus Sentinel introduces a **Data Lineage Firewall** for AI agents.

It tracks data artifacts across MCP tool calls, assigns sensitivity classes, and evaluates each artifact-to-tool transition against policy. The engine returns:

- Per-step decisions (`allow`, `escalate`, `block`)
- Explainable findings with evidence
- Session risk score (prompt + lineage)
- Enforceable policy output for runtime controls

## How it works

1. Ingest prompt and `session_steps` representing MCP tool-chain actions.
2. Tag produced artifacts as `public`, `internal`, `sensitive`, or `restricted`.
3. Infer tool categories (internal API, external network, terminal, storage, database, secrets).
4. Evaluate transitions from each input artifact to destination tool category.
5. Build a lineage graph and generate policy controls (blocked steps, approval requirements, safe execution controls).

## What makes it unique

- Lineage-aware enforcement instead of prompt-only filtering.
- Explainable artifact-level risk reasons for every step.
- Visual graph UI for judges and developers to understand decisions instantly.
- Practical path to production through machine-readable outputs.

## Target users

- Teams building MCP-powered copilots and agent workflows
- Security-conscious startups moving AI prototypes to production
- Platform teams adding governance to agent execution

## Impact

Nexus Sentinel prevents unsafe data movement while preserving legitimate automation. This increases trust, reduces accidental leaks, and gives teams a concrete control layer for agentic systems.
