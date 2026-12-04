---
id: T-10094
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-02T16:25:19Z
updated: 2026-12-03T17:49:58Z
asked: derived
trigger: lane-stuck
trigger_key: 046f717f3e2d7694
inferred_deps: [T-8559]
inferred_why: T-8559: named in its request
---
# FIX: T-8559's lane stopped for good, and the runner won't resume it
## Raw request
> FIX: T-8559's lane stopped for good, and the runner won't resume it
> lane stuck: T-8559
> CONTEXT: lane ~/.claude/foreman.lanes/T-8559 at 242c2528cc5b holds its work. Its last reasons: the land parked the lane: merge_conflict; its andon: # ANDON: T-8559 fix round 1, the guard part of the intent finding (decide it with your default, record it with sampo decide, then run sampo lane andon in the lane); the pilot's findings: changes needed: intent, adversary, edge after 1 fix round (1 fix round spent); escalated after one builder relaunch, not marked changes_asked: sampo next names…
> DONE-WHEN: its work lands or its task is re-scoped (a person unblocks T-8559: fm task unblock resets its recovery count, so this FIX's builder never runs it)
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
- 2026-12-02T16:25:19Z created
- 2026-12-03T17:49:58Z dropped: stale: T-8559 is status done (its fix round and lessons are recorded), so its lane is no longer stuck
## Follow-ups captured
