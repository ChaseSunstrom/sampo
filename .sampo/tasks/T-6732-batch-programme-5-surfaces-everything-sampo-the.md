---
id: T-6732
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/boardspecs/deck.py, plugin/lib/sampo/boardspecs/jobs.py, plugin/tests/test_boardspecs_deck.py, plugin/tests/test_boardspecs_jobs.py]
depends_on: [T-3736, T-5031, T-5034, T-5147, T-5148, T-5149, T-5150, T-5151, T-5152, T-5153, T-5154, T-5155, T-5156, T-5157, T-5158, T-5159, T-5160, T-5161, T-5162, T-5163, T-5164, T-5165, T-5166, T-5168, T-5170, T-5171, T-5172, T-5173, T-5174, T-5175, T-5176, T-5177, T-5267, T-5268, T-5269, T-5270, T-5271, T-5272, T-5273, T-5274, T-5275, T-5276, T-5277, T-5278, T-5279, T-5280, T-5281, T-5282, T-5283, T-5284]
source: user
created: 2026-11-26T01:50:48Z
updated: 2026-11-26T01:50:48Z
asked: derived
batch: [T-4236, T-4327, T-4328, T-4329, T-4330, T-4331, T-5167, T-5169]
inferred_deps: [T-3300, T-4108]
inferred_why: T-3300: named in its request; T-4108: named in its request
---
# Batch: PROGRAMME 5 Surfaces: everything Sampo …; The panel kit; The live page and the Board; The mod and the terminal; …
## Raw request
> T-4236: PROGRAMME 5 Surfaces: everything Sampo does is seen, live, and looks crafted
> T-4327: Milestone m1 of T-4236 (PROGRAMME 5 Surfaces: everything Sampo does is seen, live, and looks crafted): The panel kit. Outcome: every mechanism kind draws in cells and in SVG from one model, with real data and motion
> T-4328: Milestone m2 of T-4236 (PROGRAMME 5 Surfaces: everything Sampo does is seen, live, and looks crafted): The live page and the Board. Outcome: the live page and the Board draw from the kit, show all projects, every running job's progress and the big-task tree (T-4223), with no empty slot at any size
> T-4329: Milestone m3 of T-4236 (PROGRAMME 5 Surfaces: everything Sampo does is seen, live, and looks crafted): The mod and the terminal. Outcome: the Claude Code mod and sampo code's terminal UI draw from the kit: all panels, output and tool rows in the chat, progress of queued and background jobs (T-4108)
> T-4330: Milestone m5 of T-4236 (PROGRAMME 5 Surfaces: everything Sampo does is seen, live, and looks crafted): Skills for any project. Outcome: the panel, diagram and README skills produce the same quality in another project from one command
> T-4331: Milestone m4 of T-4236 (PROGRAMME 5 Surfaces: everything Sampo does is seen, live, and looks crafted): The face. Outcome: the website, logo, README and demo video are current and every claim on them is proved by a check (T-3300, T-3245)
> T-5167: Child jobs of T-4328 (The live page and the Board): Jobs: every running job and its progress as a kit picture
> T-5169: Child deck of T-4328 (The live page and the Board): GPU, Closed today, Benchmarks and Moons funnel as kit pictures
## Interpretation
Reading 1: do T-4236, T-4327, T-4328, T-4329, T-4330, T-4331, T-5167, T-5169 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6732. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-4236: every surface draws from the panel kit and its screenshots pass the design critique — verify with `sampo critique --help`
- [ ] T-4327: every surface draws from the panel kit and its screenshots pass the design critique — verify with `sampo critique --help`
- [ ] T-4327: every mechanism a surface draws (the Board nine, SESSIONS, ASKS, SHIP and CI, USAGE, GUARD and the big-task tree) has a kit kind, each with schema, sample and calling card, drawn dark and light in three styles — verify with `python3 plugin/tests/run.py test_panel_kinds test_panels`
- [ ] T-4327: every kit kind draws from one spec as SVG and as terminal cells, and the cells come as data (rows of text, fg, bg runs) a TypeScript surface paints, still or as one loop of frames — verify with `python3 plugin/tests/run.py test_panel_cells`
- [ ] T-4327: every kind that moves moves by one motion model (the kit SMIL subset): the browser plays it, a Python player draws it at any phase for cells, every loop divides the kit loop, and reduced motion or a hidden tab holds the still frame — verify with `python3 plugin/tests/run.py test_panel_motion test_panel_moves`
- [ ] T-4327: Sampo state (an empty, a typical and a huge snapshot) becomes a kit spec of real data, one panel per mechanism, with no empty slot and no silent cut, drawn by sampo panels live as SVG, page, terminal or cells — verify with `python3 plugin/tests/run.py test_panel_feed test_panels_live`
- [ ] T-4327: sampo panels qa holds every kind at three sizes, both themes and three styles, in SVG and in cells at 80 and 160 columns and at four phases, to no cut text, overlap, empty slot or weak contrast, and exits 1 naming kind, size, theme, renderer and fault — verify with `python3 plugin/tests/run.py test_panel_qa`
- [ ] T-4327: surfaces pin a kit version: a drawing that changes without a KIT_VERSION bump and refreshed pins fails, and the kit gap count is the measure kit-gaps — verify with `python3 plugin/tests/run.py test_panel_pins test_measure_kit`
- [ ] T-4327: docs/panels.md says what the kit is and how a surface mounts it, naming every kind and every sampo panels action — verify with `python3 plugin/tests/run.py test_panel_docs`
- [ ] T-4328: the live page and the Board draw from the kit, show all projects, every running job's progress and the big-task tree (T-4223), with no empty slot at any size
- [ ] T-4328: every picture the modern live page shows (each Board panel and the Network view) is drawn from the panel kit; canvas painters and DOM lists show only in the opt-in Forge look — verify with `python3 plugin/tests/run.py test_live_offkit`
- [ ] T-4328: every project on the machine is on the Board: a Projects picture of each, and in All mode each non-sensitive project's lanes, merges, loops, big tasks and jobs tagged and coloured by project, a sensitive one by name only — verify with `python3 plugin/tests/run.py test_live_all`
- [ ] T-4328: every running job (a sampo verb, a trainer, a hand-registered background job) is on the Board with its progress, elapsed against typical and last line, and an ended one with its result — verify with `python3 plugin/tests/run.py test_boardspecs_jobs`
- [ ] T-4328: the big-task tree (T-4223) of each open XL, HUGE and GIANT task is on the Board: children done of total, the wave, a mark per child — verify with `python3 plugin/tests/run.py test_boardspecs_work`
- [ ] T-4328: no empty grid slot, no mostly empty picture, no cut title and no sideways scroll on the Board at phone, tablet, desktop and wide sizes in dark and light — verify with `python3 plugin/tests/run.py test_board_slots`
- [ ] T-4328: docs/board.md names every panel, the kit kind that draws it and the snapshot fields it pictures — verify with `python3 plugin/tests/run.py test_board_docs`
- [ ] T-4329: the Claude Code mod and sampo code's terminal UI draw from the kit: all panels, output and tool rows in the chat, progress of queued and background jobs (T-4108)
- [ ] T-4329: the mod's pane draws every panel of the Board's live feed from the kit, cells in the terminal and SVG on desktop, moving on the kit loop and still with motion off, and its own canvas pictures are gone — verify with `python3 plugin/tests/run.py test_modkit test_mod_kitpane`
- [ ] T-4329: every running, queued, hand-registered and just-ended job shows in the mod with its progress (done of total, else elapsed against typical), its last line, a queued one's place and an ended one's result — verify with `python3 plugin/tests/run.py test_jobsview test_mod_jobs`
- [ ] T-4329: sampo code's terminal Board draws the same panels from the kit's cells, with no painter of its own — verify with `python3 plugin/tests/run.py test_code_kit`
- [ ] T-4329: the mod's tool and output rows in the chat and sampo code's activity rows take each tool's icon, verb and colour from one row table in the Board's tokens — verify with `python3 plugin/tests/run.py test_row_faces`
- [ ] T-4330: the panel, diagram and README skills produce the same quality in another project from one command
- [ ] T-4330: a project gets its architecture and flow diagram specs drafted from its real parts (every node cites a file that exists, groups are layers, edges are calls the scan found), never written from nothing — verify with `python3 plugin/tests/run.py test_readme_draft`
- [ ] T-4330: one quality bar for every project: visuals.check holds its screenshots, diagrams, panels and README to the same gate list Sampo meets for its own figures, and exits 1 naming file and gate — verify with `python3 plugin/tests/run.py test_visuals_check`
- [ ] T-4330: sampo visuals ROOT plans, drafts, draws, shoots when it can, places the snippets in the README and checks, in one command, and a rerun with nothing changed writes nothing — verify with `python3 plugin/tests/run.py test_visuals`
- [ ] T-4330: the readme-visuals and board-panels skills lead with sampo visuals and name only verbs and actions the CLI has — verify with `python3 plugin/tests/run.py test_visuals_skills`
- [ ] T-4331: the website, logo, README and demo video are current and every claim on them is proved by a check (T-3300, T-3245)
- [ ] T-4331: every README section and every site page names, in docs/proofs.json, the tests that prove its claims; a section or page with no entry, an entry for one that is gone, or a named test that does not exist fails naming it — verify with `python3 plugin/tests/run.py test_face_proofs`
- [ ] T-4331: every sampo command a built site page shows parses against the real CLI, and every README link into the published site resolves to a file and anchor of a fresh build — verify with `python3 plugin/tests/run.py test_site_commands`
- [ ] T-4331: the pane and statusline marks are the glyphs of design/sampo/logo/pane-glyph.txt, site/assets holds no old mark and no file nothing links, and each video or tour length the README states is within 5 s of its source — verify with `python3 plugin/tests/run.py test_face_media`
- [ ] T-5167: every job row (a sampo verb, a trainer, a hand-registered job with its why) rides the conveyor with done of total or elapsed against typical and its last line, an ended job shows its result while it is kept, 60 jobs stay bounded with a count of the rest, and no jobs draws its reason — verify with `python3 plugin/tests/run.py test_boardspecs_jobs`
- [ ] T-5169: GPU (tanks), Closed today (river), Benchmarks (tanks) and Moons funnel (funnel) pass panelkit.check_data from empty, typical and oversized snapshots and carry the figures the old deck, counters and charts showed — verify with `python3 plugin/tests/run.py test_boardspecs_deck`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] T-4236: the panel kit: every mechanism kind in cells and SVG from one model  <- CURRENT
2. [ ] T-4236: live page and Board on it, all projects, job and big-task progress
3. [ ] T-4236: the Claude Code mod and sampo code's terminal UI on it
4. [ ] T-4236: website, logo, README, demo: true and current
5. [ ] T-4236: panel and README skills for any project
6. [ ] T-4327: write the full plan: sampo big plan T-4327, then sampo big check T-4327
7. [ ] T-4328: write the full plan: sampo big plan T-4328, then sampo big check T-4328
8. [ ] T-4329: write the full plan: sampo big plan T-4329, then sampo big check T-4329
9. [ ] T-4330: write the full plan: sampo big plan T-4330, then sampo big check T-4330
10. [ ] T-4331: write the full plan: sampo big plan T-4331, then sampo big check T-4331
11. [ ] T-5167: a conveyor spec over the snapshot jobs rows (T-5034 fields, T-5031 registered jobs), tagged by project in All mode
12. [ ] T-5169: specs over the snapshot gpu, closed_today, bench rows and moons funnel stats
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-26T01:50:48Z created
## Follow-ups captured
