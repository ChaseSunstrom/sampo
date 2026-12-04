---
id: T-9487
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T15:44:03Z
updated: 2026-12-03T17:40:36Z
asked: derived
trigger: lane-stuck
trigger_key: 27ea6337c3a1544d
inferred_deps: [T-5860]
inferred_why: T-5860: named in its request
---
# FIX: T-5860's lane stopped for good, and the runner won't resume it
## Raw request
> FIX: T-5860's lane stopped for good, and the runner won't resume it
> lane stuck: T-5860
> CONTEXT: lane ~/.claude/foreman.lanes/T-5860 at fd3418502bed holds its work. Its last reasons: the land parked the lane: red_after_merge; its andon: - 2026-11-30T16:39:32Z blocked: the land parked the lane: red_after_merge; its andon: # ANDON: fix round 1 could not edit plugin/lib/sampo/core.py (decide it with your default, record it with sampo decide, then run sampo lane andon in the lane) (resumed 3 times by the queue runner, the last on sonnet: no more resumes)
> DONE-WHEN: its work lands or its task is re-scoped (a person unblocks T-5860: fm task unblock resets its recovery count, so this FIX's builder never runs it)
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
- 2026-12-01T15:44:03Z created
- 2026-12-03T17:40:36Z dropped: stale: T-5860 is active now, no longer stopped for good
## Follow-ups captured
