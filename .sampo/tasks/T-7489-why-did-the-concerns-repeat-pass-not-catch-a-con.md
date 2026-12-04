---
id: T-7489
type: FIX
tier: L
status: captured
priority: normal
scope: []
depends_on: []
source: steer-recur
created: 2026-11-27T21:38:07Z
updated: 2026-11-29T23:25:58Z
asked: derived
trigger: steer-recur
trigger_key: 0bcd0707bf5260d5
inferred_deps: [T-6524, T-7484, T-7487, T-7488]
inferred_why: T-6524: named in its request; T-7484: named in its request; T-7487: named in its request; T-7488: named in its request
batched_in: T-8324
---
# Why did the concerns repeat pass not catch a concern said again and again? (3 steers in…
## Raw request
> Why did the concerns repeat pass not catch a concern said again and again? (3 steers in 7 days)
> CONTEXT: steer-recur K-9DCC60 2026-W48: 3 avoidable steers of the concern K-9DCC60 between 2026-11-26T00:17:58Z and 2026-11-27T20:25:14Z; the mechanism that should have caught it is the concerns repeat pass (sampo concerns act, run by sampo steers --tick), which files or reopens a task when a concern is said again.
> CONTEXT: its last 3 firings in the ledger (kinds capture): 2026-11-27T21:26:21Z capture T-7484 {"about": ["T-1320"], "source": "discovered", "type": "FEATURE", "via": "fold"}; 2026-11-27T21:32:55Z capture T-7487 {"about": ["T-6524"], "source": "discovered", "type": "FIX"}; 2026-11-27T21:34:46Z capture T-7488 {"source": "discovered", "type": "FIX", "via": "fold"}
> CONTEXT: the thoughts the agent skipped, as the meter read them: The user explicitly demanded fixing performance problems and ensuring no CPU issues in previous messages, so the assistant should have inve… | check system resource usage and test concurrency settings before declaring the work done | the user's standing concern is speed and high volume, so the assistant should have proactively diagnosed and reported on the low merge rate…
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
- 2026-11-27T21:38:07Z created
- 2026-11-29T23:25:58Z batched into T-8324
## Follow-ups captured
