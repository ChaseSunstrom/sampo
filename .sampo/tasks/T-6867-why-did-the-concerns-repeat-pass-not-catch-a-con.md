---
id: T-6867
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: steer-recur
created: 2026-11-26T02:16:39Z
updated: 2026-11-29T23:25:58Z
asked: derived
trigger: steer-recur
trigger_key: 92038552662fb742
inferred_deps: [T-6861, T-6862, T-6863]
inferred_why: T-6861: named in its request; T-6862: named in its request; T-6863: named in its request
batched_in: T-8324
---
# Why did the concerns repeat pass not catch a concern said again and again? (3 steers in…
## Raw request
> Why did the concerns repeat pass not catch a concern said again and again? (3 steers in 7 days)
> CONTEXT: steer-recur K-FE10E5 2026-W48: 3 avoidable steers of the concern K-FE10E5 between 2026-11-25T16:09:08Z and 2026-11-26T02:05:17Z; the mechanism that should have caught it is the concerns repeat pass (sampo concerns act, run by sampo steers --tick), which files or reopens a task when a concern is said again.
> CONTEXT: its last 3 firings in the ledger (kinds capture): 2026-11-26T02:02:34Z capture T-6861 {"source": "discovered", "type": "FEATURE", "via": "fold"}; 2026-11-26T02:02:36Z capture T-6862 {"source": "discovered", "type": "FEATURE", "via": "fold"}; 2026-11-26T02:02:37Z capture T-6863 {"source": "discovered", "type": "FEATURE", "via": "fold"}
> CONTEXT: the thoughts the agent skipped, as the meter read them: the standing instruction to finish unattended and efficiently implies preventing these inefficiencies, not just reporting them after the fa… | the assistant should have recognized that relying on manual reporting or passive logging was insufficient and proactively implemented the m… | The systemic failure to self-diagnose unknown unknowns was a core concern expressed in earlier messages that should have been addressed pro…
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
- 2026-11-26T02:16:39Z created
- 2026-11-29T23:25:58Z batched into T-8324
## Follow-ups captured
