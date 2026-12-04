---
id: T-4264
type: CLEAN
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-11T12:13:12Z
updated: 2026-11-29T23:25:09Z
batched_in: T-8281
---
# train._ship_run and release._run_test each hand-roll 'child output to a file,…
## Raw request
> CLEAN: train._ship_run and release._run_test each hand-roll 'child output to a file, wait(timeout), killpg' (the T-2255 hazard: a read loop on a pipe is not a deadline): one shared helper in core, used by both and by any other caller that reads a child's pipe in a for loop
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
- 2026-11-11T12:13:12Z created
- 2026-11-29T23:25:09Z batched into T-8281
## Follow-ups captured
