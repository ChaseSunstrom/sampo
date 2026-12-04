---
id: T-5513
type: FEATURE
tier: M
status: done
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-22T01:51:08Z
updated: 2026-11-25T08:16:33Z
builder_model: haiku
base: 78c5bc21e921bb1f28824cfdaa8c84613a3f90da
base_tree: 17e81eb748962d142e9c6938183dd543b2961b2d
predict_minutes: 66
predict_attempts: 1
plan0_at: 2026-11-22T02:22:39Z
plan0_scope: []
lane_stop_tip: fbb56821c2fd4236df4723c85fe03681bb5799d6
recoveries: [merge_conflict@2026-11-22T08:49:46Z, merge_conflict@2026-11-22T18:57:51Z]
pilot_for: 2026-11-25T07:25:21Z
resolves: [merge_conflict@2026-11-22T16:16:05Z, merge_conflict@2026-11-22T18:00:03Z]
resolve_reported: cap
builder_returned: 2026-11-25T07:25:21Z
review_tree: 2ff8f85131cf
pilot_tip: 917078c5a2ca1c350002007940474d1875b6f3e5
pilot_code: 8e854546f207
pilot_ok: [adversary:917078c5a2ca1c350002007940474d1875b6f3e5, edge:917078c5a2ca1c350002007940474d1875b6f3e5]
changes_asked: lane-pilot
changes_asked_at: 2026-11-25T07:26:59Z
changes_asked_tree: 2ff8f85131cf
pilot_outcome: exception
pilot_done_for: 2026-11-25T07:25:21Z
pilot_done_tip: 917078c5a2ca1c350002007940474d1875b6f3e5
reviewed_tip: 917078c5a2ca1c350002007940474d1875b6f3e5
ptier: risky
ptier_why: sensitive: plugin/tests/test_sessions.py
accepted_tip: 917078c5a2ca1c350002007940474d1875b6f3e5
accepted_at: 1795591791.1
lane_stop: merged 2026-11-25T07:46:05Z
verified: strong
unproven: [meaning]
---
# FEATURE: prevent merge conflicts instead of resolving them: (1) measure which files…
## Raw request
> FEATURE: prevent merge conflicts instead of resolving them: (1) measure which files caused the last 200 lane conflicts (fmlanes.hot_files); (2) shared registries become conflict-free by construction: per-task CHANGELOG fragments folded at ship (T-3288 dropped, revisit), cli.py help positions computed not hand-numbered (T-5506 found 760/876 shared), MASTER.md/docs/map entries per module; (3) the scheduler refuses to start a lane whose planned files or functions overlap an open lane from any batch, not only its own (lanes.py:2749 checks one batch); (4) a builder merges current trunk into its branch right before reporting so any conflict is solved with its context, not in a recover round. User 2026-11-21: 'and preventing conflicts/fixes that need done'
## Interpretation
1. The user wants lanes that don't conflict, so no recover round (a builder re-launch, a review, a second train) is spent fixing what two parallel lanes did to one spot. Today a conflict is recorded with no files (lane_stop kind=conflict, arg empty: 0 of 39 events since 2026-11-14 name a file), help positions are hand-numbered so two lanes pick the same free number (T-5506 found 760 and 876 shared), lane brief checks overlap only inside one batch (lanes.py:2749), and a builder reports on a base that is hours old. Done when each of those four is closed and a conflict names its files.
2. A narrower reading, only measure which files conflict: rejected, the user asked to prevent them and three causes are already known.
## Assumptions (confidence)
## Acceptance criteria
- [x] a lane stopped by a conflict records the conflicting files on its lane_stop event — verify with `python3 plugin/tests/run.py test_lanes -k conflict_records`
- [x] two commands may share a help position and the order is total (ties by name) — verify with `python3 plugin/tests/run.py test_cli -k help_position`
- [x] lane brief defers a task whose scope overlaps an open unmerged lane from an earlier batch, naming it — verify with `python3 plugin/tests/run.py test_lanes -k open_lane_overlap`
- [x] the builder contract merges the build branch into its branch right before its report — verify with `python3 plugin/tests/run.py test_accept_shape test_lanes -k contract`
## Non-goals
- The user's sentence itself is covered by the four criteria; whether conflicts fell is read from the recorded conflict files after landing, not gated here.
## Approach (options → choice → why)
1) Close the four known causes: lane_stop for a conflict records the conflicting files (git's unmerged paths) so fmlanes.hot_files has data; help positions may tie, ties ordered by command name, and test_cli checks only that the order is total (no hand-picked unique number to collide); sampo lane brief defers a task whose concrete scope overlaps an open, unmerged lane from any earlier batch (the batch overlap() extended with lanes in flight), naming the lane; the builder contract merges the build branch into its branch right before its report and solves any conflict there with its own context. Fails if the trunk merge in the lane makes train merges noisier (it doesn't: the train merges the same tip).
2) use what exists: CHANGELOG.md is a union merge and MASTER.md/docs/map use the key-aware sampo-map driver (.gitattributes, T-5445/T-5472); only add the file recording and stop there. Fails: help positions and stale bases keep conflicting.
3) do less: only the builder-merges-trunk-before-report rule. Fails: the overlap in flight still starts two lanes on one function, and conflicts stay unmeasured.
Choice 1 (80%): four small changes at four known causes, each with a test; the recorded files make the next cause visible.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_docs.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/train.py, research/gap.jsonl, plugin/tests/test_lane_land.py; past FIXes T-2895, T-2933, T-2949, T-3091, T-3129.
## Execution prompt
## Steps
1. [x] tests for the four criteria; see them fail
2. [x] record conflict files on lane_stop; ties in help order by name
3. [x] extend lane brief's overlap to open lanes in flight; the contract's merge-before-report line
4. [x] run the criteria and test_lanes, test_cli narrowly
## Resume here
<!-- auto -->
- 2026-11-25T07:14:39Z steps 4/4 done
- git: worktree-agent-aa3deab12bbbac7f9; 3 uncommitted: plugin/lib/sampo/lanes.py, plugin/lib/sampo/train.py, plugin/tests/test_lanes.py
- touched since last checkpoint: plugin/tests/test_lanes.py, plugin/lib/sampo/train.py, plugin/lib/sampo/lanes.py
- failures met: sampo: lanes.py::* overlaps task t-0 (session 0); lanes.py::* overlaps task t-0 (session …; sampo: lanes.py is 0 lines: name the functions you edit, lanes.py::name (it has _ref_file…; automatic merge failed; fix conflicts and then commit the result.
## Docs impact
plugin/agents/fm-builder.md (the merge-before-report contract bullet and the never-merge exception list).
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_lanes -k conflict_records` → ✗ exit 1 · Ran 2 tests in 11.4s (1 jobs, 16 at a time; slowest: ConflictRecords 2s; cpu 5.2 s) / FAILED (1 classes: test_lanes.ConflictRecords) [ran] [tree f1ff6ab7080a] [world c30dcdb9a4] (2026-11-22T02:26:26Z)
- (step 1) `python3 plugin/tests/run.py test_cli -k help_position` → ✗ exit 1 · Ran 2 tests in 2.3s (1 jobs, 16 at a time; slowest: HelpRegistrations 0s; cpu 1.1 s) / FAILED (1 classes: test_cli.HelpRegistrations) [ran] [tree f1ff6ab7080a] [world c30dcdb9a4] (2026-11-22T02:26:34Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k open_lane_overlap` → ✗ exit 1 · Ran 1 tests in 3.4s (1 jobs, 16 at a time; slowest: OpenLaneOverlap 1s; cpu 1.4 s) / FAILED (1 classes: test_lanes.OpenLaneOverlap) [ran] [tree f1ff6ab7080a] [world c30dcdb9a4] (2026-11-22T02:26:42Z)
- (step 1) `python3 plugin/tests/run.py test_accept_shape test_lanes -k contract` → ✗ exit 1 · Ran 4 tests in 2.6s (3 jobs, 16 at a time; slowest: AndonClear 0s, BuilderContractOneSource 0s, ContractShape 0s; cpu 1.4 s) / FAILED (1 classes: test_lanes.BuilderContractOneSource) [ran] [tree f1ff6ab7080a] [world c30dcdb9a4] (2026-11-22T02:26:47Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k conflict_records` → exit 0 · Ran 2 tests in 2.7s (1 jobs, 16 at a time; slowest: ConflictRecords 1s; cpu 1.9 s) / OK [ran] [tree bc42d5858838] [world c30dcdb9a4] (2026-11-22T02:28:30Z)
- (step 2) `python3 plugin/tests/run.py test_cli -k help_position` → exit 0 · Ran 2 tests in 1.5s (1 jobs, 16 at a time; slowest: HelpRegistrations 0s; cpu 1.0 s) / OK [ran] [tree bc42d5858838] [world c30dcdb9a4] (2026-11-22T02:28:34Z)
- (step 3) `python3 plugin/tests/run.py test_lanes -k open_lane_overlap` → exit 0 · Ran 1 tests in 4.1s (1 jobs, 16 at a time; slowest: OpenLaneOverlap 1s; cpu 1.4 s) / OK [ran] [tree fbdb19ef7c04] [world c30dcdb9a4] (2026-11-22T02:29:22Z)
- (step 4) `python3 plugin/tests/run.py test_cli test_conflict_history` → exit 0 · Ran 191 tests in 36.7s (108 jobs, 16 at a time; slowest: TaskLifecycle 20s, AuditPrep 7s, StateViews 6s; cpu 84.4 s; waited 9 s of 37 s wall for a slot (24%), 9 s summed over jobs) / OK [ran] [tree fbdb19ef7c04] [world c30dcdb9a4] (2026-11-22T02:30:08Z)
- (step 4) `python3 plugin/tests/run.py test_lanes -k brief` → exit 0 · Ran 30 tests in 11.5s (30 jobs, 16 at a time; slowest: Lanes.test_brief_ready_lists_at_most_fifteen_skips_and_says_how_many_more 2s, LaneRecovery.test_a_recovery_is_counted_on_the_brief_and_unblock_starts_the_count_over 2s, Lanes.test_brief_ready_honours_limit_never_briefs_twice_and_refuses_misuse 2s; cpu 12.9 s; waited 7 s of 11 s wall for a slot (57%), 68 s summed over jobs) / OK [ran] [tree fbdb19ef7c04] [world c30dcdb9a4] (2026-11-22T02:30:24Z)
- (step 4) `python3 plugin/tests/run.py test_lane_train -k conflict` → exit 0 · Ran 7 tests in 7.6s (7 jobs, 16 at a time; slowest: Train.test_map_only_conflict_keeps_both 1s, Train.test_a_conflicting_lane_is_skipped_with_its_files_and_main_only_fast_forwards 1s, Train.test_a_local_change_the_train_conflicts_with_is_kept_as_a_named_stash 1s; cpu 7.2 s; waited 5 s of 8 s wall for a slot (66%), 18 s summed over jobs) / OK [ran] [tree fbdb19ef7c04] [world c30dcdb9a4] (2026-11-22T02:30:37Z)
- (step 4) `python3 plugin/tests/run.py test_lanes -k conflict` → exit 0 · Ran 12 tests in 5.2s (11 jobs, 16 at a time; slowest: LaneRecovery.test_a_conflict_on_a_live_lane_counts_once_the_marker_is_old_and_the_lane_shows_no_work_since 3s, MergeTrain 2s, ConflictRecords 1s; cpu 7.1 s) / OK [ran] [tree fbdb19ef7c04] [world c30dcdb9a4] (2026-11-22T02:30:47Z)
- (step 3) `python3 plugin/tests/run.py test_accept_shape test_lanes -k contract` → exit 0 · Ran 4 tests in 0.9s (3 jobs, 16 at a time; slowest: AndonClear 0s, BuilderContractOneSource 0s, ContractShape 0s; cpu 0.9 s) / OK [ran] [tree 532a6073ea7a] [world c30dcdb9a4] (2026-11-22T02:31:02Z)
- (step 4) `python3 plugin/tests/run.py test_docs test_left_out test_rename_aliases test_rename_scan test_run test_fast_equiv` → ✗ exit 1 · Ran 523 tests in 71.6s (280 jobs, 16 at a time; slowest: Installer.test_status_names_each_way_an_install_goes_stale 46s, StageBench.test_a_one_line_command_beside_a_test_run_is_under_a_second_at_p99 34s, Installer.test_a_real_offline_locked_build_of_the_committed_tree 30s; cpu 545.2 s; waited 52 s of 72 s wall for a slot (73%), 58 s summed over jobs); 229 more green in the cache / FAILED (3 classes: test_run.EnvClassified, test_docs.PluginFiles, test_rename_aliases.RenameAliases.test_every_old_module_is_a_shim_and_every_sampo_module_has_one) [ran] [tree 532a6073ea7a] [world c30dcdb9a4] (2026-11-22T02:32:20Z)
- (step 4) `python3 plugin/tests/run.py test_docs -k PluginFiles` → ✗ exit 1 · Ran 10 tests in 0.8s (1 jobs, 16 at a time; slowest: PluginFiles 0s; cpu 0.6 s) / FAILED (1 classes: test_docs.PluginFiles) [ran] [tree 532a6073ea7a] [world c30dcdb9a4] (2026-11-22T02:32:25Z)
- (step 4) `python3 plugin/tests/run.py test_run -k EnvClassified` → ✗ exit 1 · Ran 1 tests in 0.9s (1 jobs, 16 at a time; slowest: EnvClassified 0s; cpu 0.7 s) / FAILED (1 classes: test_run.EnvClassified) [ran] [tree 532a6073ea7a] [world c30dcdb9a4] (2026-11-22T02:32:29Z)
- (step 4) `python3 plugin/tests/run.py test_lanes` → exit 0 · Ran 284 tests in 34.4s (237 jobs, 16 at a time; slowest: LaneRecovery.test_a_returned_or_merged_lane_is_never_called_stalled 9s, Land 7s, Lanes.test_a_closed_tasks_merged_doc_named_in_docs_impact_stays_theirs 4s; cpu 148.4 s; waited 26 s of 34 s wall for a slot (76%), 153 s summed over jobs) / OK · files changed during the run [ran] [tree 532a6073ea7a] [world c30dcdb9a4] (2026-11-22T02:33:09Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k conflict_records` → exit 0 · Ran 2 tests in 1.5s (1 jobs, 16 at a time; slowest: ConflictRecords 1s; cpu 1.2 s) / OK [ran] [tree e01bd4c015a3] [world c30dcdb9a4] (2026-11-22T02:33:43Z)
- (ac 2) `python3 plugin/tests/run.py test_cli -k help_position` → exit 0 · Ran 2 tests in 0.9s (1 jobs, 16 at a time; slowest: HelpRegistrations 0s; cpu 0.8 s) / OK [ran] [tree e01bd4c015a3] [world c30dcdb9a4] (2026-11-22T02:33:44Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes -k open_lane_overlap` → exit 0 · Ran 1 tests in 1.3s (1 jobs, 16 at a time; slowest: OpenLaneOverlap 0s; cpu 1.0 s) / OK [ran] [tree e01bd4c015a3] [world c30dcdb9a4] (2026-11-22T02:33:46Z)
- (ac 4) `python3 plugin/tests/run.py test_accept_shape test_lanes -k contract` → exit 0 · Ran 4 tests in 1.1s (3 jobs, 16 at a time; slowest: AndonClear 0s, ContractShape 0s, BuilderContractOneSource 0s; cpu 1.1 s) / OK [ran] [tree e01bd4c015a3] [world c30dcdb9a4] (2026-11-22T02:33:49Z)
- (step 5) `python3 plugin/tests/run.py test_lanes -k open_lane_overlap` → exit 0 · Ran 1 tests in 2.2s (1 jobs, 16 at a time; slowest: OpenLaneOverlap 1s; cpu 1.4 s) / OK [ran] [tree 1eeb5db3fc1c] [world c30dcdb9a4] (2026-11-22T02:38:32Z)
- (step 6) `python3 plugin/tests/run.py test_lane_train -k conflict` → ✗ exit 1 · Ran 9 tests in 8.5s (8 jobs, 16 at a time; slowest: TrainConflictRecords 3s, Train.test_map_and_code_conflict_is_left_out 2s, Train.test_a_conflicting_lane_is_skipped_with_its_files_and_main_only_fast_forwards 2s; cpu 9.7 s) / FAILED (1 classes: test_lane_train.TrainConflictRecords) [ran] [tree 1eeb5db3fc1c] [world c30dcdb9a4] (2026-11-22T02:38:43Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes -k open_lane_overlap` → ✗ exit 1 · Ran 3 tests in 4.7s (1 jobs, 16 at a time; slowest: OpenLaneOverlap 2s; cpu 2.0 s) / FAILED (1 classes: test_lanes.OpenLaneOverlap) [ran] [tree 51dc9a3145cf] [world c30dcdb9a4] (2026-11-22T02:41:31Z)
- (step 6) `python3 plugin/tests/run.py test_lane_train -k conflict` → exit 0 · Ran 9 tests in 6.9s (8 jobs, 16 at a time; slowest: TrainConflictRecords 3s, Train.test_a_conflicting_lane_is_skipped_with_its_files_and_main_only_fast_forwards 2s, Train.test_map_and_code_conflict_is_left_out 1s; cpu 9.5 s) / OK [ran] [tree 8a7ab74086f8] [world c30dcdb9a4] (2026-11-22T02:44:09Z)
- (step 5) `python3 plugin/tests/run.py test_lanes -k open_lane_overlap -k conflict_records` → exit 0 · Ran 5 tests in 4.2s (2 jobs, 16 at a time; slowest: ConflictRecords 1s, OpenLaneOverlap 1s; cpu 2.8 s) / OK [ran] [tree 8a7ab74086f8] [world c30dcdb9a4] (2026-11-22T02:44:15Z)
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_builder -k trunk_by_branch_name` → ✗ exit 1 · Ran 1 tests in 10.1s (1 jobs, 16 at a time; slowest: Brief 2s; cpu 1.3 s) / FAILED (1 classes: test_builder.Brief) [ran] [tree 5ca94d211ef2] [world c30dcdb9a4] (2026-11-22T02:55:33Z)
- (step 2) `nice -n 10 python3 plugin/tests/run.py test_lanes -k open_lane_overlap -k holder_does_not -k recovery_is_not_held -k conflict_records` → ✗ exit 1 · Ran 9 tests in 56.2s (2 jobs, 16 at a time; slowest: OpenLaneOverlap 13s, ConflictRecords 5s; cpu 4.3 s; waited 40 s of 56 s wall for a slot (71%), 46 s summed over jobs) / FAILED (1 classes: test_lanes.OpenLaneOverlap) [ran] [tree b7d19a762d26] [world c30dcdb9a4] (2026-11-22T02:58:13Z)
- (step 3) `nice -n 10 python3 plugin/tests/run.py test_lane_train -k conflict` → ✗ exit 1 · Ran 10 tests in 21.7s (8 jobs, 16 at a time; slowest: TrainConflictRecords 6s, Train.test_a_conflicting_lane_is_skipped_with_its_files_and_main_only_fast_forwards 3s, Train.test_map_only_conflict_keeps_both 2s; cpu 10.0 s; waited 11 s of 22 s wall for a slot (51%), 41 s summed over jobs) / FAILED (1 classes: test_lane_train.TrainConflictRecords) [ran] [tree b7d19a762d26] [world c30dcdb9a4] (2026-11-22T02:58:38Z)
- (step 4) `nice -n 10 python3 plugin/tests/run.py test_lane_train -k every_earlier_lane` → ✗ exit 1 · Ran 1 tests in 7.3s (1 jobs, 16 at a time; slowest: TrainConflictRecords 3s; cpu 2.5 s) / FAILED (1 classes: test_lane_train.TrainConflictRecords) [ran] [tree b7d19a762d26] [world c30dcdb9a4] (2026-11-22T02:58:52Z)
- (step 5) `nice -n 10 python3 plugin/tests/run.py test_builder -k trunk_by_branch_name -k a_recovered_builder_may_merge` → ✗ exit 1 · Ran 2 tests in 2.7s (1 jobs, 16 at a time; slowest: Brief 1s; cpu 1.3 s) / FAILED (1 classes: test_builder.Brief) [ran] [tree 76e20efd8bf8] [world c30dcdb9a4] (2026-11-22T03:00:27Z)
- (step 5) `nice -n 10 python3 plugin/tests/run.py test_builder -k trunk_by_branch_name -k a_recovered_builder_may_merge` → exit 0 · Ran 2 tests in 1.9s (1 jobs, 16 at a time; slowest: Brief 1s; cpu 1.2 s) / OK [ran] [tree f4d33e88ab1c] [world c30dcdb9a4] (2026-11-22T03:00:42Z)
- (step 6) `nice -n 10 python3 plugin/tests/run.py test_lane_train -k conflict -k every_earlier_lane` → exit 0 · Ran 11 tests in 4.4s (8 jobs, 16 at a time; slowest: TrainConflictRecords 3s, Train.test_a_conflicting_lane_is_skipped_with_its_files_and_main_only_fast_forwards 1s, Train.test_map_only_conflict_keeps_both 1s; cpu 10.1 s) / OK [ran] [tree f4d33e88ab1c] [world c30dcdb9a4] (2026-11-22T03:01:23Z)
- (step 7) `nice -n 10 python3 plugin/tests/run.py test_lanes -k open_lane_overlap -k holder_does_not -k recovery_is_not_held -k conflict_records` → exit 0 · Ran 9 tests in 3.7s (2 jobs, 16 at a time; slowest: OpenLaneOverlap 3s, ConflictRecords 1s; cpu 3.5 s) / OK [ran] [tree f4d33e88ab1c] [world c30dcdb9a4] (2026-11-22T03:01:30Z)
- (ac 4) `python3 plugin/tests/run.py test_accept_shape test_lanes -k contract` → ✗ exit 1 · Ran 4 tests in 1.0s (3 jobs, 16 at a time; slowest: AndonClear 0s, BuilderContractOneSource 0s, ContractShape 0s; cpu 0.9 s) / FAILED (1 classes: test_lanes.BuilderContractOneSource) [ran] [tree f4d33e88ab1c] [world c30dcdb9a4] (2026-11-22T03:02:44Z)
- (ac 4) `python3 plugin/tests/run.py test_accept_shape test_lanes -k contract` → exit 0 · Ran 4 tests in 1.0s (3 jobs, 16 at a time; slowest: AndonClear 0s, BuilderContractOneSource 0s, ContractShape 0s; cpu 1.1 s) / OK [ran] [tree 37107174a381] [world c30dcdb9a4] (2026-11-22T03:02:54Z)
- (step 8) `nice -n 10 python3 plugin/tests/run.py test_cli -k help_position` → exit 0 · Ran 2 tests in 4.7s (1 jobs, 16 at a time; slowest: HelpRegistrations 0s; cpu 1.9 s) / OK [ran] [tree 12ed3923ce1a] [world c30dcdb9a4] (2026-11-22T03:05:42Z)
- (step 9) `nice -n 10 python3 plugin/tests/run.py test_accept_shape test_lanes -k contract` → exit 0 · Ran 6 tests in 6.6s (5 jobs, 16 at a time; slowest: LaneStart.test_start_reads_the_base_from_the_contract_not_from_task_text_that_quotes_one 1s, LaneStart.test_the_builder_contract_names_lane_start 0s, BuilderContractOneSource 0s; cpu 2.0 s) / OK [ran] [tree 12ed3923ce1a] [world c30dcdb9a4] (2026-11-22T03:05:52Z)
- (step 10) `nice -n 10 python3 plugin/tests/run.py test_lanes -k open_lane_overlap -k holder_does_not -k recovery_is_not_held -k conflict_records` → exit 0 · Ran 9 tests in 10.3s (2 jobs, 16 at a time; slowest: OpenLaneOverlap 7s, ConflictRecords 3s; cpu 4.4 s) / OK [ran] [tree 12ed3923ce1a] [world c30dcdb9a4] (2026-11-22T03:06:08Z)
- (ac 2) `python3 plugin/tests/run.py test_cli -k help_position` → exit 0 · Ran 2 tests in 1.6s (1 jobs, 16 at a time; slowest: HelpRegistrations 0s; cpu 1.0 s) / OK [ran] [tree 12ed3923ce1a] [world c30dcdb9a4] (2026-11-22T03:06:13Z)
- (ac 4) `python3 plugin/tests/run.py test_accept_shape test_lanes -k contract` → exit 0 · Ran 6 tests in 3.3s (5 jobs, 16 at a time; slowest: LaneStart.test_start_reads_the_base_from_the_contract_not_from_task_text_that_quotes_one 1s, AndonClear 0s, BuilderContractOneSource 0s; cpu 1.9 s) / OK [ran] [tree 12ed3923ce1a] [world c30dcdb9a4] (2026-11-22T03:06:18Z)
- (step 11) `nice -n 10 python3 plugin/tests/run.py test_lanes -k brief` → ✗ exit 1 · Ran 40 tests in 14.3s (39 jobs, 16 at a time; slowest: OpenLaneOverlap 1s, Lanes.test_brief_ready_lists_at_most_fifteen_skips_and_says_how_many_more 1s, Lanes.test_brief_records_the_model_and_model_flag_overrides 1s; cpu 15.6 s; waited 9 s of 14 s wall for a slot (67%), 111 s summed over jobs) / FAILED (2 classes: test_lanes.Lanes.test_brief_carries_code, test_lanes.Lanes.test_brief_ready_keeps_going_past_a_task_that_crashes) [ran] [tree 12ed3923ce1a] [world c30dcdb9a4] (2026-11-22T03:06:42Z)
- (step 11) `nice -n 10 python3 plugin/tests/run.py test_lanes -k brief` → exit 0 · Ran 40 tests in 19.7s (39 jobs, 16 at a time; slowest: OpenLaneOverlap 1s, Lanes.test_brief_code_quotes_the_narrow_command_and_prints_only_a_python_runner 1s, LaneRecovery.test_a_recovery_is_counted_on_the_brief_and_unblock_starts_the_count_over 1s; cpu 15.3 s; waited 11 s of 20 s wall for a slot (58%), 126 s summed over jobs) / OK [ran] [tree 5c75162db568] [world c30dcdb9a4] (2026-11-22T03:09:58Z)
- (ac 2) `python3 plugin/tests/run.py test_cli -k help_position` → exit 0 · Ran 2 tests in 1.7s (1 jobs, 16 at a time; slowest: HelpRegistrations 0s; cpu 1.1 s) / OK [ran] [tree 5c75162db568] [world c30dcdb9a4] (2026-11-22T03:10:03Z)
- (ac 4) `python3 plugin/tests/run.py test_accept_shape test_lanes -k contract` → exit 0 · Ran 6 tests in 3.3s (5 jobs, 16 at a time; slowest: LaneStart.test_start_reads_the_base_from_the_contract_not_from_task_text_that_quotes_one 1s, BuilderContractOneSource 0s, LaneStart.test_the_builder_contract_names_lane_start 0s; cpu 2.0 s) / OK [ran] [tree 5c75162db568] [world c30dcdb9a4] (2026-11-22T03:10:14Z)
- (step 7) `nice -n 10 python3 plugin/tests/run.py test_lanes -k open_lane_overlap -k holder_does_not -k recovery_is_not_held -k conflict_records` → exit 0 · Ran 9 tests in 6.9s (2 jobs, 16 at a time; slowest: OpenLaneOverlap 4s, ConflictRecords 2s; cpu 4.2 s) / OK [ran] [tree 5c75162db568] [world c30dcdb9a4] (2026-11-22T03:10:23Z)
- (audit intent) `fm-reviewer reviewed the diff for this lens; the lead read the review-fix commits and the trunk merge resolution (5a71994ed)` → approve: the four causes are closed: conflict files on lane_stop, help ties by name, open-lane overlap deferral, and the pre-report merge names the trunk branch [tree 5c75162db568] (2026-11-22T03:11:09Z)
- (audit adversary) `fm-reviewer reviewed the diff for this lens; the lead read the review-fix commits and the trunk merge resolution (5a71994ed)` → approve: the HIGH (a merge of the base sha pulls nothing) is fixed by <TRUNK> = the build branch, with a test where trunk moves after the brief [tree 5c75162db568] (2026-11-22T03:11:09Z)
- (audit edge) `fm-reviewer reviewed the diff for this lens; the lead read the review-fix commits and the trunk merge resolution (5a71994ed)` → approve: dead holders (never launched, stalled, blocked, parked) don't hold a scope; recovery is exempt; touched_by lists every clashing lane (3-lane test) [tree 5c75162db568] (2026-11-22T03:11:09Z)
- (audit operator) `fm-reviewer reviewed the diff for this lens; the lead read the review-fix commits and the trunk merge resolution (5a71994ed)` → approve: _stop_clashes never raises; builder_brief reuses brief_ready's briefs list [tree 5c75162db568] (2026-11-22T03:11:09Z)
- (audit maintainer) `fm-reviewer reviewed the diff for this lens; the lead read the review-fix commits and the trunk merge resolution (5a71994ed)` → approve: the Resume text is reworded; trunk's CONTRACT_HEADING, start dispatch and T-5511's no-SHAPE rule are kept in the merge [tree 5c75162db568] (2026-11-22T03:11:09Z)
- (step 4) `python3 plugin/tests/run.py test_lanes -k conflict_records -k open_lane_overlap -k contract` → exit 0 · Ran 9 tests in 5.7s (5 jobs, 16 at a time; slowest: ConflictRecords 2s, OpenLaneOverlap 1s, LaneStart 1s; cpu 3.5 s; left free slots to others: a priority run 2 s of 6 s wall) / OK [ran] [tree 6304fbe03631] [world c30dcdb9a4] (2026-11-22T09:28:47Z)
- (step 1) `python3 plugin/tests/run.py test_cli -k help_position` → exit 0 · Ran 2 tests in 2.3s (1 jobs, 16 at a time; slowest: HelpRegistrations 0s; cpu 1.1 s) / OK [ran] [tree 6304fbe03631] [world c30dcdb9a4] (2026-11-22T09:28:57Z)
- (step 2) `python3 plugin/tests/run.py test_lanes test_lane_train -k conflict_records` → exit 0 · Ran 3 tests in 6.3s (2 jobs, 16 at a time; slowest: TrainConflictRecords 2s, ConflictRecords 2s; cpu 3.0 s; left free slots to others: a priority run 1 s of 6 s wall) / OK [ran] [tree 6304fbe03631] [world c30dcdb9a4] (2026-11-22T09:29:04Z)
- (step 3) `python3 plugin/tests/run.py test_lanes test_accept_shape -k open_lane_overlap -k contract` → exit 0 · Ran 8 tests in 9.7s (5 jobs, 16 at a time; slowest: OpenLaneOverlap 1s, LaneStart 1s, ContractShape 0s; cpu 2.8 s; waited 8 s of 10 s wall for a slot (80%), 18 s summed over jobs; left free slots to others: a priority run 5 s of 10 s wall) / OK [ran] [tree 6304fbe03631] [world c30dcdb9a4] (2026-11-22T09:29:15Z)
- (audit intent) `lead re-read of the recovered diff (62ca2c736) against the brief's four criteria` → pass: conflict files on lane_stop, help ties by name, --ready defers on any open lane's scope, contract carries the trunk merge; builder ran 923 tests green [tree 6304fbe03631] (2026-11-22T09:30:40Z)
- (audit adversary) `lead read of brief_ready/open_lane_scopes: can a hostile or stale lane hold scope forever` → pass: merged, closed, race and non-live lanes hold nothing; the hard refusal in builder_brief removed so a one-task brief stays the explicit override (T-5725's warning), recorded as the weakest link [tree 6304fbe03631] (2026-11-22T09:30:41Z)
- (audit edge) `lead read: blocked/parked lanes, self-skip, glob scopes, merged-not-closed` → pass: each is excluded in open_lane_scopes or concrete_scope; files capped at 50 on the event [tree 6304fbe03631] (2026-11-22T09:30:41Z)
- (audit operator) `lead read of the skip line` → pass: the skip names the holding lane ('scope overlaps T-N'), so the operator knows which lane to land first [tree 6304fbe03631] (2026-11-22T09:30:41Z)
- (audit maintainer) `lead read: concrete/overlap helpers hoisted to concrete_scope/scope_overlap; contract() trunk param defaults to base` → pass: one helper set, docstrings name T-5513; the merge fixed two real breaks (concrete rename, 4-tuple _defs) [tree 6304fbe03631] (2026-11-22T09:30:42Z)
- (step 4) `python3 plugin/tests/run.py test_lanes test_cli -k conflict_records -k open_lane_overlap -k help_position -k contract` → exit 0 · Ran 11 tests in 5.6s (8 jobs, 16 at a time; slowest: ConflictRecords 1s, OpenLaneOverlap.test_open_lane_overlap_defers_a_task_briefed_in_a_later_batch 1s, OpenLaneOverlap.test_open_lane_overlap_lets_a_task_through_when_the_overlapping_lane_is_merged_but_unclosed 1s; cpu 4.2 s) / OK [ran] [tree 9b1724ae7694] [world c30dcdb9a4] (2026-11-22T11:21:26Z)
- (audit intent) `read the brief_ready resolution; 830 tests green, criteria 11 green` → pass: T-5478 batching kept; trunk helpers point at module-level concrete_scope and scope_overlap [tree 9b1724ae7694] (2026-11-22T11:23:25Z)
- (audit adversary) `checked a batch host bypassing the open-lane deferral` → pass: batchable now checks open lanes too [tree 9b1724ae7694] (2026-11-22T11:23:26Z)
- (audit edge) `checked help position ties` → pass: ties ordered by name [tree 9b1724ae7694] (2026-11-22T11:23:26Z)
- (audit operator) `read the conflict-file record` → pass: lane_stop events carry the conflicting files [tree 9b1724ae7694] (2026-11-22T11:23:26Z)
- (audit maintainer) `read the contract line` → pass: builder merges trunk right before its report; one helper, two consumers [tree 9b1724ae7694] (2026-11-22T11:23:26Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k conflict_records` → ✗ exit 1 · Ran 1 tests in 8.2s (1 jobs, 16 at a time; slowest: MergeTrain 1s; cpu 6.0 s) / FAILED (1 classes: test_lanes.MergeTrain) [ran] [tree f3024a49a760] [world c30dcdb9a4] (2026-11-25T07:12:57Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes -k open_lane_overlap` → ✗ exit 1 · Ran 1 tests in 3.4s (1 jobs, 16 at a time; slowest: Lanes 1s; cpu 1.7 s) / FAILED (1 classes: test_lanes.Lanes) [ran] [tree f3024a49a760] [world c30dcdb9a4] (2026-11-25T07:13:01Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k conflict_records` → ✗ exit 1 · Ran 1 tests in 4.1s (1 jobs, 16 at a time; slowest: MergeTrain 1s; cpu 2.4 s) / FAILED (1 classes: test_lanes.MergeTrain) [ran] [tree c8a4dbe5ff82] [world c30dcdb9a4] (2026-11-25T07:13:21Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k conflict_records` → ✗ exit 1 · Ran 1 tests in 4.4s (1 jobs, 16 at a time; slowest: MergeTrain 2s; cpu 2.2 s) / FAILED (1 classes: test_lanes.MergeTrain) [ran] [tree e05d9d99d582] [world c30dcdb9a4] (2026-11-25T07:13:42Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k conflict_records` → exit 0 · Ran 1 tests in 3.0s (1 jobs, 16 at a time; slowest: MergeTrain 2s; cpu 2.4 s) / OK [ran] [tree 15ea89f8d424] [world c30dcdb9a4] (2026-11-25T07:14:24Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes -k open_lane_overlap` → exit 0 · Ran 1 tests in 2.0s (1 jobs, 16 at a time; slowest: Lanes 1s; cpu 1.6 s) / OK [ran] [tree 15ea89f8d424] [world c30dcdb9a4] (2026-11-25T07:14:27Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k conflict_records` → exit 0 · Ran 1 tests in 3.0s (1 jobs, 16 at a time; slowest: MergeTrain 2s; cpu 2.3 s) / OK [ran] [tree 15ea89f8d424] [world c30dcdb9a4] (2026-11-25T07:15:11Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes -k open_lane_overlap` → exit 0 · Ran 1 tests in 2.2s (1 jobs, 16 at a time; slowest: Lanes 1s; cpu 1.6 s) / OK [ran] [tree 15ea89f8d424] [world c30dcdb9a4] (2026-11-25T07:15:14Z)
- (step 4) `python3 plugin/tests/run.py test_lanes -k conflict_records` → exit 0 · Ran 1 tests in 3.1s (1 jobs, 16 at a time; slowest: MergeTrain 2s; cpu 2.4 s) / OK [ran] [tree 15ea89f8d424] [world c30dcdb9a4] (2026-11-25T07:15:22Z)
- (step 3) `python3 plugin/tests/run.py test_lanes -k open_lane_overlap` → exit 0 · Ran 1 tests in 6.0s (1 jobs, 16 at a time; slowest: Lanes 1s; cpu 1.6 s) / OK [ran] [tree 15ea89f8d424] [world c30dcdb9a4] (2026-11-25T07:16:22Z)
- (step 2) `python3 plugin/tests/run.py test_cli -k help` → exit 0 · Ran 4 tests in 2.4s (4 jobs, 16 at a time; slowest: TaskShowInALane 1s, BareFm 0s, CaptureAndIntake 0s; cpu 1.8 s) / OK [ran] [tree ee64780905fb] [world c30dcdb9a4] (2026-11-25T07:22:47Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k conflict_records` → exit 0 · Ran 2 tests in 9.7s (2 jobs, 16 at a time; slowest: MergeTrain.test_conflict_records_the_conflicting_files_on_the_lane_stop_event 1s, MergeTrain.test_plain_conflict_records_the_files_when_the_project_has_no_checks 1s; cpu 3.5 s; waited 6 s of 10 s wall for a slot (67%), 11 s summed over jobs) / OK [ran] [tree e3953d0d0a65] [world c30dcdb9a4] (2026-11-25T07:24:04Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes -k open_lane_overlap` → exit 0 · Ran 1 tests in 3.5s (1 jobs, 16 at a time; slowest: Lanes 1s; cpu 1.6 s) / OK [ran] [tree e3953d0d0a65] [world c30dcdb9a4] (2026-11-25T07:24:11Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k conflict_records` → exit 0 · Ran 2 tests in 11.4s (2 jobs, 16 at a time; slowest: MergeTrain.test_conflict_records_the_conflicting_files_on_the_lane_stop_event 1s, MergeTrain.test_plain_conflict_records_the_files_when_the_project_has_no_checks 1s; cpu 3.2 s; waited 9 s of 11 s wall for a slot (76%), 9 s summed over jobs) / OK [ran] [tree e3953d0d0a65] [world c30dcdb9a4] (2026-11-25T07:24:59Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree e3953d0d0a65] (2026-11-25T07:26:25Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree e3953d0d0a65] (2026-11-25T07:26:25Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 2ff8f85131cf] (2026-11-25T07:27:20Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 2ff8f85131cf] (2026-11-25T07:27:21Z)
- (audit intent) `lead read of the intent findings against the request's three parts` → part 1 (merge trunk before report, delivered and tested) accepted; parts 2 and 3 are not in this lane: split to T-6304 (shared registries conflict-free by construction, function-level overlap) and T-6302 (follow-ups); the trunk-in-delta side effect is T-6303 [tree 2ff8f85131cf] (2026-11-25T07:29:49Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k conflict_records` → exit 0 · Ran 2 tests in 3.8s (2 jobs, 16 at a time; slowest: MergeTrain.test_conflict_records_the_conflicting_files_on_the_lane_stop_event 2s, MergeTrain.test_plain_conflict_records_the_files_when_the_project_has_no_checks 1s; cpu 3.1 s) / OK [ran] [tree ea214d5b1395] [world c30dcdb9a4] (2026-11-25T08:15:50Z)
- (ac 2) `python3 plugin/tests/run.py test_cli -k help_position` → exit 0 · Ran 1 tests in 1.1s (1 jobs, 16 at a time; slowest: HelpRegistrations 0s; cpu 0.9 s) / OK [ran] [tree ea214d5b1395] [world c30dcdb9a4] (2026-11-25T08:15:50Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes -k open_lane_overlap` → exit 0 · Ran 1 tests in 1.4s (1 jobs, 16 at a time; slowest: Lanes 1s; cpu 1.2 s) / OK [ran] [tree ea214d5b1395] [world c30dcdb9a4] (2026-11-25T08:15:50Z)
- (ac 4) `python3 plugin/tests/run.py test_accept_shape test_lanes -k contract` → exit 0 · Ran 7 tests in 1.8s (7 jobs, 16 at a time; slowest: LaneStart.test_start_reads_the_base_from_the_contract_not_from_task_text_that_quotes_one 1s, LaneStart.test_start_reads_the_base_from_the_short_contract 1s, BuilderContractOneSource 0s; cpu 2.9 s) / OK [ran] [tree ea214d5b1395] [world c30dcdb9a4] (2026-11-25T08:15:50Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 917078c5a)` → as recorded before the merge, after lane tip 917078c5a [tree ea214d5b1395] (2026-11-25T08:15:50Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 917078c5a)` → as recorded before the merge, after lane tip 917078c5a [tree ea214d5b1395] (2026-11-25T08:15:50Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 917078c5a)` → as recorded before the merge, after lane tip 917078c5a [tree ea214d5b1395] (2026-11-25T08:15:50Z)
## Log
- 2026-11-22T01:51:08Z created
- 2026-11-22T02:20:28Z set tier=M
- 2026-11-22T02:20:33Z planned: it has criteria and steps
- 2026-11-22T02:20:34Z plan: files it changes: plugin/lib/sampo/lanes.py, plugin/lib/sampo/cli.py, plugin/agents/fm-builder.md, plugin/tests/test_lanes.py, plugin/tests/test_cli.py
- 2026-11-22T02:20:52Z set priority=urgent
- 2026-11-22T02:22:13Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5513.builder.md
- 2026-11-22T02:22:39Z focused
- 2026-11-22T02:22:39Z predicted from its closes: 66 min, 1 attempt(s)
- 2026-11-22T02:35:41Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-22T02:41:51Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-22T02:45:28Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-22T03:03:08Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-22T03:10:43Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-22T08:22:21Z land: parked: conflicts with an earlier lane in the train: plugin/lib/sampo/lanes.py
- 2026-11-22T08:49:46Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-a83296ba5f69b213b removed, work kept on worktree-agent-a83296ba5f69b213b — recovery 1 of 2: merge conflict
- 2026-11-22T08:49:50Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5513.builder.md
- 2026-11-22T08:50:44Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-ac021841cc19c205e: its start point is now this checkout's (was 1bf0703d1); work done in the other is not in this diff
- 2026-11-22T08:50:44Z focused
- 2026-11-22T09:29:33Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-22T11:21:34Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-22T11:27:47Z land: parked: conflicts with foreman/build: plugin/lib/sampo/lanes.py
- 2026-11-22T16:14:53Z land: parked: conflicts with foreman/build: plugin/agents/fm-builder.md, plugin/lib/sampo/lanes.py, plugin/lib/sampo/train.py, plugin/tests/test_lanes.py
- 2026-11-22T18:03:02Z lane pilot: lane pilot resolve gave up on the merge conflict after 2 tries: the lane waits for a person
- 2026-11-22T18:57:51Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-ac021841cc19c205e removed, work kept on worktree-agent-ac021841cc19c205e — recovery 2 of 2: merge conflict
- 2026-11-22T18:57:53Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5513.builder.md
- 2026-11-25T07:10:37Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5513.builder.md
- 2026-11-25T07:10:52Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-aa3deab12bbbac7f9: its start point is now this checkout's (was 3044b01d7); work done in the other is not in this diff
- 2026-11-25T07:10:52Z focused
- 2026-11-25T07:25:21Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-25T07:27:22Z lane pilot: changes needed: intent after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-25T07:46:05Z merged worktree-agent-aa3deab12bbbac7f9 in merge train
- 2026-11-25T08:16:06Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-25T08:16:14Z done
- 2026-11-25T08:16:14Z land: close commit pending
- 2026-11-25T08:16:31Z committed f426ec9f7 (2 files)
- 2026-11-25T08:16:32Z land: close committed
- 2026-11-25T08:16:33Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-aa3deab12bbbac7f9
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5506 [FIX M, planned, 3 steps] Trunk is red in five places, which makes every lane's run noisy and starts bisects:…
- T-4349 [FEATURE M, active, 4 steps] FEATURE: sampo lane sync ID [--onto BRANCH]: a finished lane that conflicts with main…
- T-5472 [FIX M, done, 3 steps] MASTER.md and docs/map merge with a key-aware driver: a line the lane left as its base had it never comes back when trunk changed or moved …
- decision 2026-11-18: [confidence: 85%] [revisit: after 2026-11-19] Land the backlog in hand trains of about 20 lanes, each after one repo-shape run on a merge of all its…
- the similar finished task took 3 steps
## Close fields
CHANGELOG: Lanes name the files that clash when a merge stops on a conflict, help positions tie-break by name, briefs defer on overlap with an open lane, and builders merge the build branch before their report (T-5513).
TITLE: Prevent merge conflicts instead of resolving them (T-5513)
LESSON: A stop record must carry the structured facts (files, owner), not prose that a reader has to parse, and any sort key needs a total tie-break.
NUMBERS: none: this change adds event fields and tests; no timed metric was measured.
DOCS: plugin/agents/fm-builder.md (the merge-before-report contract bullet and the never-merge exception list).
## Measurements
none: this change adds event fields and tests; no timed metric was measured.
## Lessons
- A stop record must carry the structured facts (files, owner), not prose that a reader has to parse, and any sort key needs a total tie-break.
## Files touched
- plugin/agents/fm-builder.md
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/lanes.py
- plugin/lib/sampo/train.py
- plugin/tests/test_builder.py
- plugin/tests/test_cli.py
- plugin/tests/test_lane_train.py
- plugin/tests/test_lanes.py
- CHANGELOG.md
- MASTER.md
- docs/map/files-lib-2.md
- docs/map/files-lib-4.md
- docs/map/files-lib-6.md
- docs/map/ops-1.md
- docs/map/ops-3.md
- docs/map/ops-4.md
- plugin/agents/fm-fixer.md
- plugin/agents/fm-resolver.md
- plugin/lib/fmdeadfeatures.py
- plugin/lib/fmflowreport.py
- plugin/lib/fmkeeper.py
- plugin/lib/fmpilotsig.py
- plugin/lib/fmpulse.py
- plugin/lib/fmtargets.py
- plugin/lib/fmtmuxpane.py
- plugin/lib/sampo/bus.py
- plugin/lib/sampo/core.py
- plugin/lib/sampo/cost.py
- plugin/lib/sampo/deadfeatures.py
- plugin/lib/sampo/flowreport.py
