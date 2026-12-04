---
id: T-7413
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: steer-recur
created: 2026-11-27T17:28:19Z
updated: 2026-11-29T23:25:58Z
asked: derived
trigger: steer-recur
trigger_key: da98f230d1760bf6
inferred_deps: [T-6149, T-6311, T-7060, T-7411, T-7412]
inferred_why: T-6149: named in its request; T-6311: named in its request; T-7060: named in its request; T-7411: named in its request; T-7412: named in its request
batched_in: T-8324
---
# Why did the concerns repeat pass not catch a concern said again and again? (3 steers in…
## Raw request
> Why did the concerns repeat pass not catch a concern said again and again? (3 steers in 7 days)
> CONTEXT: steer-recur K-F94E74 2026-W48: 3 avoidable steers of the concern K-F94E74 between 2026-11-26T23:55:35Z and 2026-11-27T16:57:38Z; the mechanism that should have caught it is the concerns repeat pass (sampo concerns act, run by sampo steers --tick), which files or reopens a task when a concern is said again.
> CONTEXT: its last 3 firings in the ledger (kinds capture): 2026-11-27T17:27:13Z capture T-7410 {"about": ["T-7386", "T-7409"], "source": "discovered", "type": "FEATURE", "via": "fold"}; 2026-11-27T17:27:15Z capture T-7411 {"about": ["T-7148", "T-7339"], "source": "discovered", "type": "FIX", "via": "fold"}; 2026-11-27T17:27:21Z capture T-7412 {"about": ["T-6149", "T-6311"], "source": "discovered", "type": "FIX", "via": "fold"}
> CONTEXT: the thoughts the agent skipped, as the meter read them: provide a status summary with counts and ETA alongside the update | proactively report the status of the planned tasks (T-7060/61) and the current watcher state, rather than staying silent. | Report the volume of completed tasks and the cost metrics proactively as part of the status update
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
- 2026-11-27T17:28:19Z created
- 2026-11-29T23:25:58Z batched into T-8324
## Follow-ups captured
