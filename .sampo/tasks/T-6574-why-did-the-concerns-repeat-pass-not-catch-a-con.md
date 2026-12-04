---
id: T-6574
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: steer-recur
created: 2026-11-26T00:58:56Z
updated: 2026-11-26T01:51:28Z
asked: derived
trigger: steer-recur
trigger_key: 147d825a3f56b4fb
batched_in: T-6806
---
# Why did the concerns repeat pass not catch a concern said again and again? (3 steers in…
## Raw request
> Why did the concerns repeat pass not catch a concern said again and again? (3 steers in 7 days)
> CONTEXT: steer-recur K-989C3A 2026-W48: 3 avoidable steers of the concern K-989C3A between 2026-11-25T17:53:14Z and 2026-11-26T00:49:33Z; the mechanism that should have caught it is the concerns repeat pass (sampo concerns act, run by sampo steers --tick), which files or reopens a task when a concern is said again.
> CONTEXT: its last 3 firings in the ledger (kinds capture): 2026-11-26T00:10:44Z capture T-6562 {"from": "T-5241", "source": "discovered", "type": "FIX"}; 2026-11-26T00:24:00Z capture T-6571 {"source": "discovered", "trigger": "repeat", "type": "FIX"}; 2026-11-26T00:57:36Z capture T-6573 {"about": ["T-6565"], "source": "discovered", "type": "PERFORMANCE", "via": "fold"}
> CONTEXT: the thoughts the agent skipped, as the meter read them: audit the system to find why self-land and self-review were not implemented proactively before the user reported the failure | the user's standing instruction is full autonomy and finishing work unattended, so I should have kept moving on the pending features and pr… | the user explicitly requested performance fixes to stop the runner from stalling, which is a separate action from just fixing the specific …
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
- 2026-11-26T00:58:56Z created
- 2026-11-26T01:51:28Z batched into T-6806
## Follow-ups captured
