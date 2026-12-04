---
id: T-6586
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: steer-recur
created: 2026-11-26T01:25:37Z
updated: 2026-12-02T18:12:00Z
asked: derived
trigger: steer-recur
trigger_key: 94bce01f11965ac3
done_in: T-6833
---
# Why did the concerns repeat pass not catch a concern said again and again? (3 steers in…
## Raw request
> Why did the concerns repeat pass not catch a concern said again and again? (3 steers in 7 days)
> CONTEXT: steer-recur K-4B467F 2026-W48: 3 avoidable steers of the concern K-4B467F between 2026-11-25T15:34:12Z and 2026-11-26T01:15:32Z; the mechanism that should have caught it is the concerns repeat pass (sampo concerns act, run by sampo steers --tick), which files or reopens a task when a concern is said again.
> CONTEXT: its last 3 firings in the ledger (kinds capture): 2026-11-26T01:12:17Z capture T-6577 {"source": "discovered", "type": "FEATURE", "via": "fold"}; 2026-11-26T01:15:41Z capture T-6578 {"source": "discovered", "type": "PERFORMANCE", "via": "fold"}; 2026-11-26T01:25:00Z capture T-6585 {"about": ["T-6569"], "source": "discovered", "type": "FEATURE", "via": "fold"}
> CONTEXT: the thoughts the agent skipped, as the meter read them: The standing instructions and open concerns explicitly demand speed and efficiency, so the assistant should have prioritized quick, direct … | The standing instruction grants full autonomy to finish the request unattended, so the agent should have fixed the known issues instead of … | The standing instructions demanded full autonomy and minimizing manual steps/turns, so the assistant should have identified and implemented…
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
- 2026-11-26T01:25:37Z created
- 2026-11-26T01:51:43Z batched into T-6833
- 2026-12-02T18:12:00Z done in T-6833 (batch)
## Follow-ups captured
