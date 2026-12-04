---
id: T-9536
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T15:46:05Z
updated: 2026-12-01T15:46:05Z
asked: derived
trigger: lane-stuck
trigger_key: 8bade0dfa858b110
inferred_deps: [T-6815, T-8128]
inferred_why: T-6815: named in its request; T-8128: named in its request
---
# FIX: T-8128's lane stopped for good, and the runner won't resume it
## Raw request
> FIX: T-8128's lane stopped for good, and the runner won't resume it
> lane stuck: T-8128
> CONTEXT: lane ~/.claude/foreman.lanes/T-6815 at 9b074bd257d8 holds its work. Its last reasons: the land parked the lane: red_after_merge; its andon: - 2026-12-01T01:50:18Z blocked: the land parked the lane: red_after_merge; its andon: # ANDON: scope of the idempotence check (callcards.py:257, :2544) (decide it with your default, record it with sampo decide, then run sampo lane andon in the lane) (resumed 3 times by the queue runner, the last on sonnet: no more resumes)
> DONE-WHEN: its work lands or its task is re-scoped (a person unblocks T-8128: fm task unblock resets its recovery count, so this FIX's builder never runs it)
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
- 2026-12-01T15:46:05Z created
## Follow-ups captured
