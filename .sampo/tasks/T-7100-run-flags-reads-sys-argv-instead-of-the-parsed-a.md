---
id: T-7100
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-27T03:15:57Z
updated: 2026-11-29T23:27:17Z
asked: derived
inferred_deps: [T-7051]
inferred_why: T-7051: named in its request
batched_in: T-8388
---
# _run_flags` reads `sys.argv` instead of the parsed args, which is fragile if `cmd_run`…
## Raw request
> _run_flags` reads `sys.argv` instead of the parsed args, which is fragile if `cmd_run` is called programmatically. Its own task
> (noticed by an agent; research T-7051-review)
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
- 2026-11-27T03:15:57Z created
- 2026-11-29T23:27:17Z batched into T-8388
## Follow-ups captured
