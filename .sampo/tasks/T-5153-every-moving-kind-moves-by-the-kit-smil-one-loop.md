---
id: T-5153
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/cards/_lib/panelkit.py, plugin/tests/test_panel_moves.py]
depends_on: [T-5148, T-5152, T-3736, T-3734]
source: user
created: 2026-11-19T06:11:12Z
updated: 2026-11-26T01:51:13Z
parent: T-4327
big_key: k4
big_sig: 8b81beb4
harness_plan: big
batched_in: T-6779
---
# Every moving kind moves by the kit SMIL, one loop
## Raw request
> Child k4 of T-4327 (The panel kit): Every moving kind moves by the kit SMIL, one loop
## Interpretation
T-4327's Design, the interfaces this child touches:
- note: finished, the panel kit (plugin/cards/_lib/panelkit.py, driven by sampo panels in plugin/lib/sampo/panels.py) is the one model of every mechanism kind Sampo shows: each kind draws from one spec as SVG and as terminal cells, moves by one motion model in the page and in cells, is bound to Sampo own live data by one feed, and is held to a code design gate, pinned drawings and a measure, so m2 (T-4328, live page and Board), m3 (T-4329, mod and sampo code TUI) and m4 (T-4331, site and README) only mount it.
- interface: empty and project (k15): plugin/cards/_lib/panelkit.py takes a panel with empty set to words and no data and draws its chrome with the words in the content box, the one empty state every kind shares (the reason picture T-4328 relies on); any object in a panel data may carry an optional project slug that check_spec keeps and the drawing ignores, for m2 All mode. Today the kit has neither: OBJ sets additionalProperties false, so a project key fails check_spec, and T-3733 leaves an empty part out because the spec has no such field
- relied on: T-3662 (done: the kit, 13 kinds, SVG, calling cards), T-3659 (done: the Board, board.collect), T-3701 (done: the mod in the Board look), T-3734 (in a lane: --html page and --term cells from the kit SVG; creates plugin/lib/sampo/panelterm.py, plugin/lib/sampo/panelhtml.py and plugin/tests/test_panels_html.py), T-3736 (in a lane: eight moving kinds with the SMIL helpers; rewrites plugin/cards/_lib/panelkit.py), T-3733 (in a lane: sampo panels plan for any project; rewrites plugin/lib/sampo/panels.py and plugin/tests/test_panels.py), T-5001 (in a lane: custom panel sources), T-3731 (in a lane: SESSIONS, ASKS, SHIP and CI, USAGE, GUARD collectors in board.py), T-5027 (in a lane: board.bigs, the big-task tree data), T-5005 (in a lane: sampo measure)
- note: T-5052 and T-5053 (planned: eight static kinds for time, scale and state) are not waited on: a kind that lands after k4 declares moves and passes plugin/tests/test_panel_moves.py like every other
## Assumptions (confidence)
## Acceptance criteria
- [ ] every registered kind declares moves (what moves, or still); each kind that moves (packets on flows, drifting clusters, the turning globe, carts, orbits, buoys, tanks, tiles running) carries SMIL made by the _anim, _ride and _spin helpers whose every dur divides panelkit.LOOP_S, and panelmotion.frame(svg, 0.25, LOOP_S) differs from frame(svg, 0, LOOP_S) for it; a still kind carries no animation element — verify with `python3 plugin/tests/run.py test_panel_moves`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] failing plugin/tests/test_panel_moves.py over every registered kind, then moves on @kind, LOOP_S, and the 13 original kinds, load, tiles and brief moved to the helpers; the data-p, data-drift and data-globe marks stay for the page until k14  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:11:12Z created
- 2026-11-19T06:18:44Z set depends_on=['T-5148', 'T-5152', 'T-3736', 'T-3734']
- 2026-11-26T01:51:13Z batched into T-6779
## Follow-ups captured
