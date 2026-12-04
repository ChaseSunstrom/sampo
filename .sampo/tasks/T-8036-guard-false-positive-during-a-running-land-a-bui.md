---
id: T-8036
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-29T14:01:12Z
updated: 2026-11-29T23:27:11Z
asked: derived
batched_in: T-8383
---
# Guard false positive: during a running land, a builder's 'env -C <lane worktree> git…
## Raw request
> FIX: guard false positive: during a running land, a builder's 'env -C <lane worktree> git commit …' is refused as a main-checkout commit while 'git -C <lane worktree> commit …' passes; the commit-target reader should take env's -C/--chdir directory as the cwd (T-8029's builder could not commit)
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
- 2026-11-29T14:01:12Z created
- 2026-11-29T23:27:11Z batched into T-8383
## Follow-ups captured
