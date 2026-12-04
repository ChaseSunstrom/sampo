---
id: T-6220
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-23T06:06:22Z
updated: 2026-12-02T05:52:42Z
asked: derived
done_in: T-6843
---
# A pilot that ends 'not awaiting a merge' only because the lane's last commit is inside…
## Raw request
> A pilot that ends 'not awaiting a merge' only because the lane's last commit is inside the quiet window (a resolver's commit, T-6164 at 05:34) is never retried: the lane sits resolved, accepted-at-old-tip and unreviewed until the lead runs the pilot by hand; pilotsig re-spawns the pilot once the quiet window ends when that was the only reason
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
- 2026-11-23T06:06:22Z created
- 2026-11-26T01:51:48Z batched into T-6843
- 2026-12-02T05:52:42Z done in T-6843 (batch)
## Follow-ups captured
