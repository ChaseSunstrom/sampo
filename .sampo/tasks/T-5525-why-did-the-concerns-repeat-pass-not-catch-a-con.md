---
id: T-5525
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: steer-recur
created: 2026-11-22T02:37:13Z
updated: 2026-11-26T01:51:28Z
trigger: steer-recur
trigger_key: f4dd125fee75afc9
batched_in: T-6806
---
# Why did the concerns repeat pass not catch a concern said again and again? (4 steers in…
## Raw request
> Why did the concerns repeat pass not catch a concern said again and again? (4 steers in 7 days)
> CONTEXT: steer-recur K-9C32D0 2026-W47: 4 avoidable steers of the concern K-9C32D0 between 2026-11-15T19:27:58Z and 2026-11-22T01:39:15Z; the mechanism that should have caught it is the concerns repeat pass (sampo concerns act, run by sampo steers --tick), which files or reopens a task when a concern is said again.
> CONTEXT: its last 3 firings in the ledger (kinds capture): 2026-11-22T02:19:35Z capture T-5517 {"source": "discovered", "type": "FIX"}; 2026-11-22T02:21:54Z capture T-5518 {"source": "discovered", "type": "FIX"}; 2026-11-22T02:36:26Z capture T-5519 {"source": "discovered", "type": "FIX"}
> CONTEXT: the thoughts the agent skipped, as the meter read them: tests running at 100% CPU and blocking immediate work is a visible state that conflicts with the standing instructions for speed and autono… | Verify the CPU usage metrics against the 10% target before reporting the work as complete or moving on to tangential updates. | The user previously demanded performance improvements for 'each session' and 'all of those', so the scope was system-wide, not just Sampo.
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
- 2026-11-22T02:37:13Z created
- 2026-11-26T01:51:28Z batched into T-6806
## Follow-ups captured
