---
id: T-4463
type: PERFORMANCE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-12T10:43:03Z
updated: 2026-11-26T01:50:34Z
batched_in: T-6703
---
# PERF: the affected check on a hub change (cli.py, core.py, hooks.py) lists about 408…
## Raw request
> PERF: the affected check on a hub change (cli.py, core.py, hooks.py) lists about 408 test modules and hit its deadline three times on a loaded host (3,303, then 1,080, then 653 classes not run, T-4223 lane 2026-11-12): each retry makes progress from the cache but a lane waits hours; the deadline should scale with the classes left and the host's load, or the check should hand over to the train's gate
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
- 2026-11-12T10:43:03Z created
- 2026-11-26T01:50:34Z batched into T-6703
## Follow-ups captured
