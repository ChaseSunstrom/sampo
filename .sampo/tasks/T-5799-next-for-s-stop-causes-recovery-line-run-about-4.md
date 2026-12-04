---
id: T-5799
type: PERFORMANCE
tier: S
status: planned
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-22T09:52:34Z
updated: 2026-11-26T01:50:50Z
inferred_deps: [T-5789]
inferred_why: T-5789: named in its request
batched_in: T-6735
---
# next_for's stop_causes/recovery_line run about 49 git calls per fm ui build (2.0 s of the 3.4 s T-5789 measured): cache per lane keyed on its tip and lane_stop
## Raw request
> next_for's stop_causes/recovery_line run about 49 git calls per fm ui build (2.0 s of the 3.4 s T-5789 measured): cache per lane keyed on its tip and lane_stop
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] a second fm ui build with no lane change makes no git call from stop_causes or recovery_line — verify with `python3 plugin/tests/run.py test_watch -k next_for_git_calls`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] test-first: count git calls across two builds of a seeded 10-lane fixture, then cache each lane's stop causes and recovery line keyed on (tip, lane_stop, mtime of its brief)  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-22T09:52:34Z created
- 2026-11-26T01:50:50Z batched into T-6735
## Follow-ups captured
