---
id: T-8960
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: trial
created: 2026-11-30T17:41:21Z
updated: 2026-11-30T17:41:21Z
asked: derived
trigger: trial
---
# Self-fix T-4687 didn't hold: its trigger ci fired again
## Raw request
> Self-fix T-4687 didn't hold: its trigger ci fired again
> (the key was seen 45 times in the 30 days before the fix and 10 times in the 14 days after it landed; to revert locally: git log --grep T-4687 names its commit, git revert it; or fix the cause again)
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
- 2026-11-30T17:41:21Z created
## Follow-ups captured
