---
id: T-6370
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-25T10:05:22Z
updated: 2026-12-02T23:02:01Z
asked: derived
inferred_deps: [T-6159]
inferred_why: T-6159: named in its request
done_in: T-6653
---
# Sampo lane resume --force stops the builder and removes the lane's worktree first, then…
## Raw request
> FIX: sampo lane resume --force stops the builder and removes the lane's worktree first, then refuses at the load gate ('the host is loaded … no new lane'), leaving the task with no builder and no lane; the next resume says 'has no builder to resume (fm lane brief)'. Seen 2026-11-25 10:04Z on T-6331 and T-6159. Check every refusal (load, backlog, leases) before any destructive step, or roll back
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
- 2026-11-25T10:05:22Z created
- 2026-11-26T01:50:07Z batched into T-6653
- 2026-12-02T23:02:01Z done in T-6653 (batch)
## Follow-ups captured
