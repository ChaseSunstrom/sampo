---
id: T-4866
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: ahead
created: 2026-11-17T03:44:54Z
updated: 2026-11-26T01:50:12Z
trigger: ahead
trigger_key: e8f45a42b9536bb7
batched_in: T-6662
---
# Fix manual lane train to respect checks
## Raw request
> fix manual lane train to respect checks
> 
> foresight (a model's prediction, unverified by the user): the user would otherwise say "Don't wait for the reports; fix the hold so manual `sampo lane train` respects passing checks immediately."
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
- 2026-11-17T03:44:54Z created
- 2026-11-17T03:44:55Z foresight A-117: Don't wait for the reports; fix the hold so manual `sampo lane train` respects passing checks immediately. (missed: The captured defect T-4865 is a blocker for safe manual operations and should be addressed rather than just noted while…)
- 2026-11-26T01:50:12Z batched into T-6662
## Follow-ups captured
