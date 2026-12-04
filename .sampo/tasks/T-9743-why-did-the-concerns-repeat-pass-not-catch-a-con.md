---
id: T-9743
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: steer-recur
created: 2026-12-02T00:27:57Z
updated: 2026-12-03T17:54:44Z
asked: derived
trigger: steer-recur
trigger_key: 70be16e3e9bd3ee6
inferred_deps: [T-9685, T-9736, T-9740, T-9741]
inferred_why: T-9685: named in its request; T-9736: named in its request; T-9740: named in its request; T-9741: named in its request
---
# Why did the concerns repeat pass not catch a concern said again and again? (4 steers in…
## Raw request
> Why did the concerns repeat pass not catch a concern said again and again? (4 steers in 7 days)
> CONTEXT: steer-recur K-B356A6 2026-W49: 4 avoidable steers of the concern K-B356A6 between 2026-11-30T21:11:10Z and 2026-12-01T23:28:32Z; the mechanism that should have caught it is the concerns repeat pass (sampo concerns act, run by sampo steers --tick), which files or reopens a task when a concern is said again.
> CONTEXT: its last 3 firings in the ledger (kinds capture): 2026-12-01T23:31:14Z capture T-9736 {"about": ["T-7766"], "source": "discovered", "type": "FIX", "via": "fold"}; 2026-12-02T00:10:45Z capture T-9740 {"about": ["T-9685"], "source": "discovered", "type": "FEATURE"}; 2026-12-02T00:16:17Z capture T-9741 {"source": "discovered", "type": "PERFORMANCE"}
> CONTEXT: the thoughts the agent skipped, as the meter read them: report the actual speed and cost metrics as part of the progress update | The standing instructions and recent messages explicitly demand speed and high throughput, so the plan should have included eliminating idl… | The user's standing instructions and prior messages explicitly demand speed and eliminating bottlenecks, so reporting 'dormant lanes' as a …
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
- 2026-12-02T00:27:57Z created
- 2026-12-03T17:54:44Z dropped: duplicate of T-8874: the same concerns-repeat-pass miss (the planned fix in concerns.repeated()); this concern now has its own task T-10247
## Follow-ups captured
