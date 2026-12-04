---
id: T-5976
type: FIX
tier: L
status: done
priority: normal
scope: []
depends_on: []
source: steer-recur
created: 2026-11-22T20:36:58Z
updated: 2026-12-02T18:12:00Z
asked: derived
trigger: steer-recur
trigger_key: 09240fcbb871c85d
inferred_deps: [T-5967, T-5970, T-5971]
inferred_why: T-5967: named in its request; T-5970: named in its request; T-5971: named in its request
done_in: T-6833
---
# Why did the concerns repeat pass not catch a concern said again and again? (3 steers in…
## Raw request
> Why did the concerns repeat pass not catch a concern said again and again? (3 steers in 7 days)
> CONTEXT: steer-recur K-E39BC9 2026-W47: 3 avoidable steers of the concern K-E39BC9 between 2026-11-22T08:07:48Z and 2026-11-22T20:17:44Z; the mechanism that should have caught it is the concerns repeat pass (sampo concerns act, run by sampo steers --tick), which files or reopens a task when a concern is said again.
> CONTEXT: its last 3 firings in the ledger (kinds capture): 2026-11-22T20:02:43Z capture T-5967 {"source": "discovered", "type": "PERFORMANCE", "via": "fold"}; 2026-11-22T20:09:54Z capture T-5970 {"source": "discovered", "type": "SECURITY"}; 2026-11-22T20:09:59Z capture T-5971 {"source": "discovered", "type": "PERFORMANCE", "via": "fold"}
> CONTEXT: the thoughts the agent skipped, as the meter read them: Given full autonomy and standing instruction to finish unattended, do not ask permission or wait; restart sessions when code changes requir… | Do not hand the user a command to run, execute it directly per standing instructions | the user's standing instructions for full autonomy and self-improvement meant Sampo should have optimized the review process and pushed cha…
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
- 2026-11-22T20:36:58Z created
- 2026-11-26T01:51:43Z batched into T-6833
- 2026-12-02T18:12:00Z done in T-6833 (batch)
## Follow-ups captured
