---
id: T-6088
type: FIX
tier: S
status: done
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-23T02:21:28Z
updated: 2026-11-23T03:13:36Z
asked: derived
builder_model: haiku
base: 88eee84963c7b17acbe4013acc2c303e11f10030
base_tree: 7ad39d05f4902fddceb9b73e8787c92f4e0ce561
predict_minutes: 18
predict_attempts: 1
plan0_at: 2026-11-23T02:22:18Z
plan0_scope: []
builder_returned: 2026-11-23T02:58:17Z
pilot_for: 2026-11-23T02:58:17Z
review_tree: c30a8c047715
reviewed_tip: 257303e369f84f594e736187d2a5e79c0632858d
ptier: small
ptier_why: claimed S
accepted_tip: 257303e369f84f594e736187d2a5e79c0632858d
accepted_at: 1795402823.8
pilot_done_for: 2026-11-23T02:58:17Z
pilot_done_tip: 257303e369f84f594e736187d2a5e79c0632858d
pilot_outcome: accepted
lane_stop: merged 2026-11-23T03:08:34Z
verified: strong
---
# Trunk red: test_board_posture.BoardPosture Popen-count tripwire tests fail on foreman/build (an extra subprocess.run is counted by the global Popen patch)
## Raw request
> Trunk red: test_board_posture.BoardPosture Popen-count tripwire tests fail on foreman/build (an extra subprocess.run is counted by the global Popen patch)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] test_board_posture passes on trunk — verify with `python3 plugin/tests/run.py test_board_posture`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] find which recent merge added the subprocess.run the BoardPosture tripwire counts (git log -S on board/posture code since this morning), then either exclude that call from the count by what it runs or fix the code path that spawns it; keep the tripwire's intent (no unexpected child process)
## Resume here
## Docs impact
none: the guard sits inside _tip_fields, whose docstring already names the lane's folder
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_board_posture 2>&1 | tail -40` → ✗ exit 1 · Ran 19 tests in 26.4s (4 jobs, 16 at a time; slowest: BoardPosture 2s, BoardPostureBench.test_duel_vs_none_adds_an_arm_with_no_plugins 0s, BoardPostureBench.test_a_duel_runs_a_snapshot_of_the_plugin_not_the_live_folder 0s; cpu 4.8 s; waited 20 s of 26 s wall for a slot (77%), 81 s summed over jobs) / FAILED (1 classes: test_board_posture.BoardPosture) [ran] [tree b02b395c7c0b] [world c30dcdb9a4] (2026-11-23T02:30:15Z)
- (ac 1) `python3 plugin/tests/run.py test_board_posture 2>&1 | tail -50` → ✗ exit 1 · Ran 19 tests in 23.4s (2 jobs, 16 at a time; slowest: BoardPosture 2s, BoardPostureBench 0s; cpu 3.1 s; waited 20 s of 23 s wall for a slot (85%), 40 s summed over jobs) / FAILED (1 classes: test_board_posture.BoardPosture) [ran] [tree 805b85e04227] [world c30dcdb9a4] (2026-11-23T02:41:57Z)
- (ac 1) `python3 plugin/tests/run.py test_board_posture 2>&1 | tail -50` → ✗ exit 1 · Ran 19 tests in 46.9s (2 jobs, 16 at a time; slowest: BoardPosture 2s, BoardPostureBench 0s; cpu 4.2 s; waited 40 s of 47 s wall for a slot (86%), 60 s summed over jobs) / FAILED (1 classes: test_board_posture.BoardPosture) [ran] [tree 805b85e04227] [world c30dcdb9a4] (2026-11-23T02:47:16Z)
- (step 1) `python3 plugin/tests/run.py test_board_posture` → exit 0 · Ran 19 tests in 46.8s (4 jobs, 16 at a time; slowest: BoardPostureBench.test_a_duel_skips_court_cases_and_runs_each_case_n_times_in_parallel 5s, BoardPostureBench.test_a_duel_runs_a_snapshot_of_the_plugin_not_the_live_folder 3s, BoardPostureBench.test_duel_vs_none_adds_an_arm_with_no_plugins 3s; cpu 51.2 s) / OK [ran] [tree 338ccf8e5cc3] [world c30dcdb9a4] (2026-11-23T02:54:40Z)
- `python3 plugin/tests/run.py test_board_posture -k BoardPosture` → exit 0 · Ran 19 tests in 11.4s (4 jobs, 16 at a time; slowest: BoardPostureBench.test_a_duel_skips_court_cases_and_runs_each_case_n_times_in_parallel 5s, BoardPostureBench.test_duel_vs_none_adds_an_arm_with_no_plugins 3s, BoardPostureBench.test_a_duel_runs_a_snapshot_of_the_plugin_not_the_live_folder 3s; cpu 16.7 s) / OK (start tree + this task's tests) [ran] [tree 338ccf8e5cc3] [world c30dcdb9a4] (2026-11-23T02:55:11Z)
- `python3 plugin/tests/run.py test_board_posture -k BoardPosture` → exit 0 · Ran 19 tests in 5.6s (4 jobs, 16 at a time; slowest: BoardPostureBench.test_a_duel_skips_court_cases_and_runs_each_case_n_times_in_parallel 4s, BoardPostureBench.test_a_duel_runs_a_snapshot_of_the_plugin_not_the_live_folder 3s, BoardPostureBench.test_duel_vs_none_adds_an_arm_with_no_plugins 3s; cpu 11.7 s) / OK [ran] [tree 338ccf8e5cc3] [world c30dcdb9a4] (2026-11-23T02:55:11Z)
- (step 1) `python3 plugin/tests/run.py test_board_posture` → exit 0 · Ran 19 tests in 29.6s (4 jobs, 16 at a time; slowest: BoardPostureBench.test_a_duel_skips_court_cases_and_runs_each_case_n_times_in_parallel 5s, BoardPostureBench.test_a_duel_runs_a_snapshot_of_the_plugin_not_the_live_folder 3s, BoardPostureBench.test_duel_vs_none_adds_an_arm_with_no_plugins 3s; cpu 35.3 s) / OK [ran] [tree c30a8c047715] [world c30dcdb9a4] (2026-11-23T02:56:39Z)
- `python3 plugin/tests/run.py test_board_posture -k BoardPosture` → ✗ exit 1 · Ran 19 tests in 10.3s (4 jobs, 16 at a time; slowest: BoardPostureBench.test_a_duel_skips_court_cases_and_runs_each_case_n_times_in_parallel 4s, BoardPostureBench.test_a_duel_runs_a_snapshot_of_the_plugin_not_the_live_folder 3s, BoardPostureBench.test_duel_vs_none_adds_an_arm_with_no_plugins 3s; cpu 14.2 s) / FAILED (1 classes: test_board_posture.BoardPosture) (start tree + this task's tests) [ran] [tree c30a8c047715] [world c30dcdb9a4] (2026-11-23T02:57:20Z)
- `python3 plugin/tests/run.py test_board_posture -k BoardPosture` → exit 0 · Ran 19 tests in 4.7s (4 jobs, 16 at a time; slowest: BoardPostureBench.test_a_duel_skips_court_cases_and_runs_each_case_n_times_in_parallel 4s, BoardPostureBench.test_duel_vs_none_adds_an_arm_with_no_plugins 2s, BoardPostureBench.test_a_duel_runs_a_snapshot_of_the_plugin_not_the_live_folder 2s; cpu 10.2 s) / OK [ran] [tree c30a8c047715] [world c30dcdb9a4] (2026-11-23T02:57:20Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree c30a8c047715] (2026-11-23T02:59:27Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree c30a8c047715] (2026-11-23T02:59:28Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree c30a8c047715] (2026-11-23T02:59:28Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree c30a8c047715] (2026-11-23T02:59:28Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree c30a8c047715] (2026-11-23T02:59:29Z)
- (audit intent) `257303e36: hooks._tip_fields returns {} unless the cwd holds a .git file (a linked lane worktree), so a builder stop in the main checkout spawns no git child; prove: red on start tree, green now` → ok [tree c30a8c047715] (2026-11-23T03:00:22Z)
- (audit adversary) `hooks.py guard only narrows when a git read runs; isfile on the payload cwd, no shell, no new input; fails to {} as before` → ok [tree c30a8c047715] (2026-11-23T03:00:22Z)
- (audit edge) `a lane with a .git directory (not linked) gets no tip fields and falls back to the message; test_board_posture 19 ok, test_close_fields_tail 22 ok, test_left_out+test_docs 132 ok` → ok [tree c30a8c047715] (2026-11-23T03:00:22Z)
- (ac 1) `python3 plugin/tests/run.py test_board_posture` → exit 0 · Ran 19 tests in 23.4s (4 jobs, 16 at a time; slowest: BoardPostureBench.test_a_duel_skips_court_cases_and_runs_each_case_n_times_in_parallel 5s, BoardPostureBench.test_a_duel_runs_a_snapshot_of_the_plugin_not_the_live_folder 3s, BoardPostureBench.test_duel_vs_none_adds_an_arm_with_no_plugins 3s; cpu 29.4 s) / OK [ran] [tree 7ca6ecb1a9d3] [world c30dcdb9a4] (2026-11-23T03:09:12Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 257303e36)` → as recorded before the merge, after lane tip 257303e36 [tree 7ca6ecb1a9d3] (2026-11-23T03:09:12Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 257303e36)` → as recorded before the merge, after lane tip 257303e36 [tree 7ca6ecb1a9d3] (2026-11-23T03:09:12Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 257303e36)` → as recorded before the merge, after lane tip 257303e36 [tree 7ca6ecb1a9d3] (2026-11-23T03:09:12Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 257303e36)` → as recorded before the merge, after lane tip 257303e36 [tree 7ca6ecb1a9d3] (2026-11-23T03:09:12Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 257303e36)` → as recorded before the merge, after lane tip 257303e36 [tree 7ca6ecb1a9d3] (2026-11-23T03:09:12Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 257303e36)` → as recorded before the merge, after lane tip 257303e36 [tree 7ca6ecb1a9d3] (2026-11-23T03:09:12Z)
## Log
- 2026-11-23T02:21:28Z created
- 2026-11-23T02:21:32Z set priority=urgent
- 2026-11-23T02:21:33Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6088.builder.md
- 2026-11-23T02:21:39Z lane: ~/.claude/foreman.lanes/T-6088 on foreman/T-6088
- 2026-11-23T02:21:40Z local builder started: sampo code on jarvis in ~/.claude/foreman.lanes/T-6088
- 2026-11-23T02:22:18Z focused
- 2026-11-23T02:22:18Z predicted from its closes: 18 min, 1 attempt(s)
- 2026-11-23T02:51:42Z local builder stopped: sampo code ended 1
- 2026-11-23T02:52:01Z lane removed: ~/.claude/foreman.lanes/T-6088; dropped: local run stopped at its deadline before step 1; escalating to a Claude builder
- 2026-11-23T02:52:19Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6088.builder.md
- 2026-11-23T02:52:26Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-ac919347ed40d1d65: its start point is now this checkout's (was 28428a1b2); work done in the other is not in this diff
- 2026-11-23T02:52:26Z focused
- 2026-11-23T02:52:28Z parity: local run 1800 s, 0 of 1 steps, thinking ate the output budget 3x, left test_board_posture.py unparsable (rolled back); escalated to haiku
- 2026-11-23T02:58:18Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, lenses
- 2026-11-23T03:08:34Z merged worktree-agent-ac919347ed40d1d65 in merge train
- 2026-11-23T03:09:16Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-23T03:09:19Z done
- 2026-11-23T03:09:19Z land: close commit pending
- 2026-11-23T03:13:35Z committed 4e583c7f5 (1 file)
- 2026-11-23T03:13:36Z land: close committed
- 2026-11-23T03:13:36Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-ac919347ed40d1d65
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5506 [FIX M, done, 3 steps] Trunk is red in five places, which makes every lane's run noisy and starts bisects:… — lesson: A red trunk class that every builder notices…
- T-5107 [FEATURE M, planned, 2 steps] Test runs count the processes they start
- T-5112 [FEATURE S, planned, 1 steps] The merge gate holds each class's process count to its baseline
- decision 2026-11-13: [confidence: 90%] Snapshot before a one-way step: failing tests in plugin/tests/test_disk_pressure.py (doctor thresholds with a patched disk reading…
- similar past tasks were M: consider --tier M
- the similar finished task took 3 steps
- start here (files T-5506 touched): CHANGELOG.md, plugin/lib/fmmapmerge.py, plugin/lib/sampo/outcomes.py
## Close fields
CHANGELOG: A builder's stop in the main checkout no longer starts a git read of the tip commit, so the BoardPosture child count is green on trunk again (T-6088).
TITLE: Trunk red: a builder's stop outside a lane starts no tip git read (T-6088)
LESSON: A fallback read that a hook runs on every event is gated on the case it serves before it spawns a child, not after.
NUMBERS: child processes per main-checkout builder stop with no close lines: 2 → 1 (Popen count in test_tripwire_starts_at_most_four_readers_at_once)
DOCS: none: the guard sits inside _tip_fields, whose docstring already names the lane's folder
LENSES: cost: one isfile per such stop, saves one git spawn (10 s cap); error: returns {}, fails closed as before for a non-lane; races: none; test: test_board_posture.BoardPosture.test_tripwire_starts_at_most_four_readers_at_once (2 != 1 without the change); input: hook payload cwd, only stat'd.
## Measurements
child processes per main-checkout builder stop with no close lines: 2 → 1 (Popen count in test_tripwire_starts_at_most_four_readers_at_once)
## Lessons
- A fallback read that a hook runs on every event is gated on the case it serves before it spawns a child, not after.
## Files touched
- plugin/tests/test_board_posture.py
- plugin/lib/sampo/hooks.py
