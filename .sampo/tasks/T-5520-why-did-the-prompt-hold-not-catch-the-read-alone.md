---
id: T-5520
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: steer-recur
created: 2026-11-22T02:36:58Z
updated: 2026-11-26T01:51:27Z
trigger: steer-recur
trigger_key: d2ea37e7d4648bd6
batched_in: T-6805
---
# Why did the prompt hold not catch the 'read alone' root? (3 steers in 7 days)
## Raw request
> Why did the prompt hold not catch the 'read alone' root? (3 steers in 7 days)
> CONTEXT: steer-recur R1 2026-W47: 3 avoidable steers of the 'read alone' root between 2026-11-20T19:31:18Z and 2026-11-22T01:40:56Z; the mechanism that should have caught it is the prompt hold that carries the standing instructions and the user's earlier corrections into a turn (UserPromptSubmit hook, steer expansion).
> CONTEXT: its last 3 firings in the ledger (kinds steer_expand, correction): 2026-11-22T01:47:40Z steer_expand {"clauses": 0, "kind": "request"}; 2026-11-22T01:50:15Z steer_expand {"clauses": 10, "kind": "steer"}; 2026-11-22T01:51:26Z steer_expand {"clauses": 12, "kind": "steer"}
> CONTEXT: the thoughts the agent skipped, as the meter read them: Apply the earlier instruction to 'not take forever' to the kith session by prioritizing its completion and batching small tasks | The user previously demanded performance improvements for 'each session' and 'all of those', so the scope was system-wide, not just Sampo. | the standing instructions and earlier messages already defined the goal as maximal speed and efficiency, so this should have been the defau…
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
- 2026-11-22T02:36:58Z created
- 2026-11-26T01:51:27Z batched into T-6805
## Follow-ups captured
