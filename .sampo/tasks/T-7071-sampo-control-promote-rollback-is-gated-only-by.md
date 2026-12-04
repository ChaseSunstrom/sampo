---
id: T-7071
type: FEATURE
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-27T02:02:41Z
updated: 2026-11-27T02:03:43Z
asked: derived
---
# Sampo control promote|rollback is gated only by cwd and FOREMAN_WORKER_OF, so a…
## Raw request
> sampo control promote|rollback is gated only by cwd and FOREMAN_WORKER_OF, so a same-user builder can cd to the main checkout and pin its own unreviewed commit; gate promote and rollback in the guard (Bash PreToolUse, sampo ask category) (T-7045 review, medium)
> (a follow-up captured on T-7045)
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
- 2026-11-27T02:02:41Z created
- 2026-11-27T02:03:43Z dropped: duplicate of T-7069 (same follow-up, filed twice)
## Follow-ups captured
