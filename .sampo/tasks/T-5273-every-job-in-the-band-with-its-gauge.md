---
id: T-5273
type: FEATURE
tier: M
status: planned
priority: normal
scope: [mods/sampo-ui/hooks/register.tsx, mods/sampo-ui/hooks/rows.tsx, mods/sampo-ui/types/index.d.ts, mods/sampo-ui/tests/jobs.test.tsx, mods/sampo-ui/tests/fixtures/pane-jobs.ts, plugin/tests/test_mod_jobs.py]
depends_on: [T-5269, T-5270, T-5271, T-5059]
source: user
created: 2026-11-19T06:13:19Z
updated: 2026-11-26T01:50:22Z
parent: T-4329
big_key: band
big_sig: 332e3a0b
harness_plan: big
batched_in: T-6679
---
# Every job in the band with its gauge
## Raw request
> Child band of T-4329 (The mod and the terminal): Every job in the band with its gauge
## Interpretation
T-4329's Design, the interfaces this child touches:
- decision: the mod draws the chrome (rows.tsx panelHead: chip, UPPERCASE title, accent label; panelFoot: stat and foot) and the kit draws the body; terminal: one Raster per panel, frame index from the frame clock over panelkit.LOOP_S, frame 0 with motion off or reduced; desktop: one Svg per panel, interactive so the SMIL plays, alt from title and stat
- decision: the details page (pageAtom details, register.tsx:6) draws a second set of mechanism bodies with painters of the mod (kit.ts laneClusters, flowCells and histCells at register.tsx:2577, 2610 and 2657); its LANES, MERGE and CPU bodies mount the same view.kit frames (lanes, train, cpu), and laneClusters and flowCells go; histCells stays for the history spark, and TASK, TOOLS, AGENTS, QUEUE and CHECKS keep their rows since the feed has no panel for them (details)
- decision: the band waiting row (register.tsx:1429) becomes one row per job: a background shell the session started is matched to its sampo job by command line, else shown with its elapsed time only; each has a gauge in the Board tokens (done of total, else elapsed against typical, else the comet), its last line, the place of a queued one and the result of an ended one for a minute; at most five rows and a count of the rest
- interface: plugin/web/live/row-faces.json holds each tool kind icon, verb and colour role (a key of board-tokens.json) and the running, ok, error, refused and background marks; mods/sampo-ui/tools/board_palette.py writes hooks/row-faces.ts from it as it writes board-palette.ts; kit.ts toolFace (kit.ts:451), the marks rows.tsx draws itself today (rows.tsx:403, 499, 537, 605, 728) and smithtui entry_segments (smithtui.py:1058, with the read, edit, write and run actions of sampo code mapped to tool kinds) read it
## Assumptions (confidence)
## Acceptance criteria
- [ ] the band draws a row per job in view.jobs and per background shell the session started (matched to its job by command line), each with a gauge in the Board tokens (done of total, else elapsed against typical, else the comet), its last line, the place of a queued one and the result of an ended one, at most five and a count of the rest, and no row when nothing runs — verify with `python3 plugin/tests/run.py test_mod_jobs`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] failing jobs.test.tsx over a pane-jobs fixture and test_mod_jobs.py  <- CURRENT
2. [ ] the job rows in rows.tsx and the band waiting row replaced by them in register.tsx
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:13:19Z created
- 2026-11-19T06:19:51Z set depends_on=['T-5269', 'T-5270', 'T-5271', 'T-5059']
- 2026-11-26T01:50:22Z batched into T-6679
## Follow-ups captured
