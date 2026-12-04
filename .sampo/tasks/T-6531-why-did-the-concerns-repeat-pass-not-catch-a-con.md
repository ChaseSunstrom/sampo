---
id: T-6531
type: FIX
tier: L
status: captured
priority: normal
scope: []
depends_on: []
source: steer-recur
created: 2026-11-25T20:38:52Z
updated: 2026-11-26T01:51:28Z
asked: derived
trigger: steer-recur
trigger_key: 6ff8c3d00848d0af
inferred_deps: [T-5501, T-6526, T-6527, T-6528]
inferred_why: T-5501: named in its request; T-6526: named in its request; T-6527: named in its request; T-6528: named in its request
group: concerns repeat pass misses
batched_in: T-6806
---
# Why did the concerns repeat pass not catch a concern said again and again? (3 steers in…
## Raw request
> Why did the concerns repeat pass not catch a concern said again and again? (3 steers in 7 days)
> CONTEXT: steer-recur K-775E5D 2026-W48: 3 avoidable steers of the concern K-775E5D between 2026-11-25T14:10:50Z and 2026-11-25T17:49:48Z; the mechanism that should have caught it is the concerns repeat pass (sampo concerns act, run by sampo steers --tick), which files or reopens a task when a concern is said again.
> CONTEXT: its last 3 firings in the ledger (kinds capture): 2026-11-25T20:20:07Z capture T-6526 {"about": ["T-6521"], "source": "discovered", "type": "SECURITY"}; 2026-11-25T20:25:19Z capture T-6527 {"source": "discovered", "type": "FIX", "via": "fold"}; 2026-11-25T20:26:17Z capture T-6528 {"about": ["T-1215"], "source": "discovered", "type": "FEATURE", "via": "fold"}
> CONTEXT: the thoughts the agent skipped, as the meter read them: verify the runner status and the cause of any stop before reporting the plan update | explain the status and nature of T-5501 when mentioning it as a blocker | The user's standing instruction grants full autonomy and requires finishing the work unattended, so the assistant should have immediately s…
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
- 2026-11-25T20:38:52Z created
- 2026-11-26T01:51:28Z batched into T-6806
## Follow-ups captured
