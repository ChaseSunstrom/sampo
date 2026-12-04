---
id: T-7978
type: SECURITY
tier: L
status: captured
priority: urgent
scope: [plugin/lib/sampo/landlock.py]
depends_on: []
source: discovered
created: 2026-11-29T09:42:09Z
updated: 2026-11-29T23:27:58Z
asked: derived
batched_in: T-8423
---
# SECURITY: a confined worker in a plain checkout can move trunk: its tree grant covers…
## Raw request
> SECURITY: a confined worker in a plain checkout can move trunk: its tree grant covers .git/refs (no kernel ref guard), and refs_undo only reports a forged commit that HEAD does not reach. Fix: confine a worker from a plain checkout only in a lane worktree (kernel-guarded refs), or refuse it with a migration. Found by T-5909's review (adversary HIGH)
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
- 2026-11-29T09:42:09Z created
- 2026-11-29T23:27:58Z batched into T-8423
## Follow-ups captured
