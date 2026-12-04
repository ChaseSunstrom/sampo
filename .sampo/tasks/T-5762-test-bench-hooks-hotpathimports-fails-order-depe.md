---
id: T-5762
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-22T08:15:01Z
updated: 2026-11-22T19:16:45Z
builder_model: sonnet
base: b522e91d67e8397b16b0fc42ca5d9733626781d5
base_tree: 7c86cbe986dfcce436fc9aaa4803a4527edc3448
predict_minutes: 63
predict_attempts: 1
plan0_at: 2026-11-22T08:29:20Z
plan0_scope: []
pilot_for: 2026-11-22T09:00:56Z
review_tree: 9e47302d7ef9
builder_returned: 2026-11-22T09:00:56Z
reviewed_tip: 70db9b8f88977b5f2e13e7b497ae375dd9469b8a
accepted_at: 1795338072.3
lane_stop: merged 2026-11-22T19:08:28Z
ptier: trivial
ptier_why: tests only
verified: strong
unproven: [meaning]
---
# test_bench_hooks.HotPathImports fails order-dependently in batch runs (contextlib@?…
## Raw request
> test_bench_hooks.HotPathImports fails order-dependently in batch runs (contextlib@? loaded on the PreToolUse:Bash path) but passes alone and with FOREMAN_NO_TEST_CACHE=1; seen by T-5584's builder twice on 2026-11-22. Find which earlier module imports contextlib into the shared process, or isolate the class.
## Interpretation
Reading 1: test_bench_hooks.HotPathImports passes or fails the same way in a batch run as alone. The earlier module that leaves contextlib (or another module) imported in the shared worker process is found, and either the test measures imports in a fresh subprocess or the leak is fixed. Reading 2: mark it flaky and skip it in batches. Chosen: Reading 1. The test guards the hook's import cost, and a skip would hide real regressions.
## Assumptions (confidence)
## Acceptance criteria
- [x] HotPathImports gives the same verdict alone and after test_bench_family in one run, measuring a fresh subprocess — verify with `python3 plugin/tests/run.py test_bench_hooks -k HotPathImports`
- [x] In the cached batch run (no -k, recorder venv on PATH) HotPathImports passes after test_bench_family, and the recorder venv's own startup imports no contextlib — verify with `python3 plugin/tests/run.py test_bench_family test_bench_hooks test_run_cache`
## Non-goals
## Approach (options → choice → why)
1) use what exists: run.py's per-class isolation and forkcli. Outcome: isolation exists. Fails because HotPathImports reads sys.modules in a shared process. 2) do less: retry once. Outcome: green more often. Fails because the order dependence stays and wastes a rerun. 3) HotPathImports measures the hook's imports in a fresh `python3 -X importtime` subprocess of the real hook entry, so the parent's sys.modules can't matter. Its budget stays the same. Outcome: deterministic. Fails if the subprocess is slow; it is one process of about 0.2 s. Choice 3 (85%): measures exactly what the hook pays, independent of order.
## Risks and rollback
## Execution prompt
## Steps
1. [x] Reproduce the order dependence in a red run
2. [x] Measure imports in a fresh subprocess of the hook entry
## Resume here
## Docs impact
none: test-only change
## Verification evidence
- (step 2) `python3 plugin/tests/run.py test_bench_hooks -k HotPathImports` → exit 0 · Ran 3 tests in 26.8s (3 jobs, 16 at a time; slowest: HotPathImports.test_the_hot_events_load_no_heavy_module 5s, HotPathImports.test_a_recording_python_first_on_path_changes_nothing 5s, HotPathImports.test_core_finds_tempfiles_folder_and_makes_its_files_without_loading_it 0s; cpu 8.3 s; waited 20 s of 27 s wall for a slot (75%), 41 s summed over jobs) / OK [ran] [tree 9e47302d7ef9] [world c30dcdb9a4] (2026-11-22T08:37:32Z)
- (step 1) `python3 plugin/tests/run.py test_bench_hooks -k a_recording_python` → exit 0 · Ran 1 tests in 26.9s (1 jobs, 16 at a time; slowest: HotPathImports 5s; cpu 4.4 s; waited 20 s of 27 s wall for a slot (75%), 20 s summed over jobs) / OK [ran] [tree 9e47302d7ef9] [world c30dcdb9a4] (2026-11-22T08:38:00Z)
- (ac 1) `python3 plugin/tests/run.py test_bench_family test_bench_hooks -k HotPathImports` → ✗ exit 1 · run.py: no test matches test_bench_family with -k HotPathImports [ran] [tree 9e47302d7ef9] [world c30dcdb9a4] (2026-11-22T08:38:03Z)
- (ac 1) `python3 plugin/tests/run.py test_bench_hooks -k HotPathImports` → exit 0 · Ran 3 tests in 17.5s (3 jobs, 16 at a time; slowest: HotPathImports.test_the_hot_events_load_no_heavy_module 5s, HotPathImports.test_a_recording_python_first_on_path_changes_nothing 5s, HotPathImports.test_core_finds_tempfiles_folder_and_makes_its_files_without_loading_it 0s; cpu 8.2 s; waited 11 s of 18 s wall for a slot (64%), 16 s summed over jobs) / OK [ran] [tree 9e47302d7ef9] [world c30dcdb9a4] (2026-11-22T08:38:30Z)
- (ac 1) `python3 plugin/tests/run.py test_bench_hooks -k HotPathImports` → exit 0 · Ran 3 tests in 11.5s (3 jobs, 16 at a time; slowest: HotPathImports.test_the_hot_events_load_no_heavy_module 5s, HotPathImports.test_the_measurement_sees_what_the_interpreter_itself_imports_at_start 5s, HotPathImports.test_core_finds_tempfiles_folder_and_makes_its_files_without_loading_it 0s; cpu 8.1 s; waited 8 s of 11 s wall for a slot (69%), 13 s summed over jobs) / OK [ran] [tree 3407709fed40] [world c30dcdb9a4] (2026-11-22T08:58:27Z)
- (step 2) `python3 plugin/tests/run.py test_run_cache -k Recorder` → exit 0 · Ran 38 tests in 13.0s (1 jobs, 16 at a time; slowest: Recorder 11s; cpu 7.4 s) / OK [ran] [tree 3407709fed40] [world c30dcdb9a4] (2026-11-22T08:58:41Z)
- (ac 2) `python3 plugin/tests/run.py test_bench_family test_bench_hooks test_run_cache` → exit 0 · Ran 15 tests in 98.9s (11 jobs, 16 at a time; slowest: StageBench.test_a_one_line_command_beside_a_test_run_is_under_a_second_at_p99 38s, Ablation.test_a_feature_whose_off_arm_ties_full_foreman_files_one_subtraction_candidate 13s, Ablation.test_equal_spend_retries_the_plain_arm_up_to_foremans_spend 9s; cpu 228.7 s; waited 51 s of 99 s wall for a slot (52%), 192 s summed over jobs); 141 more green in the cache / OK [ran] [tree 3407709fed40] [world c30dcdb9a4] (2026-11-22T09:00:37Z)
- (audit intent) `lead read of 70db9b8f8 against the review findings` → HotPathImports gives the same verdict alone and in a cached batch: the leak (runcover.py's top-level configparser) is fixed at the source [tree 3407709fed40] (2026-11-22T09:01:10Z)
- (audit adversary) `control test read` → a planted .pth importing statistics shows in all four runs, so the measurement still sees interpreter start-up imports (not hidden by the fix) [tree 3407709fed40] (2026-11-22T09:01:10Z)
- (audit edge) `pin test red before the fix (configparser, contextlib) and green after; with and without RUNPY_COVER` → the venv start loads none of contextlib/configparser/tempfile/shutil [tree 3407709fed40] (2026-11-22T09:01:10Z)
- (audit operator) `criterion 2 runs the cached batch without -k` → test_bench_family test_bench_hooks test_run_cache exit 0 [tree 3407709fed40] (2026-11-22T09:01:10Z)
- (audit maintainer) `diff read: test-side workaround removed` → one-line source fix in _drivers plus two small tests; less code than round 1 [tree 3407709fed40] (2026-11-22T09:01:10Z)
- (ac 1) `python3 plugin/tests/run.py test_bench_hooks -k HotPathImports` → exit 0 · Ran 3 tests in 6.2s (1 jobs, 16 at a time; slowest: HotPathImports 5s; cpu 5.9 s) / OK [ran] [tree 097fdef8a464] [world c30dcdb9a4] (2026-11-22T19:16:16Z)
- (ac 2) `python3 plugin/tests/run.py test_bench_family test_bench_hooks test_run_cache` → exit 0 · Ran 158 tests in 73.0s (72 jobs, 16 at a time; slowest: StageBench.test_a_one_line_command_beside_a_test_run_is_under_a_second_at_p99 36s, Ablation.test_equal_spend_retries_the_plain_arm_up_to_foremans_spend 18s, SoakStorm 15s; cpu 373.4 s; waited 43 s of 73 s wall for a slot (59%), 385 s summed over jobs; left free slots to others: fair share 22 s of 73 s wall) / OK [ran] [tree 097fdef8a464] [world c30dcdb9a4] (2026-11-22T19:16:16Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 70db9b8f8)` → as recorded before the merge, after lane tip 70db9b8f8 [tree 097fdef8a464] (2026-11-22T19:16:16Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 70db9b8f8)` → as recorded before the merge, after lane tip 70db9b8f8 [tree 097fdef8a464] (2026-11-22T19:16:16Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 70db9b8f8)` → as recorded before the merge, after lane tip 70db9b8f8 [tree 097fdef8a464] (2026-11-22T19:16:16Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 70db9b8f8)` → as recorded before the merge, after lane tip 70db9b8f8 [tree 097fdef8a464] (2026-11-22T19:16:16Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 70db9b8f8)` → as recorded before the merge, after lane tip 70db9b8f8 [tree 097fdef8a464] (2026-11-22T19:16:16Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 70db9b8f8)` → as recorded before the merge, after lane tip 70db9b8f8 [tree 097fdef8a464] (2026-11-22T19:16:16Z)
## Log
- 2026-11-22T08:15:01Z created
- 2026-11-22T08:24:38Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5762.builder.md
- 2026-11-22T08:29:20Z focused
- 2026-11-22T08:29:20Z predicted from its closes: 63 min, 1 attempt(s)
- 2026-11-22T08:38:12Z criterion 1 verify: `python3 plugin/tests/run.py test_bench_family test_bench_hooks -k HotPathImports` → `python3 plugin/tests/run.py test_bench_hooks -k HotPathImports`
- 2026-11-22T08:38:42Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-22T09:00:56Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-22T19:08:28Z merged worktree-agent-a356ddc3450752a3f in merge train
- 2026-11-22T19:16:18Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T19:16:24Z done
- 2026-11-22T19:16:24Z land: close commit pending
- 2026-11-22T19:16:43Z committed 7a2c47c54 (1 file)
- 2026-11-22T19:16:45Z land: close committed
- 2026-11-22T19:16:45Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a356ddc3450752a3f
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4676 [PERFORMANCE M, done, 1 steps] PERF: a train whose gate is red only in classes that pass alone reruns the WHOLE gate… — lesson: Before blaming a lane for a red cl…
- T-4935 [FIX S, done, 3 steps] A test's sampo doctor --repair builds the native fast path of the tree under test (ViewsRepair's timeouts) and reads the real HOME — lesson…
- T-5730 [FIX M, active, 3 steps] PreToolUse hooks time out and block commands under load: measure the hook's p50/p99 at…
- decision 2026-11-13: T-4547: the 30-runs-without-a-prompt clause of its criterion is dropped; the fallback with a seen stamp now compares whole seconds and counts the se…
- similar finished tasks took 1–3 steps
## Close fields
CHANGELOG: test_bench_hooks.HotPathImports no longer fails in cached batch runs, where run.py's recording venv python (runcover.pth imports contextlib) sat first on PATH under the hook; the test now runs the hook under the real interpreter and has a planted-venv witness (T-5762).
TITLE: HotPathImports runs the hook under the real python, not the batch recorder's venv (T-5762)
LESSON: A test that measures a subprocess is only order-independent if the subprocess's interpreter and PATH are pinned; the runner's own instrumentation (a .pth venv first on PATH) reaches children.
NUMBERS: none: a flake fix; the batch run of test_bench_family and test_bench_hooks was red, now green
DOCS: none: test-only change
WHY-NOT-CAUGHT: the test only failed in cached batch runs (run.py puts the cover venv on PATH); a witness test planting such a venv now covers it
## Measurements
none: a flake fix; the batch run of test_bench_family and test_bench_hooks was red, now green
## Why not caught
the test only failed in cached batch runs (run.py puts the cover venv on PATH); a witness test planting such a venv now covers it
## Lessons
- A test that measures a subprocess is only order-independent if the subprocess's interpreter and PATH are pinned; the runner's own instrumentation (a .pth venv first on PATH) reaches children.
## Files touched
- plugin/tests/test_bench_hooks.py
- plugin/tests/test_run_cache.py
- plugin/tests/runcover.py
