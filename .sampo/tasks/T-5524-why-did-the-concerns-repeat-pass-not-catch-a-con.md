---
id: T-5524
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: steer-recur
created: 2026-11-22T02:37:10Z
updated: 2026-11-26T01:51:28Z
trigger: steer-recur
trigger_key: b3722d869c061d71
batched_in: T-6806
---
# Why did the concerns repeat pass not catch a concern said again and again? (5 steers in…
## Raw request
> Why did the concerns repeat pass not catch a concern said again and again? (5 steers in 7 days)
> CONTEXT: steer-recur K-9547D5 2026-W47: 5 avoidable steers of the concern K-9547D5 between 2026-11-15T06:23:04Z and 2026-11-22T00:01:14Z; the mechanism that should have caught it is the concerns repeat pass (sampo concerns act, run by sampo steers --tick), which files or reopens a task when a concern is said again.
> CONTEXT: its last 3 firings in the ledger (kinds capture): 2026-11-22T02:19:35Z capture T-5517 {"source": "discovered", "type": "FIX"}; 2026-11-22T02:21:54Z capture T-5518 {"source": "discovered", "type": "FIX"}; 2026-11-22T02:36:26Z capture T-5519 {"source": "discovered", "type": "FIX"}
> CONTEXT: the thoughts the agent skipped, as the meter read them: The user's standing instructions and recent messages explicitly demanded full autonomy and rapid resolution of blocked tasks, so the assist… | The standing instruction is to act with full autonomy and never wait, so the agent should have applied the fixes and started the work immed… | the standing instruction is to continue working unattended, not to stop and wait for a prompt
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
- 2026-11-22T02:37:10Z created
- 2026-11-26T01:51:28Z batched into T-6806
## Follow-ups captured
