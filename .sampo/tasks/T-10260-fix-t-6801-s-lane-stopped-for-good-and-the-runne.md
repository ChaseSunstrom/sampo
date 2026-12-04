---
id: T-10260
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-03T00:14:57Z
updated: 2026-12-03T17:48:41Z
asked: derived
trigger: lane-stuck
trigger_key: 8dfad43a37d2742b
inferred_deps: [T-6801]
inferred_why: T-6801: named in its request
group: stuck lanes need a recovery route
---
# FIX: T-6801's lane stopped for good, and the runner won't resume it
## Raw request
> FIX: T-6801's lane stopped for good, and the runner won't resume it
> lane stuck: T-6801
> CONTEXT: lane ~/.claude/foreman.lanes/T-6801 at d2e9c5e25c68 holds its work. Its last reasons: the land parked the lane: red_after_merge; the pilot's findings: changes needed: intent, adversary, edge after 2 fix rounds (sampo: refused: T-6801 not accepted, nothing recorded: the close would refuse this lane: self docs: MASTER.md: `fm solving` isn't an fm command. Accept again with the audits it names (--audit LENS HOW RESULT, one per lens) and the lines it the land parked the lane: red_afte…
> DONE-WHEN: its work lands or its task is re-scoped (a person unblocks T-6801: fm task unblock resets its recovery count, so this FIX's builder never runs it)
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
- 2026-12-03T00:14:57Z created
- 2026-12-03T17:48:41Z dropped: stale: T-6801 is active again in a new lane (moved 2026-12-03T06:39Z, work resumed 13:34Z); the parked lane named here is superseded
## Follow-ups captured
