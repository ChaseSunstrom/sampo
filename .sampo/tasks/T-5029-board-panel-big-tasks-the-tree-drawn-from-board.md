---
id: T-5029
type: FEATURE
tier: M
status: blocked
priority: normal
scope: [plugin/lib/sampo/board.py, plugin/lib/sampo/bigview.py, plugin/web/live/board.js, plugin/tests/test_board.py, plugin/tests/test_board_surfaces.py]
depends_on: []
source: user
created: 2026-11-18T21:00:04Z
updated: 2026-11-29T02:51:05Z
builder_model: haiku
predict_minutes: 63
predict_attempts: 1
plan0_at: 2026-11-18T21:02:10Z
plan0_scope: []
lane_stop_tip: efbd78927dc72bbff4c4890e1c3f15005f1daf7a
recoveries: [merge_conflict@2026-11-21T21:34:57Z, uncommitted@2026-11-22T01:20:24Z]
plan_verify: [python3 -m pytest plugin/tests/test_board.py -q, python3 -m pytest plugin/tests/test_board_surfaces.py -q]
base: bf5028375ec0c297551d81d6d6b9705cfb4548c6
base_tree: 040c9eaa175e2b1144bfe5f193cb3f2e180d952a
run_kept: ~/.claude/foreman.lanes/T-5029
review_tree: 4cc449a3e7fc
deferred_to: T-7473
deferred_tree: 4cc449a3e7fc
reviewed_tip: 8b3c3e84315dcb3d8dde4b53cdc1c9c2e3d3e657
ptier: normal
ptier_why: claimed M; 10 files; 376 changed lines; no linked test for plugin/lib/sampo/board.py, plugin/web/live/board.css, plugin/web/live/board.js, 1 left out
accepted_tip: 8b3c3e84315dcb3d8dde4b53cdc1c9c2e3d3e657
accepted_at: 1795813758.8
pilot_outcome: accepted
pilot_reason: 
lane_stop: merged 2026-11-27T21:27:27Z
resume_why: its builder stopped with nothing running in its lane for 1.7 h and never returned; its uncommitted work, if any, is still in the lane: read `git status` and continue from it
---
# Board panel Big tasks: the tree drawn from board.bigs on the live Board (slice of T-4328)
## Raw request
> Board panel Big tasks: the tree drawn from board.bigs on the live Board (slice of T-4328)
## Interpretation
Reading 1 (chosen): a tenth Big tasks panel on the Board drawn from s.board.bigs (rows: bar done/total, wave, children dots), with a calm empty state. Reading 2 (ruled out): a separate page, because the Board is the live default.
## Assumptions (confidence)
## Acceptance criteria
- [ ] the Board draws a Big tasks panel from s.board.bigs, no empty slot, dark and light, desktop tablet phone — verify with `python3 plugin/tests/run.py test_board`
## Non-goals
## Approach (options → choice → why)
1) use what exists: PANELS/boardModel/DRAW in board.js, the empty-state helper (T-4078); likely outcome: one panel, node model test plus shots. 2) do less: text list in an existing panel; fails if: not a picture panel, user wants crafted visuals. 3) kit-based panel; fails if: panel kit lanes T-3733/T-3734 unfinished. Choice 1 (85%): ships now, kit swap later.
## Risks and rollback
## Execution prompt
## Steps
1. [x] add the panel to board.js and its model; fixture-driven test and shots
## Resume here
<!-- auto -->
- 2026-11-27T20:35:44Z step 1/1: add the panel to board.js and its model; fixture-driven test and shots
- git: foreman/T-5029; 0 uncommitted
- touched since last checkpoint: plugin/tests/test_board.py, docs/board.md, plugin/web/live/live.css, MASTER.md, plugin/lib/sampo/board.py, plugin/web/live/board.js, README.md, plugin/tests/test_live_page.py, .fm-scratch/report.md
- failures met: tar: error is not recoverable: exiting now
## Docs impact
docs/board.md: the Big tasks row (table, row 10), the snapshot's bigs field and its cap, updated in d55b99b858
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_board` → exit 0 · run.py: waiting for a CPU slot, 5 s / run.py: got a CPU slot after 353 s [ran] [tree 7d367bebedcf] [world c30dcdb9a4] (2026-11-18T21:21:11Z)
- (step 1) `python3 plugin/tests/run.py test_board` → exit 0 · run.py: waiting for a CPU slot, 5 s / run.py: got a CPU slot after 353 s [ran] [tree 7d367bebedcf] [world c30dcdb9a4] [rewound] (2026-11-18T21:21:11Z)
- (step 1) `python3 plugin/tests/run.py test_board` → exit 0 · Ran 50 tests in 544.1s (13 jobs, 8 at a time; slowest: BoardVerbs.test_release_check_runs_doctor_and_demo_in_a_temporary_home 6s, BoardPosture 3s, WhatsNew 2s; cpu 28.0 s; waited 533 s of 544 s wall for a slot (98%), 2297 s summed over jobs; left free slots to others: a priority run 5 s of 544 s wall); 22 more green in the cache / OK [ran] [tree 76bac64b4ecf] [world c30dcdb9a4] [rewound] (2026-11-18T21:43:00Z)
- (step 1) `python3 plugin/tests/run.py test_live_page -k test_the_board_is_the_modern_default_ten -k test_the_board_takes --deadline 580` → exit 0 · Ran 3 tests in 100.2s (3 jobs, 8 at a time; slowest: Page.test_the_board_is_the_modern_default_ten_painted_panels_in_three_columns_on_a_desktop 99s, Page.test_the_board_takes_one_column_on_a_phone 4s, Page.test_the_board_takes_two_columns_on_a_tablet 3s; cpu 296.5 s; waited 20 s of 100 s wall for a slot (20%), 31 s summed over jobs) / OK [ran] [tree 76bac64b4ecf] [world c30dcdb9a4] [rewound] (2026-11-18T21:46:30Z)
- (step 1) `python3 plugin/tests/run.py test_live_page test_board --deadline 580` → ✗ exit 124 · not run class: test_board_hooks.WhatsNew / run.py: stopped at its deadline [ran] [tree d8c0e5a715eb] [world c30dcdb9a4] [rewound] (2026-11-18T22:03:56Z)
- (step 1) `python3 plugin/tests/run.py test_live_page -k test_reduced_motion_in_the_network_view -k test_a_phone_pressing_network -k test_forge_hides_the_charts --deadline 580` → exit 0 · Ran 3 tests in 16.9s (3 jobs, 8 at a time; slowest: Page.test_reduced_motion_in_the_network_view_starts_no_pulses_and_lights_the_edges 8s, Page.test_a_phone_pressing_network_scrolls_the_net_into_view 6s, Page.test_forge_hides_the_charts_and_keeps_its_tank 1s; cpu 15.7 s; waited 7 s of 17 s wall for a slot (41%), 13 s summed over jobs) / OK [ran] [tree d8c0e5a715eb] [world c30dcdb9a4] [rewound] (2026-11-18T22:04:18Z)
- (ac 1) `python3 plugin/tests/run.py test_board` → exit 0 · Ran 4 tests in 17.9s (1 jobs, 8 at a time; slowest: WhatsNew 2s; cpu 7.8 s); 68 more green in the cache / OK [ran] [tree d8c0e5a715eb] [world c30dcdb9a4] (2026-11-18T22:04:38Z)
- (step 1) `python3 plugin/tests/run.py test_board -k BoardCountWords` → exit 0 · Ran 2 tests in 2.4s (1 jobs, 8 at a time; slowest: BoardCountWords 0s; cpu 1.0 s) / OK [ran] [tree c0036e6536bb] [world c30dcdb9a4] [rewound] (2026-11-18T23:18:23Z)
- (audit intent) `fm-reviewer 2026-11-19: Read the single criterion, the diff, and the lane's board.js, test_board.py and test_live_page.py; checked the named tests exist and assert the behaviour.` → Met: mBigs and DRAW.bigs read s.board.bigs, test_board's BigsPanel tests cover rows, empty and unread, and test_live_page's board_at checks ten panels, row-edge fill, dark and light, three sizes; the live server sends no bigs yet (T-5027), documented. [tree c0036e6536bb] (2026-11-19T12:54:48Z)
- (audit edge) `fm-reviewer 2026-11-19: Traced mBigs and the draw code with empty, non-array, NaN, 5000-child and 50-tree inputs, plus the CSS nth-of-type rules and the changed frame loop.` → Bounded (12 trees, 40 dots, 5000 slice) and finite; layout holds at 1, 2 and 3 columns; one nit: a panel that throws while off screen is now retried every frame. [tree c0036e6536bb] (2026-11-19T12:54:48Z)
- (audit adversary) `fm-reviewer 2026-11-19: Checked how tree and child strings reach the page: str() strips home paths and whitespace and truncates, and everything is drawn on canvas or set as text.` → No injection or leak path; All-mode sensitive filtering uses the same A.vis as other panels; the test meant to prove redaction is vacuous because child titles never reach the model. [tree c0036e6536bb] (2026-11-19T12:54:48Z)
- (audit operator) `fm-reviewer 2026-11-19: Costed the per-snapshot mapping and the per-frame loop change: at most 12 x 5000 child map operations per snapshot, 30 fps paint loop.` → Negligible: the new panel is quiet unless a child is active, and the extra paint call per frame is an early return once a panel has painted. [tree c0036e6536bb] (2026-11-19T12:54:49Z)
- (step 1) `python3 plugin/tests/run.py test_board -k big_tasks` → ✗ exit 1 · Ran 3 tests in 23.6s (1 jobs, 16 at a time; slowest: Model 1s; cpu 4.9 s; waited 13 s of 24 s wall for a slot (57%), 13 s summed over jobs) / FAILED (1 classes: test_board.Model) [ran] [tree e09ffe914a0f] [world c30dcdb9a4] (2026-11-21T21:42:45Z)
- (ac 1) `python3 plugin/tests/run.py test_board 2>&1 | tail -60` → ✗ exit 1 · Ran 107 tests in 49.7s (58 jobs, 8 at a time; slowest: BoardPostureBench.test_a_duel_skips_court_cases_and_runs_each_case_n_times_in_parallel 10s, Boa … d_demo_in_a_temporary_home 9s, BoardExport.test_lessons_export_one_rule_file_per_task_scoped_to_its_files 9s; cpu 76.6 s; waited 14 s of 50 s wall for a slot (29%), 17 s summed over jobs); 16 more green in the cache / FAILED (4 classes: test_board.Collect, test_board.Layout, test_board_posture.BoardPosture.test_tripwire_starts_at_most_four_readers_at_once, test_board_posture.BoardPosture.test_tripwire_reads_detached_when_background_is_allowed) [ran] [tree 8872adff26aa] [world c30dcdb9a4] (2026-11-27T20:19:45Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree bbe33073291e] (2026-11-27T21:07:54Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree bbe33073291e] (2026-11-27T21:07:55Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 4cc449a3e7fc] (2026-11-27T21:09:13Z)
- (audit intent) `fm audit run (findings deferred to T-7473)` → ok [tree 4cc449a3e7fc] (2026-11-27T21:09:14Z)
- (audit edge) `fm audit run (findings deferred to T-7473)` → ok [tree 4cc449a3e7fc] (2026-11-27T21:09:14Z)
- (ac 1) `python3 plugin/tests/run.py test_board` → exit 0 · Ran 23 tests in 46.1s (9 jobs, 16 at a time; slowest: BoardVerbs.test_release_check_runs_doctor_and_demo_in_a_temporary_home 6s, Model 4s, BoardVerbs.test_outcomes_readme_is_one_sentence_with_held_total_and_ungraded 2s; cpu 44.8 s; waited 9 s of 46 s wall for a slot (19%), 45 s summed over jobs; left free slots to others: a priority run 4 s of 46 s wall); 106 more green in the cache / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:50:03Z)
- (step 1) `python3 plugin/tests/run.py test_board -k BigsPanel` → exit 0 · Ran 6 tests in 2.6s (1 jobs, 16 at a time; slowest: BigsPanel 1s; cpu 1.9 s) / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:50:07Z)
- (step 1) `sampo shot http://127.0.0.1:46459/ --full --out /tmp/claude-1000/-home-~--claude-foreman/e43fecc5-2e6f-4d14-965a-f698ee9bb28c/scratchpad/shots-t5029` → exit 0 · frame-00.png … frame-04.png (5 frames 250 ms apart, real time) / poster.png (frame-02.png: the most painted of 5) [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:50:25Z)
- (audit intent) `Read the criterion, the merged board.js model (mBigs: open trees first, twelve-tree cap, children folded to five states) and the bigs drawer, board.py PANEL_KEYS, board.css last-cell rule; checked the panel draws from s.board.bigs with an empty state and no empty slot in the desktop shot (5 frames, poster).` → pass: the panel is drawn from board.bigs with the calm empty and unread states, the fifteen-panel grid has no empty slot at desktop width; tablet and phone sizes are not shot here (covered by the test_live_page cases, not re-shot) [tree 1a93bd215ca8] (2026-11-29T02:51:00Z)
- (audit edge) `Traced mBigs with absent, non-array, NaN, 5000-child and 50-tree inputs: slice caps at 5000 and 12 trees; wave falls back to min open child wave; done clamps to total; the sort on finished() is boolean-stable.` → pass: every input yields a bounded list; the empty tree and a tree with no open child render; no unbounded loop [tree 1a93bd215ca8] (2026-11-29T02:51:01Z)
- (audit adversary) `Checked how tree id, title and tier reach the page: str() truncates to 12/80/6 characters and the panel draws on canvas text (txt), never innerHTML, so no markup or script sink; no path or secret field is read.` → pass: no injection sink; titles and ids are length-capped canvas text [tree 1a93bd215ca8] (2026-11-29T02:51:01Z)
## Log
- 2026-11-18T21:00:04Z created
- 2026-11-18T21:00:30Z criterion 1 verify: `placeholder` → `python3 plugin/tests/run.py test_board`
- 2026-11-18T21:01:17Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5029.builder.md
- 2026-11-18T21:02:10Z focused
- 2026-11-18T21:02:10Z predicted from its closes: 63 min, 1 attempt(s)
- 2026-11-18T23:07:15Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-19T12:54:47Z review nit (LOW) wf_e53d8952-56e-7/plugin/tests/test_board.py:289: test_huge_bigs_stay_bounded_redacted_and_finite never tests redaction: the '~/' string is in child titles, which mBigs drops (kids keep only id/state/wave), and the tree titles are 'y'*300, so assertNotIn('/home/') at line 272 cannot fail. Fix: Put '~/x' in the big task's own title in big_snapshot's bigs and assert the model's tree title contains '~', not '/home/'.
- 2026-11-19T12:54:47Z review nit (LOW) wf_e53d8952-56e-7/plugin/web/live/board.js:1646: The loop now calls paint for every panel whose canvas is not marked painted. A panel whose base() throws sets p.err but never painted, so an off-screen one retries base() and its try/catch on every ~30 fps frame, and a panel with no data re-runs size() (a layout read) each frame. Fix: Mark the panel as tried when it throws (e.g. in the catch set p.cv.dataset.painted = '1', or skip when p.err), so the first-frame rule fires once.
- 2026-11-19T12:54:48Z review nit (LOW) wf_e53d8952-56e-7/README.md:34: The alt text now says 'ten numbered panels' but the list still names nine and the board-dark.png and board-light.png it describes were not regenerated (the brief says 'shots'); the screenshot shows nine panels. Fix: Regenerate the two screenshots from snap-5.json, which now carries bigs, and add the BIG TASKS clause to the alt text, or keep 'nine' until the shots are retaken.
- 2026-11-21T21:22:30Z land: parked: conflicts with foreman/build: docs/board.md, plugin/lib/sampo/board.py, plugin/tests/fixtures/live/snap-5.json, plugin/tests/test_board.py, plugin/tests/test_live_page.py, plugin/web/live/board.css, plugin/web/live/board.js, plugin/web/live/live.css
- 2026-11-21T21:34:57Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/wf_e53d8952-56e-7 removed, work kept on worktree-wf_e53d8952-56e-7 — recovery 1 of 2: merge conflict
- 2026-11-21T21:35:00Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5029.builder.md
- 2026-11-21T21:36:19Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-a3ce0c207f72120ff: its start point is now this checkout's (was e75bc53ff); work done in the other is not in this diff
- 2026-11-21T21:36:19Z focused
- 2026-11-21T21:39:57Z rewind: the working files (tree ae2a55849fdf) are back to before the proof of step(s) 1: reopened, their proofs kept as rewound
- 2026-11-22T01:20:24Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-a3ce0c207f72120ff removed, work kept on worktree-agent-a3ce0c207f72120ff — recovery 2 of 2: process ended with work uncommitted
- 2026-11-22T08:32:55Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5029.builder.md
- 2026-11-27T10:52:23Z planning pass: scope plugin/lib/sampo/board.py, plugin/lib/sampo/bigview.py, plugin/web/live/board.js, plugin/tests/test_board.py, plugin/tests/test_board_surfaces.py
- 2026-11-27T20:13:52Z lane: ~/.claude/foreman.lanes/T-5029 on foreman/T-5029
- 2026-11-27T20:13:53Z focused
- 2026-11-27T20:28:01Z scope widened: docs/board.md, MASTER.md, README.md, plugin/web/live/live.css, plugin/lib/sampo/board.py comments: the fifteen-panel count they state is stale after the Big tasks panel (BoardCountWords-style check)
- 2026-11-27T20:28:01Z hypothesis: the Layout/Collect reds were pre-existing at HEAD (layout_global, T-3739) - confirmed by running an archive of HEAD; BigsPanel reds were the snapshot shape (board key) - fixed; no further edits pending on the test side
- 2026-11-27T21:27:27Z merged foreman/T-5029 in merge train
- 2026-11-27T21:27:34Z scope: widened by the lane diff reviewed and merged at tip 8b3c3e843 (land)
- 2026-11-27T21:27:41Z land: close refused: T-5029 not finished, nothing ran: 1 thing missing; T-5029 touches what the user looks at (plugin/lib/sampo/board.py, plugin/web/live/board.js) and has only `python3 plugin/tests/run.py test_board`, `python3 plugin/tests/run.py test_board`, `python3 plugin/tests/run.py test_board -k big_tasks`, 1 left out: not a surface run; unit tests alone cannot close it: look at the real surface and record it:… @ 76494a6580cd 8b3c3e843 de7838031d1a
- 2026-11-27T21:41:11Z land: close refused: T-5029 not finished, nothing ran: 1 thing missing; T-5029 touches what the user looks at (plugin/lib/sampo/board.py, plugin/web/live/board.js) and has only `python3 plugin/tests/run.py test_board`, `python3 plugin/tests/run.py test_board`, `python3 plugin/tests/run.py test_board -k big_tasks`, 1 left out: not a surface run; unit tests alone cannot close it: look at the real surface and record it:… @ 76494a6580cd 8b3c3e843 fbdd4af202f1
- 2026-11-27T22:29:34Z land: close refused: T-5029 not finished, nothing ran: 1 thing missing; T-5029 touches what the user looks at (plugin/lib/sampo/board.py, plugin/web/live/board.js) and has only `python3 plugin/tests/run.py test_board`, `python3 plugin/tests/run.py test_board`, `python3 plugin/tests/run.py test_board -k big_tasks`, 1 left out: not a surface run; unit tests alone cannot close it: look at the real surface and record it:… @ 76494a6580cd 8b3c3e843 0180b86baf6e
- 2026-11-27T22:47:44Z blocked: its builder stopped with nothing running in its lane for 1.7 h and never returned; its uncommitted work, if any, is still in the lane: read `git status` and continue from it (resumed 2 times by the queue runner: no more resumes)
- 2026-11-28T00:13:49Z land: close refused: T-5029 not finished, nothing ran: 1 thing missing; T-5029 touches what the user looks at (plugin/lib/sampo/board.py, plugin/web/live/board.js) and has only `python3 plugin/tests/run.py test_board`, `python3 plugin/tests/run.py test_board`, `python3 plugin/tests/run.py test_board -k big_tasks`, 1 left out: not a surface run; unit tests alone cannot close it: look at the real surface and record it:… @ 76494a6580cd 8b3c3e843 2d66108e6db0
- 2026-11-28T02:12:06Z land: close refused: T-5029 not finished, nothing ran: 1 thing missing; T-5029 touches what the user looks at (plugin/lib/sampo/board.py, plugin/web/live/board.js) and has only `python3 plugin/tests/run.py test_board`, `python3 plugin/tests/run.py test_board`, `python3 plugin/tests/run.py test_board -k big_tasks`, 1 left out: not a surface run; unit tests alone cannot close it: look at the real surface and record it:… @ 76494a6580cd 8b3c3e843 76eb31cdf5f4
- 2026-11-28T05:21:02Z land: close refused: T-5029 not finished, nothing ran: 1 thing missing; T-5029 touches what the user looks at (plugin/lib/sampo/board.py, plugin/web/live/board.js) and has only `python3 plugin/tests/run.py test_board`, `python3 plugin/tests/run.py test_board`, `python3 plugin/tests/run.py test_board -k big_tasks`, 1 left out: not a surface run; unit tests alone cannot close it: look at the real surface and record it:… @ 76494a6580cd 8b3c3e843 da5548a113b1
- 2026-11-28T10:42:18Z land: close refused: T-5029 not finished, nothing ran: 1 thing missing; T-5029 touches what the user looks at (plugin/lib/sampo/board.py, plugin/web/live/board.js) and has only `python3 plugin/tests/run.py test_board`, `python3 plugin/tests/run.py test_board`, `python3 plugin/tests/run.py test_board -k big_tasks`, 1 left out: not a surface run; unit tests alone cannot close it: look at the real surface and record it:… @ 76494a6580cd 8b3c3e843 da640c215431
- 2026-11-28T12:52:24Z land: close refused: T-5029 not finished, nothing ran: 1 thing missing; T-5029 touches what the user looks at (plugin/lib/sampo/board.py, plugin/web/live/board.js) and has only `python3 plugin/tests/run.py test_board`, `python3 plugin/tests/run.py test_board`, `python3 plugin/tests/run.py test_board -k big_tasks`, 1 left out: not a surface run; unit tests alone cannot close it: look at the real surface and record it:… @ 76494a6580cd 8b3c3e8431 d47c19a5c16c
- 2026-11-28T14:03:27Z land: close refused: T-5029 not finished, nothing ran: 1 thing missing; T-5029 touches what the user looks at (plugin/lib/sampo/board.py, plugin/web/live/board.js) and has only `python3 plugin/tests/run.py test_board`, `python3 plugin/tests/run.py test_board`, `python3 plugin/tests/run.py test_board -k big_tasks`, 1 left out: not a surface run; unit tests alone cannot close it: look at the real surface and record it:… @ 76494a6580cd 8b3c3e8431 33d5ad23c5d6
- 2026-11-28T16:32:51Z land: close refused: T-5029 not finished, nothing ran: 1 thing missing; T-5029 touches what the user looks at (plugin/lib/sampo/board.py, plugin/web/live/board.js) and has only `python3 plugin/tests/run.py test_board`, `python3 plugin/tests/run.py test_board`, `python3 plugin/tests/run.py test_board -k big_tasks`, 1 left out: not a surface run; unit tests alone cannot close it: look at the real surface and record it:… @ 76494a6580cd 8b3c3e8431 f154969c294f
- 2026-11-28T17:42:20Z land: close refused: T-5029 not finished, nothing ran: 1 thing missing; T-5029 touches what the user looks at (plugin/lib/sampo/board.py, plugin/web/live/board.js) and has only `python3 plugin/tests/run.py test_board`, `python3 plugin/tests/run.py test_board`, `python3 plugin/tests/run.py test_board -k big_tasks`, 1 left out: not a surface run; unit tests alone cannot close it: look at the real surface and record it:… @ 76494a6580cd 8b3c3e8431 3cab5188a4ed
- 2026-11-28T21:50:12Z scope: widened by the lane diff reviewed and merged at tip 8b3c3e8431 (land)
- 2026-11-28T21:50:19Z land: close refused: T-5029 not finished, nothing ran: 1 thing missing; T-5029 touches what the user looks at (plugin/lib/sampo/board.py, plugin/web/live/board.js) and has only `python3 plugin/tests/run.py test_board`, `python3 plugin/tests/run.py test_board`, `python3 plugin/tests/run.py test_board -k big_tasks`, 1 left out: not a surface run; unit tests alone cannot close it: look at the real surface and record it:… @ 76494a6580cd 8b3c3e8431 5c08a89e8aef
- 2026-11-29T00:15:49Z lane removed: ~/.claude/foreman.lanes/T-5029
- 2026-11-29T02:51:04Z scope: the merge touches MASTER.md, README.md and docs/board.md (the panel count, the new row), the board fixture snap-5.json and test_live_page.py: all describe or test this one panel, so they belong to it
- 2026-11-29T02:51:05Z lesson: a panel added to a count-keyed layout needs its first frame below the fold and its last-cell rule moved with the count
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5027 [FEATURE M, active, 1 steps] Board part bigs: the big-task tree in the live snapshot (slice of T-4328)
- T-5008 [FEATURE S, planned, 2 steps] sampo big review: one audit brief per wave on the integration branch (slice of T-4224)
- T-3699 [FEATURE L, active, 7 steps] Sampo Code's terminal UI (sampo code tui) in the Board look the user picked from the live view's screenshot: numbered neon chips per …
- decision 2026-11-11: T-4219 big tiers: built as parent tasks with a checked full plan, children on an integration branch, wave launches and one close (not a longer singl…
## Close fields
CHANGELOG: The live Board gains a Big tasks panel: a row per XL, HUGE or GIANT task with its children done of total, the wave it is in and a dot per child grouped by wave, a calm empty state, and a last grid row that fills (T-5029).
TITLE: Board panel Big tasks from board.bigs (T-5029)
LESSON: A panel added to a count-keyed default layout must also get its first frame when it sits below the fold, since a loop that paints only visible panels never paints it; the last-cell span rule is keyed to the count and must move with it.
NUMBERS: Board panels: 9 → 10 at this merge (test_board's Model key list); the live page has fifteen on trunk now
DOCS: docs/board.md (the Big tasks row and the snapshot's bigs field)
## Preflight
Changed in scope since this was planned (2026-11-18): plugin/lib/sampo/bigview.py, plugin/lib/sampo/board.py, plugin/tests/test_board.py, plugin/web/live/board.js; re-ground the plan against them before editing
