---
id: T-5162
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/cards/_lib/panelkit.py, plugin/tests/fixtures/panel_pins.json, plugin/tests/test_panel_pins.py, plugin/lib/sampo/panels.py, plugin/lib/sampo/cli.py]
depends_on: [T-5160, T-3736, T-3733]
source: user
created: 2026-11-19T06:11:12Z
updated: 2026-11-26T01:51:14Z
parent: T-4327
big_key: k10
big_sig: 9cfe3033
harness_plan: big
batched_in: T-6781
---
# Pinned drawings and the kit version
## Raw request
> Child k10 of T-4327 (The panel kit): Pinned drawings and the kit version
## Interpretation
T-4327's Design, the interfaces this child touches:
- note: finished, the panel kit (plugin/cards/_lib/panelkit.py, driven by sampo panels in plugin/lib/sampo/panels.py) is the one model of every mechanism kind Sampo shows: each kind draws from one spec as SVG and as terminal cells, moves by one motion model in the page and in cells, is bound to Sampo own live data by one feed, and is held to a code design gate, pinned drawings and a measure, so m2 (T-4328, live page and Board), m3 (T-4329, mod and sampo code TUI) and m4 (T-4331, site and README) only mount it.
- interface: empty and project (k15): plugin/cards/_lib/panelkit.py takes a panel with empty set to words and no data and draws its chrome with the words in the content box, the one empty state every kind shares (the reason picture T-4328 relies on); any object in a panel data may carry an optional project slug that check_spec keeps and the drawing ignores, for m2 All mode. Today the kit has neither: OBJ sets additionalProperties false, so a project key fails check_spec, and T-3733 leaves an empty part out because the spec has no such field
- decision: surfaces pin a kit version: panelkit.KIT_VERSION and plugin/tests/fixtures/panel_pins.json (a digest per kind, size, theme and renderer); a drawing change needs the bump and refreshed pins (sampo panels pin)
- relied on: T-3662 (done: the kit, 13 kinds, SVG, calling cards), T-3659 (done: the Board, board.collect), T-3701 (done: the mod in the Board look), T-3734 (in a lane: --html page and --term cells from the kit SVG; creates plugin/lib/sampo/panelterm.py, plugin/lib/sampo/panelhtml.py and plugin/tests/test_panels_html.py), T-3736 (in a lane: eight moving kinds with the SMIL helpers; rewrites plugin/cards/_lib/panelkit.py), T-3733 (in a lane: sampo panels plan for any project; rewrites plugin/lib/sampo/panels.py and plugin/tests/test_panels.py), T-5001 (in a lane: custom panel sources), T-3731 (in a lane: SESSIONS, ASKS, SHIP and CI, USAGE, GUARD collectors in board.py), T-5027 (in a lane: board.bigs, the big-task tree data), T-5005 (in a lane: sampo measure)
## Assumptions (confidence)
## Acceptance criteria
- [ ] panel_pins.json holds a digest per kind, size, theme and renderer under panelkit.KIT_VERSION; a changed drawing with the same version fails naming the kind, a kind with no pin fails, and sampo panels pin rewrites the pins only when KIT_VERSION changed — verify with `python3 plugin/tests/run.py test_panel_pins`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] failing tests in plugin/tests/test_panel_pins.py, then KIT_VERSION, the pin action and the first pins file  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:11:12Z created
- 2026-11-19T06:18:46Z set depends_on=['T-5160', 'T-3736', 'T-3733']
- 2026-11-26T01:51:14Z batched into T-6781
## Follow-ups captured
