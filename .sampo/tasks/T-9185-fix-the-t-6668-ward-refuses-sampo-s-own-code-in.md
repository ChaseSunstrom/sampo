---
id: T-9185
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T01:56:14Z
updated: 2026-12-01T05:03:25Z
asked: derived
builder_model: haiku
base: 09b975139186c7c55d14483e01b680d3779a738f
base_tree: 9f811157ed2d4332a9519f2184c35e26d4f625b2
predict_minutes: 34
predict_attempts: 1
plan0_at: 2026-12-01T02:17:59Z
plan0_scope: []
builder_returned: 2026-12-01T02:50:24Z
returned_tip: cad34050e8ad83abbd9e6f67f0e4f4ed439840a4
pilot_for: 2026-12-01T02:50:24Z
review_tree: 575473675788
reviewed_tip: a9aea7181ab60c1d217f280c9e5809a4a2cbb3f8
ptier: risky
ptier_why: sensitive: plugin/lib/fmguard.py, plugin/tests/test_guard.py; hook, guard, schema or migration path: plugin/lib/fmguard.py, plugin/tests/test_guard.py
accepted_tip: a9aea7181ab60c1d217f280c9e5809a4a2cbb3f8
accepted_at: 1796095402.0
pilot_outcome: accepted
pilot_reason: 
pilot_done_for: 2026-12-01T02:50:24Z
pilot_done_tip: a1c189c16ae1636efe3ecee5ea7a2eadacfe3f4b
pilot_done_at: 2026-12-01T03:23:32Z
lane_stop: merged 2026-12-01T04:38:05Z
verified: strong
unproven: [docs]
---
# FIX: the T-6668 ward refuses Sampo's own code in temp folders, so trunk and every ship stay red (64 refusals in ship-test.log)
## Raw request
> FIX: the T-6668 ward refuses Sampo's own code in temp folders, so trunk and every ship stay red (64 refusals in ship-test.log)
## Interpretation
Reading 1 (chosen): the T-6668 ward (fmguard._draft_run, judged through cli.guard_stored for stored commands) is right to refuse a Python draft under a temp folder that names Sampo internals, but two of Sampo's own shapes land there by accident: (A) fixture repos built in a temp folder copy plugin/tests/run.py, whose text names 'from sampo import' (three optional uses), so their stored 'python3 tests/run.py' commands are refused (red on trunk too: test_accept_check.SizedDeadline, test_close_gates, test_check_paths.CheckSkip, test_close_affected*, test_close_own_change, test_close_step_times, test_lane_behaviour_lock); (B) Sampo's own scratch trees (ship, train, hold, rel, brief, probe, verify, batch, shape) are made under gettempdir()/sampo-scratch-<uid>, so every Sampo file run from a ship or train tree is a draft (64 refusals in ship-test.log 2026-11-30 19:46; the ship stays red, nothing pushes). Fix both shapes so the ward judges them as non-drafts, the same as lane worktrees (which live on disk and pass). Reading 2 (ruled out): loosen the ward (exempt a project tree, a byte-identical copy, or a trusted tree from the draft check): it opens the hole the T-6668 review closed (a builder writes a sampo-importing script into a trusted folder and runs it), and patching guard_stored in tests only hides the red.
## Assumptions (confidence)
## Acceptance criteria
- [x] A fixture repo that copies plugin/tests/run.py into a temp folder runs its stored python3 tests/run.py: run.py names no Sampo module; its three optional sampo uses (_redactor, sandboxed, main's --sandbox) move to a sibling plugin/tests/_run_sampo.py loaded by path from run.py's own folder, each falling back as today when the file or sampo is missing (no regex-dodging: the helper keeps its plain imports and the ward still judges it beside run.py) — verify with `python3 plugin/tests/run.py test_accept_check.SizedDeadline test_close_gates test_check_paths.CheckSkip test_close_affected test_close_own_change test_close_step_times test_lane_behaviour_lock test_close_affected_narrow test_run`
- [x] Sampo's scratch trees (ship, train, hold, rel, brief, probe, verify, batch, shape) are made under a per-user folder on disk ($XDG_CACHE_HOME or ~/.cache, sampo-scratch-<uid>), not the temp root, so a stored command or test that runs Sampo's own files from a ship or train tree is not a draft; FOREMAN_SCRATCH_ROOT still wins; run.py (and helpers.py for direct unittest runs) set it inside the run's own temp folder so tests never touch the real cache; fmguard._trusted_tree uses the same default; abandoned trees are still swept (tidy) — verify with `python3 plugin/tests/run.py test_scratch_root test_train_scratch test_ship test_lanes test_lane_train`
- [x] The ward still refuses a python draft in /tmp or a project's .fm-scratch that imports sampo, and a confined builder still cannot write into the scratch root; a stored command running <scratch root>/<tree>/plugin/bin/fm is allowed — verify with `python3 plugin/tests/run.py test_guard`
## Non-goals
## Approach (options → choice → why)
1) Use what exists, two small moves: (A) run.py's three optional sampo uses (_redactor's core import, sandboxed's sandbox import, main's --sandbox) move into a sibling plugin/tests/_run_sampo.py that run.py loads by path from its own folder (importlib.util.spec_from_file_location), each falling back exactly as today when the file or sampo is missing; a fixture's copy of run.py alone then names no Sampo module, while a real tree still has the helper beside it judged by draft_dir (no evasion: the helper keeps plain imports). (B) core.scratch_base's default moves from gettempdir()/sampo-scratch-<uid> to XDG_CACHE_HOME (or ~/.cache)/sampo-scratch-<uid>; FOREMAN_SCRATCH_ROOT still wins; run.py and helpers.py set FOREMAN_SCRATCH_ROOT inside the run's own temp folder so tests never touch the real cache; fmguard._trusted_tree mirrors the new default (keeping the old temp-root names trusted for trees made before the change); tidy's sweep text and docs name the new place, and since a reboot no longer wipes trees, the sweep is checked to run on its normal schedule. Likely outcome: ~6 files, ~80 lines; ship and trunk green on the named classes; trees also stop using tmpfs RAM (helps the freeze). 2) Move the trees under <main>.lanes/. Fails if: lane enumeration picks them up as lanes, and it bypasses the T-4735 locks and sweep. 3) Exempt Sampo's trees in the ward (a trusted-tree check in draft_dir). Fails if: a confined builder can write into a trusted tree's path pattern, reopening the T-6668 hole. 4) Do less: fix only (A). Fails if: the ship and train trees stay drafts, so the ship stays red (57 of the 64 refusals are (B)). Choice 1 (85%): the smallest change that makes Sampo's own trees match lane worktrees, with no guard loosening beyond the mirror.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/lanes.py, plugin/lib/sampo/train.py, plugin/lib/sampo/cli.py, plugin/tests/test_run.py, docs/map/ops-1.md; past FIXes T-6677, T-6698, T-6896, T-8282.
## Execution prompt
## Steps
1. [x] Red first: a guard_stored case for a fm in a scratch tree, and the fixture classes (already red on trunk)
2. [x] core.scratch_base default to the per-user cache folder; fmguard._trusted_tree mirrors it; run.py/helpers set FOREMAN_SCRATCH_ROOT; docs and tidy text
3. [x] run.py's sampo uses into _run_sampo.py loaded by path; green on the named modules
## Resume here
<!-- auto -->
- 2026-12-01T02:27:45Z step 1/3: Red first: a guard_stored case for a fm in a scratch tree, and the fixture classes (already red on trunk)
- git: worktree-agent-a3c3751fc39ec3464; 8 uncommitted: plugin/lib/fmguard.py, plugin/lib/sampo/core.py, plugin/tests/helpers.py, plugin/tests/run.py, plugin/tests/test_guard.py, plugin/tests/test_run_record.py, plugin/tests/test_scratch_root.py, plugin/tests/_run_sampo.py
- touched since last checkpoint: plugin/tests/test_guard.py, plugin/lib/sampo/core.py, plugin/lib/fmguard.py, plugin/tests/test_scratch_root.py, plugin/tests/helpers.py, plugin/tests/_run_sampo.py, plugin/tests/run.py, plugin/tests/test_run_record.py
## Docs impact
none: not stated by the builder
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_accept_check.SizedDeadline test_close_gates test_check_paths.CheckSkip test_close_affected test_close_own_change test_close_step_times test_lane_behaviour_lock test_close_affected_narrow test_run` → ✗ exit 1 · not run class: test_doctor.Checks / not run class: test_run.AskedToFail [ran] [world c30dcdb9a4] (2026-12-01T02:08:12Z)
- (ac 2) `python3 plugin/tests/run.py test_scratch_root test_train_scratch test_ship test_lanes test_lane_train` → ✗ exit 1 · not run class: test_ship_failfast.UncappedClasses / not run class: test_train_scratch.SampoTrainRemover [ran] [world c30dcdb9a4] (2026-12-01T02:08:12Z)
- (ac 3) `python3 plugin/tests/run.py test_guard` → ✗ exit 1 · Ran 940 tests in 162.1s (286 jobs, 14 at a time; slowest: OptionInventory 28s, ScriptReadSpeed 28s, GuardAgainstBash.test_every_form_that_runs_a_dange … pu 474.1 s; waited 88 s of 162 s wall for a slot (54%), 722 s summed over jobs; left free slots to others: a priority run 4 s of 162 s wall); 27 more green in the cache / FAILED (6 classes: test_guard_writer_index.Reach, test_guard_cases.GuardCases.test_the_repos_corpus_agrees_with_the_guard, test_guard.Batch6668, test_guard_cases.AllowCorpus.test_every_everyday_command_passes, test_guard_hardening.Oracle.test_the_allow_corpus_agrees, +1 more) [ran] [world c30dcdb9a4] (2026-12-01T02:08:12Z)
- (ac 1) `python3 plugin/tests/run.py test_accept_check.SizedDeadline test_close_gates test_check_paths.CheckSkip test_close_affected test_close_own_change test_close_step_times test_lane_behaviour_lock test_close_affected_narrow test_run` → ✗ exit 1 · Ran 195 tests in 149.7s (154 jobs, 14 at a time; slowest: StageBench.test_a_one_line_command_beside_a_test_run_is_under_a_second_at_p99 29s, Looking 1 … _accept_check.SizedDeadline, test_close_gates.PostMergeProof.test_post_merge_red_pending_running_or_reverted_proves_nothing, test_close_gates.PostMergeProof.test_a_green_excused_by_unrelated_or_flaky_proves_no_criterion_naming_the_excused_module, test_close_affected.CloseSized.test_sized_under_the_ceiling_runs_with_the_sized_limit, test_close_affected.CloseAffectedReuse.test_a_whole_suite_gates_test_the_difference_reaches_still_runs, +44 more) [ran] [world c30dcdb9a4] (2026-12-01T02:14:27Z)
- (ac 2) `python3 plugin/tests/run.py test_scratch_root test_train_scratch test_ship test_lanes test_lane_train` → ✗ exit 124 · not run class: test_train_scratch.SampoTrainRemover / run.py: stopped at its deadline [ran] [world c30dcdb9a4] (2026-12-01T02:14:27Z)
- (ac 3) `python3 plugin/tests/run.py test_guard` → ✗ exit 1 · Ran 83 tests in 41.7s (49 jobs, 14 at a time; slowest: Oracle.test_the_allow_corpus_agrees 13s, AllowCorpus.test_an_inherited_pythonpath_doesnt_change … cpu 96.8 s; waited 12 s of 42 s wall for a slot (29%), 50 s summed over jobs); 884 more green in the cache / FAILED (6 classes: test_guard_hardening.Oracle.test_the_allow_corpus_agrees, test_guard_writer_index.Reach, test_guard_cases.AllowCorpus.test_an_inherited_pythonpath_doesnt_change_the_replay, test_guard_cases.GuardCases.test_the_repos_corpus_agrees_with_the_guard, test_guard_cases.AllowCorpus.test_every_everyday_command_passes, +1 more) [ran] [world c30dcdb9a4] (2026-12-01T02:14:27Z)
- (ac 1) `python3 plugin/tests/run.py test_accept_check.SizedDeadline test_close_gates test_check_paths.CheckSkip test_close_affected test_close_own_change test_close_step_times test_lane_behaviour_lock test_close_affected_narrow test_run` → exit 0 · run.py: waiting for a CPU slot, 5 s / run.py: got a CPU slot after 50 s [ran] [tree 6197be39b9a5] [world c30dcdb9a4] (2026-12-01T02:24:34Z)
- (step 3) `python3 plugin/tests/run.py test_accept_check.SizedDeadline test_close_gates test_check_paths.CheckSkip test_close_affected test_close_own_change test_close_step_times test_lane_behaviour_lock test_close_affected_narrow test_run` → exit 0 · run.py: waiting for a CPU slot, 5 s / run.py: got a CPU slot after 50 s [ran] [tree 6197be39b9a5] [world c30dcdb9a4] (2026-12-01T02:24:34Z)
- (ac 1) `python3 plugin/tests/run.py test_accept_check.SizedDeadline test_close_gates test_check_paths.CheckSkip test_close_affected test_close_own_change test_close_step_times test_lane_behaviour_lock test_close_affected_narrow test_run` → exit 0 · run.py: waiting for a CPU slot, 5 s / run.py: got a CPU slot after 78 s [ran] [tree f72663078cdf] [world c30dcdb9a4] (2026-12-01T02:32:38Z)
- (step 1) `python3 plugin/tests/run.py test_accept_check.SizedDeadline test_close_gates test_check_paths.CheckSkip test_close_affected test_close_own_change test_close_step_times test_lane_behaviour_lock test_close_affected_narrow test_run` → exit 0 · run.py: waiting for a CPU slot, 5 s / run.py: got a CPU slot after 78 s [ran] [tree f72663078cdf] [world c30dcdb9a4] (2026-12-01T02:32:38Z)
- (ac 2) `python3 plugin/tests/run.py test_scratch_root test_train_scratch test_ship test_lanes test_lane_train` → exit 0 · run.py: waiting for a CPU slot, 5 s / run.py: got a CPU slot after 28 s [ran] [tree 7c2f3b6880c4] [world c30dcdb9a4] (2026-12-01T02:40:00Z)
- (step 2) `python3 plugin/tests/run.py test_scratch_root test_train_scratch test_ship test_lanes test_lane_train` → exit 0 · run.py: waiting for a CPU slot, 5 s / run.py: got a CPU slot after 28 s [ran] [tree 7c2f3b6880c4] [world c30dcdb9a4] (2026-12-01T02:40:00Z)
- (ac 3) `python3 plugin/tests/run.py test_guard` → exit 0 · Ran 953 tests in 158.1s (320 jobs, 14 at a time; slowest: OptionInventory 32s, GuardAgainstBash.test_every_form_that_runs_a_dangerous_call_is_blocked 27s, ScriptReadSpeed 25s; cpu 430.7 s; waited 137 s of 158 s wall for a slot (87%), 1452 s summed over jobs; left free slots to others: a priority run 18 s of 158 s wall); 15 more green in the cache / OK [ran] [tree 7c2f3b6880c4] [world c30dcdb9a4] (2026-12-01T02:49:02Z)
- (ac 1) `python3 plugin/tests/run.py test_accept_check.SizedDeadline test_close_gates test_check_paths.CheckSkip test_close_affected test_close_own_change test_close_step_times test_lane_behaviour_lock test_close_affected_narrow test_run` → exit 0 · Ran 675 tests in 240.2s (305 jobs, 14 at a time; slowest: StageBench.test_a_one_line_command_beside_a_test_run_is_under_a_second_at_p99 42s, OwnChange 24s, PostMergeProof.test_a_green_excused_by_unrelated_or_flaky_proves_no_criterion_naming_the_excused_module 17s; cpu 629.1 s; waited 217 s of 240 s wall for a slot (90%), 2386 s summed over jobs; left free slots to others: a priority run 18 s of 240 s wall); 54 more green in the cache / OK [ran] [tree 7c2f3b6880c4d63ffd3d47b0793139ae4165e653] [world c30dcdb9a4] (2026-12-01T02:59:13Z)
- (ac 2) `python3 plugin/tests/run.py test_scratch_root test_train_scratch test_ship test_lanes test_lane_train` → exit 0 · Ran 942 tests in 268.6s (530 jobs, 14 at a time; slowest: Lanes 113s, BuilderChores 17s, Land.test_ships_after_each_train 13s; cpu 672.1 s; waited 136 s of 269 s wall for a slot (51%), 1179 s summed over jobs; left free slots to others: a priority run 6 s of 269 s wall); 506 more green in the cache / OK [ran] [tree 7c2f3b6880c4d63ffd3d47b0793139ae4165e653] [world c30dcdb9a4] (2026-12-01T02:59:13Z)
- (ac 3) `python3 plugin/tests/run.py test_guard` → exit 0 · Ran 87 tests in 16.8s (25 jobs, 14 at a time; slowest: RuleError 5s, SnapshotForms 3s, ScriptPipeShell 3s; cpu 32.2 s); 881 more green in the cache / OK [ran] [tree 7c2f3b6880c4d63ffd3d47b0793139ae4165e653] [world c30dcdb9a4] (2026-12-01T02:59:13Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 7c2f3b6880c4] (2026-12-01T03:15:12Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 7c2f3b6880c4] (2026-12-01T03:15:12Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 7c2f3b6880c4] (2026-12-01T03:15:13Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 7c2f3b6880c4] (2026-12-01T03:15:13Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 575473675788] (2026-12-01T03:22:16Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 575473675788] (2026-12-01T03:22:19Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 575473675788] (2026-12-01T03:22:23Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 575473675788] (2026-12-01T03:22:28Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 575473675788] (2026-12-01T03:22:31Z)
- (ac 1) `python3 plugin/tests/run.py test_accept_check.SizedDeadline test_close_gates test_check_paths.CheckSkip test_close_affected test_close_own_change test_close_step_times test_lane_behaviour_lock test_close_affected_narrow test_run` → exit 0 · Ran 461 tests in 226.9s (283 jobs, 14 at a time; slowest: StageBench.test_a_one_line_command_beside_a_test_run_is_under_a_second_at_p99 78s, Recorder 28s, PostMergeProof.test_post_merge_proof_is_for_the_exact_names_command_only 25s; cpu 670.8 s; waited 180 s of 227 s wall for a slot (79%), 1564 s summed over jobs; left free slots to others: fair share 26 s of 227 s wall); 267 more green in the cache / OK [ran] [tree daecfa475695] [world c30dcdb9a4] (2026-12-01T04:51:24Z)
- (ac 2) `python3 plugin/tests/run.py test_scratch_root test_train_scratch test_ship test_lanes test_lane_train` → exit 0 · Ran 1466 tests in 405.6s (780 jobs, 14 at a time; slowest: Lanes 143s, BuilderChores 27s, Land.test_ships_after_each_train 22s; cpu 907.3 s; waited 273 s of 406 s wall for a slot (67%), 2612 s summed over jobs) / OK [ran] [tree daecfa475695] [world c30dcdb9a4] (2026-12-01T04:51:24Z)
- (ac 3) `python3 plugin/tests/run.py test_guard` → exit 0 · Ran 939 tests in 127.5s (275 jobs, 14 at a time; slowest: ScriptReadSpeed 27s, GuardAgainstBash.test_every_form_that_runs_a_dangerous_call_is_blocked 19s, GuardAgainstBash.test_fuzzed_forms_never_run_a_dangerous_call_unblocked 19s; cpu 444.6 s; waited 77 s of 127 s wall for a slot (60%), 615 s summed over jobs; left free slots to others: fair share 5 s of 127 s wall); 30 more green in the cache / OK [ran] [tree daecfa475695] [world c30dcdb9a4] (2026-12-01T04:51:24Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip a9aea7181a)` → as recorded before the merge, after lane tip a9aea7181a [tree daecfa475695] (2026-12-01T04:51:24Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip a9aea7181a)` → as recorded before the merge, after lane tip a9aea7181a [tree daecfa475695] (2026-12-01T04:51:24Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip a9aea7181a)` → as recorded before the merge, after lane tip a9aea7181a [tree daecfa475695] (2026-12-01T04:51:24Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip a9aea7181a)` → as recorded before the merge, after lane tip a9aea7181a [tree daecfa475695] (2026-12-01T04:51:24Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip a9aea7181a)` → as recorded before the merge, after lane tip a9aea7181a [tree daecfa475695] (2026-12-01T04:51:24Z)
## Log
- 2026-12-01T01:56:14Z created
- 2026-12-01T01:56:48Z planning pass: fill refused: T-9185: the written plan still has a gap: a use-what-exists option in Approach: what the repo already has that does this
- 2026-12-01T02:14:38Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-9185.builder.md
- 2026-12-01T02:17:59Z focused
- 2026-12-01T02:17:59Z predicted from its closes: 34 min, 1 attempt(s)
- 2026-12-01T02:18:07Z focused
- 2026-12-01T02:56:29Z review round 1 (adversary fm-reviewer, read by lead): SHOULD-FIX plugin/tests/test_train_scratch.py:15 calls c.scratch_tree with no FOREMAN_SCRATCH_ROOT/XDG_CACHE_HOME pin, so a direct unittest run writes into the real ~/.cache; pin both in setUp as helpers.py does. REJECTED: adding the cache scratch root to fmguard._draft_folders / ctx.scratch: it would refuse Sampo's own stored commands in ship and train trees again (the bug this task fixes); ~/.cache was never a draft folder, so the move adds no reach; the class gap is captured separately.
- 2026-12-01T04:38:05Z merged worktree-agent-a3c3751fc39ec3464 in merge train
- 2026-12-01T04:51:42Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-12-01T04:51:49Z done
- 2026-12-01T04:51:49Z land: close commit pending
- 2026-12-01T05:03:24Z committed 30cfae75d7 (1 file)
- 2026-12-01T05:03:24Z land: close committed
- 2026-12-01T05:03:25Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a3c3751fc39ec3464
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6668 [FIX L, active, 8 steps] Batch: The guard refuses scratch .py drafts th…; Builders hit Claude Code's worktree iso…; A heredoc write of a scratch… — lesson: a new …
- T-6675 [FIX M, active, 9 steps] Batch: The Ward resolves a relative path writt…; Ward: a builder in another project's la…; FIX: the coordinator can't m…
- T-6710 [FEATURE M, active, 8 steps] Batch: Catch it earlier (T-3974): the T-2878 t…; Catch it earlier (T-3119): the train al…; Catch it earlier (T-4029): T… — lesson: A …
- decision 2026-11-30: [costly] Keep lane trust for the test runner (a worktree directly in <repo>.lanes/ or <repo>/.claude/worktrees/ with a byte-identical run.py); close…
## Measurements
none: not measured by the builder
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Why not caught
none: not given by the lane's builder (drafted by the land; no catch-it-earlier follow-up is filed)
## Lessons
- none: not stated by the builder
## Files touched
- plugin/tests/test_guard.py
- plugin/lib/sampo/core.py
- plugin/lib/fmguard.py
- plugin/tests/test_scratch_root.py
- plugin/tests/helpers.py
- plugin/tests/run.py
- plugin/tests/_run_sampo.py
- plugin/tests/test_run_record.py
- plugin/lib/sampo/tidy.py
- docs/map/files-lib-5.md
- plugin/tests/test_run.py
