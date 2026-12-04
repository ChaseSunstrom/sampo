---
id: T-5577
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: trial
created: 2026-11-22T05:54:08Z
updated: 2026-11-26T01:51:31Z
trigger: trial
batched_in: T-6811
---
# Self-fix T-2560 didn't hold: its trigger ci fired again
## Raw request
> Self-fix T-2560 didn't hold: its trigger ci fired again
> (the key was seen 3 times in the 30 days before the fix and 74 times in the 14 days after it landed; to revert locally: git log --grep T-2560 names its commit, git revert it; or fix the cause again)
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
- 2026-11-22T05:54:08Z created
- 2026-11-26T01:51:31Z batched into T-6811
## Follow-ups captured
