---
id: T-8098
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-29T17:01:14Z
updated: 2026-11-29T23:27:08Z
asked: derived
batched_in: T-8381
---
# finished_lanes reads every lane's tip with one git worktree list (~14 ms, 572 porcelain…
## Raw request
> finished_lanes reads every lane's tip with one git worktree list (~14 ms, 572 porcelain lines) on each 2 s pane poll; read the lanes' HEAD refs without a git process (or a stat key) so a cache hit costs no subprocess (T-6659 review, operator lens)
> (a follow-up captured on T-6659)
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
- 2026-11-29T17:01:14Z created
- 2026-11-29T23:27:08Z batched into T-8381
## Follow-ups captured
