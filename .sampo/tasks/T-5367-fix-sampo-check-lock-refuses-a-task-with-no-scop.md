---
id: T-5367
type: FIX
tier: S
status: dropped
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-19T13:46:16Z
updated: 2026-11-19T14:21:23Z
---
# FIX: sampo check --lock refuses a task with no scope without saying how to give it one;…
## Raw request
> FIX: sampo check --lock refuses a task with no scope without saying how to give it one; name the command (sampo task set ID scope=... or the files from the diff) in the refusal (noticed by the T-5361 builder, 2026-11-19)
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
- 2026-11-19T13:46:16Z created
- 2026-11-19T14:21:23Z dropped: already met on trunk: _check_lock's no-scope refusal (cli.py:7764, since 7774962f6, T-4648) names sampo task set ID scope=<files> and the Behaviour lock none: section; files from the diff don't help at lock time, which comes before the first edit
## Follow-ups captured
