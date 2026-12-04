---
id: T-7673
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: steer-recur
created: 2026-11-28T10:43:47Z
updated: 2026-11-29T23:25:58Z
asked: derived
trigger: steer-recur
trigger_key: e08f6342c2ea4150
inferred_deps: [T-7357, T-7665, T-7669, T-7670, T-7672]
inferred_why: T-7357: named in its request; T-7665: named in its request; T-7669: named in its request; T-7670: named in its request; T-7672: named in its request
group: repeated steers and their missed concern checks
batched_in: T-8324
---
# Why did the concerns repeat pass not catch a concern said again and again? (4 steers in…
## Raw request
> Why did the concerns repeat pass not catch a concern said again and again? (4 steers in 7 days)
> CONTEXT: steer-recur K-8BB044 2026-W48: 4 avoidable steers of the concern K-8BB044 between 2026-11-26T00:17:55Z and 2026-11-28T03:49:59Z; the mechanism that should have caught it is the concerns repeat pass (sampo concerns act, run by sampo steers --tick), which files or reopens a task when a concern is said again.
> CONTEXT: its last 3 firings in the ledger (kinds capture): 2026-11-28T10:34:48Z capture T-7669 {"source": "discovered", "type": "CLEAN", "via": "fold"}; 2026-11-28T10:41:10Z capture T-7670 {"about": ["T-7665"], "source": "discovered", "type": "PERFORMANCE", "via": "fold"}; 2026-11-28T10:41:40Z capture T-7672 {"about": ["T-7357", "T-2886"], "source": "discovered", "type": "FIX", "via": "fold"}
> CONTEXT: the thoughts the agent skipped, as the meter read them: verify that the previous fixes actually resolved the slowness before declaring them in place or moving on | The assistant should have recognized that complex, high-reliability orchestration logic requires robust design (e.g., explicit return handl… | acknowledge that the promised fixes had not actually resolved the recurring issues and stop relying on the queue/land cycle as the solution.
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
- 2026-11-28T10:43:47Z created
- 2026-11-29T23:25:58Z batched into T-8324
## Follow-ups captured
