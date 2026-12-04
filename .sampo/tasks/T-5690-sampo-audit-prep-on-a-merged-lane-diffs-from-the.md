---
id: T-5690
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-22T06:20:55Z
updated: 2026-11-26T01:50:54Z
batched_in: T-6743
---
# Sampo audit prep on a merged lane diffs from the task's stale base (base: field), so…
## Raw request
> sampo audit prep on a merged lane diffs from the task's stale base (base: field), so T-4265's and T-4278's review briefs carried 182k-line diffs of other tasks' work; reviewers had to pick the task's hunks by hand. Fix: for a merged lane, diff the lane's own commits (the merge commit's second parent against its first, or git diff merge-base..tip restricted to the lane's commits), and say the range in the brief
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
- 2026-11-22T06:20:55Z created
- 2026-11-26T01:50:54Z batched into T-6743
## Follow-ups captured
