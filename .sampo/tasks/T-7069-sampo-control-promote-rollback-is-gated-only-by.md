---
id: T-7069
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-27T02:02:12Z
updated: 2026-12-02T03:09:39Z
asked: derived
inferred_deps: [T-7045]
inferred_why: T-7045: named in its request
done_in: T-8288
---
# Sampo control promote|rollback is gated only by cwd and FOREMAN_WORKER_OF, so a…
## Raw request
> FIX: sampo control promote|rollback is gated only by cwd and FOREMAN_WORKER_OF, so a same-user builder can cd to the main checkout and pin its own unreviewed commit; gate promote and rollback in the guard (Bash PreToolUse, sampo ask category) (T-7045 review, medium)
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
- 2026-11-27T02:02:12Z created
- 2026-11-29T23:25:17Z batched into T-8288
- 2026-12-02T03:09:39Z done in T-8288 (batch)
## Follow-ups captured
