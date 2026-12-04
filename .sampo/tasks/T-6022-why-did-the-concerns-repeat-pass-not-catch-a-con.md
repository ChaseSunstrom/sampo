---
id: T-6022
type: FIX
tier: L
status: captured
priority: normal
scope: []
depends_on: []
source: steer-recur
created: 2026-11-22T22:53:13Z
updated: 2026-11-26T01:51:28Z
asked: derived
trigger: steer-recur
trigger_key: 49a913258a0204ae
inferred_deps: [T-6021]
inferred_why: T-6021: named in its request
batched_in: T-6806
---
# Why did the concerns repeat pass not catch a concern said again and again? (3 steers in…
## Raw request
> Why did the concerns repeat pass not catch a concern said again and again? (3 steers in 7 days)
> CONTEXT: steer-recur K-E8EF5F 2026-W47: 3 avoidable steers of the concern K-E8EF5F between 2026-11-22T22:03:13Z and 2026-11-22T22:14:02Z; the mechanism that should have caught it is the concerns repeat pass (sampo concerns act, run by sampo steers --tick), which files or reopens a task when a concern is said again.
> CONTEXT: its last 3 firings in the ledger (kinds capture): 2026-11-22T22:44:10Z capture T-6018 {"source": "discovered", "type": "SECURITY"}; 2026-11-22T22:48:15Z capture T-6020 {"source": "discovered", "type": "FIX", "via": "fold"}; 2026-11-22T22:53:00Z capture T-6021 {"source": "discovered", "type": "PERFORMANCE", "via": "fold"}
> CONTEXT: the thoughts the agent skipped, as the meter read them: report on the speed and cost metrics for the brainstormed optimizations alongside the task status | report the live system status (CPU load) and the quantified performance/cost improvements unasked | provide the specific speed and cost metrics in response to the earlier question about how much they improved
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
- 2026-11-22T22:53:13Z created
- 2026-11-26T01:51:28Z batched into T-6806
## Follow-ups captured
