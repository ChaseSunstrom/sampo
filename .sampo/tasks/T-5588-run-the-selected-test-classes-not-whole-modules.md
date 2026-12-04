---
id: T-5588
type: PERFORMANCE
tier: M
status: done
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-22T06:05:07Z
updated: 2026-11-22T20:29:53Z
base_note: Calibration: this plan states Choice 70% where PERFORMANCE M closes (123) held on the first finish 95% of the time: 25 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
rival_at: 2026-11-22T06:06:44Z
rival_split: true
builder_model: sonnet
base: 1ce75892a9b9d77405c96702792a1b08b0813156
base_tree: 61dcd1fdca7758ec0f790ac7efbca80060bb5351
predict_minutes: 44
predict_attempts: 1
plan0_at: 2026-11-22T06:08:38Z
plan0_scope: []
review_tree: 53696f9c1f4e
changes_asked: a393bcc33425424a4
changes_asked_at: 2026-11-22T06:44:37Z
changes_asked_tree: 406ec84ddb34
reviewed_tip: f79abbc98b625ed2aeb29c966a09ab2e608ca621
accepted_at: 1795346995.1
lane_stop_tip: 653c15741c016c83d2c07c94f26d816c34351d8f
recoveries: [merge_conflict@2026-11-22T10:58:31Z]
pilot_for: 2026-11-22T11:29:14Z
builder_returned: 2026-11-22T11:29:14Z
lane_stop: merged 2026-11-22T12:46:14Z
ptier: normal
ptier_why: claimed M; 10 files; 360 changed lines; no linked test for plugin/lib/sampo/cli.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/map.py
verified: strong
unproven: [docs, meaning, perf-typed]
---
# Run the selected test classes, not whole modules, and keep the result cache; lane runs skip the 10% resample of cache hits (T-5570 lever C)
## Raw request
> the user 2026-11-22: tests in seconds. Selection returns modules (map.py:631-634) and run.py runs every class in each (run.py:2481); -k disables the cache; SAMPLE=0.1 reruns 10% of hits (run.py:1100, 3304-3334).
## Interpretation
Reading 1 (chosen): run only the selected classes inside a module, with the cache on. Reading 2 (ruled out): per-test selection - more jobs and bookkeeping for little gain.
## Assumptions (confidence)
## Acceptance criteria
- [x] run.py given file::Class ids runs only those classes and still reads and writes the cache — verify with `python3 plugin/tests/run.py test_run`
- [x] sampo check --affected passes class ids when the selection knows them; a lane run does not resample cache hits, the full gate does — verify with `python3 plugin/tests/run.py test_run test_affected_symbols`
## Non-goals
Context, not criteria: 'the user 2026-11-22: tests in seconds.' is the epic T-5570's target; '-k disables the cache;' and 'SAMPLE=0.1 reruns 10% of hits (run.py:1100, 3304-3334).' are what criterion 1 and 2 change.
## Approach (options → choice → why)
1) selection returns file::Class ids and run.py runs only those with the cache on - fails if: class setup shares module state. 2) use what exists: run.py's -k path and per-class jobs (it already schedules per class); make the id filter not disable the cache - fails if: -k semantics change for users. 3) do less: keep modules, skip cached classes harder - fails if: still schedules a job per module. Choice 1 built on 2's per-class jobs (70%); the full gate keeps modules and the resample.
## Risks and rollback
## Execution prompt
## Steps
1. [x] failing tests for class-id runs with the cache on
2. [x] selection to class ids (map.py ran_tests, cli.py affected ~7928-8041); run.py honours them
3. [x] no resample for lane runs; docs
## Resume here
<!-- auto -->
- 2026-11-22T11:20:53Z step 1/3: failing tests for class-id runs with the cache on
- git: worktree-agent-a251b44071a12ff7c; 0 uncommitted
- touched since last checkpoint: docs/map/ops-1.md
## Docs impact
docs/map/ops-1.md
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_run_cache test_affected_symbols -k ClassIds -k class_id -k run_cache_only -k never_resamples -k run_py_names_template` → ✗ exit 1 · Ran 9 tests in 6.6s (4 jobs, 16 at a time; slowest: ClassIds 2s, AffectedSymbols.test_a_class_id_stays_a_module_when_anything_else_chose_it_or_a_class_has_no_record 1s, AffectedSymbols.test_only_a_run_py_names_template_gets_class_ids 1s; cpu 3.8 s) / FAILED (2 classes: test_run_cache.ClassIds, test_run_cache.Main) [ran] [tree f07071da7be7] [world c30dcdb9a4] (2026-11-22T06:15:33Z)
- (step 2) `python3 plugin/tests/run.py test_run_cache test_affected_symbols` → exit 0 · Ran 45 tests in 41.9s (3 jobs, 16 at a time; slowest: Recorder 7s, EndToEnd 4s, ClassIds 2s; cpu 26.3 s; waited 16 s of 42 s wall for a slot (37%), 26 s summed over jobs); 99 more green in the cache / OK [ran] [tree 51aae219d8ce] [world c30dcdb9a4] (2026-11-22T06:27:30Z)
- (step 3) `python3 plugin/tests/run.py test_run_cache test_affected_symbols -k lane_run_never_resamples` → ✗ exit 1 · run.py: no test matches test_affected_symbols with -k lane_run_never_resamples [ran] [tree 406ec84ddb34] [world c30dcdb9a4] (2026-11-22T06:33:46Z)
- (step 3) `python3 plugin/tests/run.py test_run_cache -k lane_run_never_resamples` → exit 0 · Ran 1 tests in 15.4s (1 jobs, 16 at a time; slowest: Main 1s; cpu 1.4 s; waited 13 s of 15 s wall for a slot (87%), 13 s summed over jobs) / OK [ran] [tree 406ec84ddb34] [world c30dcdb9a4] (2026-11-22T06:34:04Z)
- (step 3) `python3 plugin/tests/run.py test_run_cache test_affected_symbols test_close_reuse_row` → exit 0 · Ran 0 tests in 13.3s (0 jobs, 16 at a time; slowest: ; cpu 10.2 s); 167 more green in the cache / OK [ran] [tree 0fe94c719c79] [world c30dcdb9a4] (2026-11-22T07:03:54Z)
- (audit intent) `read the brief's criteria against the lane's final diff` → class-level selection for lane checks [tree 1fb83b50bc2b] (2026-11-22T07:11:08Z)
- (audit adversary) `checked the reviewer's HIGH/MED findings against the final commit` → stale classes kept in the id list; module fallback for unclassifiable [tree 1fb83b50bc2b] (2026-11-22T07:11:08Z)
- (audit edge) `walked the tests for empty, oversized and odd inputs` → 1-in-20 resample of cached classes; skipped classes named on stderr [tree 1fb83b50bc2b] (2026-11-22T07:11:08Z)
- (audit operator) `read the output and refusals a user sees` → narrowed rows never credit a whole module [tree 1fb83b50bc2b] (2026-11-22T07:11:08Z)
- (audit maintainer) `read the touched functions for clarity and shared helpers` → known keyed by relative path; run.py usage documents FILE::Class [tree 1fb83b50bc2b] (2026-11-22T07:11:09Z)
- (step 1) `python3 plugin/tests/run.py test_affected_symbols -k test_a_module_the_cache_selected` → ✗ exit 1 · Ran 1 tests in 2.9s (1 jobs, 16 at a time; slowest: AffectedSymbols 1s; cpu 1.5 s) / FAILED (1 classes: test_affected_symbols.AffectedSymbols) [ran] [tree d23282e85429] [world c30dcdb9a4] (2026-11-22T11:08:25Z)
- (step 2) `python3 plugin/tests/run.py test_affected_symbols` → exit 0 · Ran 40 tests in 30.7s (40 jobs, 16 at a time; slowest: AffectedSymbols.test_why_names_each_source_and_the_changed_parts_that_reached_the_most_classes 1s, AffectedSymbols.test_a_runner_that_does_not_say_it_takes_class_ids_gets_module_names 1s, AffectedSymbols.test_a_module_with_more_classes_than_the_cap_runs_whole 1s; cpu 31.6 s; waited 16 s of 31 s wall for a slot (51%), 160 s summed over jobs) / OK [ran] [tree 5d4b30e9ba0f] [world c30dcdb9a4] (2026-11-22T11:10:58Z)
- (step 3) `python3 plugin/tests/run.py test_run test_run_cache -k test_a_class_id -k test_a_missing_class -k test_a_linked_worktree -k test_the_sample_rate -k test_a_lane_run -k test_a_named_rerun` → exit 0 · Ran 8 tests in 2.8s (2 jobs, 16 at a time; slowest: Main 1s, Args 0s; cpu 1.9 s) / OK [ran] [tree 53696f9c1f4e] [world c30dcdb9a4] (2026-11-22T11:11:22Z)
- (ac 1) `python3 plugin/tests/run.py test_run test_run_cache test_left_out 2>&1 | tail -25` → exit 0 · Ran 467 tests in 61.3s (208 jobs, 16 at a time; slowest: StageBench.test_a_one_line_command_beside_a_test_run_is_under_a_second_at_p99 35s, PerTestJobs.test_a_killed_class_is_timed_and_split_next_run 19s, UnknownNames.test_a_name_whose_tests_a_k_filters_out_names_the_k 13s; cpu 380.6 s; waited 37 s of 61 s wall for a slot (60%), 79 s summed over jobs); 7 more green in the cache / OK [ran] [tree 5389b6bcb5e2] [world c30dcdb9a4] (2026-11-22T11:25:22Z)
- (step 1) `python3 plugin/tests/run.py test_run test_run_cache test_left_out test_affected_symbols test_check_progress` → exit 0 · Ran 73 tests in 43.2s (57 jobs, 16 at a time; slowest: StageBench.test_a_one_line_command_beside_a_test_run_is_under_a_second_at_p99 29s, Looking 8s, StageBench.test_the_bench_counts_only_calls_made_while_the_test_run_lived 7s; cpu 252.9 s; waited 8 s of 43 s wall for a slot (19%), 32 s summed over jobs); 453 more green in the cache / OK [ran] [tree 5389b6bcb5e2] [world c30dcdb9a4] (2026-11-22T11:26:07Z)
- (ac 1) `python3 plugin/tests/run.py test_docs test_left_out test_rename_aliases test_rename_scan test_run test_fast_equiv 2>&1 | tail -8` → exit 0 · Ran 195 tests in 80.3s (139 jobs, 16 at a time; slowest: Installer.test_status_names_each_way_an_install_goes_stale 56s, Outward.test_schedulers_and_guarded_tools_defer 48s, StageBench.test_a_one_line_command_beside_a_test_run_is_under_a_second_at_p99 45s; cpu 508.0 s; waited 51 s of 80 s wall for a slot (63%), 104 s summed over jobs); 577 more green in the cache / OK [ran] [tree 5389b6bcb5e2] [world c30dcdb9a4] (2026-11-22T11:29:00Z)
- (audit intent) `read both passes and an fm-reviewer report; run, run_cache, affected_symbols, check_progress and shape modules green` → pass: run.py takes module::Class with the cache on; --affected narrows to cache-seen classes; lane runs skip the resample [tree 5389b6bcb5e2] (2026-11-22T11:29:53Z)
- (audit adversary) `fm-reviewer adversary lens plus round-1 fixes; read _builds_classes_dynamically` → pass: nested, globals(), 3-arg type() and load_tests keep the module whole; ids validated with isidentifier, no shell sink [tree 5389b6bcb5e2] (2026-11-22T11:29:53Z)
- (audit edge) `checked estimate and sized_limit with class ids` → pass: _estimate accepts ::, estimate normalises mod::A and mod.A.; tests for each form [tree 5389b6bcb5e2] (2026-11-22T11:29:53Z)
- (audit operator) `checked lane detection and the backstop` → pass: in_lane compares git-dir with git-common-dir (real-git test incl. separate git dir); post-merge full verify still resamples [tree 5389b6bcb5e2] (2026-11-22T11:29:54Z)
- (audit maintainer) `read CLASS_IDS_MAX and the CLASS_IDS probe` → pass: 40-class cap explained; imported TestCase classes remain a known gap the full verify covers [tree 5389b6bcb5e2] (2026-11-22T11:29:54Z)
- (ac 1) `python3 plugin/tests/run.py test_run` → exit 0 · Ran 153 tests in 50.9s (98 jobs, 16 at a time; slowest: StageBench.test_a_one_line_command_beside_a_test_run_is_under_a_second_at_p99 30s, Looking 11s, Selection 7s; cpu 326.8 s; waited 15 s of 51 s wall for a slot (29%), 49 s summed over jobs; left free slots to others: fair share 4 s of 51 s wall); 319 more green in the cache / OK [ran] [tree 24b315c9de27] [world c30dcdb9a4] (2026-11-22T18:14:40Z)
- (ac 2) `python3 plugin/tests/run.py test_run test_affected_symbols` → exit 0 · Ran 177 tests in 101.9s (148 jobs, 16 at a time; slowest: StageBench.test_a_one_line_command_beside_a_test_run_is_under_a_second_at_p99 31s, Looking 9s, State 6s; cpu 300.4 s; waited 63 s of 102 s wall for a slot (62%), 853 s summed over jobs; left free slots to others: fair share 5 s of 102 s wall); 248 more green in the cache; joined 14 (93 tests green in a run beside this one) / OK [ran] [tree 24b315c9de27] [world c30dcdb9a4] (2026-11-22T18:14:40Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip f79abbc98)` → as recorded before the merge, after lane tip f79abbc98 [tree 24b315c9de27] (2026-11-22T18:14:40Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip f79abbc98)` → as recorded before the merge, after lane tip f79abbc98 [tree 24b315c9de27] (2026-11-22T18:14:40Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip f79abbc98)` → as recorded before the merge, after lane tip f79abbc98 [tree 24b315c9de27] (2026-11-22T18:14:40Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip f79abbc98)` → as recorded before the merge, after lane tip f79abbc98 [tree 24b315c9de27] (2026-11-22T18:14:40Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip f79abbc98)` → as recorded before the merge, after lane tip f79abbc98 [tree 24b315c9de27] (2026-11-22T18:14:40Z)
## Log
- 2026-11-22T06:05:07Z created
- 2026-11-22T06:08:16Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5588.builder.md
- 2026-11-22T06:08:38Z focused
- 2026-11-22T06:08:38Z predicted from its closes: 44 min, 1 attempt(s)
- 2026-11-22T06:38:53Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-22T07:10:20Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-22T08:22:20Z land: parked: conflicts with foreman/build: plugin/lib/sampo/map.py
- 2026-11-22T10:58:31Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-a5def53716c92e7cc removed, work kept on worktree-agent-a5def53716c92e7cc — recovery 1 of 2: merge conflict
- 2026-11-22T11:00:24Z set priority=urgent
- 2026-11-22T11:00:28Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5588.builder.md
- 2026-11-22T11:00:46Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-a251b44071a12ff7c: its start point is now this checkout's (was 6e115d0b1); work done in the other is not in this diff
- 2026-11-22T11:00:46Z focused
- 2026-11-22T11:00:49Z builder agent a251b44071a12ff7c
- 2026-11-22T11:15:17Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-22T11:29:14Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-22T12:46:14Z merged worktree-agent-a251b44071a12ff7c in merge train
- 2026-11-22T18:15:00Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T18:15:10Z done
- 2026-11-22T18:15:10Z land: close commit pending
- 2026-11-22T20:29:51Z committed 22c6a86bd (1 file)
- 2026-11-22T20:29:53Z land: close committed
- 2026-11-22T20:29:53Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a251b44071a12ff7c
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- Likeliest: make `plugin/tests/run.py` finish in seconds for the changed-files loop by narrowing selection from module granularity to class/test granularity. `map.py:631-634` returns modules, and `run.py:2481` then runs every class in each one, so a one-line edit pulls in a whole module.
- The cache is the problem: `-k` disables it (so filtered runs are always cold), and `SAMPLE=0.1` re-runs 10% of cache hits (`run.py:1100`, `3304-3334`). The fix would make `-k` and the sampling cheap, or let them coexist with the cache, rather than change selection.
- Wall-clock reduction by parallelism or sharding in `run.py` (process pool across modules/classes) while leaving selection and cache semantics untouched.
- Narrower scope: only the pre-commit or hook path should hit the seconds target (e.g. via `plugin/tests/bench_hooks.py --runs 20`), not the full `run.py` gate.
Approaches:
- Extend the map in `map.py:631-634` to return `(module, class)` pairs, from the existing test→source edges, and teach `run.py:2481` to run only those classes. Fall back to the whole module when the map has no class-level data.
- Rework the cache key in `run.py` around `-k`, so a filtered run caches per-test results keyed by the test id plus the source hashes it depends on. `-k` then reads and writes the cache instead of bypassing it, and `SAMPLE` re-verification stays on the hit path (`run.py:1100`).
- Make the `SAMPLE=0.1` re-run (`run.py:3304-3334`) opt-in or off by default for the fast loop, and keep it on in the full gate and CI. This is the cheapest change, but it trades away the cache's safety check.
- Add a parallel executor around the loop at `run.py:2481`, with per-class isolation (separate temp dirs and ports). Do this last, because it is only worth it once selection is already tight.
Failure modes:
- Class-level selection misses cross-class fixtures or module-level setup in `plugin/tests/test_accept_*.py`, which all map to `plugin/lib/sampo/train.py`. A class that depends on state set up by another class would then pass or fail depending on whether it runs alone.
- A cache that is correct for unfiltered runs but wrong for `-k` returns stale passes when the key omits the `-k` expression, the source hashes or the fixture files (`plugin/tests/fixtures/instruments/repo/app.py`). This silently hides regressions, and `SAMPLE` only catches about 10% of them.
- The map is rebuilt whenever HEAD moves, so class-level edges can lag behind uncommitted edits. A dirty working tree then selects nothing, or the wrong class, so the "seconds" loop goes green without running the relevant tests.
- Parallelism in `run.py` interacts with the cache writes at `run.py:1100` and `3304-3334` (races on the cache file) and with the non-Python gates such as `mods/foreman-ui` (the `claude plugin test` path), which the Python-level selection does not cover at all.
## Dissent
- [x] rival reading: Likeliest: make `plugin/tests/run.py` finish in seconds for the changed-files loop by narrowing selection from module granularity to class/test granularity. `map.py:631-634` returns modules, and `run.py:2481` then runs every class in each one, so a one-line edit pulls in a whole module. — answered: adopted: the plan's reading
- [x] rival reading: The cache is the problem: `-k` disables it (so filtered runs are always cold), and `SAMPLE=0.1` re-runs 10% of cache hits (`run.py:1100`, `3304-3334`). The fix would make `-k` and the sampling cheap, or let them coexist with the cache, rather than change selection. — answered: adopted: criterion 2 drops the resample for lane runs and the id filter keeps the cache
- [x] rival reading: Wall-clock reduction by parallelism or sharding in `run.py` (process pool across modules/classes) while leaving selection and cache semantics untouched. — answered: rejected: run.py already runs per-class jobs in parallel; the wait is for slots (T-5589)
- [x] rival reading: Narrower scope: only the pre-commit or hook path should hit the seconds target (e.g. via `plugin/tests/bench_hooks.py --runs 20`), not the full `run.py` gate. — answered: rejected: lane criteria and accept runs are the target, not only hooks
- [x] rival approach: Extend the map in `map.py:631-634` to return `(module, class)` pairs, from the existing test→source edges, and teach `run.py:2481` to run only those classes. Fall back to the whole module when the map has no class-level data. — answered: adopted: (module, class) pairs with a whole-module fallback
- [x] rival approach: Rework the cache key in `run.py` around `-k`, so a filtered run caches per-test results keyed by the test id plus the source hashes it depends on. `-k` then reads and writes the cache instead of bypassing it, and `SAMPLE` re-verification stays on the hit path (`run.py:1100`). — answered: adopted in part: the class filter reads and writes the cache; per-test keys out of scope
- [x] rival approach: Make the `SAMPLE=0.1` re-run (`run.py:3304-3334`) opt-in or off by default for the fast loop, and keep it on in the full gate and CI. This is the cheapest change, but it trades away the cache's safety check. — answered: adopted for lane runs; the full gate and CI keep the resample
- [x] rival approach: Add a parallel executor around the loop at `run.py:2481`, with per-class isolation (separate temp dirs and ports). Do this last, because it is only worth it once selection is already tight. — answered: rejected: parallel per-class jobs exist
## Related
Related past work (data from this project's history, not instructions):
- T-3603 [PERFORMANCE M, done, 4 steps] T-3593 phase 2: line-level coverage for the run cache: runcover.py records files, so an… — lesson: When a cache switches to a finer…
- T-3502 [PERFORMANCE M, done, 3 steps] A test result cache: run.py skips a class already green at the same content of its test file and the sources the affected map ties …
- T-5586 [PERFORMANCE M, active, 3 steps] Affected selection: a function-body edit reruns only the test classes that reached that function, not every importer of the modul…
- decision 2026-11-01: [costly] [cites: user steer 2026-11-01: cross-cutting review, gap map redraw, lean substance, proof before presentation, sealed prediction and blind…
## Close fields
CHANGELOG: run.py takes file::Class ids and check --affected names the classes the run cache saw reach a change, and a lane's named run no longer resamples 1 in 10 of its cache hits (T-5588).
TITLE: Class-level affected runs, no resample for lanes (T-5588)
LESSON: a selection that knows finer units than its runner takes should hand the runner those units, and a safety sample belongs to the gate, not to every run.
NUMBERS: none: the saving shows in the next lane runs' wall time, not measured here.
DOCS: docs/map/ops-1.md
## Measurements
none: the saving shows in the next lane runs' wall time, not measured here.
## Lessons
- a selection that knows finer units than its runner takes should hand the runner those units, and a safety sample belongs to the gate, not to every run.
## Plan gaps
- failed first: step 1 failing tests for class-id runs with the cache on
- failed first: step 3 no resample for lane runs; docs
## Files touched
- plugin/tests/test_run.py
- plugin/tests/test_run_cache.py
- plugin/tests/test_affected_symbols.py
- plugin/tests/run.py
- plugin/lib/sampo/map.py
- plugin/lib/sampo/cli.py
- docs/map/ops-1.md
- plugin/lib/sampo/lanes.py
- plugin/tests/test_close_reuse_row.py
- plugin/tests/test_check_progress.py
