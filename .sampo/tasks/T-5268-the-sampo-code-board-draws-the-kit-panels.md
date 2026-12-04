---
id: T-5268
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/smithboard.py, plugin/tests/test_code_kit.py, plugin/tests/test_code_tui.py, plugin/tests/fixtures/golden]
depends_on: [T-4327, T-3699, T-3739]
source: user
created: 2026-11-19T06:13:19Z
updated: 2026-11-26T01:50:22Z
parent: T-4329
big_key: tuikit
big_sig: 6369751a
harness_plan: big
batched_in: T-6679
---
# The sampo code Board draws the kit panels
## Raw request
> Child tuikit of T-4329 (The mod and the terminal): The sampo code Board draws the kit panels
## Interpretation
T-4329's Design, the interfaces this child touches:
- decision: the sampo code Board (smithboard.py, T-3699) draws panelfeed.spec over its own live snapshot with the run task as the loop focus, each body from panelcells.grid at the panel columns; its m_ and p_ painters are deleted; frames advance only while a run is live, at 10 fps at most, and the snapshot is read on its Feed thread, never on the drawing path
- note: relied on: T-4327 (planned: the kit, panelcells, panelfeed, sampo panels live, the qa gate), T-3734 and T-3736 (in lanes: cells from the kit SVG, the moving kinds), T-3699 (in a lane: the sampo code Board, smithboard.py), T-3739 (in a lane: Board layouts in the pane and the TUI), T-5031 and T-5034 (in lanes, slices of this milestone: registered jobs, job row fields), T-5059 (in a lane: the mod folder rename), T-3701 (done: the mod in the Board look, board-palette.ts generated from board-tokens.json by tools/board_palette.py)
## Assumptions (confidence)
## Acceptance criteria
- [ ] sampo code tui draws its Board as the panels of panelfeed.spec over its live snapshot (the run task as the loop focus), in the Board layout order less its hidden panels (smithtui.board_panels, T-3739), each body from panelcells.grid at the panel columns, at 200x60, 120x40 and 80x24 with no line wider than the screen; smithboard keeps no painter of its own (no m_ or p_ function), and its frames move only while a run is live — verify with `python3 plugin/tests/run.py test_code_kit`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] failing test_code_kit.py over a recorded demo stream and a fixture snapshot  <- CURRENT
2. [ ] panel bodies from panelcells.grid in the layout order, the m_ and p_ painters deleted, the goldens redrawn
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:13:19Z created
- 2026-11-19T06:19:48Z set depends_on=['T-4327', 'T-3699', 'T-3739']
- 2026-11-26T01:50:22Z batched into T-6679
## Follow-ups captured
