---
id: T-9535
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T15:46:03Z
updated: 2026-12-03T17:40:39Z
asked: derived
trigger: lane-stuck
trigger_key: eabd1fbe3fdafc10
inferred_deps: [T-8123]
inferred_why: T-8123: named in its request
---
# FIX: T-8123's lane stopped for good, and the runner won't resume it
## Raw request
> FIX: T-8123's lane stopped for good, and the runner won't resume it
> lane stuck: T-8123
> CONTEXT: lane ~/.claude/foreman.lanes/T-3100 at b9ec815b1f1a holds its work. Its last reasons: its builder stopped with nothing running in its lane for 23.1 h and never returned; its uncommitted work, if any, is still in the lane: read `git status` and continue from it - 2026-11-30T17:10:42Z blocked: its builder stopped with nothing running in its lane for 23.1 h and never returned; its uncommitted work, if any, is still in the lane: read `git status` and continue from it (resumed 3 times …
> DONE-WHEN: its work lands or its task is re-scoped (a person unblocks T-8123: fm task unblock resets its recovery count, so this FIX's builder never runs it)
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
- 2026-12-01T15:46:03Z created
- 2026-12-03T17:40:39Z dropped: stale: T-8123 is active again (2026-12-03T14:16Z), not blocked
## Follow-ups captured
