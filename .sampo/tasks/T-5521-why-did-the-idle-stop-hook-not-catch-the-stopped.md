---
id: T-5521
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: steer-recur
created: 2026-11-22T02:37:01Z
updated: 2026-11-26T01:51:27Z
trigger: steer-recur
trigger_key: 3f78ffea8b5689aa
batched_in: T-6805
---
# Why did the idle-stop hook not catch the 'stopped to ask' root? (8 steers in 7 days)
## Raw request
> Why did the idle-stop hook not catch the 'stopped to ask' root? (8 steers in 7 days)
> CONTEXT: steer-recur R3 2026-W47: 8 avoidable steers of the 'stopped to ask' root between 2026-11-15T06:23:04Z and 2026-11-21T20:02:10Z; the mechanism that should have caught it is the idle-stop hook that keeps a session going while the queue holds work it may do.
> CONTEXT: its last 3 firings in the ledger (kinds idle_stop, stop_gate): 2026-11-22T02:35:42Z idle_stop {"queue": 342}; 2026-11-22T02:35:58Z idle_stop {"queue": 342}; 2026-11-22T02:36:35Z idle_stop {"queue": 342}
> CONTEXT: the thoughts the agent skipped, as the meter read them: The user's standing instructions and recent messages explicitly demanded full autonomy and rapid resolution of blocked tasks, so the assist… | The standing instruction is to act with full autonomy and never wait, so the agent should have applied the fixes and started the work immed… | The user previously demanded speed and autonomy, so the assistant should have established the aggressive 30-minute timeline for the merge q…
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
- 2026-11-22T02:37:01Z created
- 2026-11-26T01:51:27Z batched into T-6805
## Follow-ups captured
