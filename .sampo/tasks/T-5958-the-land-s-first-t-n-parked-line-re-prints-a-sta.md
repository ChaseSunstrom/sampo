---
id: T-5958
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-22T19:46:07Z
updated: 2026-12-02T06:08:21Z
asked: derived
done_in: T-6764
---
# The land's '--first T-N: parked' line re-prints a stale in-memory park reason after the lane's tip moved: say it waits to be re-judged
## Raw request
> The land's '--first T-N: parked' line re-prints a stale in-memory park reason after the lane's tip moved: say it waits to be re-judged
## Interpretation
T-5180 2026-11-22: parked once at 13:08:30 (a real red, fixed at 13:18), then '--first T-5180: parked: its merge turns the repo-shape classes red' printed at 13:17, 13:27 and 13:37 though no train held it (land.log trains 3-5 lack it). train.py:4153 takes why from the long-running land's in-memory parked list via _first_state (train.py:3319-3320); the re-judge at train.py:4121 needs the lane counted finished (accepted_at after its last commit), which each new builder commit undoes. Three echoes read as three failed lands and cost a diagnosis round. Reading 1 (chosen): when the lane's tip differs from the tip it was parked at, print 'parked at <old> for <reason>; tip is now <new>: re-accept to be judged again'; drop the entry when the brief's lane_stop is cleared.
## Assumptions (confidence)
## Acceptance criteria
- [ ] a lane parked at tip A whose tip is now B is reported as waiting for a re-accept naming both tips, never with A's reason as a fresh park; a lane still at A keeps the reason — verify with `python3 plugin/tests/run.py test_train -k StaleParkEcho`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] test-first in test_train: a parked lane whose tip moves; then compare tested[t] with the tip in the --first report  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-22T19:46:07Z created
- 2026-11-26T01:51:05Z batched into T-6764
- 2026-12-02T06:08:21Z done in T-6764 (batch)
## Follow-ups captured
