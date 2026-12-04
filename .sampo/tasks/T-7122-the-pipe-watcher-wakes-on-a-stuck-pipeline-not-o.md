---
id: T-7122
type: FIX
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/sentinel.py, plugin/tests/test_sentinel.py]
depends_on: [T-7061]
source: discovered
created: 2026-11-27T04:11:16Z
updated: 2026-11-29T23:27:15Z
asked: derived
batched_in: T-8387
---
# The pipe watcher wakes on a stuck pipeline, not only a crashed one: parks, idle slots, no merges
## Raw request
> The pipe watcher wakes on a stuck pipeline, not only a crashed one: parks, idle slots, no merges
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] a land line 'parked T-N: <reason>' (the real land.log format, fixture copied from it) is the kind 'lane parked', run through its remedy slot (T-7110's resume when present) and woken only when the remedy is absent or fails; the 'pipeline fix parked' kind matches the land's real line for a lane that changes the pipeline's own modules — verify with `python3 plugin/tests/run.py test_sentinel -k LaneParked`
- [ ] the runner journal showing at least half its slots free with open queued work for 15 min (the 'N slots free, none filled; X no scope, Y L tier' line) is the kind 'slots idle', woken once with the skip counts — verify with `python3 plugin/tests/run.py test_sentinel -k SlotsIdle`
- [ ] no merge on trunk for 60 min while a finished lane waits on a merge, or a lane held 'not reviewed at this tip [lane pilot: not started]' for 10 min, is the kind 'merges stalled'; the held lane's remedy starts its pilot, and the wake names the lanes — verify with `python3 plugin/tests/run.py test_sentinel -k MergesStalled`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Failing tests first: LaneParked, SlotsIdle, MergesStalled with fixtures from the real land.log and runner journal lines  <- CURRENT
2. [ ] sentinel.py: the three kinds, state kinds read each poll from the journal line and the trunk log, each with a remedy slot
3. [ ] docs: the fmsentinel map entry, CHANGELOG
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-27T04:11:16Z created
- 2026-11-29T23:27:15Z batched into T-8387
## Follow-ups captured
