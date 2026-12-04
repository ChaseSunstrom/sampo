---
id: T-10128
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-02T17:13:33Z
updated: 2026-12-03T17:56:00Z
asked: derived
trigger: lane-stuck
trigger_key: dfcfce5a03f63125
inferred_deps: [T-9846, T-9941]
inferred_why: T-9846: named in its request; T-9941: named in its request
group: stuck lanes need a recovery route
---
# FIX: T-9846's lane stopped for good, and the runner won't resume it
## Raw request
> FIX: T-9846's lane stopped for good, and the runner won't resume it
> lane stuck: T-9846
> CONTEXT: lane ~/.claude/foreman.lanes/T-9846 at 8fb641ab9034 holds its work. Its last reasons: - 2026-12-02T07:14:02Z blocked: Four cases pass (BatchMemberTrailer, IdListSubject, GoneWorktree, ResumedMerge: 6 tests OK). Two reds block the step 2 gate: test_a_lane_whose_tip_carries_no_trailers_is_still_a_hand_close fails on unmodified HEAD too (captured T-9941; needs a rule decision on T-6524 derivation), and test_lanes.LaneReexec failed when FOREMAN_LANE_CHILD was inherited (fixed: test he…
> DONE-WHEN: its work lands or its task is re-scoped (a person unblocks T-9846: fm task unblock resets its recovery count, so this FIX's builder never runs it)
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
- 2026-12-02T17:13:33Z created
- 2026-12-03T17:56:00Z dropped: stale: T-9846's blocking red (T-9941 trailer test) is green on trunk; its stuck lane was removed and T-9846 unblocked 2026-12-03T06:24Z (status planned)
## Follow-ups captured
