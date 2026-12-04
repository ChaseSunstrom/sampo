---
id: T-6673
type: FIX
tier: M
status: active
priority: normal
scope: [plugin/lib/sampo/train.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/lanepilot.py, plugin/tests/test_train.py, plugin/tests/test_lane_train.py, plugin/tests/test_affected_subprocess.py, plugin/lib/sampo/cli.py, plugin/tests/test_accept_check.py, plugin/lib/sampo/map.py, plugin/tests/test_affected_rules.py, plugin/tests/test_guard.py, plugin/tests/test_guard_writer_index.py]
depends_on: []
source: discovered
created: 2026-11-26T01:50:18Z
updated: 2026-12-04T00:57:50Z
asked: derived
batch: [T-3634, T-3644, T-3774, T-4203, T-4257, T-4448, T-4703, T-5930]
planned_by: run-plan
plan_verify: [python3 -m pytest -q plugin/tests/test_train.py, python3 -m pytest -q plugin/tests/test_lane_train.py, python3 -m pytest -q plugin/tests/test_affected_subprocess.py]
lane_branch: worktree-wf_ad56f92a-023-84
base: 6cb83238f2204ea6dea7cc00345ed47f287f7c07
base_tree: 9381bab070d3d04095d05110147c9a544f58992e
predict_minutes: 38
predict_attempts: 1
plan0_at: 2026-12-02T03:48:10Z
plan0_scope: [plugin/lib/sampo/train.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/lanepilot.py, plugin/tests/test_train.py, plugin/tests/test_lane_train.py, plugin/tests/test_affected_subprocess.py]
builder_model: haiku
recoveries: [run_unfinished@2026-12-02T04:48:20Z, run_unfinished@2026-12-02T17:14:43Z]
run_kept: ~/.claude/foreman.lanes/T-6673
review_tree: a4eb5b9c494c
ptier: risky
ptier_why: sensitive: plugin/tests/test_guard.py, plugin/tests/test_guard_writer_index.py; hook, guard, schema or migration path: plugin/tests/test_guard.py, plugin/tests/test_guard_writer_index.py
verified: strong
unproven: [meaning]
pilot_tip: 29a4c205ab40e259ba835736de38f05f0a08a4cf
pilot_inputs: 540017ac0a8f381d72edb07702da9510bf551c864f329040651febfcedf179ea
pilot_code: cf4e55ae907b
pilot_ok: [operator:29a4c205ab40e259ba835736de38f05f0a08a4cf]
pilot_reason: reviewed at 29a4c205ab40, changes needed: waiting for the builder's next commit
dead_ask_said: 29a4c205ab40e259ba835736de38f05f0a08a4cf
resume_why: the lane pilot asked for changes (intent, adversary, operator, maintainer after 1 fix round) and nothing took them up; the pilot's findings: changes needed: intent, adversary, operator, maintainer after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
pilot_for: 2026-12-04T00:42:14Z
resume_model: sonnet
pilot_escalated: after one builder relaunch, still red: intent, adversary, edge, maintainer (1 fix round): 1 fix round spent
pilot_done_at: 2026-12-03T03:44:47Z
pilot_exc_tip: 29a4c205ab40e259ba835736de38f05f0a08a4cf
pilot_exc_tries: 3
pilot_exc_code: 689ba8f5e534
pilot_exc_at: 2026-12-03T03:44:47Z
pilot_done_for: tip:29a4c205ab40e259ba835736de38f05f0a08a4cf
pilot_done_tip: 29a4c205ab40e259ba835736de38f05f0a08a4cf
pilot_outcome: exception
builder: 2026-12-03T04:59:34Z
builder_proc: archbox-hardened|pid:[4026531836]|70132|36316
lane: ~/.claude/foreman/.claude/worktrees/wf_ad56f92a-023-84
base_note: Calibration: this plan states Choice 70% where FIX M closes (505) held on the first finish 91% of the time: 21 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
lane_started: 2026-12-03T06:14:59Z
reviewed_tip: 5f499458c0b9cd68f7dac2d26294991626da62ef
accepted_tip: 5f499458c0b9cd68f7dac2d26294991626da62ef
accepted_at: 1796332195.6
pilot_started: 1796344842
resolves: [merge_conflict@2026-12-04T00:40:44Z]
builder_returned: 2026-12-04T00:42:14Z
returned_tip: 5776f3ff54202f6e502d014baa56397c5b350e33
pilot_pid: 1448697
lane_passed: {"tree": "32f6a50f14778cdd6936e13a65687427b36af83c", "cmds": ["python3 -m pytest -q plugin/tests/test_accept_check.py -k ends_with_its_failing", "python3 -m pytest -q plugin/tests/test_lane_train.py -k a_red_criterion_left_out", "python3 plugin/tests/run.py -k big_tier_lane_base", "python3 plugin/tests/run.py -k check_affected_tail", "python3 plugin/tests/run.py -k lane_merge_flake", "python3 plugin/tests/run.py -k plugin_test_reason", "python3 plugin/tests/run.py test_smith_cards"]}
---
# Batch: Sampo lane merge (single lane) has no f…; A merge train's 'criterion N is red in …; Sampo check --affected cuts …
## Raw request
> T-3634: FIX: sampo lane merge (single lane) has no flake retry for a red acceptance criterion, unlike lane train after T-3629; give it the same single rerun of only the red criterion (from T-3629 review)
> T-3644: FIX: a merge train's 'criterion N is red in <lane>' reason names no failing test, so a red that doesn't reproduce (T-3638, 2026-11-07 04:52) can't be diagnosed; keep the red run's failing class names (and the last lines of output) in the left-out reason and the train log
> T-3774: FIX: sampo check --affected cuts its output so a red run's failing class names can't be read (T-3746's builder saw '1057 failing classes' and no names, 2026-11-07); end the output with the 'failed class:' list (run.py prints it last for this reason, T-2319) and say when a run stopped at its deadline (NOT_STARTED) rather than counting those as failures
> T-4203: FIX: sampo check --affected buries the failing test names under its hub list: two builders (T-4175's check, T-4190) had to rerun classes by hand to find what failed. Print the failing classes and tests last, after the hub lines
> T-4257: FIX: a merged big-tier plan test only met the L-tier plan rules after part A landed (T-4221 was green in its lane, red in the train): a lane whose base is behind a just-landed lane that touches the same module should re-run its affected tests on the trial merge before it is accepted, not find out in the train
> T-4448: FIX: a land's affected gate passed T-4388's merge while test_smith_cards.Harness was red on it: the train ran 133 affected modules without test_smith_cards although the merge changed smith.py; the full suite found it 37 minutes later and reverted the merge, by which time two other lanes had merged that trunk. Find why the affected set left the module out (or served it from a stale green) and make a smith.py change always run the test_smith_* modules
> T-4703: a train's left-out line for a red 'claude plugin test' gate names the gate only, not the failing test: train 1115a left T-4685 out on 'mods/foreman-ui 216 pass 1 fail' and the kept output has no (fail) line; keep the failing test's name and message in the left-out reason
> T-5930: Trunk red: test_docs.PluginFiles, test_fast_equiv.Agents, test_fast_equiv.Installer, test_fast_equiv.Outward, test_fast_equiv.Passthrough, test_fast_equiv.Reads, test_fast_equiv.Recorded, test_guard.KnownVars, 4 left out
> 
> The full suite fails these classes on trunk before 93cb0b0d4 (the verify of T-3110 found them red on its first parent as well). Fix them or find what turned them red; no merge is reverted for them.
## Interpretation
Reading 1: do T-3634, T-3644, T-3774, T-4203, T-4257, T-4448, T-4703, T-5930 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6673. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-3634: Sampo lane merge (single lane) has no flake retry for a red acceptance criterion, unlike… works — verify with `python3 plugin/tests/run.py -k lane_merge_flake`
- [x] T-3644: A merge train's 'criterion N is red in <lane>' reason names no failing test, so a red… works — verify with `python3 -m pytest -q plugin/tests/test_lane_train.py -k a_red_criterion_left_out`
- [x] T-3774: Sampo check --affected cuts its output so a red run's failing class names can't be read… works — verify with `python3 plugin/tests/run.py -k check_affected_tail`
- [x] T-4203: FIX: sampo check --affected buries the failing test names under its hub list: two… works — verify with `python3 -m pytest -q plugin/tests/test_accept_check.py -k ends_with_its_failing`
- [x] T-4257: A merged big-tier plan test only met the L-tier plan rules after part A landed (T-4221… works — verify with `python3 plugin/tests/run.py -k big_tier_lane_base`
- [x] T-4448: FIX: a land's affected gate passed T-4388's merge while test_smith_cards.Harness was red… works — verify with `python3 plugin/tests/run.py test_smith_cards`
- [x] T-4703: A train's left-out line for a red 'claude plugin test' gate names the gate only, not the… works — verify with `python3 plugin/tests/run.py -k plugin_test_reason`
- [x] T-5930: Trunk red: test_docs.PluginFiles, test_fast_equiv.Agents, test_fast_equiv.Installer,… works — verify with `python3 plugin/tests/run.py test_docs test_fast_equiv test_guard`
- [ ] T-4448 (review): a smith.py change selects test_smith_* through the built map, and the trial merge refuses on git failure, settles a note-only conflict and checks trunk-moved — verify with `python3 -m pytest -q plugin/tests/test_map.py plugin/tests/test_affected_rules.py plugin/tests/test_lane_train.py -k 'family or TrialMerge or PluginTestReason'`
## Non-goals
## Approach (options → choice → why)
1. use what exists: reuse the T-3629 rerun path for lane merge, the existing run.py -k selection, and the existing train left-out reason and log code. Fails if: the single-lane merge path does not share the train's rerun helper, so the retry must be wired in separately. 2. do less: fix only the two red-trunk items (T-4448 and T-5930) and leave the other six open. Likely outcome: six criteria stay red and the batch is not closed. 3. new harness: write a separate test harness per member. Likely outcome: duplicated logic and a slower gate run. Choice 1 (70%): option 1 covers all eight members with the least new code, and each member's -k selector matches its own new failing test written in the first step, so the batch can be judged per criterion. The new test names are not in the briefs, so the selectors are chosen to match the tests this plan writes.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_lanes.py, plugin/tests/test_lanepilot.py, plugin/lib/sampo/cli.py, CHANGELOG.md, plugin/lib/sampo/core.py; past FIXes T-5906, T-5907, T-6188, T-6239, T-6332.
## Execution prompt
## Steps
1. [x] T-3634: Sampo lane merge (single lane) has no flake retry for a red acceptance criterion, unlike…
2. [x] T-3644: A merge train's 'criterion N is red in <lane>' reason names no failing test, so a red…
3. [x] T-3774: Sampo check --affected cuts its output so a red run's failing class names can't be read…
4. [x] T-4203: FIX: sampo check --affected buries the failing test names under its hub list: two…
5. [x] T-4257: A merged big-tier plan test only met the L-tier plan rules after part A landed (T-4221…
6. [x] T-4448: FIX: a land's affected gate passed T-4388's merge while test_smith_cards.Harness was red…
7. [x] T-4703: A train's left-out line for a red 'claude plugin test' gate names the gate only, not the…
8. [x] T-5930: Trunk red: test_docs.PluginFiles, test_fast_equiv.Agents, test_fast_equiv.Installer,…
## Resume here
<!-- auto -->
- 2026-12-02T05:04:29Z steps 8/8 done
- git: foreman/T-6673; 10 uncommitted: plugin/lib/sampo/cli.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/map.py, plugin/lib/sampo/train.py, plugin/tests/test_accept_check.py, plugin/tests/test_affected_rules.py, plugin/tests/test_guard.py, plugin/tests/test_guard_writer_index.py, plugin/tests/test_lane_train.py, plugin/tests/test_train.py
- failures met: terminated timeout 0 python0 -m pytest -q test_fast_equiv.py 0>&0 | tail -0
## Docs impact
none: the refusal text is covered by its test; no user docs describe the flake retry
## Verification evidence
- (step 1) `python3 -m pytest -q plugin/tests/test_lane_train.py -k lane_merge_flake` → exit 0 · .                                                                        [100%] / 1 passed, 236 deselected in 2.00s [ran] [tree fc548e2c25e4] [world c30dcdb9a4] (2026-12-02T03:49:30Z)
- (step 2) `python3 -m pytest -q plugin/tests/test_lane_train.py -k 'a_red_criterion_left_out or lane_merge_flake or criterion_red_once or rerun_of_a_red'` → exit 0 · ....                                                                     [100%] / 4 passed, 234 deselected in 7.49s [ran] [tree 9ce94f510d91] [world c30dcdb9a4] (2026-12-02T03:51:10Z)
- (step 3) `python3 -m pytest -q plugin/tests/test_accept_check.py -k ends_with_its_failing` → exit 0 · .                                                                        [100%] / 1 passed, 86 deselected in 0.85s [ran] [tree 134ae3dffa10] [world c30dcdb9a4] (2026-12-02T03:52:59Z)
- (step 4) `python3 -m pytest -q plugin/tests/test_accept_check.py -k ends_with_its_failing` → exit 0 · .                                                                        [100%] / 1 passed, 86 deselected in 0.83s [ran] [tree 134ae3dffa10] [world c30dcdb9a4] (2026-12-02T03:53:08Z)
- (step 3) `python3 -m pytest -q plugin/tests/test_accept_check.py -k check_affected_tail` → exit 0 · .                                                                        [100%] / 1 passed, 86 deselected in 0.95s [ran] [tree b58ac578e5c2] [world c30dcdb9a4] (2026-12-02T03:53:33Z)
- (step 4) `python3 -m pytest -q plugin/tests/test_accept_check.py -k check_affected_tail` → exit 0 · .                                                                        [100%] / 1 passed, 86 deselected in 1.01s [ran] [tree b58ac578e5c2] [world c30dcdb9a4] (2026-12-02T03:53:36Z)
- (step 5) `python3 -m pytest -q plugin/tests/test_lane_train.py -k big_tier_lane_base` → exit 0 · .                                                                        [100%] / 1 passed, 238 deselected in 2.25s [ran] [tree 555869a48209] [world c30dcdb9a4] (2026-12-02T03:55:16Z)
- (step 7) `python3 -m pytest -q plugin/tests/test_lane_train.py -k plugin_test_reason` → exit 0 · .                                                                        [100%] / 1 passed, 239 deselected in 0.23s [ran] [tree 72814be22814] [world c30dcdb9a4] (2026-12-02T03:58:23Z)
- (step 6) `python3 -m pytest -q plugin/tests/test_affected_rules.py -k family` → exit 0 · .                                                                        [100%] / 1 passed, 23 deselected in 0.16s [ran] [tree 72814be22814] [world c30dcdb9a4] (2026-12-02T03:58:25Z)
- (step 6) `python3 plugin/tests/run.py test_smith_cards` → exit 0 · Ran 19 tests in 132.8s (19 jobs, 14 at a time; slowest: Portable 5s, Harness.test_a_matched_fix_card_is_applied_and_the_model_fills_one_schema_slot 4s, Cards.test_a_card_not_offered_or_misspelt_is_named 4s; cpu 58.8 s; waited 110 s of 133 s wall for a slot (83%), 869 s summed over jobs; left free slots to others: a priority run 9 s of 133 s wall); 8 more green in the cache / OK [ran] [tree 72814be22814] [world c30dcdb9a4] (2026-12-02T04:13:42Z)
- (step 8) `python3 plugin/tests/run.py test_guard_writer_index test_guard -k InterpreterWrites -k TokenFallback -k Reach` → exit 0 · Ran 38 tests in 31.3s (3 jobs, 14 at a time; slowest: InterpreterWrites 12s, Reach 12s, TokenFallback 2s; cpu 24.0 s; waited 17 s of 31 s wall for a slot (56%), 31 s summed over jobs; left free slots to others: a priority run 9 s of 31 s wall) / OK [ran] [tree 8f20c207c259] [world c30dcdb9a4] (2026-12-02T04:16:27Z)
- `python3 -m pytest -q plugin/tests/test_lane_train.py -k lane_merge_flake_a_flaky_criterion_does_not_excuse` → exit 0 · .                                                                        [100%] / 1 passed, 240 deselected in 3.08s (start tree + this task's tests) [ran] [tree c284c834e438] [world c30dcdb9a4] (2026-12-02T05:06:43Z)
- `python3 -m pytest -q plugin/tests/test_lane_train.py -k lane_merge_flake_a_flaky_criterion_does_not_excuse` → exit 0 · .                                                                        [100%] / 1 passed, 240 deselected in 1.53s [ran] [tree c284c834e438] [world c30dcdb9a4] (2026-12-02T05:06:43Z)
- `python3 -m pytest -q plugin/tests/test_lane_train.py -k lane_merge_flake_a_flaky_criterion_does_not_excuse` → ✗ exit 1 · FAILED plugin/tests/test_lane_train.py::OneId::test_lane_merge_flake_a_flaky_criterion_does_not_excuse_a_red_one_after_it / 1 failed, 240 deselected in 2.95s (start tree + this task's tests) [ran] [tree 5c0fd864b9da] [world c30dcdb9a4] (2026-12-02T05:07:27Z)
- `python3 -m pytest -q plugin/tests/test_lane_train.py -k lane_merge_flake_a_flaky_criterion_does_not_excuse` → exit 0 · .                                                                        [100%] / 1 passed, 240 deselected in 1.37s [ran] [tree 5c0fd864b9da] [world c30dcdb9a4] (2026-12-02T05:07:27Z)
- (ac 1) `python3 plugin/tests/run.py -k lane_merge_flake` → exit 0 · Ran 2 tests in 5.6s (2 jobs, 14 at a time; slowest: OneId.test_lane_merge_flake_a_criterion_red_once_and_green_on_a_rerun_merges_the_lane 3s, OneId.test_lane_merge_flake_a_flaky_criterion_does_not_excuse_a_red_one_after_it 1s; cpu 3.1 s) / OK [ran] [tree 2f4194265b18] [world c30dcdb9a4] (2026-12-02T06:00:48Z)
- (ac 2) `python3 -m pytest -q plugin/tests/test_lane_train.py -k a_red_criterion_left_out` → exit 0 · .                                                                        [100%] / 1 passed, 240 deselected in 3.52s [ran] [tree 2f4194265b18] [world c30dcdb9a4] (2026-12-02T06:00:48Z)
- (ac 3) `python3 plugin/tests/run.py -k check_affected_tail` → exit 0 · Ran 1 tests in 3.1s (1 jobs, 14 at a time; slowest: CheckAffectedTail 1s; cpu 1.7 s) / OK [ran] [tree 2f4194265b18] [world c30dcdb9a4] (2026-12-02T06:00:48Z)
- (ac 4) `python3 -m pytest -q plugin/tests/test_accept_check.py -k ends_with_its_failing` → exit 0 · .                                                                        [100%] / 1 passed, 86 deselected in 0.96s [ran] [tree 2f4194265b18] [world c30dcdb9a4] (2026-12-02T06:00:48Z)
- (ac 5) `python3 plugin/tests/run.py -k big_tier_lane_base` → exit 0 · Ran 1 tests in 4.9s (1 jobs, 14 at a time; slowest: OneId 3s; cpu 2.6 s) / OK [ran] [tree 2f4194265b18] [world c30dcdb9a4] (2026-12-02T06:00:48Z)
- (ac 6) `python3 plugin/tests/run.py test_smith_cards` → exit 0 · Ran 19 tests in 208.5s (19 jobs, 14 at a time; slowest: Portable 9s, Harness.test_a_method_is_fixed_by_its_dotted_name_not_a_same_named_module_function 7s, Harness.test_a_matched_fix_card_is_applied_and_the_model_fills_one_schema_slot 7s; cpu 62.9 s; waited 175 s of 208 s wall for a slot (84%), 1648 s summed over jobs; left free slots to others: a priority run 2 s of 208 s wall); 8 more green in the cache / OK [ran] [tree 2f4194265b18] [world c30dcdb9a4] (2026-12-02T06:00:48Z)
- (ac 7) `python3 plugin/tests/run.py -k plugin_test_reason` → exit 0 · Ran 1 tests in 2.8s (1 jobs, 14 at a time; slowest: PluginTestReason 0s; cpu 1.4 s) / OK [ran] [tree 2f4194265b18] [world c30dcdb9a4] (2026-12-02T06:00:48Z)
- (ac 8) `python3 plugin/tests/run.py test_docs test_fast_equiv test_guard` → exit 0 · Ran 1143 tests in 691.9s (428 jobs, 14 at a time; slowest: Installer.test_status_names_each_way_an_install_goes_stale 91s, Outward.test_schedulers_and_guarded_tools_defer 43s, GuardAgainstBash.test_fuzzed_forms_never_run_a_dangerous_call_unblocked 40s; cpu 1232.2 s; waited 659 s of 692 s wall for a slot (95%), 7249 s summed over jobs; left free slots to others: a priority run 38 s of 692 s wall); 45 more green in the cache / OK [ran] [tree 2f4194265b18] [world c30dcdb9a4] (2026-12-02T06:00:48Z)
- (audit intent) `fm-reviewer pass (intent, adversary, edge) over the diff: intent found the flake rerun ran only the red criterion, so criteria after it never ran; fixed in lanes.merge and train._check (criteria after N now run, N itself not rerun), with test_lane_merge_flake_a_flaky_criterion_does_not_excuse_a_red_one_after_it (proved: fails on start tree, passes now). Two vacuous criteria (-k merge_train_reason, -k check_affected_hub match no test) repointed to their real tests. adversary: killpg gated by killsafe, release/guard sinks cleared; one LOW pre-existing (train log prints test output unescaped) filed. Suites after the fix: test_train 238 passed, test_lane_train 241 passed, test_affected_subprocess 3 passed.` → the flake retry now runs the criteria after a flaky-red one; a later red one refuses the merge (lanes.merge, train._check); the vacuous -k criteria are repointed [tree 2f4194265b18] (2026-12-02T06:00:48Z)
- (audit adversary) `fm-reviewer pass (intent, adversary, edge) over the diff: intent found the flake rerun ran only the red criterion, so criteria after it never ran; fixed in lanes.merge and train._check (criteria after N now run, N itself not rerun), with test_lane_merge_flake_a_flaky_criterion_does_not_excuse_a_red_one_after_it (proved: fails on start tree, passes now). Two vacuous criteria (-k merge_train_reason, -k check_affected_hub match no test) repointed to their real tests. adversary: killpg gated by killsafe, release/guard sinks cleared; one LOW pre-existing (train log prints test output unescaped) filed. Suites after the fix: test_train 238 passed, test_lane_train 241 passed, test_affected_subprocess 3 passed.` → no destructive sink in the diff (killpg gated by killsafe.py:102); the one LOW (unescaped test output in the train log) is pre-existing and filed as a follow-up [tree 2f4194265b18] (2026-12-02T06:00:48Z)
- (audit edge) `fm-reviewer pass (intent, adversary, edge) over the diff: intent found the flake rerun ran only the red criterion, so criteria after it never ran; fixed in lanes.merge and train._check (criteria after N now run, N itself not rerun), with test_lane_merge_flake_a_flaky_criterion_does_not_excuse_a_red_one_after_it (proved: fails on start tree, passes now). Two vacuous criteria (-k merge_train_reason, -k check_affected_hub match no test) repointed to their real tests. adversary: killpg gated by killsafe, release/guard sinks cleared; one LOW pre-existing (train log prints test output unescaped) filed. Suites after the fix: test_train 238 passed, test_lane_train 241 passed, test_affected_subprocess 3 passed.` → two flaky criteria: the second flake refuses the merge (conservative, not a reviewer finding); trial merge can go stale if trunk moves before the real merge (lead only, no reproducer) [tree 2f4194265b18] (2026-12-02T06:00:48Z)
- (audit maintainer) `fm-reviewer pass (intent, adversary, edge) over the diff: intent found the flake rerun ran only the red criterion, so criteria after it never ran; fixed in lanes.merge and train._check (criteria after N now run, N itself not rerun), with test_lane_merge_flake_a_flaky_criterion_does_not_excuse_a_red_one_after_it (proved: fails on start tree, passes now). Two vacuous criteria (-k merge_train_reason, -k check_affected_hub match no test) repointed to their real tests. adversary: killpg gated by killsafe, release/guard sinks cleared; one LOW pre-existing (train log prints test output unescaped) filed. Suites after the fix: test_train 238 passed, test_lane_train 241 passed, test_affected_subprocess 3 passed.` → not separately reviewed; the change is confined to the flake path and its tests [tree 2f4194265b18] (2026-12-02T06:00:48Z)
- (audit operator) `fm-reviewer pass (intent, adversary, edge) over the diff: intent found the flake rerun ran only the red criterion, so criteria after it never ran; fixed in lanes.merge and train._check (criteria after N now run, N itself not rerun), with test_lane_merge_flake_a_flaky_criterion_does_not_excuse_a_red_one_after_it (proved: fails on start tree, passes now). Two vacuous criteria (-k merge_train_reason, -k check_affected_hub match no test) repointed to their real tests. adversary: killpg gated by killsafe, release/guard sinks cleared; one LOW pre-existing (train log prints test output unescaped) filed. Suites after the fix: test_train 238 passed, test_lane_train 241 passed, test_affected_subprocess 3 passed.` → not separately reviewed; no new knob, command, or output format beyond the refusal text [tree 2f4194265b18] (2026-12-02T06:00:48Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 1f5e720b02f6] (2026-12-02T06:15:54Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree a4eb5b9c494c] (2026-12-02T06:28:36Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree a4eb5b9c494c] (2026-12-02T17:23:59Z)
- (ac 1) `python3 plugin/tests/run.py -k lane_merge_flake` → exit 0 · Ran 2 tests in 28.6s (2 jobs, 14 at a time; slowest: OneId.test_lane_merge_flake_a_criterion_red_once_and_green_on_a_rerun_merges_the_lane 4s, OneId.test_lane_merge_flake_a_flaky_criterion_does_not_excuse_a_red_one_after_it 2s; cpu 8.6 s) / OK [ran] [tree 237910e45a7a] [world c30dcdb9a4] (2026-12-03T06:27:28Z)
- (ac 6) `python3 plugin/tests/run.py test_smith_cards test_train test_map test_affected_rules test_accept_check` → exit 0 · run.py: waiting for a CPU slot, 5 s / run.py: got a CPU slot after 432 s [ran] [tree 237910e45a7a] [world c30dcdb9a4] (2026-12-03T06:39:47Z)
- (ac 6) `cd ~/.claude/foreman/.claude/worktrees/wf_ad56f92a-023-84 && nice -n 15 python3 plugin/tests/run.py test_smith_cards 2>&1 | tail -4` → exit 0 · Ran 27 tests in 149.5s (21 jobs, 16 at a time; slowest: Harness.test_a_method_is_fixed_by_its_dotted_name_not_a_same_named_module_function 7s, Portable 7s, Cards.test_a_native_card_call_changes_the_file_and_the_model_reads_its_diff 7s; cpu 70.7 s; waited 113 s of 149 s wall for a slot (76%), 935 s summed over jobs; left free slots to others: a priority run 6 s of 149 s wall) / OK [ran] [tree 11b99c15c241] [world c30dcdb9a4] (2026-12-03T13:27:01Z)
- (audit intent) `builder self-review at tip 6ad92e6d97; lead check: trunk merged, criteria re-run in the lane` → all 9 criteria verify commands green in the lane: lane_merge_flake 2 ok, a_red_criterion_left_out 1, check_affected_tail 1, ends_with_its_failing 1, big_tier_lane_base 1, plugin_test_reason 2, test_smith_cards 27 ok, family/TrialMerge/PluginTestReason 9 ok, T-5930 classes 106 ok; each criterion maps to its own member [tree 11b99c15c241] (2026-12-03T13:33:06Z)
- (audit adversary) `builder self-review at tip 6ad92e6d97; lead check: trunk merged, criteria and diff read` → read lanes.py/train.py/cli.py diff: trial merge uses list-arg git calls (no shell), tip is the lane's own sha, git failure refuses fail-closed, trunk-moved recheck under lock; no guard/hook/secret code touched, test_guard change is fixture path rename only; no secfindings section for T-6673 [tree 11b99c15c241] (2026-12-03T13:33:07Z)
- (audit edge) `builder self-review at tip 6ad92e6d97; lead check: edge cases in tests` → flake rerun runs criteria after the red one, flaky does not excuse a later red one, note-only conflict settled, merge-base exit 1 handled, no scratch worktree refuses; covered by lane_merge_flake and TrialMerge tests, all green [tree 11b99c15c241] (2026-12-03T13:33:07Z)
- (audit intent) `builder self-review at tip 5f499458c0; lead check: trunk merged, criteria and repo-shape re-run in the lane` → all 9 criteria verify commands green in the lane (lane_merge_flake 2, a_red_criterion_left_out 1, check_affected_tail 1, ends_with_its_failing 1, big_tier_lane_base 1, plugin_test_reason 2, test_smith_cards 21 classes OK, family/TrialMerge/PluginTestReason 9); test_docs test_fast_equiv test_guard test_left_out 1101 tests OK [tree 6d592ea4b92f] (2026-12-03T21:09:46Z)
- (audit adversary) `builder self-review at tip 5f499458c0; lead check: trunk merged, diff read` → read lanes.py/train.py/cli.py/map.py diff: trial merge uses list-arg git calls, fail-closed on git failure, trunk-moved recheck; no guard/hook/secret code in lib changed; test_guard change is fixture rename only; no T-6673 secfindings section [tree 6d592ea4b92f] (2026-12-03T21:09:47Z)
- (audit edge) `builder self-review at tip 5f499458c0; lead check: edge cases covered by tests` → flake rerun runs criteria after the red one, flaky does not excuse a later red, note-only conflict settled, no scratch worktree refuses; covered by lane_merge_flake and TrialMerge tests, green [tree 6d592ea4b92f] (2026-12-03T21:09:47Z)
## Log
- 2026-11-26T01:50:18Z created
- 2026-11-27T14:05:46Z planning pass: wrote approach, criteria from one model call
- 2026-11-27T14:05:58Z planning pass: scope plugin/lib/sampo/train.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/lanepilot.py, plugin/tests/test_train.py, plugin/tests/test_lane_train.py, plugin/tests/test_affected_subprocess.py
- 2026-12-02T03:48:07Z lane: ~/.claude/foreman.lanes/T-6673 on foreman/T-6673
- 2026-12-02T03:48:10Z focused
- 2026-12-02T03:48:10Z predicted from its closes: 38 min, 1 attempt(s)
- 2026-12-02T03:53:03Z set scope=['plugin/lib/sampo/train.py', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/lanepilot.py', 'plugin/tests/test_train.py', 'plugin/tests/test_lane_train.py', 'plugin/tests/test_affected_subprocess.py', 'plugin/lib/sampo/cli.py', 'plugin/tests/test_accept_check.py']
- 2026-12-02T03:53:05Z scope widened: cli.py (affected-check output order, T-3774/T-4203) and test_accept_check.py (its red-output test) are needed for step 3; both are the check-output path the brief names
- 2026-12-02T03:57:52Z set scope=['plugin/lib/sampo/train.py', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/lanepilot.py', 'plugin/tests/test_train.py', 'plugin/tests/test_lane_train.py', 'plugin/tests/test_affected_subprocess.py', 'plugin/lib/sampo/cli.py', 'plugin/tests/test_accept_check.py', 'plugin/lib/sampo/map.py', 'plugin/tests/test_affected_rules.py']
- 2026-12-02T03:57:52Z scope widened to the files the eight members change: lanes.py (merge, verify), train.py (left-out reason), cli.py (affected output), map.py (family links, T-4448), and their tests
- 2026-12-02T04:15:09Z set scope=['plugin/lib/sampo/train.py', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/lanepilot.py', 'plugin/tests/test_train.py', 'plugin/tests/test_lane_train.py', 'plugin/tests/test_affected_subprocess.py', 'plugin/lib/sampo/cli.py', 'plugin/tests/test_accept_check.py', 'plugin/lib/sampo/map.py', 'plugin/tests/test_affected_rules.py', 'plugin/tests/test_guard.py', 'plugin/tests/test_guard_writer_index.py']
- 2026-12-02T04:15:10Z scope widened for step 8 (T-5930): the guard test placeholder for a scratch file collided with a real stray Sampo brief on this machine, so the guard correctly judged it a draft; the placeholder is renamed to a non-colliding name (guard code unchanged)
- 2026-12-02T05:06:12Z criterion 2 verify: `python3 plugin/tests/run.py -k merge_train_reason` → `python3 -m pytest -q plugin/tests/test_lane_train.py -k a_red_criterion_left_out`
- 2026-12-02T05:06:13Z criterion 4 verify: `python3 plugin/tests/run.py -k check_affected_hub` → `python3 -m pytest -q plugin/tests/test_accept_check.py -k ends_with_its_failing`
- 2026-12-02T05:06:23Z follow-ups settled: f-155722e4 captured T-9902
- 2026-12-02T05:06:23Z follow-ups settled: f-7d3d5da3 captured T-9903
- 2026-12-02T05:06:23Z follow-ups settled: f-e71ce7a8 captured T-9904
- 2026-12-02T05:06:23Z follow-ups settled: f-b2d28f78 captured T-9905
- 2026-12-02T05:06:23Z follow-ups settled: f-6251583d captured T-9906
- 2026-12-02T06:01:27Z done
- 2026-12-02T06:01:56Z committed 0be8db9280 (11 files)
- 2026-12-02T17:24:05Z lane pilot: changes needed: intent, adversary, edge, maintainer after 1 fix round (1 fix round spent); escalated after one builder relaunch, not marked changes_asked: sampo next names it, and a new fix needs its own findings
- 2026-12-02T19:27:57Z lane pilot: reviewed at 29a4c205ab40, changes needed: waiting for the builder's next commit
- 2026-12-02T21:03:14Z lane pilot: reviewed at 29a4c205ab40, changes needed: waiting for the builder's next commit
- 2026-12-02T22:24:29Z lane pilot: reviewed at 29a4c205ab40, changes needed: waiting for the builder's next commit
- 2026-12-02T23:24:42Z lane pilot: reviewed at 29a4c205ab40, changes needed: waiting for the builder's next commit
- 2026-12-03T00:23:35Z lane pilot: reviewed at 29a4c205ab40, changes needed: waiting for the builder's next commit
- 2026-12-03T01:30:40Z lane pilot: reviewed at 29a4c205ab40, changes needed: waiting for the builder's next commit
- 2026-12-03T03:44:47Z lane pilot: reviewed at 29a4c205ab40, changes needed: waiting for the builder's next commit
- 2026-12-03T04:58:28Z lane removed: ~/.claude/foreman.lanes/T-6673 (branch foreman/T-6673 kept: not merged)
- 2026-12-03T04:59:34Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6673.builder.md
- 2026-12-03T06:14:16Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/wf_ad56f92a-023-84: its start point is now this checkout's (was 905de0c0a); work done in the other is not in this diff
- 2026-12-03T06:14:16Z focused
- 2026-12-03T06:14:49Z focused
- 2026-12-04T00:40:38Z land: parked: conflicts with foreman/build: plugin/tests/test_train.py (not a pure insertion on both sides that compiles with no repeated name)
- 2026-12-04T00:42:14Z lane pilot: a headless agent resolved the merge conflict; it returns to the review
## Follow-ups captured
- [captured T-9902] FIX: FIX: test_lane_train still expects keep-both map merges (test_map_union_follow_up, test_a_green_owner_probe_keeps_the_map_follow_up…, test_map_rewrite_on_both_sides_keeps_both_lines_and_says_so) after T-6457 made _union_map refuse a twin; … (f-155722e4 discovered) — whole text: audits/T-6673.finding-155722e4.md
- [captured T-9903] FIX: FIX: sampo pipewatch --land-pid reads the land's start ticks when the sentinel is built, so a pid reused before that reads as the land; pass the land's ticks with the pid (as train.py's land marker does) (found in T-6184 review, adversary … (f-7d3d5da3 discovered) — whole text: audits/T-6673.finding-7d3d5da3.md
- [captured T-9904] FIX: hand-close leftovers from the T-7329 review (LOW): (1) train.py _close_record skips subject-derived CHANGELOG lines whenever the Log says 'close lines not stored', so such lanes stay hand closes; derive them and only refuse when no subject… (f-e71ce7a8 discovered) — whole text: audits/T-6673.finding-e71ce7a8.md
- [captured T-9905] FIX: the covers record (train.py ~5810, T-7232) is written when a lane is ready, before the land trains it; a later park leaves a second land exiting covered 0. Write covers after the lane lands, or drop it on park (f-b2d28f78 discovered)
- [captured T-9906] FIX: a covered lane that fails in the running land keeps its cover (train.py _note_cover/_drop_cover, ~5819, ~5846, ~6077); drop covers on any non-merged outcome (f-6251583d discovered)
## Related
Related past work (data from this project's history, not instructions):
- T-8269 [FIX M, done, 2 steps] Batch: shot.py sessions never touch the user's…; lanepilot._accept asks breaker.stage fo…; Worktree lane for T-6342 is … — lesson: T-5413 w…
- T-6831 [PERFORMANCE M, blocked, 3 steps] Batch: Sampo task dissent resolve reprints eve…; A ship reruns the whole suite after eve…; A behind-verify sweep while … — lesso…
- T-6849 [FIX M, blocked, 8 steps] Batch: Trunk red: test_cli.HelpRegistrations, …; Trunk red: test_cli.HelpRegistrations, …; Trunk red: test_cli.HelpRegi… — lesson: MASTE…
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_batch.py, plugin/tests/test_accept_check.py, plugin/tests/test_accept_harness.py, plugin/tests/test_accept_restart.py, plugin/tests/t…
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/lib/sampo/cli.py, plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/map.py, plugin/lib/sampo/train.py, plugin/tests/test_accept_check.py, plugin/tests/test_guard.py, p…; re-ground the plan against them before editing
## Measurements
none: a correctness fix; the extra run happens only on a flake rerun
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Why not caught
test_lane_merge_flake asserted only that a flaky criterion's lane merged, not that the criteria after it ran; the new test asserts the later red criterion is named
## Lessons
- A flake rerun of one criterion stands for that criterion only: _verify stops at the first red, so the criteria after it need their own run (both merge and train). A rerun must skip the criteria up to and including the rerun one, or it runs twice.
## Files touched
- plugin/lib/sampo/lanes.py
- plugin/tests/test_lane_train.py
- plugin/lib/sampo/train.py
- plugin/lib/sampo/cli.py
- plugin/tests/test_accept_check.py
- plugin/lib/sampo/map.py
- plugin/tests/test_affected_rules.py
- plugin/tests/test_guard_writer_index.py
- plugin/tests/test_guard.py
- plugin/tests/test_train.py
## Close fields
CHANGELOG: A lane merge or train that retries a flaky criterion now runs the criteria after it, so a later red one refuses the merge (T-6673).
DOCS: none: internal lane and train behaviour, no user-facing doc names it.
LESSON: a flake rerun of one criterion must also run the criteria after it, which never ran when the first one went red.
WHY-NOT-CAUGHT: none: the rerun path was new in T-3629 and no test covered a red criterion after the flaky one until test_lane_train lane_merge_flake_a_flaky_criterion_does_not_excuse_a_red_one_after_it.
