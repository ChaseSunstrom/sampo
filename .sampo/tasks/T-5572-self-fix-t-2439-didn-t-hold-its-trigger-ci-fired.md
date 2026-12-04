---
id: T-5572
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: trial
created: 2026-11-22T05:53:57Z
updated: 2026-11-26T01:51:31Z
trigger: trial
batched_in: T-6811
---
# Self-fix T-2439 didn't hold: its trigger ci fired again
## Raw request
> Self-fix T-2439 didn't hold: its trigger ci fired again
> (the key was seen 2 times in the 30 days before the fix and 39 times in the 14 days after it landed; to revert locally: git log --grep T-2439 names its commit, git revert it; or fix the cause again)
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
- 2026-11-22T05:53:57Z created
- 2026-11-26T01:51:31Z batched into T-6811
## Follow-ups captured
