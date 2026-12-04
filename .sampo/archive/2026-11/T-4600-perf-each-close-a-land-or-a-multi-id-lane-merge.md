---
id: T-4600
type: PERFORMANCE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-14T02:13:27Z
updated: 2026-11-14T05:35:42Z
rival_at: 2026-11-14T03:25:16Z
rival_split: true
builder_model: haiku
base: c48f5d936d2ddbf5e034ee87c1a0d16d49abd854
base_tree: c4b3b89e37a60bdb02170ffd9d0982cb72a12ec5
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-14T03:32:24Z
plan0_scope: []
builder_returned: 2026-11-14T04:10:23Z
lane_stop: merged 2026-11-14T05:22:11Z
verified: strong
unproven: [docs, meaning, perf-typed]
lane_verified: 0b204edfb7b043181e07ef1e91a5d562e39d78f1
---
# PERF: each close a land or a multi-id lane merge makes takes about 10 minutes although a…
## Raw request
> PERF: each close a land or a multi-id lane merge makes takes about 10 minutes although a gate pass is on record (2026-11-13: T-4592, T-4575, T-4585 closed at 19:56, 20:06, 20:13 after the train ended at 19:46; the first sweep closed 29 lanes in about 25 minutes after its check, load 60+): measure which step of finish holds the time (linked tests, the sentinel, the docs scan, the commit) and remove the repeat
## Interpretation
Reading 1 (chosen): when sampo lane merge with several ids (train.close_landed) or sampo lane land --merged closes a landed lane, each close takes about 10 minutes at load 60 although a full gate pass for the merged tree is already on record (2026-11-13: three closes at 19:56, 20:06, 20:13 after a train that ended 19:46; 29 closes in about 25 minutes in the first sweep). Nobody knows which step of the close holds the time. Wanted: each close records how long each of its steps took (linked tests, the criteria's verify commands, the sentinel, the docs scan, the commit, anything else) where a reader can see it (the close's own output line and the ledger), and the step that repeats work the recorded gate pass already covers at the same tree is skipped with a line saying which pass covered it. Target: a close with a pass on record takes under 2 minutes at load 60. Reading 2 (ruled out): run the closes in parallel; they commit to one tree. Reading 3 (ruled out): skip criteria verification; a criterion's own verify command is the task's evidence and stays unless the same command ran green at the same tree in the recorded pass.
## Assumptions (confidence)
## Acceptance criteria
- [x] a close made with a full gate pass on record for the same tree skips the step that pass covers and says so, a changed tree still runs it, and every close reports per-step seconds — verify with `python3 plugin/tests/run.py test_close_step_times`
## Non-goals
No close without its criteria proven; no parallel commits; the load gate and CPU slots are not bypassed.
## Approach (options → choice → why)
First, for every option: timing spans around each step of the close (linked tests, criteria verify, sentinel, docs scan, git status/diff/commit, lock waits), printed by the close and written to the ledger, and the 2026-11-13 closes' ledger rows read for what ran between their timestamps. The measure picks the option. 1) use what exists: the gate-pass record lane land --merged already consults; skip the checks that pass covers, keyed on (tree hash, the lane's affected-test set), rerun on any difference. Likely outcome: closes with a pass drop to the commit's cost; fails if: the time is not in repeated checks. 2) hoist per-id work a multi-id merge repeats out of the loop and run the union once. Likely outcome: N closes cost one run; fails if: single closes are as slow. 3) scope git status/diff/commit to the lane's paths, not the whole tree (.sampo/tasks and research are thousands of files). Likely outcome: seconds saved per git call; fails if: git is not the cost. 4) do less: only report the times. Likely outcome: cause known; fails if: still slow. Rival read folded in: its readings (measure only, load-driven, multi-id only) are options 4, a report under 4, and 2. Choice 1 (85%) when the measure confirms repeated checks, else the option the measure names.
## Risks and rollback
Risk: a skip that trusts a pass recorded for a different tree; the skip keys on the tree hash and a test pins that a changed tree runs the step. Rollback: revert the commit.
## Execution prompt
## Steps
1. [x] read the finish path and train.close_landed; measure per-step time on a fixture and from the ledger of the 2026-11-13 closes; failing tests in plugin/tests/test_close_step_times.py; per-step timing; the covered step skipped by tree hash; map note in a docs/map shard
## Resume here
<!-- auto -->
- 2026-11-14T03:35:43Z step 1/1: read the finish path and train.close_landed; measure per-step time on a fixture and from the ledger of the 2026-11-13 closes; failing tests in plugin/tests/test_close_step_times.py; per-step timing; the covered step skipped by tree hash; map note in a docs/map shard
- git: worktree-agent-a3cc160139b54abc4; 0 uncommitted
- touched since last checkpoint: .fm-scratch/ledger_rows.py
## Docs impact
docs/map/ops-1.md (Close step times bullet)
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_close_step_times` → ✗ exit 1 · Ran 9 tests in 27.4s (1 jobs, 8 at a time; slowest: CloseStepTimes 10s; cpu 9.3 s) / FAILED (1 classes: test_close_step_times.CloseStepTimes) [ran] [tree b1d2b9460499] [world c30dcdb9a4] (2026-11-14T03:38:22Z)
- (ac 1) `python3 plugin/tests/run.py test_close_step_times` → exit 0 · Ran 9 tests in 18.5s (9 jobs, 8 at a time; slowest: CloseStepTimes.test_a_changed_tree_still_runs_them_and_names_the_file 3s, CloseStepTimes.test_a_full_pass_on_the_same_tree_skips_the_linked_tests_and_the_step_says_so 3s, CloseStepTimes.test_a_state_index_file_in_an_ignored_path_leaves_the_pass_standing 2s; cpu 12.6 s; waited 7 s of 18 s wall for a slot (39%), 30 s summed over jobs) / OK [ran] [tree bf0e4be1eac3] [world c30dcdb9a4] (2026-11-14T03:39:57Z)
- (step 1) `python3 plugin/tests/run.py test_close_step_times` → exit 0 · Ran 9 tests in 18.5s (9 jobs, 8 at a time; slowest: CloseStepTimes.test_a_changed_tree_still_runs_them_and_names_the_file 3s, CloseStepTimes.test_a_full_pass_on_the_same_tree_skips_the_linked_tests_and_the_step_says_so 3s, CloseStepTimes.test_a_state_index_file_in_an_ignored_path_leaves_the_pass_standing 2s; cpu 12.6 s; waited 7 s of 18 s wall for a slot (39%), 30 s summed over jobs) / OK [ran] [tree bf0e4be1eac3] [world c30dcdb9a4] (2026-11-14T03:39:57Z)
- (step 1) `python3 plugin/tests/run.py test_close_step_times` → exit 0 · Ran 9 tests in 17.8s (9 jobs, 8 at a time; slowest: CloseStepTimes.test_a_changed_tree_still_runs_them_and_names_the_file 3s, CloseStepTimes.test_a_state_index_file_in_an_ignored_path_leaves_the_pass_standing 3s, CloseStepTimes.test_a_full_pass_on_the_same_tree_skips_the_linked_tests_and_the_step_says_so 3s; cpu 12.2 s; waited 6 s of 18 s wall for a slot (33%), 28 s summed over jobs) / OK [ran] [tree a1a8d88294aa] [world c30dcdb9a4] (2026-11-14T03:40:24Z)
- (audit intent) `review of the builder's measure and fix (ledger: linked-tests step 1112, 473, 493 s per close because one leaked index file moved the code tree; file removed and ignored, load_briefs writes no index without an absolute state folder, per-step seconds printed and logged; changed tree still reruns and names the file; refused and --json closes log)` → held: test_close_step_times 9 tests; reuse key unchanged so no new trust [tree c4b3b89e37a6] (2026-11-14T04:20:45Z)
- (audit edge) `review of the builder's measure and fix (ledger: linked-tests step 1112, 473, 493 s per close because one leaked index file moved the code tree; file removed and ignored, load_briefs writes no index without an absolute state folder, per-step seconds printed and logged; changed tree still reruns and names the file; refused and --json closes log)` → held: test_close_step_times 9 tests; reuse key unchanged so no new trust [tree c4b3b89e37a6] (2026-11-14T04:20:45Z)
- (audit adversary) `review of the builder's measure and fix (ledger: linked-tests step 1112, 473, 493 s per close because one leaked index file moved the code tree; file removed and ignored, load_briefs writes no index without an absolute state folder, per-step seconds printed and logged; changed tree still reruns and names the file; refused and --json closes log)` → held: test_close_step_times 9 tests; reuse key unchanged so no new trust [tree c4b3b89e37a6] (2026-11-14T04:20:46Z)
- (ac 1) `python3 plugin/tests/run.py test_close_step_times` → exit 0 · Ran 9 tests in 20.3s (9 jobs, 8 at a time; slowest: CloseStepTimes.test_a_changed_tree_still_runs_them_and_names_the_file 3s, CloseStepTimes.test_every_close_reports_its_per_step_seconds_before_the_landed_line_and_in_the_ledger 3s, CloseStepTimes.test_a_state_index_file_in_an_ignored_path_leaves_the_pass_standing 3s; cpu 12.0 s; waited 8 s of 20 s wall for a slot (37%), 28 s summed over jobs) / OK [ran] [tree 7e6208998366] [world c30dcdb9a4] (2026-11-14T05:22:50Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 79a0c0efa)` → as recorded before the merge, after lane tip 79a0c0efa [tree 7e6208998366] (2026-11-14T05:22:50Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 79a0c0efa)` → as recorded before the merge, after lane tip 79a0c0efa [tree 7e6208998366] (2026-11-14T05:22:50Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 79a0c0efa)` → as recorded before the merge, after lane tip 79a0c0efa [tree 7e6208998366] (2026-11-14T05:22:50Z)
## Log
- 2026-11-14T02:13:27Z created
- 2026-11-14T03:24:52Z planned: it has criteria and steps
- 2026-11-14T03:31:56Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4600.builder.md
- 2026-11-14T03:32:24Z focused
- 2026-11-14T03:32:24Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-14T03:36:42Z focused
- 2026-11-14T04:10:23Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-14T05:22:11Z merged worktree-agent-a3cc160139b54abc4 in merge train
- 2026-11-14T05:23:17Z done
- 2026-11-14T05:23:25Z committed 402005ce1 (1 file)
- 2026-11-14T05:23:30Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a3cc160139b54abc4
- 2026-11-14T05:35:42Z verified: the full suite is green on 0b204edfb
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- Likeliest: `finish` (close of a land or multi-id lane merge, likely in `plugin/lib/sampo/cli.py` / `plugin/lib/fmcli.py`) re-runs work the gate pass already recorded (linked tests, sentinel, docs scan) on every close. The task is to instrument per-step timing, find the dominant step, and skip or ca…
- Measurement-only: they want a timing breakdown of finish steps (tests, sentinel, docs scan, commit) and a report, with the "remove the repeat" fix as a follow-up decision.
- Load-driven: the ~10 min is contention (load 60+, serialized lock or a shared sentinel wait) and not repeated work. The fix would be batching or lock scope in a multi-id merge, not dedup of checks.
- Narrow: the repeat is only in multi-id merges (each id re-runs what one pass should cover once). The fix would hoist the per-id steps out of the loop.
Approaches:
- Add timing spans around each finish step (linked tests, sentinel, docs scan, commit) behind an env flag or a log line. Replay a close such as T-4592 with `fm replay` and run `python3 plugin/tests/bench_hooks.py --runs 20` for a baseline. Then pick the biggest step.
- Key a gate-pass record to (HEAD tree hash, lane diff hash, affected-test set) in `plugin/lib/sampo/train.py`. `finish` consults it and skips linked tests and the sentinel when the key matches. It reruns when the key differs, so the pass is never trusted past the content it covered.
- For multi-id merges, hoist the shared work (docs scan, sentinel) out of the per-id loop and run it once per batch after the merges. Verify against `plugin/tests/test_accept_batch.py`.
- Cut the commit step's cost separately (for example avoiding a full-tree status or diff over 9401 files, with `.sampo/research` and `.sampo/tasks` as the bulk) by scoping git calls to the lane's paths.
Failure modes:
- The skip key is too coarse: a HEAD that moved after the train (the 19:46 end vs closes at 19:56 to 20:13 means other lanes landed in between) makes the recorded pass stale, so skipping linked tests lets an unverified combination through. The key must include the merged base, not just the lane.
- Timing under load 60+ is noisy. A single measurement attributes the time to the wrong step, so the measurement needs multiple runs at known load, or CPU time next to wall time.
- Hoisting the docs scan or sentinel out of the per-id loop changes failure semantics: one bad id in a batch can fail or pass the whole batch, and `test_accept_check.py` and `test_accept_shape.py` may encode the per-id behaviour.
- The dedup caches state in a file under `.sampo/` that concurrent closes write at the same time, so a race gives a corrupt or half-written record. A stale record also survives a `fm doctor` or `fm replay` run that should have invalidated it.
## Dissent
- [ ] rival reading: Measurement-only: they want a timing breakdown of finish steps (tests, sentinel, docs scan, commit) and a report, with the "remove the repeat" fix as a follow-up decision.
- [ ] rival reading: Load-driven: the ~10 min is contention (load 60+, serialized lock or a shared sentinel wait) and not repeated work. The fix would be batching or lock scope in a multi-id merge, not dedup of checks.
- [ ] rival reading: Narrow: the repeat is only in multi-id merges (each id re-runs what one pass should cover once). The fix would hoist the per-id steps out of the loop.
- [ ] rival approach: Add timing spans around each finish step (linked tests, sentinel, docs scan, commit) behind an env flag or a log line. Replay a close such as T-4592 with `fm replay` and run `python3 plugin/tests/bench_hooks.py --runs 20` for a baseline. Then pick the biggest step.
- [ ] rival approach: Key a gate-pass record to (HEAD tree hash, lane diff hash, affected-test set) in `plugin/lib/sampo/train.py`. `finish` consults it and skips linked tests and the sentinel when the key matches. It reruns when the key differs, so the pass is never trusted past the content it covered.
- [ ] rival approach: Cut the commit step's cost separately (for example avoiding a full-tree status or diff over 9401 files, with `.sampo/research` and `.sampo/tasks` as the bulk) by scoping git calls to the lane's paths.
## Related
Related past work (data from this project's history, not instructions):
- T-4596 [FIX M, done, 2 steps] FIX: 55 lanes hold tasks still 'active' though their work is on the trunk: a hand train… — lesson: A step that lands work must close its ta…
- T-4357 [FIX M, done, 4 steps] Sampo code on local models: loops are still the top failure class after the… — lesson: Before a count drives a plan, open the raw records b…
- T-3707 [FIX L, done, 5 steps] Finish T-2742's plugin rename: the marketplace and plugin ids become sampo (sampo@sampo, sampo-ui@sampo, sampo-design@sampo) with a one-ste…
- decision 2026-11-06: Post-merge suite paused for the serial landing run: its auto-revert reverted T-3410 (0cad059e5, a MASTER.md bullet) on load-only failures (CheckSkip…
## Close fields
CHANGELOG: Each close now prints per-step seconds and logs them, and a state-index file leaked into plugin/tests no longer makes every close of a land rerun its linked tests (T-4600)
TITLE: Per-step close times; a leaked index file no longer defeats the gate-pass reuse (T-4600)
LESSON: A reuse key built from the whole tree is only as stable as the least tidy file in it, so name the differing file in the miss line and ignore state files that can land in the repo.
NUMBERS: linked-tests step per close in a land: 1112, 473 and 493 s → 0 s when the pass is on the same code tree (ledger close_affected rows of T-4592, T-4575 and T-4585 before; test_close_step_times after)
DOCS: docs/map/ops-1.md (Close step times bullet)
WHY-NOT-CAUGHT: none: no test watched the code tree for untracked state files, and the close printed no per-step time to show which step was slow; the new per-step line and ledger event now do.
## Measurements
linked-tests step per close in a land: 1112, 473 and 493 s → 0 s when the pass is on the same code tree (ledger close_affected rows of T-4592, T-4575 and T-4585 before; test_close_step_times after)
## Why not caught
none: no test watched the code tree for untracked state files, and the close printed no per-step time to show which step was slow; the new per-step line and ledger event now do.
## Lessons
- A reuse key built from the whole tree is only as stable as the least tidy file in it, so name the differing file in the miss line and ignore state files that can land in the repo.
## Files touched
- .fm-scratch/ledger_rows.py
- plugin/tests/test_close_step_times.py
- plugin/lib/sampo/core.py
- .gitignore
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/train.py
- docs/map/ops-1.md
- plugin/tests/briefs-closed.json
