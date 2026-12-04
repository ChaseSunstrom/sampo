---
id: T-4076
type: FIX
tier: S
status: done
priority: normal
scope: [plugin/web/live/board.js, plugin/tests/test_board.py]
depends_on: []
source: user
created: 2026-11-09T14:55:43Z
updated: 2026-11-09T16:25:50Z
base: 5db3025c361a0416a142edeb0f1cb5ceca33c92c
base_tree: 158353ff858e6f0b08279a83b2717a75c1b9f448
predict_minutes: 17
predict_attempts: 1
plan0_at: 2026-11-09T14:55:59Z
plan0_scope: [plugin/web/live/board.js, plugin/tests/test_board.py]
verified: strong
lane_stop: merged 2026-11-09T16:19:13Z
lane_verified: ab15ceae4dd744f1798bb9ad284b926eed5dd923
---
# FIX: Board QA round 1 (T-3659 step 7, 2026-11-09 shots at 1600/900/390 light and dark): the lanes panel says 75 lanes but draws 16 with no word of the rest, and the library's kept-per-hour chart is a blank box labelled 'peak 1' when nothing was kept in 24 h
## Raw request
> FIX: Board QA round 1 (T-3659 step 7, 2026-11-09 shots at 1600/900/390 light and dark): the lanes panel says 75 lanes but draws 16 with no word of the rest, and the library's kept-per-hour chart is a blank box labelled 'peak 1' when nothing was kept in 24 h
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] the lanes footer names the lanes not drawn, and an all-zero kept-per-hour chart says nothing was kept with peak 0 — verify with `python3 plugin/tests/run.py test_board`
- [x] QA round 2: a fresh server's first snapshot (no CPU reading yet) shows the CPU panel waiting, not 0.0 cores busy and under goal — verify with `python3 plugin/tests/run.py test_board`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] red: test_board: boardModel's lanes footer carries +N more; the library painter's empty-hours text
2. [x] fix: board.js lanes footer and library hourly empty state
3. [x] round 2: the CPU panel reads 0.0 under goal on a fresh server: known only with a reading
## Resume here
## Docs impact
none: comments in board.js
## Verification evidence
- (step 3) `python3 plugin/tests/run.py test_board.Model.test_a_fresh_servers_first_snapshot_has_no_cpu_reading_and_says_so` → ✗ exit 1 · Ran 1 tests in 1.1s (1 jobs, 16 at a time; slowest: Model 0s; cpu 1.0 s) / FAILED (1 classes: test_board.Model) [ran] [tree 9853344ad16e] [world 3c28630d6b] (2026-11-09T14:59:57Z)
- (step 1) `python3 plugin/tests/run.py test_board` → exit 0 · Ran 19 tests in 5.4s (10 jobs, 16 at a time; slowest: BoardVerbs.test_release_check_runs_doctor_and_demo_in_a_temporary_home 3s, BoardVerbs.test_round_close_tags_head_and_lists_the_tasks_closed_since_ [ran] [tree c9dcc6c5a4fe] [world 3c28630d6b] (2026-11-09T15:02:17Z)
- (step 2) `python3 plugin/tests/run.py test_board` → exit 0 · Ran 0 tests in 1.5s (0 jobs, 16 at a time; slowest: ; cpu 1.4 s); 51 more green in the cache / OK [ran] [tree c9dcc6c5a4fe] [world 3c28630d6b] (2026-11-09T15:02:19Z)
- (step 3) `python3 plugin/tests/run.py test_board` → exit 0 · Ran 3 tests in 5.0s (3 jobs, 16 at a time; slowest: BoardPostureBench.test_a_duel_skips_court_cases_and_runs_each_case_n_times_in_parallel 2s, BoardPostureBench.test_duel_vs_none_adds_an_arm_with_no_p [ran] [tree c9dcc6c5a4fe] [world 3c28630d6b] (2026-11-09T15:02:24Z)
- (ac 1) `python3 plugin/tests/run.py test_board` → exit 0 · Ran 0 tests in 1.5s (0 jobs, 16 at a time; slowest: ; cpu 1.4 s); 51 more green in the cache / OK [ran] [tree c9dcc6c5a4fe] [world 3c28630d6b] (2026-11-09T15:02:26Z)
- (ac 2) `python3 plugin/tests/run.py test_board` → exit 0 · Ran 7 tests in 3.1s (1 jobs, 16 at a time; slowest: BoardSurfaces 1s; cpu 2.9 s); 44 more green in the cache / OK [ran] [tree c9dcc6c5a4fe] [world 3c28630d6b] (2026-11-09T15:02:29Z)
- `python3 plugin/tests/run.py test_board` → ✗ exit 1 · Ran 29 tests in 9.8s (5 jobs, 16 at a time; slowest: BoardPostureBench 6s, BoardVerbs 6s, BoardPosture 1s; cpu 17.0 s); 22 more green in the cache / FAILED (1 classes: test_board.Model) (start tree + this task's tests) [ran] [tree c9dcc6c5a4fe] [world 3c28630d6b] (2026-11-09T15:02:48Z)
- `python3 plugin/tests/run.py test_board` → exit 0 · Ran 8 tests in 7.7s (1 jobs, 16 at a time; slowest: BoardVerbs 5s; cpu 7.4 s); 43 more green in the cache / OK [ran] [tree c9dcc6c5a4fe] [world 3c28630d6b] (2026-11-09T15:02:48Z)
- (ac 1) `python3 plugin/tests/run.py test_board` → exit 0 · reused: the same command passed on this tree and world at 2026-11-09T15:02:48Z [ran] [tree c9dcc6c5a4fe] [world 3c28630d6b] (2026-11-09T15:02:50Z)
- (ac 2) `python3 plugin/tests/run.py test_board` → exit 0 · reused: the same command passed on this tree and world at 2026-11-09T15:02:48Z [ran] [tree c9dcc6c5a4fe] [world 3c28630d6b] (2026-11-09T15:02:50Z)
- (audit edge) `self: read the diff: the lanes meta appends ' · +N more' only when the model dropped lanes; the library painter keeps its bar scale (peak floor 1) but labels the true top and writes 'nothing kept in 24 h' over an all-zero chart; mCpu is known only with a reading (now non-null), so the existing waiting path and the 'no CPU reading yet' footer show; the test canvas now records fillText; QA round 3 shots at 1600, 900 and 390, light and dark, show all three right` → one lane over the cap reads +1 more; a minutes ring with no now (can't happen: both are set together) still draws its bars; the all-projects view uses the same lanes meta [tree c9dcc6c5a4fe] (2026-11-09T15:02:50Z)
- (audit design) `self: read the diff: the lanes meta appends ' · +N more' only when the model dropped lanes; the library painter keeps its bar scale (peak floor 1) but labels the true top and writes 'nothing kept in 24 h' over an all-zero chart; mCpu is known only with a reading (now non-null), so the existing waiting path and the 'no CPU reading yet' footer show; the test canvas now records fillText; QA round 3 shots at 1600, 900 and 390, light and dark, show all three right` → round 3 shots checked by eye: the footer fits at 390 (wraps inside the footer), the empty-chart text sits centred in the chart box in both schemes [tree c9dcc6c5a4fe] (2026-11-09T15:02:50Z)
- (audit self) `self: read the diff: the lanes meta appends ' · +N more' only when the model dropped lanes; the library painter keeps its bar scale (peak floor 1) but labels the true top and writes 'nothing kept in 24 h' over an all-zero chart; mCpu is known only with a reading (now non-null), so the existing waiting path and the 'no CPU reading yet' footer show; the test canvas now records fillText; QA round 3 shots at 1600, 900 and 390, light and dark, show all three right` → no findings [tree c9dcc6c5a4fe] (2026-11-09T15:02:50Z)
## Log
- 2026-11-09T14:55:43Z created
- 2026-11-09T14:55:46Z set status=planned, scope=['plugin/web/live/board.js', 'plugin/tests/test_board.py']
- 2026-11-09T14:55:50Z lane: ~/.claude/foreman.lanes/T-4076 on foreman/T-4076
- 2026-11-09T14:55:59Z focused
- 2026-11-09T14:55:59Z predicted from its closes: 17 min, 1 attempt(s)
- 2026-11-09T15:05:27Z done
- 2026-11-09T15:05:32Z committed 5a211edb6 (1 file)
- 2026-11-09T16:19:13Z merged foreman/T-4076 in merge train
- 2026-11-09T16:19:15Z lane removed: ~/.claude/foreman.lanes/T-4076
- 2026-11-09T16:25:50Z verified: the full suite is green on d94739fbc, which contains ab15ceae4
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3699 [FEATURE L, active, 7 steps] Sampo Code's terminal UI (sampo code tui) in the Board look the user picked from the live view's screenshot: numbered neon chips per …
- T-3247 [FEATURE M, done, 5 steps] README figures (T-3245 part 1): demo/readme_figures.py draws every README table and four real-data charts as light and dark SVGs in Sam…
- T-3659 [FEATURE L, active, 9 steps] Live view Board: the reference board look (numbered neon panels, animated mechanisms) from one shared panel kit, every panel a real S…
- decision 2026-11-08: T-3699: keep the Board's 5-minute idle read (db79cedb9) and revert the key-press-only read (6ca186e20): an idle board frozen until a key press shows…
- likely tests for the scope: mods/foreman-ui/tests/foreman-ui.test.tsx, plugin/tests/test_board.py, plugin/tests/test_cli.py, plugin/tests/test_design_surfaces.py, plugin/tests/test_design_tokens.py, plugin/tests/test_docs.py, p…
## Close fields
CHANGELOG: the Board's lanes footer names the lanes it has no room to draw (+59 more), an empty kept-per-hour chart says nothing was kept (peak 0, not 1), and a fresh server's CPU panel waits for its first reading instead of showing 0.0 cores busy (T-4076)
TITLE: Board QA: undrawn lanes named, empty charts and first readings honest (T-4076)
LESSON: an empty or first-frame state must say so; a zero that means 'not measured yet' reads as a measurement
NUMBERS: 75 lanes out, 16 drawn, 59 unnamed; kept per hour peak shown as 1 with nothing kept; CPU 0.0 of 16 while 15.9 were busy (QA rounds 1-2, 2026-11-09)
DOCS: none: comments in board.js
## Measurements
75 lanes out, 16 drawn, 59 unnamed; kept per hour peak shown as 1 with nothing kept; CPU 0.0 of 16 while 15.9 were busy (QA rounds 1-2, 2026-11-09)
## Why not caught
test_board checked the model's bounds and that every painter draws without a fault, never what a panel says; its canvas recorded no text until this task
## Lessons
- an empty or first-frame state must say so; a zero that means 'not measured yet' reads as a measurement
## Plan gaps
- added late: round 2: the CPU panel reads 0.0 under goal on a fresh server: known only with a reading
- failed first: step 3 round 2: the CPU panel reads 0.0 under goal on a fresh server: known only with a reading
## Files touched
- plugin/tests/test_board.py
- plugin/web/live/board.js
