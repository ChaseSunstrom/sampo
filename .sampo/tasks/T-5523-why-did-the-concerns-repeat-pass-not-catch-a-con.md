---
id: T-5523
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: steer-recur
created: 2026-11-22T02:37:07Z
updated: 2026-11-26T01:51:28Z
trigger: steer-recur
trigger_key: 1e1b75cdcc24a59b
batched_in: T-6806
---
# Why did the concerns repeat pass not catch a concern said again and again? (5 steers in…
## Raw request
> Why did the concerns repeat pass not catch a concern said again and again? (5 steers in 7 days)
> CONTEXT: steer-recur K-857D81 2026-W47: 5 avoidable steers of the concern K-857D81 between 2026-11-19T21:35:49Z and 2026-11-22T01:40:56Z; the mechanism that should have caught it is the concerns repeat pass (sampo concerns act, run by sampo steers --tick), which files or reopens a task when a concern is said again.
> CONTEXT: its last 3 firings in the ledger (kinds capture): 2026-11-22T02:19:35Z capture T-5517 {"source": "discovered", "type": "FIX"}; 2026-11-22T02:21:54Z capture T-5518 {"source": "discovered", "type": "FIX"}; 2026-11-22T02:36:26Z capture T-5519 {"source": "discovered", "type": "FIX"}
> CONTEXT: the thoughts the agent skipped, as the meter read them: The user previously demanded speed and autonomy, so the assistant should have established the aggressive 30-minute timeline for the merge q… | verify the task count and subagent behavior to explain the slowness before claiming progress | the standing instructions and earlier messages already defined the goal as maximal speed and efficiency, so this should have been the defau…
> CONTEXT: the fix is to that mechanism (why it did not act, or acted on the wrong thing), never a new one beside it.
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
- 2026-11-22T02:37:07Z created
- 2026-11-26T01:51:28Z batched into T-6806
## Follow-ups captured
