---
id: T-9499
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T15:44:33Z
updated: 2026-12-03T17:39:34Z
asked: derived
trigger: lane-stuck
trigger_key: 4aea872de40489c7
inferred_deps: [T-6640]
inferred_why: T-6640: named in its request
---
# FIX: T-6640's lane stopped for good, and the runner won't resume it
## Raw request
> FIX: T-6640's lane stopped for good, and the runner won't resume it
> lane stuck: T-6640
> CONTEXT: lane ~/.claude/foreman.lanes/T-6640 at 6f55c5dc8d03 holds its work. Its last reasons: - 2026-11-29T23:25:41Z blocked: 3 of 6 members done with evidence (T-3345 reply channel, T-3825 Moons sparkline, T-6507 glass restyle: 60/60 page tests green, both themes and sizes reviewed). Not finished: T-3827 needs the before run of 4d3cb0cb23, which the guard blocks outside the lane (needs your approval; after figure 382.2 s recorded); T-6407 Factory and T-6506 Control are L programmes that …
> DONE-WHEN: its work lands or its task is re-scoped (a person unblocks T-6640: fm task unblock resets its recovery count, so this FIX's builder never runs it)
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
- 2026-12-01T15:44:33Z created
- 2026-12-03T17:39:34Z dropped: stale: T-6640 lane removed and task unblocked 2026-12-03T13:41 (planned again); the stuck condition is gone
## Follow-ups captured
