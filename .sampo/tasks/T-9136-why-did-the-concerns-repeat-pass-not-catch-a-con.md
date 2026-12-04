---
id: T-9136
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: steer-recur
created: 2026-12-01T00:04:19Z
updated: 2026-12-03T17:54:34Z
asked: derived
trigger: steer-recur
trigger_key: 72d73c4f8f474ef8
inferred_deps: [T-9056, T-9133, T-9134, T-9135]
inferred_why: T-9056: named in its request; T-9133: named in its request; T-9134: named in its request; T-9135: named in its request
---
# Why did the concerns repeat pass not catch a concern said again and again? (3 steers in…
## Raw request
> Why did the concerns repeat pass not catch a concern said again and again? (3 steers in 7 days)
> CONTEXT: steer-recur K-590DCF 2026-W49: 3 avoidable steers of the concern K-590DCF between 2026-11-28T21:18:54Z and 2026-11-30T20:16:27Z; the mechanism that should have caught it is the concerns repeat pass (sampo concerns act, run by sampo steers --tick), which files or reopens a task when a concern is said again.
> CONTEXT: its last 3 firings in the ledger (kinds capture): 2026-11-30T23:58:43Z capture T-9133 {"about": ["T-9056", "T-8892", "T-3923"], "source": "discovered", "type": "FIX"}; 2026-12-01T00:01:22Z capture T-9134 {"from": "T-8892-review", "source": "discovered", "type": "FEATURE", "via": "fold"}; 2026-12-01T00:02:51Z capture T-9135 {"deferred_from": "T-8773", "findings": 4, "source": "discovered"}
> CONTEXT: the thoughts the agent skipped, as the meter read them: The pipeline's role is to handle autonomous fixes, so if it required manual intervention, the automation failure should have been the prima… | Explain that the pipeline is currently blocked by the 130 USD spending cap, which prevents the automatic reviews needed to fix the stuck it… | the standing instruction was to prevent bottlenecks and the assistant had just listed current blockers that were not marked as auto-resolvi…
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
- 2026-12-01T00:04:19Z created
- 2026-12-03T17:54:34Z dropped: duplicate of T-8874: the same concerns-repeat-pass miss (the planned fix in concerns.repeated()); this concern now has its own task T-10243
## Follow-ups captured
