---
id: T-7857
type: FIX
tier: M
status: done
priority: urgent
scope: [plugin/tests/test_guard.py, plugin/tests/test_guard_pipes.py, plugin/tests/test_guard_sampo.py, plugin/tests/test_guard_try.py, plugin/lib/sampo/train.py, plugin/tests/test_train.py]
depends_on: []
source: discovered
created: 2026-11-29T04:40:47Z
updated: 2026-11-29T14:40:03Z
asked: derived
builder_model: haiku
base: e6b66b4e6f294b29f2618ac6da652e39ed5b01ed
base_tree: 58b6913cde6306fd74c47c4891d1493e39dda3d0
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-29T05:05:24Z
plan0_scope: [plugin/tests/test_guard.py, plugin/tests/test_guard_pipes.py, plugin/tests/test_guard_sampo.py, plugin/tests/test_guard_try.py, plugin/lib/sampo/train.py, plugin/tests/test_train.py]
builder_returned: 2026-11-29T05:26:58Z
returned_tip: b43d142fe72143731af240fce7f5f82401f3420d
pilot_for: 2026-11-29T05:26:58Z
review_tree: b02c7b0bd5d1
deferred_to: T-7871
deferred_tree: b02c7b0bd5d1
reviewed_tip: 0eaf203cf98eb282065294c80503cefbd7f3b553
ptier: risky
ptier_why: sensitive: plugin/tests/test_guard.py, plugin/tests/test_guard_option_inventory.py; hook, guard, schema or migration path: plugin/tests/test_guard.py, plugin/tests/test_guard_option_inventory.py
accepted_tip: 0eaf203cf98eb282065294c80503cefbd7f3b553
accepted_at: 1795930907.1
pilot_outcome: accepted
pilot_reason: 
pilot_done_for: 2026-11-29T05:26:58Z
pilot_done_tip: b43d142fe72143731af240fce7f5f82401f3420d
pilot_done_at: 2026-11-29T05:41:47Z
lane_stop: merged 2026-11-29T06:35:17Z
verified: strong
---
# Pipeline: guard test classes read the ambient PYTHON* variables, so a train's base and lanes park red on DataRead/SameAsFm; shape cull parks on base-red classes; option inventory red (exam model)
## Raw request
> Pipeline: guard test classes read the ambient PYTHON* variables, so a train's base and lanes park red on DataRead/SameAsFm; shape cull parks on base-red classes; option inventory red (exam model)
## Interpretation
Reading 1 (chosen): the trains park innocent lanes because classes are red on the base itself: the guard classes read the runner's ambient PYTHON* variables (_proved_py refuses a python reader when PYTHONPATH/PYTHONHOME is set; PYTHONPATH=/nonexistent reproduces DataRead and SameAsFm), and test_lanes.LaneStart (TimeoutError after 36 s) and test_lanes.SpeedNarrow (0 != 1) are red on trunk eacc49327b run alone; the cull then blames whichever lane's merge shows them. Reading 2 (ruled out): the parked lanes' own diffs break these classes; ruled out because the same classes fail on trunk with no lane merged.
## Assumptions (confidence)
## Acceptance criteria
- [x] the guard classes are green with PYTHONPATH set in the runner's env — verify with `PYTHONPATH=/nonexistent python3 plugin/tests/run.py test_guard test_guard_pipes test_guard_sampo test_guard_try`
- [x] _shape_cull never parks a lane on a class that is red on the base too (it judges by the base verdict per class) — verify with `python3 plugin/tests/run.py test_train -k shape`
- [x] the option inventory test is green ({'exam model': ['cmd_exam']} != {}) — verify with `python3 plugin/tests/run.py test_guard_option_inventory`
- [x] test_lanes.LaneStart (lock timeout in the lease take, TimeoutError after 36 s) and test_lanes.SpeedNarrow (lone carriage return, 0 != 1) are green on trunk; both were red on eacc49327b and parked T-2987 and T-6745 — verify with `python3 plugin/tests/run.py test_lanes -k LaneStart -k SpeedNarrow`
## Non-goals
## Approach (options → choice → why)
1) hermetic tests only (fails if: the land's env keeps leaking into other env-sensitive classes); 2) scrub at the spawn only (fails if: any other runner env leaks again); 3) both plus a base-verdict cull and the two test_lanes trunk reds fixed (fails if: a base red that is flaky passes on the base run and still parks a lane); 4) use what exists: train.py already keeps per-class base verdicts for its bisect, reuse them in _shape_cull instead of a new base run, and mock.patch.dict is the repo's env-isolation pattern (fails if: the bisect's base verdicts are not kept for the classes the cull sees); 5) do less: fix only the red classes and leave the cull (fails if: the next base red parks lanes the same way). Choice 3 (80%): the tests must not depend on the runner's env and the cull must never blame a lane for a base red.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/fmguard.py, plugin/tests/test_lane_train.py, docs/map/files-lib-6.md, plugin/lib/sampo/lanes.py, plugin/tests/test_lane_land.py; past FIXes T-5444, T-5472, T-6896, T-6950, T-7189.
## Execution prompt
## Steps
1. [x] Red first: a test that runs the DataRead and SameAsFm rows with PYTHONPATH set fails on trunk
2. [x] GuardCase and the classes in test_guard_pipes/sampo/try pop PYTHONINSPECT and fmguard._PY_PATH_VARS with mock.patch.dict in setUp, so the guard judges the rows hermetically
3. [x] Find where the land's runs get a PYTHON* variable (or an unreadable cwd for _shadowed) and scrub it at that spawn
4. [x] _shape_cull (train.py ~1637): a class red on the base is never this lane's red; test it
5. [x] Fix the exam model option-inventory red
6. [x] Fix test_lanes.LaneStart (lock timeout in the lease take) and test_lanes.SpeedNarrow (lone carriage return in a hook file), red on trunk: root-cause each, fix code or test to its contract
## Resume here
<!-- auto -->
- 2026-11-29T05:19:00Z step 4/6: _shape_cull (train.py ~1637): a class red on the base is never this lane's red; test it
- git: worktree-agent-ac24e47fd42a467af; 4 uncommitted: plugin/lib/sampo/train.py, plugin/tests/helpers.py, plugin/tests/test_guard.py, plugin/tests/test_train.py
- touched since last checkpoint: plugin/tests/test_guard.py, ANDON.md, plugin/tests/test_guard_try.py, plugin/tests/test_guard_pipes.py, plugin/tests/helpers.py, plugin/lib/sampo/train.py, .fm-scratch/runcls.py, plugin/tests/test_train.py
## Docs impact
none: the lane's commits change no docs file (drafted by the land)
## Verification evidence
- (ac 1) `PYTHONPATH=/nonexistent python3 plugin/tests/run.py test_guard test_guard_pipes test_guard_sampo test_guard_try` → ✗ exit 1 · Ran 238 tests in 75.4s (58 jobs, 16 at a time; slowest: OptionInventory 25s, Oracle 17s, GuardAgainstBash.test_fuzzed_forms_never_run_a_dangerous_call_unblocked 14s; cpu 285.2 s; waited 29 s of 75 s wall for a slot (39%), 211 s summed over jobs); 662 more green in the cache / FAILED (9 classes: test_guard_sampo.SameAsFm, test_guard_option_inventory.OptionInventory, test_guard_overrefusal.HeredocFilterTail, test_guard_writer_index.Allowed, test_guard.InterpreterWrites, +4 more) [ran] [world c30dcdb9a4] (2026-11-29T05:03:42Z)
- (ac 3) `python3 plugin/tests/run.py test_guard_option_inventory` → ✗ exit 1 · Ran 4 tests in 22.1s (1 jobs, 16 at a time; slowest: OptionInventory 17s; cpu 21.2 s); 8 more green in the cache / FAILED (1 classes: test_guard_option_inventory.OptionInventory) [ran] [world c30dcdb9a4] (2026-11-29T05:03:42Z)
- (ac 4) `python3 plugin/tests/run.py test_lanes -k LaneStart -k SpeedNarrow` → ✗ exit 1 · Ran 29 tests in 36.9s (15 jobs, 16 at a time; slowest: LaneStart.test_a_lock_timeout_in_the_lease_take_does_not_fail_the_start 36s, SpeedNarrow 1s, LaneStart.test_start_takes_the_scope_leases_but_not_one_another_session_holds 1s; cpu 9.5 s) / FAILED (2 classes: test_lanes.LaneStart.test_a_lock_timeout_in_the_lease_take_does_not_fail_the_start, test_lanes.SpeedNarrow) [ran] [world c30dcdb9a4] (2026-11-29T05:03:42Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree b02c7b0bd5d1] (2026-11-29T05:41:43Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree b02c7b0bd5d1] (2026-11-29T05:41:43Z)
- (audit intent) `fm audit run (findings deferred to T-7871)` → ok [tree b02c7b0bd5d1] (2026-11-29T05:41:44Z)
- (audit operator) `fm audit run (findings deferred to T-7871)` → ok [tree b02c7b0bd5d1] (2026-11-29T05:41:44Z)
- (audit maintainer) `fm audit run (findings deferred to T-7871)` → ok [tree b02c7b0bd5d1] (2026-11-29T05:41:45Z)
- (step 1) `python3 plugin/tests/run.py test_guard` → ✗ exit 1 · Ran 900 tests in 204.5s (304 jobs, 16 at a time; slowest: ScriptReadSpeed 26s, OptionInventory 26s, GuardAgainstBash.test_fuzzed_forms_never_run_a_dangerous_call_unblocked 16s; cpu 424.2 s; waited 169 s of 204 s wall for a slot (83%), 2248 s summed over jobs; left free slots to others: a priority run 29 s of 204 s wall); 26 more green in the cache / FAILED (1 classes: test_guard.DataPythonAfter) [ran] [tree d68129508671] [world c30dcdb9a4] (2026-11-29T07:56:03Z)
- (step 2) `python3 plugin/tests/run.py test_guard` → ✗ exit 1 · Ran 139 tests in 58.3s (28 jobs, 16 at a time; slowest: ScriptReadSpeed 24s, KnownVars 5s, Hook 3s; cpu 73.6 s); 773 more green in the cache / FAILED (1 classes: test_guard.DataPythonAfter) [ran] [tree d68129508671] [world c30dcdb9a4] (2026-11-29T07:57:03Z)
- (step 3) `python3 plugin/tests/run.py test_guard` → ✗ exit 1 · Ran 127 tests in 42.1s (34 jobs, 16 at a time; slowest: PluginChanges 10s, Refused 9s, KnownVars 5s; cpu 68.4 s); 785 more green in the cache / FAILED (1 classes: test_guard.DataPythonAfter) [ran] [tree d68129508671] [world c30dcdb9a4] (2026-11-29T07:57:47Z)
- (step 4) `python3 plugin/tests/run.py test_train` → ✗ exit 1 · Ran 388 tests in 282.8s (199 jobs, 16 at a time; slowest: PipelineLanesTrainFirst 136s, LeftoverKnownRed 34s, TrunkMoves 32s; cpu 580.6 s; waited 142 s of 283 s wall for a slot (50%), 1568 s summed over jobs; left free slots to others: a priority run 26 s of 283 s wall); 10 more green in the cache; joined 2 classes from a run beside this one (test_train_map_cap.MasterOverflow, test_train_map_cap.Symlinks: 10 of this run's tests) / FAILED (1 classes: test_train.ExcuseSitesKnownRed) [ran] [tree d68129508671] [world c30dcdb9a4] (2026-11-29T08:02:31Z)
- (step 5) `python3 plugin/tests/run.py test_guard_option_inventory` → exit 0 · Ran 0 tests in 2.9s (0 jobs, 16 at a time; slowest: ; cpu 2.7 s); 12 more green in the cache / OK [ran] [tree d68129508671] [world c30dcdb9a4] (2026-11-29T08:02:35Z)
- (step 6) `python3 plugin/tests/run.py test_lanes` → exit 0 · Ran 88 tests in 54.6s (44 jobs, 16 at a time; slowest: LaneRecovery 31s, Land 7s, RecordedAuditsCount 3s; cpu 74.7 s); 796 more green in the cache / OK [ran] [tree d68129508671] [world c30dcdb9a4] (2026-11-29T08:03:31Z)
- (ac 1) `PYTHONPATH=/nonexistent python3 plugin/tests/run.py test_guard test_guard_pipes test_guard_sampo test_guard_try` → exit 0 · Ran 902 tests in 99.3s (296 jobs, 16 at a time; slowest: ScriptReadSpeed 26s, SameAsFm 20s, Latency 18s; cpu 427.8 s; waited 62 s of 99 s wall for a slot (62%), 484 s summed over jobs; left free slots to others: fair share 2 s of 99 s wall); 68 more green in the cache / OK [ran] [tree c7e278fcd0b8] [world c30dcdb9a4] (2026-11-29T12:03:58Z)
- (ac 2) `python3 plugin/tests/run.py test_train -k shape` → exit 0 · Ran 14 tests in 1.9s (10 jobs, 16 at a time; slowest: SlimGate 1s, BehindAffected.test_behind_affected_a_head_that_changes_one_module_runs_its_classes_and_the_shape_pass_only 1s, BehindAffected.test_behind_affected_a_head_no_test_reaches_runs_the_shape_pass_alone 1s; cpu 5.1 s) / OK [ran] [tree c7e278fcd0b8] [world c30dcdb9a4] (2026-11-29T12:03:58Z)
- (ac 3) `python3 plugin/tests/run.py test_guard_option_inventory` → exit 0 · Ran 4 tests in 28.6s (1 jobs, 16 at a time; slowest: OptionInventory 22s; cpu 28.0 s); 8 more green in the cache / OK [ran] [tree c7e278fcd0b8] [world c30dcdb9a4] (2026-11-29T12:03:58Z)
- (ac 4) `python3 plugin/tests/run.py test_lanes -k LaneStart -k SpeedNarrow` → exit 0 · Ran 29 tests in 3.5s (15 jobs, 16 at a time; slowest: LaneStart.test_a_lock_timeout_in_the_lease_take_does_not_fail_the_start 2s, SpeedNarrow 1s, LaneStart.test_start_takes_the_scope_leases_but_not_one_another_session_holds 1s; cpu 10.4 s) / OK [ran] [tree c7e278fcd0b8] [world c30dcdb9a4] (2026-11-29T12:03:58Z)
- (step 1) `python3 plugin/tests/run.py test_guard` → exit 0 · Ran 104 tests in 50.2s (21 jobs, 16 at a time; slowest: ScriptReadSpeed 22s, InterpreterWrites 11s, HeredocFilterTail 11s; cpu 76.9 s); 866 more green in the cache / OK [ran] [tree c7e278fcd0b8] [world c30dcdb9a4] (2026-11-29T12:03:58Z)
- (step 2) `python3 plugin/tests/run.py test_guard` → exit 0 · Ran 104 tests in 50.2s (21 jobs, 16 at a time; slowest: ScriptReadSpeed 22s, InterpreterWrites 11s, HeredocFilterTail 11s; cpu 76.9 s); 866 more green in the cache / OK [ran] [tree c7e278fcd0b8] [world c30dcdb9a4] (2026-11-29T12:03:58Z)
- (step 3) `python3 plugin/tests/run.py test_guard` → exit 0 · Ran 104 tests in 50.2s (21 jobs, 16 at a time; slowest: ScriptReadSpeed 22s, InterpreterWrites 11s, HeredocFilterTail 11s; cpu 76.9 s); 866 more green in the cache / OK [ran] [tree c7e278fcd0b8] [world c30dcdb9a4] (2026-11-29T12:03:58Z)
- (step 4) `python3 plugin/tests/run.py test_train` → ✗ exit 1 · Ran 408 tests in 185.2s (200 jobs, 16 at a time; slowest: PipelineLanesTrainFirst 108s, TrunkMoves 31s, LeftoverKnownRed 26s; cpu 550.5 s; waited 72 s of 185 s wall for a slot (39%), 612 s summed over jobs; left free slots to others: fair share 9 s of 185 s wall) / FAILED (2 classes: test_train.EveryPathToTrunkIsReviewed.test_every_call_site_is_placed, test_train.ExcuseSitesKnownRed) [ran] [tree c7e278fcd0b8] [world c30dcdb9a4] (2026-11-29T12:03:58Z)
- (step 4) `python3 plugin/tests/run.py test_train` → ✗ exit 1 · Ran 383 tests in 114.1s (232 jobs, 16 at a time; slowest: PipelineLanesTrainFirst.test_live_default_batch_takes_one_express_and_twenty_ordinary_lanes_ … ne_lane_among_20_feature_lanes_trains_first_when_live 48s, TrunkMoves 31s; cpu 578.1 s; waited 89 s of 114 s wall for a slot (78%), 744 s summed over jobs; left free slots to others: fair share 5 s of 114 s wall); 26 more green in the cache / FAILED (2 classes: test_train.EveryPathToTrunkIsReviewed.test_every_call_site_is_placed, test_train.ExcuseSitesKnownRed.test_every_function_that_excuses_a_red_consults_the_lanes_own_tests_or_says_why_not) [ran] [tree 62ea3939c548] [world c30dcdb9a4] (2026-11-29T12:45:15Z)
- (step 4) `python3 plugin/tests/run.py test_train` → exit 0 · Ran 409 tests in 164.7s (261 jobs, 16 at a time; slowest: PipelineLanesTrainFirst.test_live_default_batch_takes_one_express_and_twenty_ordinary_lanes_as_one_train 76s, PipelineLanesTrainFirst.test_pipeline_lane_among_20_feature_lanes_trains_first_when_live 57s, TrunkMoves 31s; cpu 588.7 s; waited 125 s of 165 s wall for a slot (76%), 1171 s summed over jobs; left free slots to others: fair share 3 s of 165 s wall) / OK [ran] [tree b53573d59e82] [world c30dcdb9a4] (2026-11-29T14:22:03Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 0eaf203cf9)` → as recorded before the merge, after lane tip 0eaf203cf9 [tree b53573d59e82] (2026-11-29T14:22:03Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 0eaf203cf9)` → as recorded before the merge, after lane tip 0eaf203cf9 [tree b53573d59e82] (2026-11-29T14:22:03Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 0eaf203cf9)` → as recorded before the merge, after lane tip 0eaf203cf9 [tree b53573d59e82] (2026-11-29T14:22:03Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 0eaf203cf9)` → as recorded before the merge, after lane tip 0eaf203cf9 [tree b53573d59e82] (2026-11-29T14:22:03Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 0eaf203cf9)` → as recorded before the merge, after lane tip 0eaf203cf9 [tree b53573d59e82] (2026-11-29T14:22:03Z)
## Log
- 2026-11-29T04:40:47Z created
- 2026-11-29T04:40:58Z criterion 3 verify: `python3 plugin/tests/run.py test_option_inventory` → `python3 plugin/tests/run.py test_guard_option_inventory`
- 2026-11-29T04:40:58Z set priority=urgent
- 2026-11-29T04:59:08Z set priority=urgent
- 2026-11-29T04:59:09Z steer: widened to the two trunk reds that parked T-2987 and T-6745 at 22:54:50; builders test through sampo check --affected, since run.py is refused in lanes until T-7801 lands
- 2026-11-29T05:03:54Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-7857.builder.md
- 2026-11-29T05:05:24Z focused
- 2026-11-29T05:05:24Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-29T05:05:33Z focused
- 2026-11-29T06:35:17Z merged worktree-agent-ac24e47fd42a467af in merge train
- 2026-11-29T06:35:20Z scope: widened by the lane diff reviewed and merged at tip 0eaf203cf9 (land)
- 2026-11-29T06:35:20Z steps settled (land): step 1 took criterion 1's run (PYTHONPATH=/nonexistent python3 plugin/tests/run.py test_gu…)
- 2026-11-29T06:35:20Z steps settled (land): step 2 took criterion 1's run (PYTHONPATH=/nonexistent python3 plugin/tests/run.py test_gu…)
- 2026-11-29T06:35:20Z steps settled (land): step 3 took criterion 1's run (PYTHONPATH=/nonexistent python3 plugin/tests/run.py test_gu…)
- 2026-11-29T06:35:20Z steps settled (land): step 4 took criterion 1's run (PYTHONPATH=/nonexistent python3 plugin/tests/run.py test_gu…)
- 2026-11-29T06:35:20Z steps settled (land): step 5 took criterion 1's run (PYTHONPATH=/nonexistent python3 plugin/tests/run.py test_gu…)
- 2026-11-29T06:35:20Z steps settled (land): step 6 took criterion 1's run (PYTHONPATH=/nonexistent python3 plugin/tests/run.py test_gu…)
- 2026-11-29T06:35:26Z land: close refused: T-7857 not finished, nothing ran: 3 things missing; docs impact missing: --docs "<docs updated | none: why>"; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; its lane is kept @ 6a474aae9d48 0eaf203cf9 c1a435d2b696
- 2026-11-29T07:39:16Z land: close refused: T-7857 not finished, nothing ran: 3 things missing; docs impact missing: --docs "<docs updated | none: why>"; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; its lane is kept @ 6a474aae9d48 0eaf203cf9 1489c312520f
- 2026-11-29T08:12:39Z land: close refused: T-7857 not finished, nothing ran: 3 things missing; docs impact missing: --docs "<docs updated | none: why>"; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; its lane is kept @ 3c3c2cb3d1c2 0eaf203cf9 1c980878cec9
- 2026-11-29T08:57:36Z land: close refused: T-7857 not finished, nothing ran: 3 things missing; docs impact missing: --docs "<docs updated | none: why>"; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; its lane is kept @ 3c3c2cb3d1c2 0eaf203cf9 38dc6a09e8cb
- 2026-11-29T12:03:59Z land: close refused: T-7857 not finished; failing (recorded):; step 4: python3 plugin/tests/run.py test_train → ✗ exit 1 · Ran 408 tests in 185.2s (200 jobs, 16 at a time; slowest: PipelineLanesTrainFirst 108s, TrunkMoves 31s, LeftoverKnownRed 26s; cpu 550.5 s; waited 72 s of 185 s wall for a slot (39%), 612 s summed over jobs; left free slots to others: fair share 9 s of 185 s wall) / FAILED (2 classes: test_train.E… @ 08241ca05859 0eaf203cf9 d1ca1d619bd5
- 2026-11-29T12:45:15Z land: close refused: T-7857 not finished; failing (recorded):; step 4: python3 plugin/tests/run.py test_train → ✗ exit 1 · Ran 383 tests in 114.1s (232 jobs, 16 at a time; slowest: PipelineLanesTrainFirst.test_live_default_batch_takes_one_express_and_twenty_ordinary_lanes_ … ne_lane_among_20_feature_lanes_trains_first_when_live 48s, TrunkMoves 31s; cpu 578.1 s; waited 89 s of 114 s wall for a slot (78%), 744 s summed… @ f077b0ff3fc6 0eaf203cf9 f6d644e291c8
- 2026-11-29T14:22:10Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-29T14:22:15Z done
- 2026-11-29T14:22:15Z land: close commit pending
- 2026-11-29T14:40:02Z committed b876a06b56 (1 file)
- 2026-11-29T14:40:03Z land: close committed
- 2026-11-29T14:40:03Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-ac24e47fd42a467af
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-7666 [FIX M, planned, 4 steps] Live land moves trunk on a compile and 6 shape modules: run the whole-tree scan classes and the batch's affected classes, base reds forg…
- T-6681 [FIX M, blocked, 9 steps] Batch: Train smart blame (T-3602) blamed T-365…; FIX: merge train 4 left T-3931 out on a…; test_left_out prints a Resou… — lesson: Mod t…
- T-6231 [FIX M, blocked, 3 steps] Baseline red after T-6184: 11 classes still fail on trunk 542a38fa7 (ship refused 00:23)
- decision 2026-11-29: T-7793: the red_after_merge park is stale; no code change for it
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_batch.py, plugin/tests/test_accept_check.py, plugin/tests/test_accept_harness.py, plugin/tests/test_accept_restart.py, plugin/tests/t…
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Why not caught
none: not given by the lane's builder (drafted by the land; no catch-it-earlier follow-up is filed)
## Lessons
- none: not given by the lane's builder (drafted by the land; its code is on trunk)
## Plan gaps
- failed first: step 1 Red first: a test that runs the DataRead and SameAsFm rows with PYTHONPATH set fails on trunk
- failed first: step 2 GuardCase and the classes in test_guard_pipes/sampo/try pop PYTHONINSPECT and fmguard._PY_PATH_VARS…
- failed first: step 3 Find where the land's runs get a PYTHON* variable (or an unreadable cwd for _shadowed) and scrub it…
- failed first: step 4 _shape_cull (train.py ~1637): a class red on the base is never this lane's red; test it
## Files touched
- .fm-scratch/runcls.py
- plugin/tests/test_guard.py
- plugin/tests/test_guard_try.py
- plugin/tests/test_guard_pipes.py
- ANDON.md
- plugin/tests/helpers.py
- plugin/lib/sampo/train.py
- plugin/tests/test_train.py
- plugin/tests/test_guard_option_inventory.py
- .fm-scratch/dbg_cr.py
- plugin/tests/test_lanes.py
- .fm-scratch/dbg_lane.py
