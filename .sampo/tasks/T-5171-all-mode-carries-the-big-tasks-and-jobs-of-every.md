---
id: T-5171
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/live.py, plugin/tests/test_live_all.py]
depends_on: [T-5165, T-5027, T-5031, T-5034]
source: user
created: 2026-11-19T06:11:25Z
updated: 2026-11-26T01:51:15Z
parent: T-4328
big_key: allmode
big_sig: b06bac7b
harness_plan: big
batched_in: T-6782
---
# All mode carries the big tasks and jobs of every project
## Raw request
> Child allmode of T-4328 (The live page and the Board): All mode carries the big tasks and jobs of every project
## Interpretation
T-4328's Design, the interfaces this child touches:
- note: relied on: T-4327 (the kit: panelfeed k6 and k7, SMIL k4, kinds load, tiles and brief), T-3730 (All mode, done: live.py:561 snapshot_all), T-4223 (big status tree, done: bigview.py:99 _tree), T-5027 (board.bigs), T-5029 (Big tasks canvas panel, replaced here), T-3731 (Sessions, Asks, Ship and CI, Usage, Guard parts), T-3739 (layouts and fillRow), T-5034 (job rows: elapsed, typical, last line, result), T-5031 (hand-registered jobs), T-3736 (conveyor and the SMIL helpers)
- note: live.py: T-3811 (a blocked lane) reworks its collector caches on trunk; serve and allmode keep to the Handler route, the board field, _slice and snapshot_all, out of _cached and _stale, so that rework rebases cleanly
## Assumptions (confidence)
## Acceptance criteria
- [ ] an All snapshot carries board.bigs and the jobs of every non-sensitive project (hand-registered ones with their why), each tagged by project, a sensitive project only by name, and a board.kit drawn from the merged snapshot with the hidden chips in its hashes, within the All budget (other projects from the 10 s per-project cache) — verify with `python3 plugin/tests/run.py test_live_all`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] _slice and snapshot_all gain bigs; jobs() adds the live hand-registered entries of the running journal with their why through the T-5031 reader (one job list); board.kit rebuilt from the merged snapshot with hide  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:11:25Z created
- 2026-11-19T06:18:53Z set depends_on=['T-5165', 'T-5027', 'T-5031', 'T-5034']
- 2026-11-26T01:51:15Z batched into T-6782
## Follow-ups captured
