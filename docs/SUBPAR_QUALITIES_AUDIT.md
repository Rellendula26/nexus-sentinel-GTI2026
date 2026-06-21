# Nexus Sentinel Subpar Qualities Audit

This document is intentionally critical. It lists where the app is currently weak and what must improve for stronger hackathon and startup outcomes.

## Severity Rubric

- **P0**: Demo-breaker or trust-breaker
- **P1**: Material weakness that hurts judging quality
- **P2**: Important polish or scale concern
- **P3**: Nice-to-have enhancement

## Current Subpar Qualities

## P0

1. **No automated regression tests**
   - Risk: a small change can silently break scoring or policy outcomes before submission.
   - Fix: add deterministic tests for allow/escalate/block paths and endpoint contract shape.

## P1

2. **UI has weak failure handling**
   - Risk: network or API issues produce a confusing experience during live demo.
   - Fix: add request error banners, loading states, and safe fallbacks.

3. **Benchmark output is not exportable in-report format**
   - Risk: hard to show evidence quickly in slides or docs.
   - Fix: add markdown benchmark report export.

4. **Risk narrative is not explicit enough in outputs**
   - Risk: judges may see numbers but not the quick takeaway.
   - Fix: add concise "storyline insight" text and top recommendations in UI.

## P2

5. **Graph layout is static and can overlap for longer workflows**
   - Risk: harder readability when adding more scenarios.
   - Fix: dynamic x/y positioning by node count and text truncation.

6. **No explicit confidence or quality indicator for policy outcome**
   - Risk: output feels binary without uncertainty communication.
   - Fix: add confidence band based on signal richness.

7. **Port fallback works but chosen URL is not machine-exposed**
   - Risk: scripts cannot easily consume selected runtime URL.
   - Fix: expose active port in health endpoint metadata.

## P3

8. **No persistent session replay export**
   - Risk: weaker post-demo audit story.
   - Fix: add optional run artifact JSON file export.

## Iterative Optimization Plan (Now)

1. Add tests for policy decisions and analyzer contract.
2. Improve UI reliability and judge-facing clarity.
3. Add benchmark markdown export and richer summary.
4. Improve server metadata for selected port.

## Optimization Log

- **Iteration 0**: Audit created, improvements pending.
- **Iteration 1**: Implemented P0/P1 fixes:
  - Added regression tests (`tests/test_policy_engine.py`)
  - Added UI loading/error handling and recommendation panel
  - Added benchmark markdown export (`src/evaluate.py --markdown-output`)
  - Added health metadata with active host/port/base URL in `src/server.py`
- **Iteration 2**: Added final pitch assets and judge-flow benchmark report generation.
- **Iteration 3**: Closed remaining major gaps:
  - Replaced confidence heuristic with signal-based confidence model using lineage metrics.
  - Added replay export capability (`--export`) and integrated exports into demo/judge flows.
  - Extended tests to validate confidence field contract and replay envelope export.

## Current Status

- Fixed: #1, #2, #3, #4, #7
- Partially addressed: #5 (improved dynamic layout for larger node sets)
- Fixed in iteration 3: #6 (signal-based confidence band), #8 (session replay export artifacts)
- Remaining backlog: deeper graph rendering for very large workflows (future)
