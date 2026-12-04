---
id: T-9486
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T15:44:01Z
updated: 2026-12-03T17:40:33Z
asked: derived
trigger: lane-stuck
trigger_key: 06b74c4e08f0d8c1
inferred_deps: [T-5730]
inferred_why: T-5730: named in its request
---
# FIX: T-5730's lane stopped for good, and the runner won't resume it
## Raw request
> FIX: T-5730's lane stopped for good, and the runner won't resume it
> lane stuck: T-5730
> CONTEXT: lane ~/.claude/foreman.lanes/T-5730 at f5b30a2079d5 holds its work. Its last reasons: the land parked the lane: red_after_merge; its builder left uncommitted work in the lane: read git status, keep what is good, finish and commit it; its andon: - 2026-11-30T04:21:46Z blocked: the land parked the lane: red_after_merge; its builder left uncommitted work in the lane: read git status, keep what is good, finish and commit it; its andon: # ANDON: plugin/lib/sampo/core.py is outside this…
> DONE-WHEN: its work lands or its task is re-scoped (a person unblocks T-5730: fm task unblock resets its recovery count, so this FIX's builder never runs it)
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
- 2026-12-01T15:44:01Z created
- 2026-12-03T17:40:33Z dropped: stale: T-5730 is active now, no longer stopped for good
## Follow-ups captured
