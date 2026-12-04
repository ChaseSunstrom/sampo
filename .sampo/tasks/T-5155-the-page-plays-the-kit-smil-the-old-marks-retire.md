---
id: T-5155
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/cards/_lib/panelkit.py, plugin/lib/sampo/panelhtml.py, plugin/tests/test_panels_html.py]
depends_on: [T-5153, T-3734, T-3736]
source: user
created: 2026-11-19T06:11:12Z
updated: 2026-11-26T01:51:13Z
parent: T-4327
big_key: k14
big_sig: ad71ad11
harness_plan: big
batched_in: T-6779
---
# The page plays the kit SMIL; the old marks retired
## Raw request
> Child k14 of T-4327 (The panel kit): The page plays the kit SMIL; the old marks retired
## Interpretation
T-4327's Design, the interfaces this child touches:
- note: finished, the panel kit (plugin/cards/_lib/panelkit.py, driven by sampo panels in plugin/lib/sampo/panels.py) is the one model of every mechanism kind Sampo shows: each kind draws from one spec as SVG and as terminal cells, moves by one motion model in the page and in cells, is bound to Sampo own live data by one feed, and is held to a code design gate, pinned drawings and a measure, so m2 (T-4328, live page and Board), m3 (T-4329, mod and sampo code TUI) and m4 (T-4331, site and README) only mount it.
- interface: empty and project (k15): plugin/cards/_lib/panelkit.py takes a panel with empty set to words and no data and draws its chrome with the words in the content box, the one empty state every kind shares (the reason picture T-4328 relies on); any object in a panel data may carry an optional project slug that check_spec keeps and the drawing ignores, for m2 All mode. Today the kit has neither: OBJ sets additionalProperties false, so a project key fails check_spec, and T-3733 leaves an empty part out because the spec has no such field
- decision: plugin/lib/sampo/panelhtml.py script pauses and seeks the SMIL (svg pauseAnimations and setCurrentTime 0) under prefers-reduced-motion and in a hidden tab, and keeps its feed
- relied on: T-3662 (done: the kit, 13 kinds, SVG, calling cards), T-3659 (done: the Board, board.collect), T-3701 (done: the mod in the Board look), T-3734 (in a lane: --html page and --term cells from the kit SVG; creates plugin/lib/sampo/panelterm.py, plugin/lib/sampo/panelhtml.py and plugin/tests/test_panels_html.py), T-3736 (in a lane: eight moving kinds with the SMIL helpers; rewrites plugin/cards/_lib/panelkit.py), T-3733 (in a lane: sampo panels plan for any project; rewrites plugin/lib/sampo/panels.py and plugin/tests/test_panels.py), T-5001 (in a lane: custom panel sources), T-3731 (in a lane: SESSIONS, ASKS, SHIP and CI, USAGE, GUARD collectors in board.py), T-5027 (in a lane: board.bigs, the big-task tree data), T-5005 (in a lane: sampo measure)
## Assumptions (confidence)
## Acceptance criteria
- [ ] no kind draws a data-p, data-drift or data-globe mark and the page script holds no mover for them; the page script pauses every svg and seeks it to 0 (pauseAnimations, setCurrentTime) under prefers-reduced-motion and while the tab is hidden, plays it again when shown, and keeps its feed — verify with `python3 plugin/tests/run.py test_panels_html`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] failing tests in plugin/tests/test_panels_html.py, then the marks dropped from panelkit.py and the movers in the panelhtml.py script replaced by the SMIL pause and seek  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:11:12Z created
- 2026-11-19T06:18:45Z set depends_on=['T-5153', 'T-3734', 'T-3736']
- 2026-11-26T01:51:13Z batched into T-6779
## Follow-ups captured
