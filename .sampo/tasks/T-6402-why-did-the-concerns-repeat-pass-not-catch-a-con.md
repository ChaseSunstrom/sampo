---
id: T-6402
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: steer-recur
created: 2026-11-25T13:35:19Z
updated: 2026-12-02T18:12:00Z
asked: derived
trigger: steer-recur
trigger_key: 5b9c270fbca232f2
inferred_deps: [T-6398]
inferred_why: T-6398: named in its request
group: concerns repeat pass misses
done_in: T-6833
---
# Why did the concerns repeat pass not catch a concern said again and again? (3 steers in…
## Raw request
> Why did the concerns repeat pass not catch a concern said again and again? (3 steers in 7 days)
> CONTEXT: steer-recur K-020837 2026-W48: 3 avoidable steers of the concern K-020837 between 2026-11-22T18:47:07Z and 2026-11-25T12:53:32Z; the mechanism that should have caught it is the concerns repeat pass (sampo concerns act, run by sampo steers --tick), which files or reopens a task when a concern is said again.
> CONTEXT: its last 3 firings in the ledger (kinds capture): 2026-11-25T12:55:41Z capture T-6398 {"source": "discovered", "type": "PERFORMANCE", "via": "fold"}; 2026-11-25T12:55:54Z capture T-6399 {"source": "discovered", "type": "FIX", "via": "fold"}; 2026-11-25T13:30:13Z capture T-6401 {"source": "discovered", "type": "FIX"}
> CONTEXT: the thoughts the agent skipped, as the meter read them: the standing instructions demanded full autonomy and speed, so the assistant should have pushed merges and monitored the 100% CPU limit una… | recognize that the user's previous complaint about slow merges and the current explanation of sequential testing are the same failure mode,… | the standing instruction limits CPU usage to respect the shared 16-core machine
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
- 2026-11-25T13:35:19Z created
- 2026-11-26T01:51:43Z batched into T-6833
- 2026-12-02T18:12:00Z done in T-6833 (batch)
## Follow-ups captured
