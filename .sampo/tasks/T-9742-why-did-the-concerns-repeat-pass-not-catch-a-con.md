---
id: T-9742
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: steer-recur
created: 2026-12-02T00:27:52Z
updated: 2026-12-03T17:54:41Z
asked: derived
trigger: steer-recur
trigger_key: 725a225b3f7db23a
inferred_deps: [T-9685, T-9736, T-9740, T-9741]
inferred_why: T-9685: named in its request; T-9736: named in its request; T-9740: named in its request; T-9741: named in its request
---
# Why did the concerns repeat pass not catch a concern said again and again? (3 steers in…
## Raw request
> Why did the concerns repeat pass not catch a concern said again and again? (3 steers in 7 days)
> CONTEXT: steer-recur K-398394 2026-W49: 3 avoidable steers of the concern K-398394 between 2026-11-30T19:19:09Z and 2026-12-01T19:37:26Z; the mechanism that should have caught it is the concerns repeat pass (sampo concerns act, run by sampo steers --tick), which files or reopens a task when a concern is said again.
> CONTEXT: its last 3 firings in the ledger (kinds capture): 2026-12-01T23:31:14Z capture T-9736 {"about": ["T-7766"], "source": "discovered", "type": "FIX", "via": "fold"}; 2026-12-02T00:10:45Z capture T-9740 {"about": ["T-9685"], "source": "discovered", "type": "FEATURE"}; 2026-12-02T00:16:17Z capture T-9741 {"source": "discovered", "type": "PERFORMANCE"}
> CONTEXT: the thoughts the agent skipped, as the meter read them: The standing instruction to 'find and identify all bottlenecks and fix all of them' implies a comprehensive, proactive sweep rather than re… | The standing instruction for full autonomy and efficient execution implies minimizing intermediate steps and maximizing one-shot quality. | include the financial cost breakdown in the status update, as requested previously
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
- 2026-12-02T00:27:52Z created
- 2026-12-03T17:54:41Z dropped: duplicate of T-8874: the same concerns-repeat-pass miss (the planned fix in concerns.repeated()); this concern now has its own task T-10246
## Follow-ups captured
