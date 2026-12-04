---
id: T-6779
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/cards/_lib/panelkit.py, plugin/cards/panel-brief, plugin/lib/sampo/panelhtml.py, plugin/skills/board-panels/SKILL.md, plugin/skills/readme-visuals/SKILL.md, plugin/tests/stackrepos.py, plugin/tests/test_fold_whole.py, plugin/tests/test_panel_kinds.py, plugin/tests/test_panel_moves.py, plugin/tests/test_panels.py, plugin/tests/test_panels_html.py, plugin/tests/test_stackrepos.py, plugin/tests/test_visuals_skills.py, plugin/tests/test_visuals_stacks.py]
depends_on: [T-3733, T-3734, T-3736, T-4246, T-4327, T-5005, T-5019, T-5020, T-5022, T-5148, T-5149, T-5255, T-5256, T-5257, T-5279]
source: user
created: 2026-11-26T01:51:13Z
updated: 2026-11-26T01:51:13Z
asked: derived
batch: [T-5151, T-5152, T-5153, T-5155, T-5258, T-5275, T-5280, T-5281]
---
# Batch: Kit kind brief, for the Board THE LOOP; The kit empty state and project tag; Every moving kind moves by the kit …
## Raw request
> T-5151: Child k2 of T-4327 (The panel kit): Kit kind brief, for the Board THE LOOP
> T-5152: Child k15 of T-4327 (The panel kit): The kit empty state and project tag
> T-5153: Child k4 of T-4327 (The panel kit): Every moving kind moves by the kit SMIL, one loop
> T-5155: Child k14 of T-4327 (The panel kit): The page plays the kit SMIL; the old marks retired
> T-5258: Child f7 of T-4325 (The fold): The fold end to end on a seeded project
> T-5275: Child repos of T-4330 (Skills for any project): Four fixture stacks for every test
> T-5280: Child skills of T-4330 (Skills for any project): The skills lead with sampo visuals
> T-5281: Child stacks of T-4330 (Skills for any project): Four stacks, one bar: the end-to-end proof
## Interpretation
Reading 1: do T-5151, T-5152, T-5153, T-5155, T-5258, T-5275, T-5280, T-5281 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6779. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-5151: brief (the words asked flowing into a brief card: criteria met or not, steps with the current one lit, the choice confidence as a ring, the stage track) is a kit kind with schema, sample and a panel-brief calling card, drawn dark and light in three styles at minimum and default size — verify with `python3 plugin/tests/run.py test_panel_kinds test_panels`
- [ ] T-5152: a panel with empty set to words and no data passes check_spec and draws, for every registered kind, its chrome and the words inside the content box in SVG dark and light; check_spec refuses a panel with neither data nor empty; an object in any kind data that carries a project slug passes check_spec and draws as it does without one — verify with `python3 plugin/tests/run.py test_panel_kinds`
- [ ] T-5153: every registered kind declares moves (what moves, or still); each kind that moves (packets on flows, drifting clusters, the turning globe, carts, orbits, buoys, tanks, tiles running) carries SMIL made by the _anim, _ride and _spin helpers whose every dur divides panelkit.LOOP_S, and panelmotion.frame(svg, 0.25, LOOP_S) differs from frame(svg, 0, LOOP_S) for it; a still kind carries no animation element — verify with `python3 plugin/tests/run.py test_panel_moves`
- [ ] T-5155: no kind draws a data-p, data-drift or data-globe mark and the page script holds no mover for them; the page script pauses every svg and seeks it to 0 (pauseAnimations, setCurrentTime) under prefers-reduced-motion and while the tab is hidden, plays it again when shown, and keeps its feed — verify with `python3 plugin/tests/run.py test_panels_html`
- [ ] T-5258: on a seeded project a reader file and the rule propose, accept sets the verdicts, check marks a sample of built, apply moves the items, the page lists every item with its verdict or as placed, fold-unfolded is 0 and standalone-open passes its bound — verify with `python3 plugin/tests/run.py test_fold_whole`
- [ ] T-5275: stackrepos builds four repos in a temp folder (pyapi, nodeq and gocli moved out of test_panels.py, and webapp with pages, its own DESIGN.md and a start command), none holding a Sampo file; readme.scan(root, parts=True) finds the parts each promises, readme.palette reads the webapp DESIGN.md and readme.plan finds its start command; test_panels builds its repos from stackrepos and stays green — verify with `python3 plugin/tests/run.py test_stackrepos test_panels`
- [ ] T-5280: readme-visuals and board-panels name sampo visuals as their first step and the single verbs (sampo readme draft, diagram, shots, sampo panels plan, render) as the way to redo one figure, stay under 6000 characters with the core in the first 3000, and every sampo command they name parses, held by test_docexamples.examples and check — verify with `python3 plugin/tests/run.py test_visuals_skills`
- [ ] T-5281: in a fresh copy of each stackrepos fixture (no Sampo files in it) sampo visuals makes a diagram pair, panel pairs and README snippets, every figure passes visuals.check, the webapp with its own DESIGN.md is drawn in its colours and the others in the board style, and no figure or snippet names Sampo, a task id or a private path — verify with `python3 plugin/tests/run.py test_visuals_stacks`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] T-5151: failing test for brief in plugin/tests/test_panel_kinds.py, then its @kind draw function, the panel-brief calling card and brief added to the KINDS list of test_panels.py  <- CURRENT
2. [ ] T-5152: failing tests in plugin/tests/test_panel_kinds.py over every registered kind, then the empty field in PANEL, its drawing in panel_svg and the optional project key in the kit object schemas
3. [ ] T-5153: failing plugin/tests/test_panel_moves.py over every registered kind, then moves on @kind, LOOP_S, and the 13 original kinds, load, tiles and brief moved to the helpers; the data-p, data-drift and data-globe marks stay for the page until k14
4. [ ] T-5155: failing tests in plugin/tests/test_panels_html.py, then the marks dropped from panelkit.py and the movers in the panelhtml.py script replaced by the SMIL pause and seek
5. [ ] T-5258: one test module driving the CLI through propose, accept, check, apply, page and measure on a temp project, asserting the shared ledger and proposals schema end to end
6. [ ] T-5275: failing test_stackrepos.py, then stackrepos.py with the three builders moved from test_panels.py and webapp added; test_panels imports them
7. [ ] T-5280: failing test_visuals_skills.py, then the first step of both skills rewritten around sampo visuals
8. [ ] T-5281: the four-stack test over visuals.make with a stub shooter; a fault it finds is fixed in the owning file with a logged scope widening, or captured
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-26T01:51:13Z created
## Follow-ups captured
