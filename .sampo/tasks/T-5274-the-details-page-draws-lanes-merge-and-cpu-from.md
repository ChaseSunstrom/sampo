---
id: T-5274
type: FEATURE
tier: M
status: planned
priority: normal
scope: [mods/sampo-ui/hooks/register.tsx, mods/sampo-ui/hooks/kit.ts, mods/sampo-ui/tests/board.test.tsx, plugin/tests/test_mod_details.py]
depends_on: [T-5270, T-5273, T-5059]
source: user
created: 2026-11-19T06:13:19Z
updated: 2026-11-26T01:50:22Z
parent: T-4329
big_key: details
big_sig: af1280f5
harness_plan: big
batched_in: T-6679
---
# The details page draws LANES, MERGE and CPU from the kit
## Raw request
> Child details of T-4329 (The mod and the terminal): The details page draws LANES, MERGE and CPU from the kit
## Interpretation
T-4329's Design, the interfaces this child touches:
- decision: a frame is Raster-ready: standard base64 of little-endian u32 codePoint, fg, bg per cell, row-major (RasterProps, as kit.ts cells writes it at kit.ts:135, the default background 0x01000000), every code point printable, in the BMP and one column wide (else the kit dot), checked in Python, so the mod passes it to Raster unchanged
- decision: the details page (pageAtom details, register.tsx:6) draws a second set of mechanism bodies with painters of the mod (kit.ts laneClusters, flowCells and histCells at register.tsx:2577, 2610 and 2657); its LANES, MERGE and CPU bodies mount the same view.kit frames (lanes, train, cpu), and laneClusters and flowCells go; histCells stays for the history spark, and TASK, TOOLS, AGENTS, QUEUE and CHECKS keep their rows since the feed has no panel for them (details)
- decision: the band waiting row (register.tsx:1429) becomes one row per job: a background shell the session started is matched to its sampo job by command line, else shown with its elapsed time only; each has a gauge in the Board tokens (done of total, else elapsed against typical, else the comet), its last line, the place of a queued one and the result of an ended one for a minute; at most five rows and a count of the rest
- interface: plugin/web/live/row-faces.json holds each tool kind icon, verb and colour role (a key of board-tokens.json) and the running, ok, error, refused and background marks; mods/sampo-ui/tools/board_palette.py writes hooks/row-faces.ts from it as it writes board-palette.ts; kit.ts toolFace (kit.ts:451), the marks rows.tsx draws itself today (rows.tsx:403, 499, 537, 605, 728) and smithtui entry_segments (smithtui.py:1058, with the read, edit, write and run actions of sampo code mapped to tool kinds) read it
## Assumptions (confidence)
## Acceptance criteria
- [ ] the details page mounts the view.kit frames of lanes, train and cpu as the bodies of its LANES, MERGE and CPU panels (a Raster in the terminal, the kit SVG on desktop) with their captions and stats kept; kit.ts keeps no laneClusters or flowCells (nor dotCanvas once nothing draws with it), and no panel of the pane draws a Board mechanism with a painter of its own — verify with `python3 plugin/tests/run.py test_mod_details`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] failing test_mod_details.py over the mod sources, and board.test.tsx over the busy fixture with a kit  <- CURRENT
2. [ ] the three bodies swapped for kit frames; laneClusters, flowCells and their tests deleted
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:13:19Z created
- 2026-11-19T06:19:51Z set depends_on=['T-5270', 'T-5273', 'T-5059']
- 2026-11-26T01:50:22Z batched into T-6679
## Follow-ups captured
