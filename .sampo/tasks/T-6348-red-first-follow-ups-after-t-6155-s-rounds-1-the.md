---
id: T-6348
type: FIX
tier: S
status: planned
priority: normal
scope: []
depends_on: [T-6155]
source: discovered
created: 2026-11-25T09:12:09Z
updated: 2026-11-26T01:50:00Z
asked: derived
batched_in: T-6644
---
# Red-first follow-ups after T-6155's rounds: (1) the red run's scratch cap measures only the log folder, not the tree the jailed writer fills (callcards.py ~751/763); (2) a task re-planned with new criteria never gets red tests again because briefed() sees any old lane_redfirst event (redfirst.py ~494/567); (3) gate() switches a class off only after RED_MIN red-first lanes, so a class with fewer never turns off on a falling first-pass rate (redfirst.py ~746)
## Raw request
> Red-first follow-ups after T-6155's rounds: (1) the red run's scratch cap measures only the log folder, not the tree the jailed writer fills (callcards.py ~751/763); (2) a task re-planned with new criteria never gets red tests again because briefed() sees any old lane_redfirst event (redfirst.py ~494/567); (3) gate() switches a class off only after RED_MIN red-first lanes, so a class with fewer never turns off on a falling first-pass rate (redfirst.py ~746)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] the scratch cap counts the whole run tree, a re-planned task's new criteria get a red job, and the gate decision is documented and tested below RED_MIN — verify with `python3 plugin/tests/run.py test_lanes -k RedFirstFollowups`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] test-first: RedFirstFollowups red on trunk  <- CURRENT
2. [ ] tree-wide _du; briefed() keyed on the criteria digest; gate below RED_MIN
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-25T09:12:09Z created
- 2026-11-25T09:12:11Z set depends_on=['T-6155']
- 2026-11-26T01:50:00Z batched into T-6644
## Follow-ups captured
