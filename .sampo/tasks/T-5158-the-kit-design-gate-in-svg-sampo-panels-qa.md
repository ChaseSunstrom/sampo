---
id: T-5158
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/panelqa.py, plugin/lib/fmpanelqa.py, plugin/lib/sampo/panels.py, plugin/lib/sampo/cli.py, plugin/tests/test_panel_qa.py]
depends_on: [T-5155, T-5157, T-3733]
source: user
created: 2026-11-19T06:11:12Z
updated: 2026-11-26T01:51:14Z
parent: T-4327
big_key: k9
big_sig: 7e325b55
harness_plan: big
batched_in: T-6781
---
# The kit design gate in SVG: sampo panels qa
## Raw request
> Child k9 of T-4327 (The panel kit): The kit design gate in SVG: sampo panels qa
## Interpretation
T-4327's Design, the interfaces this child touches:
- note: finished, the panel kit (plugin/cards/_lib/panelkit.py, driven by sampo panels in plugin/lib/sampo/panels.py) is the one model of every mechanism kind Sampo shows: each kind draws from one spec as SVG and as terminal cells, moves by one motion model in the page and in cells, is bound to Sampo own live data by one feed, and is held to a code design gate, pinned drawings and a measure, so m2 (T-4328, live page and Board), m3 (T-4329, mod and sampo code TUI) and m4 (T-4331, site and README) only mount it.
- decision: the gate is code, never a model: plugin/lib/sampo/panelqa.py and sampo panels qa [SPEC|--live] check text boxes (inside the panel, no overlap, cut only with an ellipsis), ink coverage of the content box, text contrast of 4.5 to 1 or more (panelkit.contrast), and cell rows (no blank panel, words whole), at the kind minimum, default and twice default size, dark and light, three styles, SVG (k9) and cells at 80 and 160 columns (k16), at t 0, 0.25, 0.5 and 0.75; a fault the gate finds in a kind is fixed in its drawing (k17), never waived
- note: sampo panels qa is the kit share of T-3755 (captured: a UI QA gate every UI lane passes): the SVG-box and cell-grid checks for kit panels; the page DOM, pane and design-lens parts stay in T-3755, which calls plugin/lib/sampo/panelqa.py for kit panels
- relied on: T-3662 (done: the kit, 13 kinds, SVG, calling cards), T-3659 (done: the Board, board.collect), T-3701 (done: the mod in the Board look), T-3734 (in a lane: --html page and --term cells from the kit SVG; creates plugin/lib/sampo/panelterm.py, plugin/lib/sampo/panelhtml.py and plugin/tests/test_panels_html.py), T-3736 (in a lane: eight moving kinds with the SMIL helpers; rewrites plugin/cards/_lib/panelkit.py), T-3733 (in a lane: sampo panels plan for any project; rewrites plugin/lib/sampo/panels.py and plugin/tests/test_panels.py), T-5001 (in a lane: custom panel sources), T-3731 (in a lane: SESSIONS, ASKS, SHIP and CI, USAGE, GUARD collectors in board.py), T-5027 (in a lane: board.bigs, the big-task tree data), T-5005 (in a lane: sampo measure)
## Assumptions (confidence)
## Acceptance criteria
- [ ] sampo panels qa [SPEC|--live] checks every panel at the minimum, default and twice default size, dark and light, three styles, in SVG at t 0, 0.25, 0.5 and 0.75 for text outside its panel, overlapping text, a cut without an ellipsis, an empty content box and text contrast under 4.5 to 1; one seeded faulty drawing per check exits 1 naming kind, size, theme, style, renderer, phase and fault, and a clean spec exits 0 — verify with `python3 plugin/tests/run.py test_panel_qa`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] failing tests with one seeded fault per check, then the checks in panelqa.py over text boxes from the kit glyph metrics, panelkit.contrast and panelmotion.frame, and the qa action  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:11:12Z created
- 2026-11-19T06:18:46Z set depends_on=['T-5155', 'T-5157', 'T-3733']
- 2026-11-26T01:51:14Z batched into T-6781
## Follow-ups captured
