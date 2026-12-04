---
id: T-5522
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: steer-recur
created: 2026-11-22T02:37:04Z
updated: 2026-11-26T01:51:28Z
trigger: steer-recur
trigger_key: 9d5f994d67b59694
batched_in: T-6806
---
# Why did the unproven-claim check not catch the 'runs is not done' root? (6 steers in 7…
## Raw request
> Why did the unproven-claim check not catch the 'runs is not done' root? (6 steers in 7 days)
> CONTEXT: steer-recur R7 2026-W47: 6 avoidable steers of the 'runs is not done' root between 2026-11-15T19:27:58Z and 2026-11-22T01:47:31Z; the mechanism that should have caught it is the unproven-claim check that reads a 'done' against the task's evidence.
> CONTEXT: its last 3 firings in the ledger (kinds unproven_claim, close_steps): 2026-11-22T02:35:36Z close_steps T-3330 {"notes": {}, "s": 8.2, "steps": {"other": 8.2}}; 2026-11-22T02:36:38Z close_steps T-3362 {"notes": {"affected": "waived"}, "s": 61.3, "steps": {"advice": 0.1, "affected": 10.1, "commit": 5.4, "done": 13.9, "landed": 2.6, "other": 12.3, "record": 0.…; 2026-11-22T02:36:46Z close_steps T-3364 {"notes": {}, "s": 7.1, "steps": {"other": 7.1}}
> CONTEXT: the thoughts the agent skipped, as the meter read them: acknowledge and address the user's repeated complaint about high CPU usage and slow tests before continuing with new tasks | Verify the CPU usage metrics against the 10% target before reporting the work as complete or moving on to tangential updates. | The standing instruction for full autonomy and the user's earlier emphasis on speed/efficiency meant the assistant should have proactively …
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
- 2026-11-22T02:37:04Z created
- 2026-11-26T01:51:28Z batched into T-6806
## Follow-ups captured
