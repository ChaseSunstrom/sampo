---
id: T-4350
type: FIX
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-11T17:53:49Z
updated: 2026-11-26T01:50:13Z
batched_in: T-6664
---
# FIX: the PreToolUse hook refused a Monitor call whose command was 'while kill -0 PID; do…
## Raw request
> FIX: the PreToolUse hook refused a Monitor call whose command was 'while kill -0 PID; do sleep 20; done; echo ended; tail -n 6 FILE' with 'a foreground wait loop holds this session idle … run it … as a Monitor': the call WAS a Monitor (2026-11-11). The wait-loop rule reads the command text and not the tool that runs it; a Monitor or a run_in_background command is exactly the advised form and must pass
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
- 2026-11-11T17:53:49Z created
- 2026-11-26T01:50:13Z batched into T-6664
## Follow-ups captured
