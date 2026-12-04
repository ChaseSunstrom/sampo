---
id: T-7030
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: steer-recur
created: 2026-11-27T00:10:01Z
updated: 2026-11-29T23:25:58Z
asked: derived
trigger: steer-recur
trigger_key: 36ac387d8a23b1a6
inferred_deps: [T-6869, T-7024, T-7025, T-7028]
inferred_why: T-6869: named in its request; T-7024: named in its request; T-7025: named in its request; T-7028: named in its request
batched_in: T-8324
---
# Why did the concerns repeat pass not catch a concern said again and again? (3 steers in…
## Raw request
> Why did the concerns repeat pass not catch a concern said again and again? (3 steers in 7 days)
> CONTEXT: steer-recur K-AE5BEC 2026-W48: 3 avoidable steers of the concern K-AE5BEC between 2026-11-25T15:59:14Z and 2026-11-26T22:36:04Z; the mechanism that should have caught it is the concerns repeat pass (sampo concerns act, run by sampo steers --tick), which files or reopens a task when a concern is said again.
> CONTEXT: its last 3 firings in the ledger (kinds capture): 2026-11-27T00:01:33Z capture T-7024 {"deferred_from": "T-6869", "findings": 6, "source": "discovered"}; 2026-11-27T00:01:49Z capture T-7025 {"deferred_from": "T-6238", "findings": 5, "source": "discovered"}; 2026-11-27T00:06:23Z capture T-7028 {"deferred_from": "T-5365", "findings": 4, "source": "discovered"}
> CONTEXT: the thoughts the agent skipped, as the meter read them: The standing instruction to finish unattended and the previous complaint about bottlenecks meant the assistant should have proactively expl… | provide the specific reason for the delay or a precise ETA without being asked | the delay in fixing was the user's primary pain point and should have been addressed immediately rather than just listing status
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
- 2026-11-27T00:10:01Z created
- 2026-11-29T23:25:58Z batched into T-8324
## Follow-ups captured
