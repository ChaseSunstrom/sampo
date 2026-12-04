---
id: T-6041
type: SECURITY
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-23T00:33:53Z
updated: 2026-11-26T01:49:58Z
asked: derived
batched_in: T-6642
---
# SECURITY: core.worktree_id and lanes.review_tree run unhardened git inside a lane after…
## Raw request
> SECURITY: core.worktree_id and lanes.review_tree run unhardened git inside a lane after an untrusted session (fix session, builders): every trusted git call in a lane needs -c core.fsmonitor= -c core.hooksPath=/dev/null -c diff.external= and --no-ext-diff; sweep all git calls on lane worktrees (train._git, lanes, core) through one hardened helper with a walker test (found by T-5707's builder)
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
- 2026-11-23T00:33:53Z created
- 2026-11-26T01:49:58Z batched into T-6642
## Follow-ups captured
