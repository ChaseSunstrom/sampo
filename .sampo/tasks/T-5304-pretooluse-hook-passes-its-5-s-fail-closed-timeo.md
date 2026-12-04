---
id: T-5304
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-19T06:13:43Z
updated: 2026-11-26T01:49:39Z
batched_in: T-6618
---
# PreToolUse hook passes its 5 s fail-closed timeout under load, so commands are refused:…
## Raw request
> PreToolUse hook passes its 5 s fail-closed timeout under load, so commands are refused: kith hit '[command hook]: timed out; blocking' 29 times in 12 h on 2026-11-18 (load about 19 on 16 cores), this session 3 times. Today's PreToolUse hook_ms: p50 30 ms, p99 2.3 s, max 4.85 s logged (the timed-out ones are never logged), while guard_ms on the slow ones is 10 to 40 ms: the time is outside the guard, most likely _snapshot_note's 3 s working-tree read budget plus start-up and the note builders. Fix: one deadline for the whole hook under the timeout (snapshot and notes give way first, never the guard), and log a hook that ran out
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
- 2026-11-19T06:13:43Z created
- 2026-11-26T01:49:39Z batched into T-6618
## Follow-ups captured
