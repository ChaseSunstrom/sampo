---
id: T-6930
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-26T16:47:50Z
updated: 2026-12-02T12:34:43Z
asked: derived
inferred_deps: [T-6626]
inferred_why: T-6626: named in its request
done_in: T-8351
---
# A lane's builder wrote ~/.cache/claude-ops/t3207_repro.py outside its worktree (T-6626,…
## Raw request
> FIX: a lane's builder wrote ~/.cache/claude-ops/t3207_repro.py outside its worktree (T-6626, 2026-11-25) though T-6166 (done) confines interpreter writes in a lane: find the write path T-6166 misses and close it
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
- 2026-11-26T16:47:50Z created
- 2026-11-29T23:26:30Z batched into T-8351
- 2026-12-02T12:34:43Z done in T-8351 (batch)
## Follow-ups captured
