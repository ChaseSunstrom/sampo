---
id: T-9479
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T15:43:44Z
updated: 2026-12-03T17:40:07Z
asked: derived
trigger: lane-stuck
trigger_key: 0622306b6dffa772
done_in: T-5150
---
# FIX: T-5150's lane stopped for good, and the runner won't resume it
## Raw request
> FIX: T-5150's lane stopped for good, and the runner won't resume it
> lane stuck: T-5150
> CONTEXT: lane ~/.claude/foreman.lanes/T-5150 at f11750fe0ef1 holds its work. Its last reasons: the land parked the lane: red_after_merge; its andon: - 2026-11-30T04:21:46Z blocked: the land parked the lane: red_after_merge; its andon: # ANDON: T-5150 review finding on panelmotion (scope) (decide it with your default, record it with sampo decide, then run sampo lane andon in the lane) (resumed 3 times by the queue runner, the last on sonnet: no more resumes)
> DONE-WHEN: its work lands or its task is re-scoped (a person unblocks T-5150: fm task unblock resets its recovery count, so this FIX's builder never runs it)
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
- 2026-12-01T15:43:44Z created
- 2026-12-03T17:40:07Z done in T-5150: done on trunk: T-5150 is done (status done), so its lane no longer stops anything
## Follow-ups captured
