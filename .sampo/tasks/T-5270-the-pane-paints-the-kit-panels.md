---
id: T-5270
type: FEATURE
tier: M
status: planned
priority: normal
scope: [mods/sampo-ui/hooks/kitpane.tsx, mods/sampo-ui/hooks/register.tsx, mods/sampo-ui/types/index.d.ts, mods/sampo-ui/tests/kitpane.test.tsx, mods/sampo-ui/tests/pictures.test.tsx, mods/sampo-ui/tests/fixtures/pane-kit.ts, plugin/tests/test_mod_kitpane.py]
depends_on: [T-5267, T-4327, T-5059, T-3739]
source: user
created: 2026-11-19T06:13:19Z
updated: 2026-11-26T01:50:22Z
parent: T-4329
big_key: pane
big_sig: 4a5d46d4
harness_plan: big
batched_in: T-6679
---
# The pane paints the kit panels
## Raw request
> Child pane of T-4329 (The mod and the terminal): The pane paints the kit panels
## Interpretation
T-4329's Design, the interfaces this child touches:
- decision: the details page (pageAtom details, register.tsx:6) draws a second set of mechanism bodies with painters of the mod (kit.ts laneClusters, flowCells and histCells at register.tsx:2577, 2610 and 2657); its LANES, MERGE and CPU bodies mount the same view.kit frames (lanes, train, cpu), and laneClusters and flowCells go; histCells stays for the history spark, and TASK, TOOLS, AGENTS, QUEUE and CHECKS keep their rows since the feed has no panel for them (details)
- decision: the band waiting row (register.tsx:1429) becomes one row per job: a background shell the session started is matched to its sampo job by command line, else shown with its elapsed time only; each has a gauge in the Board tokens (done of total, else elapsed against typical, else the comet), its last line, the place of a queued one and the result of an ended one for a minute; at most five rows and a count of the rest
## Assumptions (confidence)
## Acceptance criteria
- [ ] the board page of the pane asks sampo ui for --kit at its width with the digest it holds, mounts one Raster per view.kit panel in the terminal and one Svg per panel on desktop inside its numbered chrome, in the Board layout order less its hidden panels and with its spans (view.board_layout, T-3739), plays the frames on its frame clock and holds frame 0 with motion off, keeps its frames when a poll sends none, shows empty-state words before the first kit, and register.tsx imports nothing from canvas.ts — verify with `python3 plugin/tests/run.py test_mod_kitpane`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] failing kitpane.test.tsx over a pane-kit fixture and test_mod_kitpane.py (the wiring, and the fixture through pane_replay when claude is installed)  <- CURRENT
2. [ ] kitpane.tsx and the board page mounting it; the pane grid tests of pictures.test.tsx moved to kitpane.test.tsx
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:13:19Z created
- 2026-11-19T06:19:48Z set depends_on=['T-5267', 'T-4327', 'T-5059', 'T-3739']
- 2026-11-26T01:50:22Z batched into T-6679
## Follow-ups captured
- [ ] FIX: The foreman-ui mod's painting flag stays true for good if a blit never resolves (register.tsx:553, trunk too): all motion stops; time the blit out and clear the flag (f-f625083c followup)
