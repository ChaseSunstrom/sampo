---
id: T-9137
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: steer-recur
created: 2026-12-01T00:04:25Z
updated: 2026-12-03T17:54:38Z
asked: derived
trigger: steer-recur
trigger_key: 7d8ba7e11cf5d960
inferred_deps: [T-9056, T-9133, T-9134, T-9135]
inferred_why: T-9056: named in its request; T-9133: named in its request; T-9134: named in its request; T-9135: named in its request
---
# Why did the concerns repeat pass not catch a concern said again and again? (3 steers in…
## Raw request
> Why did the concerns repeat pass not catch a concern said again and again? (3 steers in 7 days)
> CONTEXT: steer-recur K-D411D4 2026-W49: 3 avoidable steers of the concern K-D411D4 between 2026-11-29T23:13:51Z and 2026-11-30T20:51:04Z; the mechanism that should have caught it is the concerns repeat pass (sampo concerns act, run by sampo steers --tick), which files or reopens a task when a concern is said again.
> CONTEXT: its last 3 firings in the ledger (kinds capture): 2026-11-30T23:58:43Z capture T-9133 {"about": ["T-9056", "T-8892", "T-3923"], "source": "discovered", "type": "FIX"}; 2026-12-01T00:01:22Z capture T-9134 {"from": "T-8892-review", "source": "discovered", "type": "FEATURE", "via": "fold"}; 2026-12-01T00:02:51Z capture T-9135 {"deferred_from": "T-8773", "findings": 4, "source": "discovered"}
> CONTEXT: the thoughts the agent skipped, as the meter read them: the high volume of past merges implies a systemic flaw, and the user's standing instructions for 'super speed' and full autonomy mean it sh… | The standing instructions and earlier messages explicitly demanded 10x faster throughput and massive efficiency, so the current slow pace i… | report the performance and cost metrics as part of the status update since they are the core value of the work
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
- 2026-12-01T00:04:25Z created
- 2026-12-03T17:54:38Z dropped: duplicate of T-8874: the same concerns-repeat-pass miss (the planned fix in concerns.repeated()); this concern now has its own task T-10245
## Follow-ups captured
