---
id: T-10119
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-02T17:10:29Z
updated: 2026-12-03T17:47:45Z
asked: derived
trigger: lane-stuck
trigger_key: e6dc501a9e2cd0b0
inferred_deps: [T-7466]
inferred_why: T-7466: named in its request
group: stuck lanes need a recovery route
---
# FIX: T-7466's lane stopped for good, and the runner won't resume it
## Raw request
> FIX: T-7466's lane stopped for good, and the runner won't resume it
> lane stuck: T-7466
> CONTEXT: lane ~/.claude/foreman.lanes/T-7466 at 418d6a01df46 holds its work. Its last reasons: the land parked the lane: merge_conflict; its andon: # ANDON: T-7466 fix round 1, findings I did not change (decide it with your default, record it with sampo decide, then run sampo lane andon in the lane); the pilot's findings: changes needed: intent, adversary, edge after 1 fix round (sampo: refused: T-7466 not accepted, nothing recorded: the close would refuse this lane: an open andon in the l…
> DONE-WHEN: its work lands or its task is re-scoped (a person unblocks T-7466: fm task unblock resets its recovery count, so this FIX's builder never runs it)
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
- 2026-12-02T17:10:29Z created
- 2026-12-03T17:47:45Z dropped: stale: T-7466 is active again (updated 2026-12-03T14:15Z), no longer stuck
## Follow-ups captured
