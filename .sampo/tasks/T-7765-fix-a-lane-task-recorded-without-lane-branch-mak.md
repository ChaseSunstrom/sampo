---
id: T-7765
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-28T22:22:03Z
updated: 2026-11-30T03:17:49Z
asked: derived
done_in: T-8276
---
# FIX: a lane task recorded without lane_branch makes sampo task prove/evidence/finish run…
## Raw request
> FIX: a lane task recorded without lane_branch makes sampo task prove/evidence/finish run silently on the main checkout instead of the lane; the lane verbs must resolve the lane from the worktree or refuse, never fall back to main without saying so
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
- 2026-11-28T22:22:03Z created
- 2026-11-29T23:25:04Z batched into T-8276
- 2026-11-30T03:17:49Z done in T-8276 (batch)
## Follow-ups captured
