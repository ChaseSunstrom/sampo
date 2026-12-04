---
id: T-5975
type: FIX
tier: L
status: done
priority: normal
scope: []
depends_on: []
source: steer-recur
created: 2026-11-22T20:36:56Z
updated: 2026-12-02T18:12:00Z
asked: derived
trigger: steer-recur
trigger_key: 13f0dd06aa6c17e1
inferred_deps: [T-5967, T-5970, T-5971]
inferred_why: T-5967: named in its request; T-5970: named in its request; T-5971: named in its request
done_in: T-6833
---
# Why did the concerns repeat pass not catch a concern said again and again? (3 steers in…
## Raw request
> Why did the concerns repeat pass not catch a concern said again and again? (3 steers in 7 days)
> CONTEXT: steer-recur K-10F928 2026-W47: 3 avoidable steers of the concern K-10F928 between 2026-11-22T05:48:03Z and 2026-11-22T19:48:40Z; the mechanism that should have caught it is the concerns repeat pass (sampo concerns act, run by sampo steers --tick), which files or reopens a task when a concern is said again.
> CONTEXT: its last 3 firings in the ledger (kinds capture): 2026-11-22T20:02:43Z capture T-5967 {"source": "discovered", "type": "PERFORMANCE", "via": "fold"}; 2026-11-22T20:09:54Z capture T-5970 {"source": "discovered", "type": "SECURITY"}; 2026-11-22T20:09:59Z capture T-5971 {"source": "discovered", "type": "PERFORMANCE", "via": "fold"}
> CONTEXT: the thoughts the agent skipped, as the meter read them: audit the recent session to identify and internalize the user's recurring corrections and preferences without being prompted | the standing instruction to build the complete ambitious version with tests and a review, combined with the recent complaints about chores … | The current manual messaging and turn-based workflow for these security fixes directly contradicts the standing instruction to automate and…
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
- 2026-11-22T20:36:56Z created
- 2026-11-26T01:51:43Z batched into T-6833
- 2026-12-02T18:12:00Z done in T-6833 (batch)
## Follow-ups captured
