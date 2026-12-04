---
id: T-9789
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-02T00:30:29Z
updated: 2026-12-03T17:46:45Z
asked: derived
trigger: lane-stuck
trigger_key: c6305aa64e09738d
inferred_deps: [T-9056]
inferred_why: T-9056: named in its request
---
# FIX: T-9056's lane stopped for good, and the runner won't resume it
## Raw request
> FIX: T-9056's lane stopped for good, and the runner won't resume it
> lane stuck: T-9056
> CONTEXT: lane ~/.claude/foreman.lanes/T-9056 at faf1db2b2f04 holds its work. Its last reasons: - 2026-11-30T21:07:38Z blocked: Step 3 (green test_train + test_lane_land whole) cannot go green: test_train has 4 failing classes (ExcuseSitesKnownRed, CloseKnownRed x2, StandingShip) and test_lane_train 4 (map_rewrite_on_both_sides, Covered green_owner_probe, map_union_follow_up, live_land_shape_base_red). All 8 fail on base faf1db2b2f too (checked in the earlier base comparison), so they preda…
> DONE-WHEN: its work lands or its task is re-scoped (a person unblocks T-9056: fm task unblock resets its recovery count, so this FIX's builder never runs it)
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
- 2026-12-02T00:30:29Z created
- 2026-12-03T17:46:45Z dropped: stale: T-9056 was unblocked 2026-12-03T06:24 and has a builder brief again (planned); done-when met
## Follow-ups captured
