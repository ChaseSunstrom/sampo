---
id: T-9779
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-02T00:30:01Z
updated: 2026-12-03T17:55:57Z
asked: derived
trigger: lane-stuck
trigger_key: 60dc208362b756e3
inferred_deps: [T-8373, T-9690]
inferred_why: T-8373: named in its request; T-9690: named in its request
---
# FIX: T-8373's lane stopped for good, and the runner won't resume it
## Raw request
> FIX: T-8373's lane stopped for good, and the runner won't resume it
> lane stuck: T-8373
> CONTEXT: lane ~/.claude/foreman.lanes/T-8373 at 6f0db4a2f555 holds its work. Its last reasons: - 2026-12-01T22:12:42Z blocked: Batch done, 8/8 step evidence green, but two trunk-level reds block the close: (1) test_private_sink_inventory.test_the_target_the_walk_cannot_place_does_not_grow is 247 vs cap 240 (already 249 at HEAD; tracked as T-9690, cap not raised); (2) test_lanepilot_fix.AfterSession's two andon-note tests fail at the close with 'the close would refuse this lane: an open and…
> DONE-WHEN: its work lands or its task is re-scoped (a person unblocks T-8373: fm task unblock resets its recovery count, so this FIX's builder never runs it)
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
- 2026-12-02T00:30:01Z created
- 2026-12-03T17:55:57Z dropped: stale: T-8373's trunk reds (T-9690 sink ratchet, trailer test) are green on trunk; its stuck lane was removed and T-8373 unblocked 2026-12-03T06:46Z with a fresh builder brief (status planned)
## Follow-ups captured
