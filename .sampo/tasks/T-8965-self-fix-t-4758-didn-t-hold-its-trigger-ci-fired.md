---
id: T-8965
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: trial
created: 2026-11-30T17:41:37Z
updated: 2026-11-30T17:41:37Z
asked: derived
trigger: trial
---
# Self-fix T-4758 didn't hold: its trigger ci fired again
## Raw request
> Self-fix T-4758 didn't hold: its trigger ci fired again
> (the key was seen 50 times in the 30 days before the fix and 4 times in the 14 days after it landed; to revert locally: git log --grep T-4758 names its commit, git revert it; or fix the cause again)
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
- 2026-11-30T17:41:37Z created
## Follow-ups captured
