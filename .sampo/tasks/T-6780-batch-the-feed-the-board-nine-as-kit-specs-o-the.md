---
id: T-6780
type: FEATURE
tier: M
status: planned
priority: normal
scope: [MASTER.md, docs/board.md, docs/map/files-lib-6.md, docs/panels.md, plugin/lib/fmboardkit.py, plugin/lib/fmfoldapply.py, plugin/lib/fmpanelfeed.py, plugin/lib/sampo/boardkit.py, plugin/lib/sampo/boardspecs/__init__.py, plugin/lib/sampo/foldapply.py, plugin/lib/sampo/panelfeed.py, plugin/tests/test_board_docs.py, plugin/tests/test_boardkit.py, plugin/tests/test_boardspecs_work.py, plugin/tests/test_fold_apply.py, plugin/tests/test_panel_docs.py, plugin/tests/test_panel_feed.py]
depends_on: [T-3731, T-4246, T-5020, T-5027, T-5152, T-5161, T-5162, T-5167, T-5168, T-5169, T-5171, T-5173, T-5252, T-5263]
source: user
created: 2026-11-26T01:51:13Z
updated: 2026-11-26T01:51:13Z
asked: derived
batch: [T-5154, T-5156, T-5163, T-5164, T-5166, T-5175, T-5254, T-5257]
---
# Batch: The feed: the Board nine as kit specs o…; The feed: sessions, asks, ship and CI, …; docs/panels.md: the kit and …
## Raw request
> T-5154: Child k6 of T-4327 (The panel kit): The feed: the Board nine as kit specs of real data
> T-5156: Child k7 of T-4327 (The panel kit): The feed: sessions, asks, ship and CI, usage, guard and the big-task tree
> T-5163: Child k12 of T-4327 (The panel kit): docs/panels.md: the kit and how a surface mounts it
> T-5164: Child kitpart of T-4328 (The live page and the Board): Board panel entries and pictures from the panel kit
> T-5166: Child bigs of T-4328 (The live page and the Board): The tree of every open big task on the Board
> T-5175: Child docs of T-4328 (The live page and the Board): docs/board.md: every panel, its kit kind and its data
> T-5254: Child f4 of T-4325 (The fold): Fold apply: merged, dropped and built carried out once, nothing lost
> T-5257: Child f5 of T-4325 (The fold): Fold apply joins: a joined item becomes its milestone's folded item or child
## Interpretation
Reading 1: do T-5154, T-5156, T-5163, T-5164, T-5166, T-5175, T-5254, T-5257 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6780. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-5154: panelfeed.spec(snapshot) maps lanes, train, cpu, loop, library, models, sampo, state and tests to cluster, funnel, load, brief, globe, arch, terminal, filetree and tiles panels that pass check_spec for an empty, a typical and a huge snapshot; an empty part is a panel with empty words saying what it waits for, an over-long part keeps the newest and says how many more in its foot, no home path or private term survives, and each item keeps its project tag — verify with `python3 plugin/tests/run.py test_panel_feed`
- [ ] T-5156: the SESSIONS, ASKS, SHIP and CI, USAGE and GUARD parts (T-3731) and the big-task tree (board.bigs, T-5027) map to orbit, river, lanes, tanks, gate and lanes panels that pass check_spec when present, empty and over-long — verify with `python3 plugin/tests/run.py test_panel_feed`
- [ ] T-5163: docs/panels.md names every registered kind with its brief and moves, every sampo panels action, the model, the empty state, the two renderers, the motion subset, the feed map, the gate, the pins and the measure, and docs/board.md The kit section points to it — verify with `python3 plugin/tests/run.py test_panel_docs`
- [ ] T-5164: boardkit.panels gives one entry per panelfeed panel keyed by its part and one per boardspecs panel, in order, each with a hash that changes only with its data; svg draws every entry kind body in dark and light; a raising or invalid spec gives only that panel its reason picture; a boardspecs key the feed already maps is refused; panels on an oversized snapshot stays under 50 ms; the kit feed tests stay green — verify with `python3 plugin/tests/run.py test_boardkit test_panel_feed`
- [ ] T-5166: from empty, typical and oversized snapshots (14 big tasks, 40 children each) the Big tasks entry of boardkit.panels draws a lane per open XL, HUGE and GIANT task with done of total, its wave and a mark per child in its state, keeps the newest and counts the rest, tags each by project in All mode, and an empty snapshot draws its reason; the feed tests stay green — verify with `python3 plugin/tests/run.py test_boardspecs_work test_panel_feed`
- [ ] T-5175: docs/board.md has a row per boardkit panel (the feed panels and the boardspecs panels) naming its kit kind and the snapshot fields it pictures, and says how All mode, the Network view and the Forge look draw — verify with `python3 plugin/tests/run.py test_board_docs`
- [ ] T-5254: sampo fold apply gives a merged item's target a step line and closes the item dropped as merged into ID, closes dropped and built items with the reason or the evidence, does nothing for stays, leaves an item whose brief names a lane and a row whose target is closed with the reason, deletes no brief, moves nothing on a rerun and prints one summary of every move and every row left; --dry-run changes nothing — verify with `python3 plugin/tests/run.py test_fold_apply`
- [ ] T-5257: sampo fold apply folds a joined captured item with no criteria into its milestone through big fold, adopts a planned, criteria-bearing or lane-holding one through big adopt, leaves a joined row whose target is no open big task with the reason, names in the summary each milestone whose big check now asks for a folds line, and moves nothing on a rerun — verify with `python3 plugin/tests/run.py test_fold_apply`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] T-5154: failing tests over three fixture snapshots, then one mapping function per part in panelfeed.py through the board.py redaction  <- CURRENT
2. [ ] T-5156: failing tests with the T-3731 and T-5027 part shapes, then their mapping functions in panelfeed.py
3. [ ] T-5163: failing test reading the registry and the panels parser against docs/panels.md, then write the page and the pointer
4. [ ] T-5164: failing tests in plugin/tests/test_boardkit.py over empty, typical and oversized fixture snapshots and a raising stub spec
5. [ ] T-5164: boardkit.py with panels, svg, project_accent and the bounded cache; the boardspecs package with pkgutil discovery; panelfeed gains parts(snapshot), the (part, panel) pairs its spec() is made of, if it has none, so the key stays outside the kit panel
6. [ ] T-5164: the fmboardkit shim, its MASTER bullet and its docs/map/files-lib-6.md line
7. [ ] T-5166: failing tests over board.bigs fixtures in the T-5027 shape; the panelfeed big-task mapping widened from one tree to every open big task, test_panel_feed updated to match
8. [ ] T-5175: rewrite the panel table from boardkit.panels; a test diffs the table against boardkit.panels on a fixture snapshot
9. [ ] T-5254: red tests on a temp project: one row each of merged, dropped, built and stays, a refuted built row now stays, a lane-holding item, a closed target, a rerun, --dry-run
10. [ ] T-5254: foldapply.py with cmd_apply over the drop path, log lines on both briefs and fold_apply events, and the summary; a joined row is left and named until the joins land; its shim and its row in docs/map/files-lib-6.md
11. [ ] T-5257: red tests on a temp project: a captured and a planned joined item, a captured item with criteria, a lane-holding item, a target that is an M task, a closed milestone, a rerun, --dry-run
12. [ ] T-5257: the joined path in foldapply.py over big.task_fold and big.task_adopt; update the row in docs/map/files-lib-6.md
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-26T01:51:13Z created
## Follow-ups captured
