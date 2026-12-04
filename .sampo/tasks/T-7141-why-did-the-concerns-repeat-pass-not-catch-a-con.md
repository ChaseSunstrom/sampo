---
id: T-7141
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: steer-recur
created: 2026-11-27T04:42:03Z
updated: 2026-11-29T23:25:58Z
asked: derived
trigger: steer-recur
trigger_key: 8781f5092938c0b9
inferred_deps: [T-7110, T-7136, T-7137, T-7140]
inferred_why: T-7110: named in its request; T-7136: named in its request; T-7137: named in its request; T-7140: named in its request
batched_in: T-8324
---
# Why did the concerns repeat pass not catch a concern said again and again? (4 steers in…
## Raw request
> Why did the concerns repeat pass not catch a concern said again and again? (4 steers in 7 days)
> CONTEXT: steer-recur K-C856E1 2026-W48: 4 avoidable steers of the concern K-C856E1 between 2026-11-26T15:32:03Z and 2026-11-27T04:09:36Z; the mechanism that should have caught it is the concerns repeat pass (sampo concerns act, run by sampo steers --tick), which files or reopens a task when a concern is said again.
> CONTEXT: its last 3 firings in the ledger (kinds capture): 2026-11-27T04:38:41Z capture T-7136 {"source": "discovered", "type": "PERFORMANCE", "via": "fold"}; 2026-11-27T04:38:43Z capture T-7137 {"source": "discovered", "type": "FIX", "via": "fold"}; 2026-11-27T04:41:47Z capture T-7140 {"deferred_from": "T-7110", "findings": 4, "source": "discovered"}
> CONTEXT: the thoughts the agent skipped, as the meter read them: The standing instruction 'Never sit idle on a long job' and 'Full autonomy' meant the agent should have proactively defined a fallback or f… | align the monitoring latency with the user's requirement for immediate reaction, not a 45-minute wait. | resolve the captured blockers immediately instead of waiting for permission or a nudge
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
- 2026-11-27T04:42:03Z created
- 2026-11-29T23:25:58Z batched into T-8324
## Follow-ups captured
