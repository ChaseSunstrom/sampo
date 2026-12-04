---
id: T-9780
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-02T00:30:04Z
updated: 2026-12-03T17:45:25Z
asked: derived
trigger: lane-stuck
trigger_key: 146be8e6383681f9
inferred_deps: [T-8396]
inferred_why: T-8396: named in its request
---
# FIX: T-8396's lane stopped for good, and the runner won't resume it
## Raw request
> FIX: T-8396's lane stopped for good, and the runner won't resume it
> lane stuck: T-8396
> CONTEXT: lane ~/.claude/foreman.lanes/T-8396 at 6270bd1029e3 holds its work. Its last reasons: - 2026-12-01T22:33:41Z blocked: Stuck at step 2 (T-7179): the lane log has no traceback. T-7179 never had a lane; rerunning sampo lane pilot T-7179 gives the designed refusal 'its lane worktree is gone' (lanepilot.gate:408), so no cause exists to fix and test_lane_pilot -k SameException cannot be made to pass honestly. Done: T-7178 ShipRef test committed (6270bd1029, green). Step 3 scorecard reco…
> DONE-WHEN: its work lands or its task is re-scoped (a person unblocks T-8396: fm task unblock resets its recovery count, so this FIX's builder never runs it)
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
- 2026-12-02T00:30:04Z created
- 2026-12-03T17:45:25Z dropped: stale: T-8396 was unblocked 2026-12-03T08:21 and is planned again; done-when met
## Follow-ups captured
