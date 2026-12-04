---
id: T-5165
type: FEATURE
tier: S
status: planned
priority: normal
scope: [plugin/lib/sampo/live.py, plugin/tests/test_live_panel.py]
depends_on: [T-5164]
source: user
created: 2026-11-19T06:11:25Z
updated: 2026-11-30T02:08:10Z
parent: T-4328
big_key: serve
big_sig: e8cf881c
harness_plan: big
batched_in: T-6782
---
# The live server serves kit pictures
## Raw request
> Child serve of T-4328 (The live page and the Board): The live server serves kit pictures
## Interpretation
T-4328's Design, the interfaces this child touches:
- note: relied on: T-4327 (the kit: panelfeed k6 and k7, SMIL k4, kinds load, tiles and brief), T-3730 (All mode, done: live.py:561 snapshot_all), T-4223 (big status tree, done: bigview.py:99 _tree), T-5027 (board.bigs), T-5029 (Big tasks canvas panel, replaced here), T-3731 (Sessions, Asks, Ship and CI, Usage, Guard parts), T-3739 (layouts and fillRow), T-5034 (job rows: elapsed, typical, last line, result), T-5031 (hand-registered jobs), T-3736 (conveyor and the SMIL helpers)
- note: live.py: T-3811 (a blocked lane) reworks its collector caches on trunk; serve and allmode keep to the Handler route, the board field, _slice and snapshot_all, out of _cached and _stale, so that rework rebases cleanly
## Assumptions (confidence)
## Acceptance criteria
- [ ] the snapshot carries board.kit (Projects fed by the cached machine rows), GET /api/panel answers a panel svg as image/svg+xml by key, scheme and hash with a long cache and answers 404 to an unknown key or a stale hash, and a spec that raises leaves the rest of the snapshot whole — verify with `python3 plugin/tests/run.py test_live_panel`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] failing tests with fixture snapshots and a server on 127.0.0.1; live.board adds kit from boardkit.panels with ctx machine; the Handler adds the /api/panel route; nothing in _cached or _stale changes  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:11:25Z created
- 2026-11-26T01:51:15Z batched into T-6782
## Follow-ups captured
- [ ] CLEAN: CLEAN: live.py reads /proc with literal paths (lines 123-317 and peer_uid) instead of a PROC constant; the macOS fallback is missing there (f-385512a9 discovered)
