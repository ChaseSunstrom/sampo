---
id: T-3301
type: RESEARCH
tier: M
status: captured
priority: urgent
scope: []
depends_on: []
source: self
created: 2026-11-06T03:46:05Z
updated: 2026-11-27T02:12:45Z
friction_at: 2026-11-27T12:50:07Z
batched_in: T-6616
---
# Improve fm code: sampo mission + sampo ideas from the user's friction
## Raw request
> fm code run killed
> (the user's friction with fm code: run fm mission --request on it, then sampo ideas, then a build round)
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
- 2026-11-06T03:46:05Z created
- 2026-11-06T03:46:05Z run friction: killed: a run was left unfinished (killed outright)
- 2026-11-06T19:32:13Z run friction: preflight: --ask answers questions only, and the planner planned
- 2026-11-06T19:33:08Z run friction: preflight: the model gave no valid plan after repairs,
- 2026-11-06T19:37:14Z run friction: preflight: https://<host>/llm/v/chat/completions: TimeoutError('The read operation timed out')
- 2026-11-26T01:49:37Z batched into T-6616
- 2026-11-27T02:12:45Z finding: fm code already traps SIGTERM/SIGHUP (cmd_code, smith.py ~8707) and has --resume ID; a SIGKILL skips the finally, so the kill path leaves the journal for --resume. No repro of the reported kill yet; needs the user's run log.
- 2026-11-27T12:50:08Z run friction: preflight: T- is done: there's nothing to work
## Follow-ups captured
