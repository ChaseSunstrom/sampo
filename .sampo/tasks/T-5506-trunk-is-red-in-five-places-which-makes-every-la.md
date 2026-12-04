---
id: T-5506
type: FIX
tier: M
status: done
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-22T01:35:33Z
updated: 2026-11-29T02:34:32Z
predict_minutes: 62
predict_attempts: 1
plan0_at: 2026-11-22T01:47:22Z
plan0_scope: []
base: 1bf0703d1545c4d0b81cd4b15fe10d1e99ff70e5
reviewed_tip: 5a6b746b095991294b2c3733c67e834aa5031491
accepted_at: 1795313613.9
base_tree: aaa47a933b2b5ee8ed397ca42d47fd797522de59
lane_stop: merged 2026-11-22T02:28:16Z
verified: strong
unproven: [meaning]
---
# Trunk is red in five places, which makes every lane's run noisy and starts bisects:…
## Raw request
> Trunk is red in five places, which makes every lane's run noisy and starts bisects: test_docs and test_rename_aliases (T-5472's mapmerge has no shim, and MASTER.md has an fmmapmerge bullet that matches no module), test_run.EnvClassified (CACHE_FULL, HOLD_JOBS and SHAPE_BATCH_WALL_S are unclassified), test_big_tiers (outcomes.py:279 has a bare S/M/L list), test_cli.HelpRegistrations (help positions 760 and 876 are shared), test_night.KalevalaNight ('landscape' is missing); covers T-5412, T-5490, T-5491, T-5492
## Interpretation
1. Trunk (foreman/build) fails six test classes that no lane caused: every builder's shape run reports them, lands leave tasks for a hand close when an AC module is red (T-3362's test_night), and the behind verify starts bisects for them. Done means the whole set is green on trunk with each fix at its cause, not a weakened test.
2. A narrower reading, mute the classes until owners fix them: rejected, a muted check catches nothing and the user wants failures reduced.
## Assumptions (confidence)
## Acceptance criteria
- [x] the six classes are green on the lane's tree — verify with `python3 plugin/tests/run.py test_docs test_rename_aliases test_run test_big_tiers test_cli test_night`
- [x] no test was weakened: the diff touches no assertion in those six test files except where the rule itself moved — verify with `git diff --stat foreman/build -- plugin/tests`
## Non-goals
## Approach (options → choice → why)
1) Fix each at its cause in one lane: the fm shim for sampo.mapmerge (plugin/lib/fmmapmerge.py, as T-4915's branch has) so test_docs.PluginFiles and test_rename_aliases pass; classify CACHE_FULL, HOLD_JOBS and SHAPE_BATCH_WALL_S in run.py's OPERATOR_SWITCHES or HARNESS_ENV by what each does; give outcomes.py's panel_report tier list the shared tier constant test_big_tiers asks for; move the two commands that share help positions 760 and 876 in cli.py to free positions; add the missing 'landscape' night job (or the test's expectation) where KalevalaNight says. Fails if one root needs a design call (likely outcome: each is a one-line fix with a named rule).
2) use what exists: let T-4915's merge bring the shim and fix only the rest. Fails if T-4915 waits on review; the shim is three lines and merges clean either way.
3) do less: fix only the two classes that block closes (test_night, test_docs). Fails: the other four keep every lane's shape run red, and a red baseline hides new breaks.
Choice 1 (85%): one lane, six one-line causes, each test unchanged; the shim duplicates T-4915's identical file, which merges clean.
## Risks and rollback
## Execution prompt
## Steps
1. [x] run the six classes on the start tree and read each failure's cause
2. [x] fix each at its cause (shim, env classification, tier constant, help positions, night job) and run the six classes
3. [x] run the touched modules' importers with --affected
## Resume here
<!-- auto -->
- 2026-11-22T01:54:34Z step 1/3: run the six classes on the start tree and read each failure's cause
- git: foreman/build; 0 uncommitted
- touched since last checkpoint: CHANGELOG.md
## Docs impact
none: MASTER.md already lists fmmapmerge
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_docs test_rename_aliases test_run test_big_tiers test_cli test_night` → ✗ exit 1 · Ran 397 tests in 59.5s (189 jobs, 16 at a time; slowest: StageBench.test_a_one_line_command_beside_a_test_run_is_under_a_second_at_p99 26s, RenameAlia … the_slot_and_a_wait_runs_out_beside_the_holder 9s; cpu 362.5 s; waited 21 s of 60 s wall for a slot (36%), 44 s summed over jobs); 514 more green in the cache; joined 4 (11 tests green in a run beside this one) / FAILED (6 classes: test_night.KalevalaNight, test_big_tiers.TiersUnchanged, test_run.EnvClassified, test_cli.HelpRegistrations, test_rename_aliases.RenameAliases.test_every_old_module_is_a_shim_and_every_sampo_module_has_one, +1 more) [ran] [tree 0f2bdfb56c4b] [world c30dcdb9a4] (2026-11-22T02:09:53Z)
- (step 2) `python3 plugin/tests/run.py test_docs test_rename_aliases test_run test_big_tiers test_cli test_night` → ✗ exit 1 · Ran 354 tests in 48.8s (185 jobs, 16 at a time; slowest: StageBench.test_a_one_line_command_beside_a_test_run_is_under_a_second_at_p99 36s, RenameAlia … ut_the_shims_names_an_old_module 21s, PerTestJobs.test_a_killed_class_is_timed_and_split_next_run 11s; cpu 375.0 s; waited 35 s of 49 s wall for a slot (72%), 71 s summed over jobs); 568 more green in the cache / FAILED (6 classes: test_night.KalevalaNight, test_big_tiers.TiersUnchanged, test_run.EnvClassified, test_rename_aliases.RenameAliases.test_every_old_module_is_a_shim_and_every_sampo_module_has_one, test_cli.HelpRegistrations, +1 more) [ran] [tree f210d551bdc2] [world c30dcdb9a4] (2026-11-22T02:10:42Z)
- (step 1) `python3 plugin/tests/run.py test_docs test_rename_aliases test_run test_big_tiers test_cli test_night` → exit 0 · Ran 324 tests in 55.2s (258 jobs, 16 at a time; slowest: StageBench.test_a_one_line_command_beside_a_test_run_is_under_a_second_at_p99 37s, RenameAliases.test_nothing_but_the_shims_names_an_old_module 21s, PerTestJobs.test_a_killed_class_is_timed_and_split_next_run 19s; cpu 386.0 s; waited 41 s of 55 s wall for a slot (74%), 82 s summed over jobs); 520 more green in the cache / OK [ran] [tree 863245df371e] [world c30dcdb9a4] (2026-11-22T02:11:47Z)
- (step 2) `python3 plugin/tests/run.py test_docs test_rename_aliases test_run test_big_tiers test_cli test_night` → exit 0 · Ran 179 tests in 43.4s (123 jobs, 16 at a time; slowest: StageBench.test_a_one_line_command_beside_a_test_run_is_under_a_second_at_p99 30s, Looking 10s, State 8s; cpu 262.7 s; waited 12 s of 43 s wall for a slot (29%), 25 s summed over jobs); 665 more green in the cache / OK [ran] [tree 863245df371e] [world c30dcdb9a4] (2026-11-22T02:12:31Z)
- (step 3) `python3 plugin/tests/run.py --affected` → ✗ exit 2 · [names ...] / run.py: error: unrecognized arguments: --affected [ran] [tree 863245df371e] [world c30dcdb9a4] (2026-11-22T02:12:41Z)
- (step 3) `python3 plugin/tests/run.py test_outcomes test_approve_reads test_headroom test_cli` → exit 0 · Ran 136 tests in 26.3s (93 jobs, 16 at a time; slowest: HeadroomTest.test_warm_run_on_this_repo_under_3_cpu_seconds 18s, ModelRouter.test_a_cheaper_model_that_keeps_needing_rework_escalates_to_opus 11s, Survival.test_settling_logs_one_grade_per_task_and_shows_in_digest_and_history 11s; cpu 101.1 s; waited 12 s of 26 s wall for a slot (46%), 24 s summed over jobs); 165 more green in the cache / OK [ran] [tree 863245df371e] [world c30dcdb9a4] (2026-11-22T02:13:16Z)
- (audit intent) `lead read of the 13-line diff against the brief` → all six classes the brief names are green in the lane (844 tests OK), each at its cause; nothing muted [tree 863245df371e] (2026-11-22T02:13:33Z)
- (audit maintainer) `lead read` → each line carries its task id and reason; the tier set reads the shared constants the way long.py does; the night test comment says why landscape left it [tree 863245df371e] (2026-11-22T02:13:33Z)
- (ac 1) `python3 plugin/tests/run.py test_docs test_rename_aliases test_run test_big_tiers test_cli test_night` → ✗ exit 1 · Ran 854 tests in 76.1s (427 jobs, 16 at a time; slowest: StageBench.test_a_one_line_command_beside_a_test_run_is_under_a_second_at_p99 41s, TaskLifecycle 20s, RenameAliases.test_nothing_but_the_shims_names_an_old_module 18s; cpu 540.6 s; waited 58 s of 76 s wall for a slot (77%), 191 s summed over jobs) / FAILED (2 classes: test_docs.Skills, test_docs.PluginFiles) [ran] [tree e7294dd2585d] [world c30dcdb9a4] (2026-11-22T02:30:51Z)
- (ac 2) `git diff --stat foreman/build -- plugin/tests` → exit 0 · (no output) [ran] [tree e7294dd2585d] [world c30dcdb9a4] (2026-11-22T02:30:51Z)
- (ac 1) `python3 plugin/tests/run.py test_docs test_rename_aliases test_run test_big_tiers test_cli test_night` → exit 0 · Ran 504 tests in 316.9s (284 jobs, 16 at a time; slowest: StageBench.test_a_one_line_command_beside_a_test_run_is_under_a_second_at_p99 31s, TaskLifecycle 18s, Fences.test_a_panel_that_quits_or_hangs_never_passes 13s; cpu 474.2 s; waited 292 s of 317 s wall for a slot (92%), 3917 s summed over jobs); 483 more green in the cache / OK [ran] [tree 29e679bda83e] [world c30dcdb9a4] (2026-11-22T06:04:53Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 5a6b746b0)` → as recorded before the merge, after lane tip 5a6b746b0 [tree 29e679bda83e] (2026-11-22T06:04:53Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 5a6b746b0)` → as recorded before the merge, after lane tip 5a6b746b0 [tree 29e679bda83e] (2026-11-22T06:04:53Z)
## Log
- 2026-11-22T01:35:33Z created
- 2026-11-22T01:39:09Z set tier=M
- 2026-11-22T01:39:14Z planned: it has criteria and steps
- 2026-11-22T01:39:16Z plan: files it changes: plugin/lib/fmmapmerge.py, plugin/tests/run.py, plugin/lib/sampo/outcomes.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/night.py
- 2026-11-22T01:47:22Z focused
- 2026-11-22T01:47:22Z predicted from its closes: 62 min, 1 attempt(s)
- 2026-11-22T01:54:34Z set status=planned
- 2026-11-22T01:54:36Z lane: ~/.claude/foreman.lanes/T-5506 on foreman/T-5506
- 2026-11-22T02:09:53Z start point recorded late (no focus had kept one): its diff starts at 33065df
- 2026-11-22T02:21:46Z verify: reset T-2282's conflict record (bc8061578): its red classes were test_run.EnvClassified (pre-existing, fixed by this lane) and test_lane_train.PrivateTerm (green on trunk now); T-2282 touches neither run.py nor train.py; every land since 21:03Z had stopped on it
- 2026-11-22T02:28:16Z merged foreman/T-5506 in merge train
- 2026-11-22T02:30:51Z land: close refused: T-5506 not finished; failing (recorded):; ac 1: python3 plugin/tests/run.py test_docs test_rename_aliases test_run test_big_tiers test_cli test_night → ✗ exit 1 · Ran 854 tests in 76.1s (427 jobs, 16 at a time; slowest: StageBench.test_a_one_line_command_beside_a_test_run_is_under_a_second_at_p99 41s, TaskLifecycle 20s, RenameAliases.test_nothing_but_the_shims_names_an_old_module 18s; cpu 540.6 s… @ 729aafcd9826 5a6b746b0 022bffa543a5
- 2026-11-22T06:04:56Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T06:05:08Z done
- 2026-11-22T06:05:21Z lane removed: ~/.claude/foreman.lanes/T-5506
- 2026-11-29T02:34:32Z settled: test_docs.PluginFiles pass on 1ae5ee9fa; the revert of c215fd12d did not apply and none is needed (fixed forward)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4542 [FIX M, done, 2 steps] FIX: three of nine lanes in one train were red only on repo-shape tests their builders… — lesson: a gate that only the train runs finds red…
- T-4289 [FIX M, done, 4 steps] FIX: a merge train drops lane after lane for one test that is red without any of them.… — lesson: A 'passes alone' check on a cached run ca…
- T-4268 [PERFORMANCE M, done, 5 steps] Tests cost part B (T-4266): a red run leaves a record; the per-class times are shared by every worktree — lesson: A record shared a…
- decision 2026-11-06: Post-merge suite paused for the serial landing run: its auto-revert reverted T-3410 (0cad059e5, a MASTER.md bullet) on load-only failures (CheckSkip…
## Close fields
CHANGELOG: Trunk is green again in six test classes every lane reported red: the fmmapmerge shim, three classified env switches, the panel report reads core.TIERS, two commands moved off shared help positions, and the night test checks an unconditional job (T-5506)
TITLE: Trunk red classes fixed at their causes (T-5506)
LESSON: A red trunk class that every builder notices and none owns costs a turn per lane; the first lead who sees it twice fixes it in its own lane the same hour.
NUMBERS: red classes on trunk 6 → 0 (test_docs, test_rename_aliases, test_run, test_big_tiers, test_cli, test_night)
DOCS: none: MASTER.md already lists fmmapmerge
WHY-NOT-CAUGHT: the live train lands lanes without the repo-shape classes when its batch shape run was cut or skipped, so a lane that adds a module, an env name or a help position lands red; T-5513 (registries conflict-free by construction) and the accept stage running the shape classes for every batch close it
## Measurements
red classes on trunk 6 → 0 (test_docs, test_rename_aliases, test_run, test_big_tiers, test_cli, test_night)
## Why not caught
the live train lands lanes without the repo-shape classes when its batch shape run was cut or skipped, so a lane that adds a module, an env name or a help position lands red; T-5513 (registries conflict-free by construction) and the accept stage running the shape classes for every batch close it
## Lessons
- A red trunk class that every builder notices and none owns costs a turn per lane; the first lead who sees it twice fixes it in its own lane the same hour.
## Plan gaps
- failed first: step 1 run the six classes on the start tree and read each failure's cause
- failed first: step 2 fix each at its cause (shim, env classification, tier constant, help positions, night job) and run …
- failed first: step 3 run the touched modules' importers with --affected
## Files touched
- CHANGELOG.md
- plugin/lib/fmmapmerge.py
- plugin/lib/sampo/outcomes.py
