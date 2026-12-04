---
id: T-5783
type: FIX
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-22T09:08:31Z
updated: 2026-11-26T01:51:23Z
batched_in: T-6799
---
# The user's rule no longer holds: Parallel Missions 5-8 (user steer 2026-10-31) stays: an L stays in the main thr…
## Raw request
> [steer-check 77462e27@189f8e34c265] fm genesis steer (T-2350): the user's rule `Parallel Missions 5-8 (user steer 2026-10-31) stays: an L stays in the main thr…` has the check `python3 plugin/tests/run.py test_lanes`, and at commit 189f8e34c265 it fails: exit 1: FAILED (1 classes: test_lanes.Lanes). Fix what broke the rule; the rule stands until the user's own steer reverses it.
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-22T09:08:31Z created
- 2026-11-26T01:51:23Z batched into T-6799
## Follow-ups captured
