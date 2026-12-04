---
id: T-6962
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: steer-recur
created: 2026-11-26T21:47:23Z
updated: 2026-11-29T23:25:58Z
asked: derived
trigger: steer-recur
trigger_key: 7883c9d9074c5719
inferred_deps: [T-6959, T-6960, T-6961]
inferred_why: T-6959: named in its request; T-6960: named in its request; T-6961: named in its request
batched_in: T-8324
---
# Why did the concerns repeat pass not catch a concern said again and again? (3 steers in…
## Raw request
> Why did the concerns repeat pass not catch a concern said again and again? (3 steers in 7 days)
> CONTEXT: steer-recur K-4B4CF7 2026-W48: 3 avoidable steers of the concern K-4B4CF7 between 2026-11-25T17:09:48Z and 2026-11-26T21:15:59Z; the mechanism that should have caught it is the concerns repeat pass (sampo concerns act, run by sampo steers --tick), which files or reopens a task when a concern is said again.
> CONTEXT: its last 3 firings in the ledger (kinds capture): 2026-11-26T21:38:40Z capture T-6959 {"about": ["T-6305"], "source": "discovered", "type": "FIX", "via": "fold"}; 2026-11-26T21:38:42Z capture T-6960 {"about": ["T-6305"], "source": "discovered", "type": "FIX", "via": "fold"}; 2026-11-26T21:38:43Z capture T-6961 {"about": ["T-6305"], "source": "discovered", "type": "FIX", "via": "fold"}
> CONTEXT: the thoughts the agent skipped, as the meter read them: The user's standing instruction is to provide full visibility and not sit idle or report partial status without details; I should have proa… | check the status of the other active lanes/agents before reporting a bottleneck | Provide a clear status summary of what is finished versus what is in progress instead of only detailing recent changes.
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
- 2026-11-26T21:47:23Z created
- 2026-11-29T23:25:58Z batched into T-8324
## Follow-ups captured
