---
id: T-7460
type: FIX
tier: M
status: captured
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-27T20:24:42Z
updated: 2026-11-29T23:26:58Z
asked: derived
batched_in: T-8373
---
# FIX: the no-lead drill's deadline kills only the stage's process group: a Claude session…
## Raw request
> FIX: the no-lead drill's deadline kills only the stage's process group: a Claude session started with its own session (serve.py start_new_session) survives the 150-minute kill. Kill the stage's descendants too (drill.py _run_stage; siblings lanes.py:1350, lanes.py:1536, bisecthunk.py:24, callcards.py:803, cli.py:4509 share the pattern). Test: a grandchild with setsid is gone after the deadline.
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
- 2026-11-27T20:24:42Z created
- 2026-11-29T23:26:58Z batched into T-8373
## Follow-ups captured
