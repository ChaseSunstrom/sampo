---
id: T-10130
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-02T17:17:01Z
updated: 2026-12-03T17:48:13Z
asked: derived
trigger: lane-stuck
trigger_key: 0ffc25185de026f7
inferred_deps: [T-8319]
inferred_why: T-8319: named in its request
group: stuck lanes need a recovery route
---
# FIX: T-8319's lane stopped for good, and the runner won't resume it
## Raw request
> FIX: T-8319's lane stopped for good, and the runner won't resume it
> lane stuck: T-8319
> CONTEXT: lane ~/.claude/foreman.lanes/T-8319 at 530aa58d14b8 holds its work. Its last reasons: its builder stopped with nothing running in its lane for 12.0 h and never returned (its andon: # ANDON: T-8319 review finding not fixed: outside-lane FOREMAN_DRIVE_TASK); its uncommitted work, if any, is still in the lane: read `git status` and continue from it its builder stopped with nothing running in its lane for 12.0 h and never returned (its andon: - 2026-12-02T17:16:53Z blocked: its builde…
> DONE-WHEN: its work lands or its task is re-scoped (a person unblocks T-8319: fm task unblock resets its recovery count, so this FIX's builder never runs it)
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
- 2026-12-02T17:17:01Z created
- 2026-12-03T17:48:13Z dropped: stale: T-8319 is active again (updated 2026-12-03T14:18Z), no longer stuck
## Follow-ups captured
