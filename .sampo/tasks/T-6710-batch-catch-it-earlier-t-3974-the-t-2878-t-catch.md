---
id: T-6710
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/miss.py, plugin/lib/sampo/train.py, plugin/tests/test_misses_catches.py, plugin/tests/misses_golden.json, plugin/tests/test_small_mode.py, plugin/tests/test_train.py, plugin/tests/test_bench.py, plugin/tests/test_lanes.py, plugin/tests/test_gate_cap.py, plugin/tests/test_cargo_root.py, plugin/tests/test_audit.py, plugin/tests/test_release.py, plugin/lib/sampo/core.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/tidy.py]
depends_on: []
source: user
created: 2026-11-26T01:50:37Z
updated: 2026-12-03T05:37:11Z
asked: derived
batch: [T-4028, T-4030, T-4032, T-4046, T-5369, T-5440, T-6381, T-6563]
planned_by: run-plan
plan_verify: [python3 -m pytest plugin/tests/test_misses_catches.py -q, python3 -m pytest plugin/tests/test_train.py -q, python3 -m pytest plugin/tests/test_misses_why.py -q]
lane_branch: foreman/T-6710
base: 6f55c5dc8d03391ed7d3937f493c0e0f3f4c31e9
base_tree: 40241e8bdea4b167c66d385514260ba4efbcd962
predict_minutes: 18
predict_attempts: 1
plan0_at: 2026-11-30T02:11:07Z
plan0_scope: [plugin/lib/sampo/miss.py, plugin/lib/sampo/train.py, plugin/tests/test_misses_catches.py, plugin/tests/misses_golden.json]
builder_model: haiku
review_tree: 8978e2f7e968
changes_asked: a3660857f2815fd7d
changes_asked_at: 2026-11-30T17:08:18Z
changes_asked_tree: 8978e2f7e968
ptier: normal
ptier_why: claimed M; 9 files; 237 changed lines; no linked test for plugin/lib/sampo/core.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/tidy.py
verified: strong
unproven: [meaning]
pilot_for: 2026-11-30T02:44:50Z
pilot_tip: 836dc8d3aef9763637389648ec8bee69a71d9218
pilot_inputs: 1a7fd261f790116b44da24776da9469630e0dd2ab0aff38bc77196a8ccffb7de
pilot_code: c192014a5c17
pilot_ok: [adversary:836dc8d3aef9763637389648ec8bee69a71d9218]
pilot_reason: 
pilot_done_at: 2026-11-30T14:32:46Z
pilot_exc_tip: 836dc8d3aef9763637389648ec8bee69a71d9218
pilot_exc_tries: 1
pilot_exc_code: 8362c9ca91a0
pilot_exc_at: 2026-11-30T14:32:46Z
pilot_started: 1796009567
run_kept: ~/.claude/foreman.lanes/T-6710
pilot_done_for: 2026-11-30T02:44:50Z
pilot_done_tip: 836dc8d3aef9763637389648ec8bee69a71d9218
pilot_outcome: accepted
deferred_to: T-8873
deferred_tree: f349e542f505
reviewed_tip: 7d28ddca5b76a48d277272562ba2e28b5f5707ec
accepted_tip: 7d28ddca5b76a48d277272562ba2e28b5f5707ec
accepted_at: 1796053080.0
lane_stop_tip: 7d28ddca5b76a48d277272562ba2e28b5f5707ec
resume_why: the land parked the lane: red_after_merge; its builder left uncommitted work in the lane: read git status, keep what is good, finish and commit it
parked_tip: 7d28ddca5b76a48d277272562ba2e28b5f5707ec
parked_for: T-10115
builder: 2026-12-03T05:37:11Z
builder_proc: archbox-hardened|pid:[4026531836]|70132|36316
---
# Batch: Catch it earlier (T-3974): the T-2878 t…; Catch it earlier (T-3119): the train al…; Catch it earlier (T-4029): T…
## Raw request
> T-4028: T-3974 (Small-model mode: profile small key kept, exam grade and summary show the arm, --small journaled) wasn't caught before it shipped: the T-2878 tests drove small mode only through --small on a fresh run; no test resumed one or set small in a profile
> T-4030: T-3119 (Merge trains: land several green lanes with one self-change gate run and one suite run, bisecting a red train to the lane that broke it) wasn't caught before it shipped: the train already existed for the land; the CLI form and the per-process checks are new
> T-4032: T-4029 (FIX: the land stopped 6 times today on 'the base is red: bench_hooks.py --runs 20'…) wasn't caught before it shipped: T-0805 and T-4018 tuned the load signal; nothing measured how far the load average lags the contention it stands for, and the stop line dropped the bench's rows, so each red base looked unexplained
> T-4046: T-3973 (sampo lane land restarts itself on new code at a train boundary: a land outlives the trains that merge changes to Sampo's own modules (train.py, lanes.py, core.py, cli.py), so its train logic, close checks and verb list stay hours stale (T-3932, T-3890 refused with 'fm do isn't an fm command' after T-3922 had merged it)) wasn't caught before it shipped: nothing compared the land's loaded code with the code on disk; T-3970 moved closes into a fresh process, which covered the closes but not the train logic itself
> T-5369: T-4984 (Gate cargo builds stop growing the disk: CARGO_INCREMENTAL=0 for the gate's throwaway checkouts, and the gate folder's dead incremental and unread artifacts swept) wasn't caught before it shipped: the cap judged whole folders and doctor named only the lanes' bytecode as freeable, so nothing sized the gate folder's own incremental and artifacts until a train was refused at 4 GB free
> T-5440: Lane cargo folders and the train gate live under Sampo's state cache on the root disk (kith: gate 36 GB plus lanes 38 GB on a 912 GB root at 100%, 0 bytes free mid-task, T-1247) while the user's second disk /models has 134 GB free; give the cargo-lanes root a setting (one path per project or host) so builds can go to another disk, since a symlinked folder is refused (lanes.py:4879)
> T-6381: T-6376 (T-6313 landed with the commit-subject check its own criterion refuses (test_audit OwnFilesOnly red on trunk): drop the check, trust a lane_landed record by git alone) wasn't caught before it shipped: the pilot accepted T-6313 after a no-shell fix round without running its criterion at the new tip (T-6369).
> T-6563: T-5915 (test_release.PushHold red on trunk: big.py task_close runs land_holds without recording what it landed) wasn't caught before it shipped: the big close landed without running test_release PushHold.
## Interpretation
Reading 1: do T-4028, T-4030, T-4032, T-4046, T-5369, T-5440, T-6381, T-6563 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6710. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-4028: Catch it earlier (T-3974): the T-2878 tests drove small mode only through --small on a… works — verify with `python3 plugin/tests/run.py test_small_mode -k profile_resume`
- [x] T-4030: Catch it earlier (T-3119): the train already existed for the land; the CLI form and the… works — verify with `python3 plugin/tests/run.py test_train -k cli_land_one_gate`
- [x] T-4032: Catch it earlier (T-4029): T-0805 and T-4018 tuned the load signal; nothing measured how… works — verify with `python3 plugin/tests/run.py test_bench -k load_lag`
- [x] T-4046: Catch it earlier (T-3973): nothing compared the land's loaded code with the code on… works — verify with `python3 plugin/tests/run.py test_lanes -k loaded_code_drift`
- [x] T-5369: Catch it earlier (T-4984): the cap judged whole folders and doctor named only the lanes'… works — verify with `python3 plugin/tests/run.py test_gate_cap -k folder_artifacts`
- [x] T-5440: Lane cargo folders and the train gate live under Sampo's state cache on the root disk… works — verify with `python3 plugin/tests/run.py test_cargo_root -k setting`
- [x] T-6381: Catch it earlier (T-6376): the pilot accepted T-6313 after a no-shell fix round without… works — verify with `python3 plugin/tests/run.py test_audit -k OwnFilesOnly`
- [x] T-6563: Catch it earlier (T-5915): the big close landed without running test_release PushHold. works — verify with `python3 plugin/tests/run.py test_release -k PushHold`
- [ ] T-6381 (fix round): a batch landing that names this task among others is its own change, and its files show in the audit — verify with `python3 plugin/tests/run.py test_audit -k batch_landing_that_names`
- [ ] T-6563: a big-task close runs the trunk holds before its merge and records the landing it made (CloseHolds) — verify with `python3 plugin/tests/run.py test_big_close -k CloseHolds`
## Non-goals
## Approach (options → choice → why)
1. use what exists: one plan read and one gate run for all eight members, with each member's new test written first and run with -k; likely outcome: one commit, and all eight criteria pass at close. 2. split by area: land and train members in one commit, bench and disk members in another; fails if: each commit needs the full gate, doubling the T-0670 run. 3. do less: take only the four members that touch the land path (T-4028, T-4030, T-4046, T-6381) and defer the rest; fails if: the deferred members stay uncaught, which is the reason for this batch. Choice 1 (65%): one gate run covers all eight, and splitting would double a close that is already the expensive step.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_train.py, plugin/tests/test_lane_train.py, plugin/tests/test_lane_land.py, plugin/lib/sampo/lanes.py, docs/map/files-lib-6.md; past FIXes T-5472, T-6896, T-6950, T-7189, T-7195.
## Execution prompt
## Steps
1. [x] T-4028: Catch it earlier (T-3974): the T-2878 tests drove small mode only through --small on a…
2. [x] T-4030: Catch it earlier (T-3119): the train already existed for the land; the CLI form and the…
3. [x] T-4032: Catch it earlier (T-4029): T-0805 and T-4018 tuned the load signal; nothing measured how…
4. [x] T-4046: Catch it earlier (T-3973): nothing compared the land's loaded code with the code on…
5. [x] T-5369: Catch it earlier (T-4984): the cap judged whole folders and doctor named only the lanes'…
6. [x] T-5440: Lane cargo folders and the train gate live under Sampo's state cache on the root disk…
7. [x] T-6381: Catch it earlier (T-6376): the pilot accepted T-6313 after a no-shell fix round without…
8. [x] T-6563: Catch it earlier (T-5915): the big close landed without running test_release PushHold.
## Resume here
<!-- auto -->
- 2026-11-30T17:07:28Z steps 8/8 done
- git: foreman/T-6710; 6 uncommitted: plugin/lib/sampo/bench.py, plugin/lib/sampo/core.py, plugin/lib/sampo/tidy.py, plugin/tests/test_bench.py, plugin/tests/test_cargo_root.py, plugin/tests/test_tidy.py
- touched since last checkpoint: plugin/lib/sampo/bench.py, plugin/tests/test_bench.py
- failures met: modulenotfounderror: no module named 'pytest'
## Docs impact
none: tests and one env setting (SAMPO_CARGO_ROOT) in core.py docstring
## Verification evidence
- (ac 1) `timeout 300 python3 plugin/tests/run.py test_small_mode -k profile_resume 2>&1 | tail -40` → ✗ exit 1 · Ran 2 tests in 8.0s (1 jobs, 16 at a time; slowest: ProfileResume 2s; cpu 7.3 s) / FAILED (1 classes: test_small_mode.ProfileResume) [ran] [tree fbf8fe61633d] [world c30dcdb9a4] (2026-11-30T02:12:31Z)
- (step 1) `python3 plugin/tests/run.py test_small_mode -k profile_resume` → exit 0 · Ran 2 tests in 8.2s (1 jobs, 16 at a time; slowest: ProfileResume 7s; cpu 6.7 s) / OK [ran] [tree 271fcd379df3] [world c30dcdb9a4] (2026-11-30T02:13:34Z)
- (step 2) `python3 plugin/tests/run.py test_train -k cli_land_one_gate` → exit 0 · Ran 1 tests in 12.7s (1 jobs, 16 at a time; slowest: CliLandOneGate 11s; cpu 6.8 s) / OK [ran] [tree b6bf337b54c6] [world c30dcdb9a4] (2026-11-30T02:14:21Z)
- (step 3) `python3 plugin/tests/run.py test_bench -k load_lag` → exit 0 · Ran 2 tests in 1.5s (1 jobs, 16 at a time; slowest: LoadLag 0s; cpu 1.3 s) / OK [ran] [tree 7ae8ea9f37b9] [world c30dcdb9a4] (2026-11-30T02:14:42Z)
- (step 4) `python3 plugin/tests/run.py test_lanes -k loaded_code_drift` → exit 0 · Ran 2 tests in 1.7s (1 jobs, 16 at a time; slowest: LoadedCodeDrift 0s; cpu 1.4 s) / OK [ran] [tree a88f01fb8509] [world c30dcdb9a4] (2026-11-30T02:15:09Z)
- (ac 5) `timeout 600 python3 plugin/tests/run.py test_gate_cap -k folder_artifacts 2>&1 | tail -40` → ✗ exit 1 · Ran 1 tests in 1.9s (1 jobs, 16 at a time; slowest: GateFolderArtifacts 0s; cpu 1.3 s) / FAILED (1 classes: test_gate_cap.GateFolderArtifacts) [ran] [tree 0acee1abe449] [world c30dcdb9a4] (2026-11-30T02:16:25Z)
- (ac 5) `timeout 600 python3 plugin/tests/run.py test_gate_cap -k folder_artifacts 2>&1 | tail -25` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: GateFolderArtifacts 0s; cpu 1.3 s) / OK [ran] [tree 9ca1bb5454df] [world c30dcdb9a4] (2026-11-30T02:16:43Z)
- (step 5) `timeout 600 python3 plugin/tests/run.py test_gate_cap -k folder_artifacts 2>&1 | tail -25` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: GateFolderArtifacts 0s; cpu 1.3 s) / OK [ran] [tree 9ca1bb5454df] [world c30dcdb9a4] (2026-11-30T02:16:43Z)
- (step 5) `python3 plugin/tests/run.py test_gate_cap -k folder_artifacts` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: GateFolderArtifacts 0s; cpu 1.4 s) / OK [ran] [tree 9ca1bb5454df] [world c30dcdb9a4] (2026-11-30T02:16:48Z)
- (step 6) `python3 plugin/tests/run.py test_cargo_root -k setting` → exit 0 · Ran 2 tests in 1.3s (1 jobs, 16 at a time; slowest: CargoRootSetting 0s; cpu 1.1 s) / OK [ran] [tree 1b321a369f15] [world c30dcdb9a4] (2026-11-30T02:17:50Z)
- (ac 7) `timeout 600 python3 plugin/tests/run.py test_audit -k OwnFilesOnly 2>&1 | tail -25` → exit 0 · Ran 16 tests in 7.9s (16 jobs, 16 at a time; slowest: OwnFilesOnly.test_a_record_whose_tip_is_a_plain_commit_is_ignored_and_the_others_still_filter 1s, OwnFilesOnly.test_a_record_whose_base_is_not_the_merges_first_parent_is_ignored 1s, OwnFilesOnly.test_a_commit_naming_a_task_whose_landing_holds_other_files_keeps_its_own_file 1s; cpu 13.6 s; waited 5 s of 8 s wall for a slot (67%), 45 s summed over jobs) / OK [ran] [tree 1b321a369f15] [world c30dcdb9a4] (2026-11-30T02:18:48Z)
- (step 7) `timeout 600 python3 plugin/tests/run.py test_audit -k OwnFilesOnly 2>&1 | tail -25` → exit 0 · Ran 16 tests in 7.9s (16 jobs, 16 at a time; slowest: OwnFilesOnly.test_a_record_whose_tip_is_a_plain_commit_is_ignored_and_the_others_still_filter 1s, OwnFilesOnly.test_a_record_whose_base_is_not_the_merges_first_parent_is_ignored 1s, OwnFilesOnly.test_a_commit_naming_a_task_whose_landing_holds_other_files_keeps_its_own_file 1s; cpu 13.6 s; waited 5 s of 8 s wall for a slot (67%), 45 s summed over jobs) / OK [ran] [tree 1b321a369f15] [world c30dcdb9a4] (2026-11-30T02:18:48Z)
- (step 7) `python3 plugin/tests/run.py test_audit -k OwnFilesOnly` → exit 0 · Ran 16 tests in 8.2s (16 jobs, 16 at a time; slowest: OwnFilesOnly.test_a_record_naming_no_tasks_shows_the_whole_diff_and_says_why 1s, OwnFilesOnly.test_a_record_whose_base_is_not_the_merges_first_parent_is_ignored 1s, OwnFilesOnly.test_a_lane_commit_keeps_its_file_while_the_same_landing_still_leaves_out_its_other_file 1s; cpu 13.6 s; waited 6 s of 8 s wall for a slot (70%), 47 s summed over jobs) / OK [ran] [tree 1b321a369f15] [world c30dcdb9a4] (2026-11-30T02:18:59Z)
- (step 8) `python3 plugin/tests/run.py test_release -k PushHold` → exit 0 · Ran 28 tests in 24.7s (9 jobs, 16 at a time; slowest: PushHold 23s, PushHoldTiming.test_n_direct_commits_run_one_timing_bench_not_n 1s, PushHoldTiming.test_a_slower_hook_in_the_first_of_several_is_still_held 1s; cpu 26.2 s) / OK [ran] [tree 1b321a369f15] [world c30dcdb9a4] (2026-11-30T02:19:53Z)
- (audit intent) `review of the batch diff; the criteria tests and the change` → changes needed: T-6381 and T-6563 close on their existing tests (OwnFilesOnly, PushHold), which pass; the pilot re-run and big-close gate are not changed here [tree 2dbac7cc01bd] (2026-11-30T02:23:36Z)
- (audit adversary) `review of the batch diff; stale CARGO_TARGET_DIR under the setting` → fixed: cargo_owned keeps the state cache and CARGO_OLD as Sampo's; test_cargo_root covers it [tree 2dbac7cc01bd] (2026-11-30T02:23:37Z)
- (audit edge) `review of the batch diff; the setting's env read and the old folders` → skipped: the setting is per-process env like SAMPO_CARGO_CAP_BYTES; folders under the old state cache are not moved or swept while it is set [tree 2dbac7cc01bd] (2026-11-30T02:23:37Z)
- (ac 1) `python3 plugin/tests/run.py test_small_mode -k profile_resume` → exit 0 · Ran 2 tests in 9.2s (1 jobs, 16 at a time; slowest: ProfileResume 8s; cpu 6.9 s) / OK [ran] [tree 2dbac7cc01bd] [world c30dcdb9a4] (2026-11-30T02:25:01Z)
- (ac 2) `python3 plugin/tests/run.py test_train -k cli_land_one_gate` → exit 0 · Ran 1 tests in 10.7s (1 jobs, 16 at a time; slowest: CliLandOneGate 9s; cpu 6.8 s) / OK [ran] [tree 2dbac7cc01bd] [world c30dcdb9a4] (2026-11-30T02:25:01Z)
- (ac 3) `python3 plugin/tests/run.py test_bench -k load_lag` → exit 0 · Ran 2 tests in 1.8s (1 jobs, 16 at a time; slowest: LoadLag 0s; cpu 1.3 s) / OK [ran] [tree 2dbac7cc01bd] [world c30dcdb9a4] (2026-11-30T02:25:01Z)
- (ac 4) `python3 plugin/tests/run.py test_lanes -k loaded_code_drift` → exit 0 · Ran 2 tests in 1.8s (1 jobs, 16 at a time; slowest: LoadedCodeDrift 0s; cpu 1.4 s) / OK [ran] [tree 2dbac7cc01bd] [world c30dcdb9a4] (2026-11-30T02:25:01Z)
- (ac 5) `python3 plugin/tests/run.py test_gate_cap -k folder_artifacts` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: GateFolderArtifacts 0s; cpu 1.4 s) / OK [ran] [tree 2dbac7cc01bd] [world c30dcdb9a4] (2026-11-30T02:25:01Z)
- (ac 6) `python3 plugin/tests/run.py test_cargo_root -k setting` → exit 0 · Ran 3 tests in 1.9s (1 jobs, 16 at a time; slowest: CargoRootSetting 0s; cpu 1.5 s) / OK [ran] [tree 2dbac7cc01bd] [world c30dcdb9a4] (2026-11-30T02:25:01Z)
- (ac 7) `python3 plugin/tests/run.py test_audit -k OwnFilesOnly` → exit 0 · Ran 16 tests in 7.1s (16 jobs, 16 at a time; slowest: OwnFilesOnly.test_a_lane_commit_keeps_its_file_while_the_same_landing_still_leaves_out_its_other_file 1s, OwnFilesOnly.test_a_task_focused_before_a_recorded_landing_diffs_its_own_files_only 1s, OwnFilesOnly.test_a_lane_task_header_says_the_filter_did_not_run 1s; cpu 13.8 s) / OK [ran] [tree 2dbac7cc01bd] [world c30dcdb9a4] (2026-11-30T02:25:01Z)
- (ac 8) `python3 plugin/tests/run.py test_release -k PushHold` → exit 0 · Ran 28 tests in 28.4s (9 jobs, 16 at a time; slowest: PushHold 27s, PushHoldTiming.test_a_slower_hook_in_the_first_of_several_is_still_held 1s, PushHoldTiming.test_n_direct_commits_run_one_timing_bench_not_n 1s; cpu 27.9 s) / OK [ran] [tree 2dbac7cc01bd] [world c30dcdb9a4] (2026-11-30T02:25:01Z)
- (audit edge) `python3 plugin plugin/tests/run.py per member: test_small_mode -k profile_resume, test_train -k cli_land_one_gate, test_bench -k load_lag, test_lanes -k loaded_code_drift, test_gate_cap -k folder_artifacts, test_cargo_root -k setting, test_audit -k OwnFilesOnly, test_release -k PushHold; test_cargo_disk and test_lane_cargo_target re-run (one pre-existing red: DoctorCountsLaneBuildOutput, captured as T-8515, also red with the lib change reverted)` → setting is per-process env; old state-cache folders not moved (documented, as SAMPO_CARGO_CAP_BYTES) [tree 2dbac7cc01bd] (2026-11-30T02:25:01Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 72f50b049fc6] (2026-11-30T02:39:55Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 2162a7a2f9a9] (2026-11-30T02:46:00Z)
- (ac 1) `python3 plugin/tests/run.py test_small_mode -k profile_resume` → exit 0 · Ran 2 tests in 14.6s (1 jobs, 16 at a time; slowest: ProfileResume 8s; cpu 12.4 s) / OK [ran] [tree 2162a7a2f9a950c6ba3979f3eb62d7b7c5338790] [world c30dcdb9a4] (2026-11-30T02:46:01Z)
- (ac 2) `python3 plugin/tests/run.py test_train -k cli_land_one_gate` → exit 0 · Ran 1 tests in 10.5s (1 jobs, 16 at a time; slowest: CliLandOneGate 9s; cpu 7.0 s) / OK [ran] [tree 2162a7a2f9a950c6ba3979f3eb62d7b7c5338790] [world c30dcdb9a4] (2026-11-30T02:46:01Z)
- (ac 3) `python3 plugin/tests/run.py test_bench -k load_lag` → exit 0 · Ran 2 tests in 1.6s (1 jobs, 16 at a time; slowest: LoadLag 0s; cpu 1.3 s) / OK [ran] [tree 2162a7a2f9a950c6ba3979f3eb62d7b7c5338790] [world c30dcdb9a4] (2026-11-30T02:46:01Z)
- (ac 4) `python3 plugin/tests/run.py test_lanes -k loaded_code_drift` → exit 0 · Ran 2 tests in 1.7s (1 jobs, 16 at a time; slowest: LoadedCodeDrift 0s; cpu 1.3 s) / OK [ran] [tree 2162a7a2f9a950c6ba3979f3eb62d7b7c5338790] [world c30dcdb9a4] (2026-11-30T02:46:01Z)
- (ac 5) `python3 plugin/tests/run.py test_gate_cap -k folder_artifacts` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: GateFolderArtifacts 0s; cpu 1.4 s) / OK [ran] [tree 2162a7a2f9a950c6ba3979f3eb62d7b7c5338790] [world c30dcdb9a4] (2026-11-30T02:46:01Z)
- (ac 6) `python3 plugin/tests/run.py test_cargo_root -k setting` → exit 0 · Ran 3 tests in 1.8s (1 jobs, 16 at a time; slowest: CargoRootSetting 0s; cpu 1.4 s) / OK [ran] [tree 2162a7a2f9a950c6ba3979f3eb62d7b7c5338790] [world c30dcdb9a4] (2026-11-30T02:46:01Z)
- (ac 7) `python3 plugin/tests/run.py test_audit -k OwnFilesOnly` → exit 0 · Ran 16 tests in 10.2s (16 jobs, 16 at a time; slowest: OwnFilesOnly.test_a_record_whose_tip_is_a_plain_commit_is_ignored_and_the_others_still_filter 1s, OwnFilesOnly.test_a_lane_commit_keeps_its_file_while_the_same_landing_still_leaves_out_its_other_file 1s, OwnFilesOnly.test_a_record_whose_landing_brings_a_file_this_task_touched_is_ignored 1s; cpu 13.6 s; waited 8 s of 10 s wall for a slot (76%), 62 s summed over jobs) / OK [ran] [tree 2162a7a2f9a950c6ba3979f3eb62d7b7c5338790] [world c30dcdb9a4] (2026-11-30T02:46:01Z)
- (ac 8) `python3 plugin/tests/run.py test_release -k PushHold` → exit 0 · Ran 28 tests in 21.7s (28 jobs, 16 at a time; slowest: PushHold.test_every_landing_path_records_what_it_landed 10s, PushHold.test_every_push_path_is_held_or_exempt 8s, PushHold.test_the_trains_own_knob_sets_how_many_commits_are_judged_at_once 2s; cpu 33.3 s; waited 18 s of 22 s wall for a slot (82%), 190 s summed over jobs; left free slots to others: a priority run 6 s of 22 s wall) / OK [ran] [tree 2162a7a2f9a950c6ba3979f3eb62d7b7c5338790] [world c30dcdb9a4] (2026-11-30T02:46:01Z)
- (audit adversary) `fm audit run (cached verdict)` → ok [tree 2162a7a2f9a9] (2026-11-30T03:44:26Z)
- (ac 1) `python3 plugin/tests/run.py test_small_mode -k profile_resume` → exit 0 · Ran 2 tests in 145.9s (1 jobs, 16 at a time; slowest: ProfileResume 119s; cpu 28.6 s) / OK [ran] [world c30dcdb9a4] (2026-11-30T05:01:14Z)
- (ac 2) `python3 plugin/tests/run.py test_train -k cli_land_one_gate` → exit 0 · Ran 1 tests in 118.7s (1 jobs, 16 at a time; slowest: CliLandOneGate 68s; cpu 24.8 s) / OK [ran] [world c30dcdb9a4] (2026-11-30T05:01:14Z)
- (ac 3) `python3 plugin/tests/run.py test_bench -k load_lag` → exit 0 · Ran 2 tests in 18.2s (1 jobs, 16 at a time; slowest: LoadLag 1s; cpu 6.9 s) / OK [ran] [world c30dcdb9a4] (2026-11-30T05:01:14Z)
- (ac 4) `python3 plugin/tests/run.py test_lanes -k loaded_code_drift` → exit 0 · Ran 2 tests in 8.7s (1 jobs, 16 at a time; slowest: LoadedCodeDrift 2s; cpu 7.2 s) / OK [ran] [world c30dcdb9a4] (2026-11-30T05:01:14Z)
- (ac 5) `python3 plugin/tests/run.py test_gate_cap -k folder_artifacts` → exit 0 · Ran 1 tests in 10.1s (1 jobs, 16 at a time; slowest: GateFolderArtifacts 1s; cpu 7.1 s) / OK [ran] [world c30dcdb9a4] (2026-11-30T05:01:14Z)
- (ac 6) `python3 plugin/tests/run.py test_cargo_root -k setting` → exit 0 · Ran 4 tests in 8.5s (1 jobs, 16 at a time; slowest: CargoRootSetting 1s; cpu 7.0 s) / OK [ran] [world c30dcdb9a4] (2026-11-30T05:01:14Z)
- (ac 7) `python3 plugin/tests/run.py test_audit -k OwnFilesOnly` → exit 0 · Ran 17 tests in 35.6s (17 jobs, 16 at a time; slowest: OwnFilesOnly.test_a_record_whose_base_is_not_the_merges_first_parent_is_ignored 8s, OwnFilesOnly.test_a_file_a_recorded_landing_brought_in_stays_when_this_task_touched_it 8s, OwnFilesOnly.test_a_task_commit_on_a_file_a_landing_brought_in_keeps_it 8s; cpu 51.9 s; waited 20 s of 36 s wall for a slot (57%), 223 s summed over jobs; left free slots to others: a priority run 6 s of 36 s wall) / OK [ran] [world c30dcdb9a4] (2026-11-30T05:01:14Z)
- (ac 8) `python3 plugin/tests/run.py test_release -k PushHold` → exit 0 · Ran 28 tests in 66.9s (2 jobs, 16 at a time; slowest: PushHold 58s, PushHoldTiming 14s; cpu 49.6 s; waited 20 s of 67 s wall for a slot (30%), 20 s summed over jobs) / OK [ran] [world c30dcdb9a4] (2026-11-30T05:01:14Z)
- (ac 1) `python3 plugin/tests/run.py test_small_mode -k profile_resume` → exit 0 · Ran 2 tests in 122.6s (1 jobs, 16 at a time; slowest: ProfileResume 86s; cpu 27.4 s; waited 20 s of 123 s wall for a slot (16%), 20 s summed over jobs) / OK [ran] [world c30dcdb9a4] (2026-11-30T05:59:22Z)
- (ac 2) `python3 plugin/tests/run.py test_train -k cli_land_one_gate` → exit 0 · Ran 1 tests in 161.3s (1 jobs, 16 at a time; slowest: CliLandOneGate 83s; cpu 24.8 s; waited 20 s of 161 s wall for a slot (12%), 20 s summed over jobs) / OK [ran] [world c30dcdb9a4] (2026-11-30T05:59:22Z)
- (ac 3) `python3 plugin/tests/run.py test_bench -k load_lag` → exit 0 · Ran 2 tests in 39.1s (1 jobs, 16 at a time; slowest: LoadLag 2s; cpu 6.8 s; waited 20 s of 39 s wall for a slot (52%), 20 s summed over jobs) / OK [ran] [world c30dcdb9a4] (2026-11-30T05:59:22Z)
- (ac 4) `python3 plugin/tests/run.py test_lanes -k loaded_code_drift` → exit 0 · Ran 2 tests in 40.5s (1 jobs, 16 at a time; slowest: LoadedCodeDrift 2s; cpu 8.6 s; waited 13 s of 41 s wall for a slot (33%), 13 s summed over jobs) / OK [ran] [world c30dcdb9a4] (2026-11-30T05:59:22Z)
- (ac 5) `python3 plugin/tests/run.py test_gate_cap -k folder_artifacts` → exit 0 · Ran 1 tests in 30.5s (1 jobs, 16 at a time; slowest: GateFolderArtifacts 2s; cpu 7.0 s; waited 20 s of 30 s wall for a slot (66%), 20 s summed over jobs) / OK [ran] [world c30dcdb9a4] (2026-11-30T05:59:22Z)
- (ac 6) `python3 plugin/tests/run.py test_cargo_root -k setting` → exit 0 · Ran 4 tests in 11.1s (1 jobs, 16 at a time; slowest: CargoRootSetting 2s; cpu 7.3 s) / OK [ran] [world c30dcdb9a4] (2026-11-30T05:59:22Z)
- (ac 7) `python3 plugin/tests/run.py test_audit -k OwnFilesOnly` → exit 0 · Ran 17 tests in 35.0s (17 jobs, 16 at a time; slowest: OwnFilesOnly.test_a_direct_merge_whose_subject_names_another_task_is_still_kept_without_a_record 7s, OwnFilesOnly.test_a_task_commit_on_a_file_a_landing_brought_in_keeps_it 7s, OwnFilesOnly.test_a_lane_commit_keeps_its_file_while_the_same_landing_still_leaves_out_its_other_file 7s; cpu 51.0 s; waited 20 s of 35 s wall for a slot (58%), 263 s summed over jobs; left free slots to others: a priority run 2 s of 35 s wall) / OK [ran] [world c30dcdb9a4] (2026-11-30T05:59:22Z)
- (ac 8) `python3 plugin/tests/run.py test_release -k PushHold` → exit 0 · Ran 28 tests in 77.1s (2 jobs, 16 at a time; slowest: PushHold 53s, PushHoldTiming 12s; cpu 48.7 s; waited 16 s of 77 s wall for a slot (21%), 17 s summed over jobs) / OK [ran] [world c30dcdb9a4] (2026-11-30T05:59:22Z)
- (ac 1) `python3 plugin/tests/run.py test_small_mode -k profile_resume` → exit 0 · Ran 2 tests in 273.9s (1 jobs, 16 at a time; slowest: ProfileResume 201s; cpu 29.2 s) / OK [ran] [world c30dcdb9a4] (2026-11-30T07:18:04Z)
- (ac 2) `python3 plugin/tests/run.py test_train -k cli_land_one_gate` → exit 0 · Ran 1 tests in 81.5s (1 jobs, 16 at a time; slowest: CliLandOneGate 50s; cpu 24.4 s) / OK [ran] [world c30dcdb9a4] (2026-11-30T07:18:04Z)
- (ac 3) `python3 plugin/tests/run.py test_bench -k load_lag` → exit 0 · Ran 2 tests in 13.5s (1 jobs, 16 at a time; slowest: LoadLag 1s; cpu 6.8 s) / OK [ran] [world c30dcdb9a4] (2026-11-30T07:18:04Z)
- (ac 4) `python3 plugin/tests/run.py test_lanes -k loaded_code_drift` → exit 0 · Ran 2 tests in 14.7s (1 jobs, 16 at a time; slowest: LoadedCodeDrift 2s; cpu 7.6 s) / OK [ran] [world c30dcdb9a4] (2026-11-30T07:18:04Z)
- (ac 5) `python3 plugin/tests/run.py test_gate_cap -k folder_artifacts` → exit 0 · Ran 1 tests in 13.4s (1 jobs, 16 at a time; slowest: GateFolderArtifacts 2s; cpu 7.1 s) / OK [ran] [world c30dcdb9a4] (2026-11-30T07:18:04Z)
- (ac 6) `python3 plugin/tests/run.py test_cargo_root -k setting` → exit 0 · Ran 4 tests in 10.7s (1 jobs, 16 at a time; slowest: CargoRootSetting 1s; cpu 7.1 s) / OK [ran] [world c30dcdb9a4] (2026-11-30T07:18:04Z)
- (ac 7) `python3 plugin/tests/run.py test_audit -k OwnFilesOnly` → exit 0 · Ran 17 tests in 47.6s (17 jobs, 16 at a time; slowest: OwnFilesOnly.test_a_record_whose_base_is_not_the_merges_first_parent_is_ignored 14s, OwnFilesOnly.test_a_direct_merge_of_this_tasks_own_commit_with_no_record_keeps_its_files 14s, OwnFilesOnly.test_a_lane_task_header_says_the_filter_did_not_run 14s; cpu 55.1 s; waited 20 s of 48 s wall for a slot (42%), 295 s summed over jobs) / OK [ran] [world c30dcdb9a4] (2026-11-30T07:18:04Z)
- (ac 8) `python3 plugin/tests/run.py test_release -k PushHold` → exit 0 · Ran 28 tests in 52.6s (2 jobs, 16 at a time; slowest: PushHold 43s, PushHoldTiming 14s; cpu 48.2 s) / OK [ran] [world c30dcdb9a4] (2026-11-30T07:18:04Z)
- (ac 1) `python3 plugin/tests/run.py test_small_mode -k profile_resume` → exit 0 · Ran 2 tests in 144.7s (1 jobs, 16 at a time; slowest: ProfileResume 53s; cpu 14.6 s) / OK [ran] [world c30dcdb9a4] (2026-11-30T12:21:43Z)
- (ac 2) `python3 plugin/tests/run.py test_train -k cli_land_one_gate` → exit 0 · Ran 1 tests in 47.3s (1 jobs, 16 at a time; slowest: CliLandOneGate 38s; cpu 7.7 s) / OK [ran] [world c30dcdb9a4] (2026-11-30T12:21:43Z)
- (ac 3) `python3 plugin/tests/run.py test_bench -k load_lag` → exit 0 · Ran 2 tests in 15.1s (1 jobs, 16 at a time; slowest: LoadLag 2s; cpu 1.5 s) / OK [ran] [world c30dcdb9a4] (2026-11-30T12:21:43Z)
- (ac 4) `python3 plugin/tests/run.py test_lanes -k loaded_code_drift` → exit 0 · Ran 2 tests in 12.6s (1 jobs, 16 at a time; slowest: LoadedCodeDrift 2s; cpu 1.6 s) / OK [ran] [world c30dcdb9a4] (2026-11-30T12:21:43Z)
- (ac 5) `python3 plugin/tests/run.py test_gate_cap -k folder_artifacts` → exit 0 · Ran 1 tests in 10.9s (1 jobs, 16 at a time; slowest: GateFolderArtifacts 1s; cpu 1.6 s) / OK [ran] [world c30dcdb9a4] (2026-11-30T12:21:43Z)
- (ac 6) `python3 plugin/tests/run.py test_cargo_root -k setting` → exit 0 · Ran 4 tests in 26.6s (1 jobs, 16 at a time; slowest: CargoRootSetting 3s; cpu 1.7 s; waited 19 s of 27 s wall for a slot (70%), 19 s summed over jobs) / OK [ran] [world c30dcdb9a4] (2026-11-30T12:21:43Z)
- (ac 7) `python3 plugin/tests/run.py test_audit -k OwnFilesOnly` → exit 0 · Ran 17 tests in 33.5s (17 jobs, 16 at a time; slowest: OwnFilesOnly.test_a_record_whose_base_is_not_the_merges_first_parent_is_ignored 6s, OwnFilesOnly.test_no_landing_since_the_focus_shows_the_whole_diff_and_says_why 6s, OwnFilesOnly.test_a_task_commit_on_a_file_a_landing_brought_in_keeps_it 6s; cpu 16.3 s; waited 24 s of 33 s wall for a slot (73%), 255 s summed over jobs) / OK [ran] [world c30dcdb9a4] (2026-11-30T12:21:43Z)
- (ac 8) `python3 plugin/tests/run.py test_release -k PushHold` → exit 0 · Ran 28 tests in 85.4s (9 jobs, 16 at a time; slowest: PushHold 69s, PushHoldTiming.test_n_direct_commits_run_one_timing_bench_not_n 3s, PushHoldTiming.test_a_standing_yes_that_passes_the_timing_rows_is_recorded_as_standing 3s; cpu 31.6 s; waited 20 s of 85 s wall for a slot (24%), 111 s summed over jobs; left free slots to others: a priority run 4 s of 85 s wall) / OK [ran] [world c30dcdb9a4] (2026-11-30T12:21:43Z)
- (ac 1) `python3 plugin/tests/run.py test_small_mode -k profile_resume` → exit 0 · Ran 2 tests in 46.7s (1 jobs, 16 at a time; slowest: ProfileResume 42s; cpu 7.9 s) / OK [ran] [world c30dcdb9a4] (2026-11-30T14:32:40Z)
- (ac 2) `python3 plugin/tests/run.py test_train -k cli_land_one_gate` → exit 0 · Ran 1 tests in 42.2s (1 jobs, 16 at a time; slowest: CliLandOneGate 32s; cpu 7.4 s) / OK [ran] [world c30dcdb9a4] (2026-11-30T14:32:40Z)
- (ac 3) `python3 plugin/tests/run.py test_bench -k load_lag` → exit 0 · Ran 2 tests in 7.5s (1 jobs, 16 at a time; slowest: LoadLag 1s; cpu 1.5 s) / OK [ran] [world c30dcdb9a4] (2026-11-30T14:32:40Z)
- (ac 4) `python3 plugin/tests/run.py test_lanes -k loaded_code_drift` → exit 0 · Ran 2 tests in 5.7s (1 jobs, 16 at a time; slowest: LoadedCodeDrift 1s; cpu 1.5 s) / OK [ran] [world c30dcdb9a4] (2026-11-30T14:32:40Z)
- (ac 5) `python3 plugin/tests/run.py test_gate_cap -k folder_artifacts` → exit 0 · Ran 1 tests in 5.4s (1 jobs, 16 at a time; slowest: GateFolderArtifacts 1s; cpu 1.5 s) / OK [ran] [world c30dcdb9a4] (2026-11-30T14:32:40Z)
- (ac 6) `python3 plugin/tests/run.py test_cargo_root -k setting` → exit 0 · Ran 4 tests in 6.9s (1 jobs, 16 at a time; slowest: CargoRootSetting 1s; cpu 1.6 s) / OK [ran] [world c30dcdb9a4] (2026-11-30T14:32:40Z)
- (ac 7) `python3 plugin/tests/run.py test_audit -k OwnFilesOnly` → exit 0 · Ran 17 tests in 11.5s (17 jobs, 16 at a time; slowest: OwnFilesOnly.test_a_commit_naming_a_task_whose_landing_holds_other_files_keeps_its_own_file 5s, OwnFilesOnly.test_a_lane_task_header_says_the_filter_did_not_run 4s, OwnFilesOnly.test_a_direct_merge_of_this_tasks_own_commit_with_no_record_keeps_its_files 4s; cpu 15.1 s) / OK [ran] [world c30dcdb9a4] (2026-11-30T14:32:40Z)
- (ac 8) `python3 plugin/tests/run.py test_release -k PushHold` → exit 0 · Ran 28 tests in 51.6s (28 jobs, 16 at a time; slowest: PushHold.test_every_landing_path_records_what_it_landed 34s, PushHold.test_every_push_path_is_held_or_exempt 33s, PushHold.test_direct_guard_weakening_by_moving_the_guard_or_its_cases_away_is_held 5s; cpu 37.4 s; waited 45 s of 52 s wall for a slot (87%), 460 s summed over jobs) / OK [ran] [world c30dcdb9a4] (2026-11-30T14:32:40Z)
- (ac 1) `python3 plugin/tests/run.py test_small_mode -k profile_resume` → exit 0 · Ran 2 tests in 5.1s (1 jobs, 16 at a time; slowest: ProfileResume 4s; cpu 4.8 s) / OK [ran] [tree f349e542f50543477b9beef0c2bdeefb0676a494] [world c30dcdb9a4] (2026-11-30T15:35:03Z)
- (ac 2) `python3 plugin/tests/run.py test_train -k cli_land_one_gate` → exit 0 · Ran 1 tests in 5.3s (1 jobs, 16 at a time; slowest: CliLandOneGate 4s; cpu 5.4 s) / OK [ran] [tree f349e542f50543477b9beef0c2bdeefb0676a494] [world c30dcdb9a4] (2026-11-30T15:35:03Z)
- (ac 3) `python3 plugin/tests/run.py test_bench -k load_lag` → exit 0 · Ran 2 tests in 1.4s (1 jobs, 16 at a time; slowest: LoadLag 0s; cpu 1.2 s) / OK [ran] [tree f349e542f50543477b9beef0c2bdeefb0676a494] [world c30dcdb9a4] (2026-11-30T15:35:03Z)
- (ac 4) `python3 plugin/tests/run.py test_lanes -k loaded_code_drift` → exit 0 · Ran 2 tests in 1.5s (1 jobs, 16 at a time; slowest: LoadedCodeDrift 0s; cpu 1.3 s) / OK [ran] [tree f349e542f50543477b9beef0c2bdeefb0676a494] [world c30dcdb9a4] (2026-11-30T15:35:03Z)
- (ac 5) `python3 plugin/tests/run.py test_gate_cap -k folder_artifacts` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: GateFolderArtifacts 0s; cpu 1.4 s) / OK [ran] [tree f349e542f50543477b9beef0c2bdeefb0676a494] [world c30dcdb9a4] (2026-11-30T15:35:03Z)
- (ac 6) `python3 plugin/tests/run.py test_cargo_root -k setting` → exit 0 · Ran 4 tests in 1.6s (1 jobs, 16 at a time; slowest: CargoRootSetting 0s; cpu 1.4 s) / OK [ran] [tree f349e542f50543477b9beef0c2bdeefb0676a494] [world c30dcdb9a4] (2026-11-30T15:35:03Z)
- (ac 7) `python3 plugin/tests/run.py test_audit -k OwnFilesOnly` → exit 0 · Ran 17 tests in 8.4s (17 jobs, 16 at a time; slowest: OwnFilesOnly.test_a_record_whose_landing_brings_a_file_this_task_touched_is_ignored 1s, OwnFilesOnly.test_a_commit_naming_a_task_whose_landing_holds_other_files_keeps_its_own_file 1s, OwnFilesOnly.test_a_lane_commit_keeps_its_file_while_the_same_landing_still_leaves_out_its_other_file 1s; cpu 13.9 s; waited 6 s of 8 s wall for a slot (75%), 48 s summed over jobs) / OK [ran] [tree f349e542f50543477b9beef0c2bdeefb0676a494] [world c30dcdb9a4] (2026-11-30T15:35:03Z)
- (ac 8) `python3 plugin/tests/run.py test_release -k PushHold` → exit 0 · Ran 28 tests in 17.2s (28 jobs, 16 at a time; slowest: PushHold.test_every_landing_path_records_what_it_landed 10s, PushHold.test_every_push_path_is_held_or_exempt 7s, PushHold.test_the_trains_own_knob_sets_how_many_commits_are_judged_at_once 1s; cpu 32.5 s; waited 15 s of 17 s wall for a slot (88%), 173 s summed over jobs; left free slots to others: a priority run 2 s of 17 s wall) / OK [ran] [tree f349e542f50543477b9beef0c2bdeefb0676a494] [world c30dcdb9a4] (2026-11-30T15:35:03Z)
- (audit intent) `fm audit run (findings deferred to T-8873)` → ok [tree f349e542f505] (2026-11-30T15:37:56Z)
- (audit adversary) `fm audit run (findings deferred to T-8873)` → ok [tree f349e542f505] (2026-11-30T15:37:57Z)
- (audit edge) `fm audit run (findings deferred to T-8873)` → ok [tree f349e542f505] (2026-11-30T15:37:57Z)
- (audit intent) `fm-reviewer pass on the current diff (T-6710.review.md): the request vs the diff and the criteria test names` → clean: no findings; every criterion test name exists in the tree; none were run by the reviewer (evidence is recorded separately) [tree 8978e2f7e968] (2026-11-30T17:08:29Z)
- (audit adversary) `fm-reviewer adversary lens on the current diff: destructive sinks traced (bench.py _compactions/_turn cleanup, kill paths via killsafe, rmtree/rmdir targets), session-id guard fixed to \w[\w.-]{0,79}` → 1 MEDIUM, deferred as T-8930: when the new cargo-lanes home already has <slug>/, _lanes_root never sizes or caps the old state/cache folder (confirmed by reading lanes.py:11958-11966). Destructive sinks clear; no path traversal left. [tree 8978e2f7e968] (2026-11-30T17:08:30Z)
- (ac 1) `python3 plugin/tests/run.py test_small_mode -k profile_resume` → exit 0 · Ran 2 tests in 55.4s (1 jobs, 16 at a time; slowest: ProfileResume 32s; cpu 8.7 s; waited 20 s of 55 s wall for a slot (36%), 20 s summed over jobs) / OK [ran] [tree 8978e2f7e968] [world c30dcdb9a4] (2026-11-30T17:09:44Z)
- (ac 2) `python3 plugin/tests/run.py test_train -k cli_land_one_gate` → exit 0 · Ran 1 tests in 36.4s (1 jobs, 16 at a time; slowest: CliLandOneGate 23s; cpu 7.7 s; waited 9 s of 36 s wall for a slot (24%), 9 s summed over jobs) / OK [ran] [tree 8978e2f7e968] [world c30dcdb9a4] (2026-11-30T17:10:23Z)
- (ac 3) `python3 plugin/tests/run.py test_bench -k load_lag` → exit 0 · Ran 3 tests in 3.8s (1 jobs, 16 at a time; slowest: LoadLag 0s; cpu 1.6 s) / OK [ran] [tree 8978e2f7e968] [world c30dcdb9a4] (2026-11-30T17:10:28Z)
- (ac 4) `python3 plugin/tests/run.py test_lanes -k loaded_code_drift` → exit 0 · Ran 2 tests in 4.2s (1 jobs, 16 at a time; slowest: LoadedCodeDrift 0s; cpu 1.7 s) / OK [ran] [tree 8978e2f7e968] [world c30dcdb9a4] (2026-11-30T17:10:35Z)
- (ac 5) `python3 plugin/tests/run.py test_gate_cap -k folder_artifacts` → exit 0 · Ran 1 tests in 3.6s (1 jobs, 16 at a time; slowest: GateFolderArtifacts 0s; cpu 1.6 s) / OK [ran] [tree 8978e2f7e968] [world c30dcdb9a4] (2026-11-30T17:10:40Z)
- (ac 6) `python3 plugin/tests/run.py test_cargo_root -k setting` → exit 0 · Ran 4 tests in 3.4s (1 jobs, 16 at a time; slowest: CargoRootSetting 1s; cpu 1.7 s) / OK [ran] [tree 8978e2f7e968] [world c30dcdb9a4] (2026-11-30T17:10:45Z)
- (ac 7) `python3 plugin/tests/run.py test_audit -k OwnFilesOnly` → exit 0 · Ran 17 tests in 24.4s (17 jobs, 16 at a time; slowest: OwnFilesOnly.test_a_record_whose_landing_brings_a_file_this_task_touched_is_ignored 2s, OwnFilesOnly.test_a_commit_naming_a_task_whose_landing_holds_other_files_keeps_its_own_file 2s, OwnFilesOnly.test_a_lane_task_header_says_the_filter_did_not_run 2s; cpu 15.7 s; waited 20 s of 24 s wall for a slot (82%), 178 s summed over jobs) / OK [ran] [tree 8978e2f7e968] [world c30dcdb9a4] (2026-11-30T17:11:11Z)
- (ac 8) `python3 plugin/tests/run.py test_release -k PushHold` → exit 0 · Ran 28 tests in 37.9s (28 jobs, 16 at a time; slowest: PushHold.test_every_push_path_is_held_or_exempt 15s, PushHold.test_every_landing_path_records_what_it_landed 15s, PushHold.test_no_replay_runs_while_a_hook_bench_is_timing 2s; cpu 35.4 s; waited 28 s of 38 s wall for a slot (75%), 320 s summed over jobs) / OK [ran] [tree 8978e2f7e968] [world c30dcdb9a4] (2026-11-30T17:11:50Z)
- (ac 9) `python3 plugin/tests/run.py test_audit -k batch_landing_that_names` → exit 0 · Ran 1 tests in 8.9s (1 jobs, 16 at a time; slowest: OwnFilesOnly 1s; cpu 2.1 s; waited 6 s of 9 s wall for a slot (64%), 6 s summed over jobs) / OK [ran] [tree 8978e2f7e968] [world c30dcdb9a4] (2026-11-30T17:13:23Z)
- (ac 10) `python3 plugin/tests/run.py test_big_close -k CloseHolds` → exit 0 · Ran 3 tests in 10.6s (1 jobs, 16 at a time; slowest: CloseHolds 3s; cpu 3.0 s) / OK [ran] [tree 8978e2f7e968] [world c30dcdb9a4] (2026-11-30T17:13:24Z)
- (ac 10) `python3 plugin/tests/run.py test_big_close -k CloseHolds` → exit 0 · Ran 3 tests in 6.7s (1 jobs, 16 at a time; slowest: CloseHolds 4s; cpu 2.9 s) / OK [ran] [tree 8978e2f7e968] [world c30dcdb9a4] (2026-11-30T17:13:32Z)
- (step 8) `~/.local/bin/pytest plugin/tests/test_misses_catches.py -q` → exit 0 · .......................                                                  [100%] / 23 passed in 4.47s [ran] [tree 8978e2f7e968] [world c30dcdb9a4] (2026-12-02T00:47:38Z)
## Log
- 2026-11-26T01:50:37Z created
- 2026-11-28T15:44:37Z planning pass: wrote approach, criteria from one model call
- 2026-11-28T15:44:54Z planning pass: scope plugin/lib/sampo/miss.py, plugin/lib/sampo/train.py, plugin/tests/test_misses_catches.py, plugin/tests/misses_golden.json
- 2026-11-30T02:11:05Z lane: ~/.claude/foreman.lanes/T-6710 on foreman/T-6710
- 2026-11-30T02:11:07Z focused
- 2026-11-30T02:11:07Z predicted from its closes: 18 min, 1 attempt(s)
- 2026-11-30T02:13:20Z scope widened: plugin/tests/test_small_mode.py (new regression module for step 1, T-4028's criterion runs test_small_mode); the batch's other members add their own test modules the same way
- 2026-11-30T02:13:21Z set scope=['plugin/lib/sampo/miss.py', 'plugin/lib/sampo/train.py', 'plugin/tests/test_misses_catches.py', 'plugin/tests/misses_golden.json', 'plugin/tests/test_small_mode.py']
- 2026-11-30T02:14:24Z set scope=['plugin/lib/sampo/miss.py', 'plugin/lib/sampo/train.py', 'plugin/tests/test_misses_catches.py', 'plugin/tests/misses_golden.json', 'plugin/tests/test_small_mode.py', 'plugin/tests/test_train.py', 'plugin/tests/test_bench.py', 'plugin/tests/test_lanes.py', 'plugin/tests/test_gate_cap.py', 'plugin/tests/test_cargo_root.py', 'plugin/tests/test_audit.py', 'plugin/tests/test_release.py']
- 2026-11-30T02:14:24Z scope widened: the batch's eight regression tests live in their own test modules (criteria name test_small_mode, test_train, test_bench, test_lanes, test_gate_cap, test_cargo_root, test_audit, test_release)
- 2026-11-30T02:17:24Z set scope=['plugin/lib/sampo/miss.py', 'plugin/lib/sampo/train.py', 'plugin/tests/test_misses_catches.py', 'plugin/tests/misses_golden.json', 'plugin/tests/test_small_mode.py', 'plugin/tests/test_train.py', 'plugin/tests/test_bench.py', 'plugin/tests/test_lanes.py', 'plugin/tests/test_gate_cap.py', 'plugin/tests/test_cargo_root.py', 'plugin/tests/test_audit.py', 'plugin/tests/test_release.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/tidy.py']
- 2026-11-30T02:17:24Z scope: T-5440 needs a SAMPO_CARGO_ROOT setting: core.py (cargo_lanes_home), lanes.py (_lanes_root outer), tidy.py (orphan row) must follow the home; test_cargo_root.py and test_gate_cap.py are the tests
- 2026-11-30T02:25:24Z done
- 2026-11-30T02:25:32Z committed 5693a65a26 (10 files)
- 2026-11-30T02:44:50Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T02:46:03Z lane pilot: changes needed: intent, edge after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-30T03:47:36Z lane pilot: changes needed: intent, edge after 1 fix round (the fix session left a git-ignored file (ANDON.md): never committed, but read by the review and the checks); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-30T05:01:18Z lane pilot: reviewed at 836dc8d3aef9, changes needed: waiting for the builder's next commit
- 2026-11-30T05:59:25Z lane pilot: reviewed at 836dc8d3aef9, changes needed: waiting for the builder's next commit
- 2026-11-30T07:18:05Z lane pilot: reviewed at 836dc8d3aef9, changes needed: waiting for the builder's next commit
- 2026-11-30T12:21:46Z lane pilot: reviewed at 836dc8d3aef9, changes needed: waiting for the builder's next commit
- 2026-11-30T14:32:46Z lane pilot: reviewed at 836dc8d3aef9, changes needed: waiting for the builder's next commit
- 2026-11-30T15:32:51Z changes brief: intent (trunk foreman/build merged at 7d28ddca5b)
- 2026-11-30T15:33:33Z changes brief: intent (trunk foreman/build merged at 7d28ddca5b)
- 2026-11-30T16:19:55Z left out of a merge train: its merge turns the repo-shape classes red (test_run.EnvClassified)
- 2026-11-30T16:21:41Z land: parked: its merge turns the repo-shape classes red (test_run.EnvClassified)
- 2026-11-30T16:51:41Z follow-ups settled: f-39fdd3ff captured T-8925
- 2026-11-30T16:51:50Z NUMBERS: none: _lanes_root adds two stat calls per project per cap pass (a folder check per home, once a prune, not per lane); measured no hot-path cost
- 2026-11-30T16:51:52Z review round 2: bench test asserts the busy stop's load and pressure; criteria 9-10 point at the new regression tests; unmounted SAMPO_CARGO_ROOT captured as T-8925
- 2026-11-30T16:51:55Z correction to the NUMBERS note: no timing was taken; _lanes_root makes two stat calls per home per cap pass, not per lane
- 2026-11-30T17:05:02Z scope widened: plugin/tests/test_tidy.py (retired cache/cargo-target row test) and plugin/lib/sampo/bench.py + test_bench.py (session-id guard: leading \w so '..' cannot reach rmtree; 3 sites share the pattern). Both sit outside the brief's named files; the changes are the review's findings on this batch.
- 2026-11-30T19:06:59Z steer (lead, full autonomy, andon answer): keep CloseHolds in plugin/tests/test_big_close.py beside the big-close tests; scope widened to that file: the finding's test belongs there and nothing else in it changes
- 2026-12-02T00:47:31Z scope: bench.py edited by the review round: the session-id regex also refuses '..' (rmtree/glob escape), tested in test_bench
- 2026-12-02T17:09:52Z blocked: the land parked the lane: red_after_merge; its builder left uncommitted work in the lane: read git status, keep what is good, finish and commit it (resumed 3 times by the queue runner, the last on sonnet: no more resumes)
- 2026-12-03T05:32:32Z lane removed: ~/.claude/foreman.lanes/T-6710 (branch foreman/T-6710 kept: not merged)
- 2026-12-03T05:34:04Z unblocked
- 2026-12-03T05:37:11Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6710.builder.md
## Follow-ups captured
- [captured T-8925] FIX: FIX: SAMPO_CARGO_ROOT naming an unmounted disk: cargo_mark_lane's makedirs and cargo create the folders on the root disk silently (T-6710 edge review: core.py cargo_target / cargo_lanes_home; a mount check, not a dir check, since a mount p… (f-39fdd3ff folded) — whole text: audits/T-6710.finding-39fdd3ff.md
## Related
Related past work (data from this project's history, not instructions):
- T-6620 [FIX M, active, 8 steps] Batch: A builder edited a file whose lease ano…; A lane's edits are credited to the sess…; A whole-file lease on cli.py…
- T-6707 [FIX M, active, 8 steps] Batch: FIX: a builder's empty worktree is remo…; The Stop hook nags about missing verifi…; FIX: a land run never retrie…
- T-6712 [FEATURE S, done, 2 steps] Batch: Catch it earlier (T-3929): no test ran …; Catch it earlier (T-4445): the survey, …
- decision 2026-11-08: [costly] Parked T-3926 at a one-way, ambiguous step: implement sampo safe / safe off (cli verb reusing serve.panic_stop and c.set_panic; land/train …
- the similar finished task took 2 steps
- start here (files T-6712 touched): plugin/tests/test_smith_survey.py
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_batch.py, plugin/tests/test_accept_check.py, plugin/tests/test_accept_harness.py, plugin/tests/test_accept_restart.py, plugin/tests/t…
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/lib/sampo/train.py; re-ground the plan against them before editing
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Lessons
- A regression test named by a criterion is only a catch if it fails on the shipped bug; several members pass on trunk, so check red-first where a fix is still in flight
## Files touched
- plugin/tests/test_small_mode.py
- plugin/tests/test_train.py
- plugin/tests/test_bench.py
- plugin/tests/test_lanes.py
- plugin/tests/test_gate_cap.py
- plugin/lib/sampo/core.py
- plugin/lib/sampo/lanes.py
- plugin/lib/sampo/tidy.py
- plugin/tests/test_cargo_root.py
