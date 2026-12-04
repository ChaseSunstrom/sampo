---
id: T-6424
type: FIX
tier: L
status: captured
priority: normal
scope: []
depends_on: []
source: steer-recur
created: 2026-11-25T15:15:57Z
updated: 2026-11-26T01:51:28Z
asked: derived
trigger: steer-recur
trigger_key: 7a78792d62bf10f1
inferred_deps: [T-5378, T-6417, T-6418, T-6419]
inferred_why: T-5378: named in its request; T-6417: named in its request; T-6418: named in its request; T-6419: named in its request
group: concerns repeat pass misses
batched_in: T-6806
---
# Why did the concerns repeat pass not catch a concern said again and again? (3 steers in…
## Raw request
> Why did the concerns repeat pass not catch a concern said again and again? (3 steers in 7 days)
> CONTEXT: steer-recur K-9463C8 2026-W48: 3 avoidable steers of the concern K-9463C8 between 2026-11-23T00:42:45Z and 2026-11-25T15:11:40Z; the mechanism that should have caught it is the concerns repeat pass (sampo concerns act, run by sampo steers --tick), which files or reopens a task when a concern is said again.
> CONTEXT: its last 3 firings in the ledger (kinds capture): 2026-11-25T14:51:31Z capture T-6417 {"source": "discovered", "type": "SECURITY"}; 2026-11-25T14:51:32Z capture T-6418 {"about": ["T-5378"], "source": "discovered", "type": "SECURITY"}; 2026-11-25T14:59:16Z capture T-6419 {"about": ["T-6412"], "source": "discovered", "type": "FEATURE", "via": "fold"}
> CONTEXT: the thoughts the agent skipped, as the meter read them: The standing instructions and brainstorm request explicitly demanded system-wide optimization for all subagents and a specific 10x cost goa… | the user's standing instructions and previous messages already mandated automation and cost reduction, so the agent should have stopped to … | The standing instructions for 'cheaper' and the open concerns for 'reducing token waste' and 'efficiency' already mandated minimizing model…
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
- 2026-11-25T15:15:57Z created
- 2026-11-26T01:51:28Z batched into T-6806
## Follow-ups captured
