---
id: T-10136
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-02T17:18:27Z
updated: 2026-12-03T17:48:28Z
asked: derived
trigger: lane-stuck
trigger_key: 5aebf2a9dbdfd19d
inferred_deps: [T-8374, T-9029]
inferred_why: T-8374: named in its request; T-9029: named in its request
group: stuck lanes need a recovery route
---
# FIX: T-9029's lane stopped for good, and the runner won't resume it
## Raw request
> FIX: T-9029's lane stopped for good, and the runner won't resume it
> lane stuck: T-9029
> CONTEXT: lane ~/.claude/foreman.lanes/T-8374 at 06a9e57269f0 holds its work. Its last reasons: its builder stopped with nothing running in its lane for 16.4 h and never returned (its andon: # ANDON: T-9029 review finding (intent, lanes.py _stale_stamp): restore the land-based expiry?); its uncommitted work, if any, is still in the lane: read `git status` and continue from it its builder stopped with nothing running in its lane for 16.4 h and never returned (its andon: - 2026-12-02T17:18:19…
> DONE-WHEN: its work lands or its task is re-scoped (a person unblocks T-9029: fm task unblock resets its recovery count, so this FIX's builder never runs it)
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
- 2026-12-02T17:18:27Z created
- 2026-12-03T17:48:28Z dropped: stale: T-9029 is planned and T-8374 active again (2026-12-03), no longer stuck; same lane as T-10132
## Follow-ups captured
