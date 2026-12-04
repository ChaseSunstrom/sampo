---
id: T-5333
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/kalevala_screen.py, plugin/tests/test_kalevala_screen.py]
depends_on: [T-5043]
source: user
created: 2026-11-19T06:14:02Z
updated: 2026-11-26T01:49:54Z
parent: T-4339
big_key: screen
big_sig: 7108f4f3
harness_plan: big
batched_in: T-6637
---
# Cheap screening first and the measured per-level projection
## Raw request
> Child screen of T-4339 (Depth): Cheap screening first and the measured per-level projection
## Interpretation
T-4339's Design, the interfaces this child touches:
- none names its files: read T-4339's Design
## Assumptions (confidence)
## Acceptance criteria
- [ ] halving keeps the top share at each cheaper rung (a scenario subset on a local stage model, then the full set) so only the promising few reach a full run, ties kept in a stable order; rates reads per rung Claude spend, local seconds and wall seconds per graded pair from journal and cache rows and marks a rung with none as default; project(depth, base, frac, rates) gives per level Claude spend, local GPU hours and wall time, the Claude spend falling level over level and the total under twice the level 1 budget — verify with `python3 plugin/tests/run.py test_kalevala_screen`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] tests first, then kalevala_screen.py: halving(rungs, keep), rates(rows) and project(depth, base, frac, rates) on levelcache budget and ticks  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:14:02Z created
- 2026-11-19T06:20:23Z set depends_on=['T-5043']
- 2026-11-26T01:49:54Z batched into T-6637
## Follow-ups captured
