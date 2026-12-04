---
id: T-5151
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/cards/_lib/panelkit.py, plugin/cards/panel-brief, plugin/tests/test_panels.py, plugin/tests/test_panel_kinds.py]
depends_on: [T-5149, T-3736, T-3733]
source: user
created: 2026-11-19T06:11:12Z
updated: 2026-11-30T11:49:12Z
parent: T-4327
big_key: k2
big_sig: 3dc67d76
harness_plan: big
batched_in: T-6779
---
# Kit kind brief, for the Board THE LOOP
## Raw request
> Child k2 of T-4327 (The panel kit): Kit kind brief, for the Board THE LOOP
## Interpretation
T-4327's Design, the interfaces this child touches:
- note: finished, the panel kit (plugin/cards/_lib/panelkit.py, driven by sampo panels in plugin/lib/sampo/panels.py) is the one model of every mechanism kind Sampo shows: each kind draws from one spec as SVG and as terminal cells, moves by one motion model in the page and in cells, is bound to Sampo own live data by one feed, and is held to a code design gate, pinned drawings and a measure, so m2 (T-4328, live page and Board), m3 (T-4329, mod and sampo code TUI) and m4 (T-4331, site and README) only mount it.
- interface: empty and project (k15): plugin/cards/_lib/panelkit.py takes a panel with empty set to words and no data and draws its chrome with the words in the content box, the one empty state every kind shares (the reason picture T-4328 relies on); any object in a panel data may carry an optional project slug that check_spec keeps and the drawing ignores, for m2 All mode. Today the kit has neither: OBJ sets additionalProperties false, so a project key fails check_spec, and T-3733 leaves an empty part out because the spec has no such field
- relied on: T-3662 (done: the kit, 13 kinds, SVG, calling cards), T-3659 (done: the Board, board.collect), T-3701 (done: the mod in the Board look), T-3734 (in a lane: --html page and --term cells from the kit SVG; creates plugin/lib/sampo/panelterm.py, plugin/lib/sampo/panelhtml.py and plugin/tests/test_panels_html.py), T-3736 (in a lane: eight moving kinds with the SMIL helpers; rewrites plugin/cards/_lib/panelkit.py), T-3733 (in a lane: sampo panels plan for any project; rewrites plugin/lib/sampo/panels.py and plugin/tests/test_panels.py), T-5001 (in a lane: custom panel sources), T-3731 (in a lane: SESSIONS, ASKS, SHIP and CI, USAGE, GUARD collectors in board.py), T-5027 (in a lane: board.bigs, the big-task tree data), T-5005 (in a lane: sampo measure)
## Assumptions (confidence)
## Acceptance criteria
- [ ] brief (the words asked flowing into a brief card: criteria met or not, steps with the current one lit, the choice confidence as a ring, the stage track) is a kit kind with schema, sample and a panel-brief calling card, drawn dark and light in three styles at minimum and default size — verify with `python3 plugin/tests/run.py test_panel_kinds test_panels`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] failing test for brief in plugin/tests/test_panel_kinds.py, then its @kind draw function, the panel-brief calling card and brief added to the KINDS list of test_panels.py  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:11:12Z created
- 2026-11-19T06:18:44Z set depends_on=['T-5149', 'T-3736', 'T-3733']
- 2026-11-26T01:51:13Z batched into T-6779
## Follow-ups captured
- [ ] CLEAN: render tests skip green when no Chromium: the class passes with zero renders (about 25 headless_chrome() skipUnless decorators, e.g. test_panels.py:662) (f-3fde9fac discovered)
- [ ] FEATURE: FEATURE: a cell loop spans the kit's real cycle: frames() samples one 1 s loop (panelmotion.frame loop_s=1.0) but kit SMIL runs 1.2-4 s (panelkit.py:1270, :2261 dur 4.0), so a looping player jumps at each repeat. Decide the loop length fro… (f-48850455 discovered) — whole text: audits/T-5151.finding-48850455.md
- [ ] FEATURE: - test_panels.py:1 still says "29 kinds of mechanism" (past nit, unchanged by this diff) (f-10816a2a discovered)
- [ ] FEATURE: Panel and works skip the Chromium contrast checks silently when no headless Chromium is found: 14 skipUnless(headless_chrome()) sites, so a green run can skip the T-7407 bar (test_panels.py:607). Fail instead of skip when CI is set, or run… (f-e88a439c discovered) — whole text: audits/T-5151.finding-e88a439c.md
