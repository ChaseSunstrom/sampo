---
id: T-5820
type: FIX
tier: S
status: done
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-22T11:17:48Z
updated: 2026-11-22T12:46:50Z
asked: derived
builder_model: sonnet
base: 1ce75892a9b9d77405c96702792a1b08b0813156
base_tree: 61dcd1fdca7758ec0f790ac7efbca80060bb5351
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-22T11:18:26Z
plan0_scope: []
builder_returned: 2026-11-22T11:27:17Z
pilot_for: 2026-11-22T11:27:17Z
reviewed_tip: 131f32bf4380c71e419e69d70cd6158816ed4d3b
accepted_at: 1795346893.4
lane_stop: merged 2026-11-22T12:46:14Z
verified: strong
---
# Sampo pulse and the Board say a live train is not running while it runs (board.py:123…
## Raw request
> sampo pulse and the Board say a live train is not running while it runs (board.py:123 part_train looks only for a 'lane train' process, but trains run inside 'lane land' now): read the train lock instead (c.lock_held on <p.dir>/train/.lock, minus a hand close's 'closing' mark), so 'running: no' stops reading as a wedge
## Interpretation
Reading 1: part_train's running flag reads the train lock (the lock train.train holds for a whole run, lanes.train_lock) so a train inside a land counts; a hand close's hold (lanes.CLOSE_MARK file under the lock folder) does not. Reading 2: also match 'lane land' processes. Chosen: Reading 1, because a land process is often only closing or waiting, and the lock is the one fact a train sets.
## Assumptions (confidence)
## Acceptance criteria
- [x] part_train reports running while the train lock is held by a train, and not running for a free lock or a hand close's hold — verify with `python3 plugin/tests/run.py test_board -k train_running`
## Non-goals
## Approach (options → choice → why)
1) c.lock_held(<p.dir>/train/.lock) and no CLOSE_MARK file, OR the old 'lane train' process match. Outcome: true exactly while a train runs. Fails if the lock file name changes (test pins it via lanes.train_lock). 2) match 'lane land' processes. Outcome: simple. Fails: a land closing or waiting reads as a running train. 3) a status file the train writes. Outcome: precise. Fails: a killed train leaves it stale; the lock frees itself. Choice 1 (90%): the lock is self-cleaning and already the source of truth.
## Risks and rollback
## Execution prompt
## Steps
1. [x] Red test in test_board: a held train lock reads running, a free lock or a closing mark reads not running
2. [x] part_train reads the lock as above, keeping the process match
3. [x] Run test_board and test_pulse
## Resume here
## Docs impact
none: no doc names the Board's running flag
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_board -k train_running` → ✗ exit 1 · Ran 1 tests in 7.4s (1 jobs, 16 at a time; slowest: Collect 0s; cpu 4.6 s) / FAILED (1 classes: test_board.Collect) [ran] [tree f20dd27bc680] [world c30dcdb9a4] (2026-11-22T11:20:50Z)
- (step 2) `python3 plugin/tests/run.py test_board -k train_running` → exit 0 · Ran 1 tests in 2.3s (1 jobs, 16 at a time; slowest: Collect 1s; cpu 1.3 s) / OK [ran] [tree 9ca80f9c00ea] [world c30dcdb9a4] (2026-11-22T11:21:13Z)
- (step 3) `python3 plugin/tests/run.py test_board test_pulse` → ✗ exit 1 · Ran 118 tests in 56.9s (55 jobs, 16 at a time; slowest: BoardVerbs.test_release_check_runs_doctor_and_demo_in_a_temporary_home 8s, BoardExport.test_lessons_export_one_rule_file_per_task_scoped_to_its_files 7s, BoardPostureBench.test_a_duel_skips_court_cases_and_runs_each_case_n_times_in_parallel 7s; cpu 75.1 s; waited 15 s of 57 s wall for a slot (26%), 147 s summed over jobs); 15 more green in the cache / FAILED (1 classes: test_board_verbs.BoardVerbs.test_release_check_runs_doctor_and_demo_in_a_temporary_home) [ran] [tree 9ca80f9c00ea] [world c30dcdb9a4] (2026-11-22T11:22:15Z)
- (step 3) `python3 plugin/tests/run.py test_board` → ✗ exit 1 · Ran 28 tests in 55.0s (11 jobs, 16 at a time; slowest: BoardVerbs.test_release_check_runs_doctor_and_demo_in_a_temporary_home 8s, BoardPosture 4s, BoardVerbs.test_round_close_tags_head_and_lists_the_tasks_closed_since_the_last_round 2s; cpu 39.5 s; waited 12 s of 55 s wall for a slot (22%), 45 s summed over jobs); 76 more green in the cache / FAILED (1 classes: test_board_verbs.BoardVerbs.test_release_check_runs_doctor_and_demo_in_a_temporary_home) [ran] [tree 9ca80f9c00ea] [world c30dcdb9a4] (2026-11-22T11:23:32Z)
- (step 3) `python3 plugin/tests/run.py test_pulse` → exit 0 · Ran 0 tests in 6.5s (0 jobs, 16 at a time; slowest: ; cpu 5.3 s); 15 more green in the cache / OK [ran] [tree 9ca80f9c00ea] [world c30dcdb9a4] (2026-11-22T11:23:43Z)
- (step 3) `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_pulse` → exit 0 · Ran 15 tests in 2.3s (1 jobs, 16 at a time; slowest: Pulse 1s; cpu 1.7 s) / OK [ran] [tree 9ca80f9c00ea] [world c30dcdb9a4] (2026-11-22T11:23:50Z)
- (step 2) `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_board -k train_running` → exit 0 · Ran 1 tests in 1.3s (1 jobs, 16 at a time; slowest: Collect 0s; cpu 1.0 s) / OK [ran] [tree d655236f08cb] [world c30dcdb9a4] (2026-11-22T11:24:18Z)
- (step 3) `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_pulse` → exit 0 · Ran 15 tests in 1.7s (1 jobs, 16 at a time; slowest: Pulse 1s; cpu 1.4 s) / OK [ran] [tree d655236f08cb] [world c30dcdb9a4] (2026-11-22T11:24:24Z)
- (step 2) `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_board -k train_running` → exit 0 · Ran 1 tests in 1.1s (1 jobs, 16 at a time; slowest: Collect 0s; cpu 0.9 s) / OK [ran] [tree 4ed30da939b0] [world c30dcdb9a4] (2026-11-22T11:25:34Z)
- (step 3) `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_pulse` → exit 0 · Ran 15 tests in 1.8s (1 jobs, 16 at a time; slowest: Pulse 1s; cpu 1.4 s) / OK [ran] [tree 4ed30da939b0] [world c30dcdb9a4] (2026-11-22T11:25:39Z)
- (step 3) `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_board` → ✗ exit 1 · Ran 104 tests in 24.0s (25 jobs, 16 at a time; slowest: BoardVerbs.test_release_check_runs_doctor_and_demo_in_a_temporary_home 11s, BoardPostureBench.test_a_duel_skips_court_cases_and_runs_each_case_n_times_in_parallel 10s, BoardExport.test_lessons_export_one_rule_file_per_task_scoped_to_its_files 9s; cpu 37.9 s; waited 5 s of 24 s wall for a slot (22%), 45 s summed over jobs) / FAILED (1 classes: test_board_verbs.BoardVerbs.test_release_check_runs_doctor_and_demo_in_a_temporary_home) [ran] [tree 4ed30da939b0] [world c30dcdb9a4] (2026-11-22T11:26:05Z)
- `python3 plugin/tests/run.py test_board -k train_running` → ✗ exit 1 · Ran 1 tests in 7.8s (1 jobs, 16 at a time; slowest: Collect 0s; cpu 5.3 s) / FAILED (1 classes: test_board.Collect) (start tree + this task's tests) [ran] [tree 4ed30da939b0] [world c30dcdb9a4] (2026-11-22T11:26:56Z)
- `python3 plugin/tests/run.py test_board -k train_running` → exit 0 · Ran 1 tests in 1.1s (1 jobs, 16 at a time; slowest: Collect 0s; cpu 0.9 s) / OK [ran] [tree 4ed30da939b0] [world c30dcdb9a4] (2026-11-22T11:26:56Z)
- (audit intent) `read board.py diff and test; prove red on start tree, green now` → pass: running follows the train lock, minus a live hand-close mark; lane train match kept [tree 4ed30da939b0] (2026-11-22T11:28:10Z)
- (audit adversary) `checked the mark read` → pass: bounded to 32 bytes, non-numeric or oversized never raises, pid <= 0 rejected so kill(0) never signals a group [tree 4ed30da939b0] (2026-11-22T11:28:11Z)
- (audit edge) `checked an empty mark and a trunk revert's hold` → pass: empty mark is a close only if under 10 s old; a revert reads running for seconds, as train_live already does [tree 4ed30da939b0] (2026-11-22T11:28:11Z)
- (audit operator) `ran test_pulse uncached and test_board` → pass: pulse 15 green; one test_board red predates the change (files-1.md fm-resolver shorthand), captured [tree 4ed30da939b0] (2026-11-22T11:28:12Z)
- (audit maintainer) `read _train_runs` → pass: read-only helper; duplicate closing rule with train._closing noted for a follow-up [tree 4ed30da939b0] (2026-11-22T11:28:12Z)
- (ac 1) `python3 plugin/tests/run.py test_board -k train_running` → exit 0 · Ran 1 tests in 1.4s (1 jobs, 16 at a time; slowest: Collect 0s; cpu 1.0 s) / OK [ran] [tree 28b2e419dd79] [world c30dcdb9a4] (2026-11-22T12:46:31Z)
- (step 3) `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_board` → exit 0 · Ran 104 tests in 6.7s (25 jobs, 16 at a time; slowest: BoardVerbs.test_release_check_runs_doctor_and_demo_in_a_temporary_home 6s, BoardPostureBench.test_a_duel_skips_court_cases_and_runs_each_case_n_times_in_parallel 6s, BoardExport.test_lessons_export_one_rule_file_per_task_scoped_to_its_files 6s; cpu 36.2 s) / OK [ran] [tree 28b2e419dd79] [world c30dcdb9a4] (2026-11-22T12:46:31Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 131f32bf4)` → as recorded before the merge, after lane tip 131f32bf4 [tree 28b2e419dd79] (2026-11-22T12:46:31Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 131f32bf4)` → as recorded before the merge, after lane tip 131f32bf4 [tree 28b2e419dd79] (2026-11-22T12:46:31Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 131f32bf4)` → as recorded before the merge, after lane tip 131f32bf4 [tree 28b2e419dd79] (2026-11-22T12:46:31Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 131f32bf4)` → as recorded before the merge, after lane tip 131f32bf4 [tree 28b2e419dd79] (2026-11-22T12:46:31Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 131f32bf4)` → as recorded before the merge, after lane tip 131f32bf4 [tree 28b2e419dd79] (2026-11-22T12:46:31Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 131f32bf4)` → as recorded before the merge, after lane tip 131f32bf4 [tree 28b2e419dd79] (2026-11-22T12:46:31Z)
## Log
- 2026-11-22T11:17:48Z created
- 2026-11-22T11:18:01Z set priority=urgent
- 2026-11-22T11:18:07Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5820.builder.md
- 2026-11-22T11:18:26Z focused
- 2026-11-22T11:18:26Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-22T11:27:17Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-22T12:46:14Z merged worktree-agent-af3936f2a63949a9c in merge train
- 2026-11-22T12:46:37Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T12:46:41Z done
- 2026-11-22T12:46:41Z land: close commit pending
- 2026-11-22T12:46:49Z committed 763373c9f (1 file)
- 2026-11-22T12:46:50Z land: close committed
- 2026-11-22T12:46:50Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-af3936f2a63949a9c
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4951 [FIX M, done, 3 steps] A Rust lane that sets CARGO_TARGET_DIR to its own worktree builds a second copy beside… — lesson: A setting written where git won't ignore …
- T-5591 [PERFORMANCE M, done, 3 steps] Sampo pulse: one call shows load, disk, builders, lane land/train/verify/check/finish… — lesson: A long verb that registers itself …
- T-5793 [FIX M, active, 4 steps] A land wedged for an hour after its restart: train 1 (T-5724) began at 02:22:27 and never ended; the main thread sat in a futex wait, two…
- decision 2026-11-08: [costly] Parked T-3926 at a one-way, ambiguous step: implement sampo safe / safe off (cli verb reusing serve.panic_stop and c.set_panic; land/train …
## Close fields
CHANGELOG: Sampo pulse and the Board report a train as running while it holds the train lock, so a train inside a lane land shows as running (T-5820)
TITLE: Board: a train counts as running while it holds the train lock (T-5820)
LESSON: A process name is a weak fact for a long job that runs inside another verb: read the lock the job holds, and treat a hand close's own mark as the one exception
NUMBERS: none: a display flag, pinned by unit tests rather than a measured metric
DOCS: none: no doc names the Board's running flag
## Measurements
none: a display flag, pinned by unit tests rather than a measured metric
## Lessons
- A process name is a weak fact for a long job that runs inside another verb: read the lock the job holds, and treat a hand close's own mark as the one exception
## Plan gaps
- failed first: step 1 Red test in test_board: a held train lock reads running, a free lock or a closing mark reads not ru…
- failed first: step 3 Run test_board and test_pulse
## Files touched
- plugin/tests/test_board.py
- plugin/lib/sampo/board.py
