---
id: T-7462
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: steer-recur
created: 2026-11-27T20:26:38Z
updated: 2026-11-29T23:25:58Z
asked: derived
trigger: steer-recur
trigger_key: acb117821668eb3f
inferred_deps: [T-7458, T-7460, T-7461]
inferred_why: T-7458: named in its request; T-7460: named in its request; T-7461: named in its request
batched_in: T-8324
---
# Why did the concerns repeat pass not catch a concern said again and again? (3 steers in…
## Raw request
> Why did the concerns repeat pass not catch a concern said again and again? (3 steers in 7 days)
> CONTEXT: steer-recur K-0B4173 2026-W48: 3 avoidable steers of the concern K-0B4173 between 2026-11-26T01:53:39Z and 2026-11-27T17:49:52Z; the mechanism that should have caught it is the concerns repeat pass (sampo concerns act, run by sampo steers --tick), which files or reopens a task when a concern is said again.
> CONTEXT: its last 3 firings in the ledger (kinds capture): 2026-11-27T20:09:52Z capture T-7458 {"from": "T-6925-review", "source": "discovered", "type": "FEATURE", "via": "fold"}; 2026-11-27T20:24:42Z capture T-7460 {"source": "discovered", "type": "FIX"}; 2026-11-27T20:24:47Z capture T-7461 {"about": ["T-5771"], "source": "discovered", "type": "CLEAN", "via": "fold"}
> CONTEXT: the thoughts the agent skipped, as the meter read them: measure the land's actual progress and provide a concrete status or ETA rather than just saying it is normal | The 300+ second duration for the pilot command was just captured in the logs, so the assistant should have flagged the latency or explained… | proactively diagnose the land bottleneck and propose autonomous capture mechanisms immediately, as per the standing instruction to finish t…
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
- 2026-11-27T20:26:38Z created
- 2026-11-29T23:25:58Z batched into T-8324
## Follow-ups captured
