---
id: T-5269
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/web/live/row-faces.json, mods/sampo-ui/tools/board_palette.py, mods/sampo-ui/hooks/row-faces.ts, mods/sampo-ui/hooks/kit.ts, mods/sampo-ui/hooks/rows.tsx, plugin/lib/sampo/smithtui.py, plugin/tests/test_row_faces.py, plugin/tests/fixtures/golden]
depends_on: [T-5268, T-5059, T-3699]
source: user
created: 2026-11-19T06:13:19Z
updated: 2026-11-26T01:50:22Z
parent: T-4329
big_key: rows
big_sig: 62131ded
harness_plan: big
batched_in: T-6679
---
# One row table for the chat tool rows and the sampo code activity rows
## Raw request
> Child rows of T-4329 (The mod and the terminal): One row table for the chat tool rows and the sampo code activity rows
## Interpretation
T-4329's Design, the interfaces this child touches:
- decision: a frame is Raster-ready: standard base64 of little-endian u32 codePoint, fg, bg per cell, row-major (RasterProps, as kit.ts cells writes it at kit.ts:135, the default background 0x01000000), every code point printable, in the BMP and one column wide (else the kit dot), checked in Python, so the mod passes it to Raster unchanged
- decision: the mod draws the chrome (rows.tsx panelHead: chip, UPPERCASE title, accent label; panelFoot: stat and foot) and the kit draws the body; terminal: one Raster per panel, frame index from the frame clock over panelkit.LOOP_S, frame 0 with motion off or reduced; desktop: one Svg per panel, interactive so the SMIL plays, alt from title and stat
- decision: the details page (pageAtom details, register.tsx:6) draws a second set of mechanism bodies with painters of the mod (kit.ts laneClusters, flowCells and histCells at register.tsx:2577, 2610 and 2657); its LANES, MERGE and CPU bodies mount the same view.kit frames (lanes, train, cpu), and laneClusters and flowCells go; histCells stays for the history spark, and TASK, TOOLS, AGENTS, QUEUE and CHECKS keep their rows since the feed has no panel for them (details)
- interface: plugin/web/live/row-faces.json holds each tool kind icon, verb and colour role (a key of board-tokens.json) and the running, ok, error, refused and background marks; mods/sampo-ui/tools/board_palette.py writes hooks/row-faces.ts from it as it writes board-palette.ts; kit.ts toolFace (kit.ts:451), the marks rows.tsx draws itself today (rows.tsx:403, 499, 537, 605, 728) and smithtui entry_segments (smithtui.py:1058, with the read, edit, write and run actions of sampo code mapped to tool kinds) read it
- note: relied on: T-4327 (planned: the kit, panelcells, panelfeed, sampo panels live, the qa gate), T-3734 and T-3736 (in lanes: cells from the kit SVG, the moving kinds), T-3699 (in a lane: the sampo code Board, smithboard.py), T-3739 (in a lane: Board layouts in the pane and the TUI), T-5031 and T-5034 (in lanes, slices of this milestone: registered jobs, job row fields), T-5059 (in a lane: the mod folder rename), T-3701 (done: the mod in the Board look, board-palette.ts generated from board-tokens.json by tools/board_palette.py)
## Assumptions (confidence)
## Acceptance criteria
- [ ] row-faces.json names every tool kind icon, verb and colour role (a board-tokens.json key) and the running, ok, error, refused and background marks; hooks/row-faces.ts is generated from it and board_palette.py --check fails a stale one; kit.ts toolFace and the tool and output rows of rows.tsx draw their icons, verbs and marks from it with no glyph of their own; the sampo code activity rows (smithtui entry_segments, its read, edit, write and run actions mapped to tool kinds) take the same icon, mark and colour role; a face changed in only one place fails — verify with `python3 plugin/tests/run.py test_row_faces`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] failing test_row_faces.py reading the json, the generated ts, the rows.tsx marks and smithtui entry_segments  <- CURRENT
2. [ ] the json, board_palette.py writing row-faces.ts, toolFace, the rows.tsx marks and entry_segments reading it; the goldens redrawn
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:13:19Z created
- 2026-11-19T06:19:48Z set depends_on=['T-5268', 'T-5059', 'T-3699']
- 2026-11-26T01:50:22Z batched into T-6679
## Follow-ups captured
