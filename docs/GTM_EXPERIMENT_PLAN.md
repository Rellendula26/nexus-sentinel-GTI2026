# GTM Experiment Plan (Hackathon-Realistic)

## Goal

Validate whether runtime lineage enforcement is a top-3 pain for teams shipping MCP-enabled agents.

## 2-Week Experiment

## Week 1 - Discovery

- Conduct 8-12 founder-led interviews with:
  - AI platform engineers
  - security engineers
  - engineering managers
- Questions:
  - Where do agents currently access sensitive systems?
  - What is the biggest blocker to production rollout?
  - What incidents/near-misses have happened?

## Week 2 - Product Validation

- Run 3 live demos using Nexus Sentinel scenarios plus one custom workflow per team.
- Measure:
  - number of high-risk steps blocked
  - number of escalations required
  - qualitative trust score before/after demo
- Ask for:
  - design partner commitment
  - pilot success criteria
  - intro to budget owner

## Success Criteria

- At least 3 teams confirm this is a critical blocker to deployment
- At least 2 design partner commitments
- At least 1 explicit paid-pilot path discussion

## Evidence to capture

- Interview notes with exact pain language
- Pilot simulation report (`docs/PILOT_SIMULATION_REPORT.md`)
- Replay artifacts from live walkthroughs (`artifacts/judge-replays/`)

## Constraint

Do not claim production traction until pilots are live and measurable.
