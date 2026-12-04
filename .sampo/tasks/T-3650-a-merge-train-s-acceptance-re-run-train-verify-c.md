---
id: T-3650
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-07T11:27:31Z
updated: 2026-11-26T01:50:17Z
batched_in: T-6671
---
# A merge train's acceptance re-run (train._verify / core.run_command) passes the caller's…
## Raw request
> FIX: a merge train's acceptance re-run (train._verify / core.run_command) passes the caller's operator switches to a lane's own criterion commands; a lane branched before T-3625 runs its old run.py, which doesn't strip them, so FOREMAN_LOAD_GATE=0 from the merge runner made T-3583's test_lanes.LoadGates red twice (2026-11-07 05:1x). Strip run.OPERATOR_SWITCHES in the env of every criterion and probe command the train runs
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
- 2026-11-07T11:27:31Z created
- 2026-11-26T01:50:17Z batched into T-6671
## Follow-ups captured
