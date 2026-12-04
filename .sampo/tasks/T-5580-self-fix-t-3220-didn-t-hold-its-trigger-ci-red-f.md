---
id: T-5580
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: trial
created: 2026-11-22T05:54:16Z
updated: 2026-11-26T01:51:02Z
trigger: trial
batched_in: T-6759
---
# Self-fix T-3220 didn't hold: its trigger ci-red fired again
## Raw request
> Self-fix T-3220 didn't hold: its trigger ci-red fired again
> (the key was seen 13 times in the 30 days before the fix and 71 times in the 14 days after it landed; to revert locally: git log --grep T-3220 names its commit, git revert it; or fix the cause again)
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
- 2026-11-22T05:54:16Z created
- 2026-11-26T01:51:02Z batched into T-6759
## Follow-ups captured
