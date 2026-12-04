---
id: T-6298
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: steer-recur
created: 2026-11-25T07:15:00Z
updated: 2026-12-02T18:12:00Z
asked: derived
trigger: steer-recur
trigger_key: e404d557de7d1808
inferred_deps: [T-6285, T-6286, T-6287]
inferred_why: T-6285: named in its request; T-6286: named in its request; T-6287: named in its request
done_in: T-6833
---
# Why did the concerns repeat pass not catch a concern said again and again? (3 steers in…
## Raw request
> Why did the concerns repeat pass not catch a concern said again and again? (3 steers in 7 days)
> CONTEXT: steer-recur K-351998 2026-W48: 3 avoidable steers of the concern K-351998 between 2026-11-22T07:09:41Z and 2026-11-23T19:40:28Z; the mechanism that should have caught it is the concerns repeat pass (sampo concerns act, run by sampo steers --tick), which files or reopens a task when a concern is said again.
> CONTEXT: its last 3 firings in the ledger (kinds capture): 2026-11-24T22:00:04Z capture T-6285 {"source": "discovered", "type": "FEATURE", "via": "fold"}; 2026-11-24T23:00:06Z capture T-6286 {"source": "discovered", "type": "FEATURE", "via": "fold"}; 2026-11-25T00:00:03Z capture T-6287 {"source": "discovered", "type": "FEATURE", "via": "fold"}
> CONTEXT: the thoughts the agent skipped, as the meter read them: investigate why the failure occurred at the final review stage instead of earlier, and proactively fix the resulting queue bottleneck | report the cost and performance gains as part of the completion summary | propose a concrete plan for scaling builders while mitigating the 'untested' risk before asking about the goal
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
- 2026-11-25T07:15:00Z created
- 2026-11-26T01:51:43Z batched into T-6833
- 2026-12-02T18:12:00Z done in T-6833 (batch)
## Follow-ups captured
