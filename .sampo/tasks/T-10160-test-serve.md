---
id: T-10160
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-02T18:05:38Z
updated: 2026-12-03T17:48:47Z
asked: derived
group: same test_serve HeldStartWaits red
---
# test_serve…
## Raw request
> FIX: test_serve HeldStartWaits::test_a_fresh_start_waits_while_a_pilot_round_holds_its_lane_then_starts is red on main (T-9797 AC2): the start never happens within 120 s after the hold clears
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
- 2026-12-02T18:05:38Z created
- 2026-12-03T17:48:47Z dropped: duplicate of T-10008: HeldStartWaits red on trunk (active, urgent; still red now: lane not removed after refused start)
## Follow-ups captured
