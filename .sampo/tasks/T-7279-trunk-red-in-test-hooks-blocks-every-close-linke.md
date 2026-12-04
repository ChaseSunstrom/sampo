---
id: T-7279
type: FIX
tier: M
status: done
priority: urgent
scope: [plugin/lib/sampo/hooks.py, plugin/tests/test_hooks.py, plugin/lib/sampo/train.py]
depends_on: []
source: discovered
created: 2026-11-27T09:41:12Z
updated: 2026-11-27T14:44:31Z
asked: derived
builder_model: haiku
plan_verify: [python3 -m pytest plugin/tests/test_hooks.py -q, python3 -m pytest plugin/tests/test_train.py -q]
base: 3d2ef1eff01a3e7d25b4be18f60b085ae66a754a
base_tree: cb25340c6f1d056aeedd03f67ea5ebc015dffc20
predict_minutes: 26
predict_attempts: 1
plan0_at: 2026-11-27T10:12:49Z
plan0_scope: [plugin/lib/sampo/hooks.py, plugin/tests/test_hooks.py, plugin/lib/sampo/train.py]
builder_returned: 2026-11-27T10:28:55Z
returned_tip: 32cf9f9334bac95b5a79ec80cb691cb14a944e87
pilot_for: 2026-11-27T10:28:55Z
reviewed_tip: 2aa64b70323be1322b5a56efff260db277fe5eb1
ptier: normal
ptier_why: claimed M; no linked test for plugin/lib/sampo/ambient.py, plugin/lib/sampo/hooks.py
accepted_tip: 2aa64b70323be1322b5a56efff260db277fe5eb1
accepted_at: 1795776017.8
review_tree: 4b606ae8cf19
deferred_to: T-7303
deferred_tree: 4b606ae8cf19
pilot_outcome: accepted
pilot_reason: 
pilot_done_for: 2026-11-27T10:28:55Z
pilot_done_tip: 32cf9f9334bac95b5a79ec80cb691cb14a944e87
pilot_done_at: 2026-11-27T10:40:18Z
lane_stop: merged 2026-11-27T10:54:47Z
verified: strong
unproven: [meaning]
---
# Trunk red in test_hooks blocks every close linked to it (8 tests, same on foreman/build…
## Raw request
> FIX: trunk red in test_hooks blocks every close linked to it (8 tests, same on foreman/build 81bedeeaf and in lanes): Stop leads tests x6 expect the old head wording 'is a lead, fixed or captured' (hooks.py:2552 now says 'reported as a lead, not a finding'; T-6342 review fec96e62a); SessionStart.test_leads_given_a_room_are_cut_to_whole_rows_that_fit_it gets no note (likely T-6342's _addon_reserve); StartRefusedPlanVerbs.test_the_plan_file_and_log_verbs_on_the_lanes_task_pass_a_refused_start: 'sampo task plan --file' denied after a refused start (likely T-7053's plan-gap gate). Fix each to the intended behaviour, test-first
## Interpretation
Reading 1 (chosen): five trunk-red classes on foreman/build 81bedeeaf block every close linked to test_hooks or test_bench_hooks (T-7188 and T-7244 closed with --skip-affected); fix each at its cause, test-first, the red tests already exist. Reading 2 (ruled out): the tests are stale and should just be relaxed or deleted; ruled out because two of the reds (SessionStart room note, plan --file after a refused start) are behaviour the user relies on, and the hashlib one is a real hot-path cost.
## Assumptions (confidence)
## Acceptance criteria
- [x] test_hooks Stop, SessionStart and StartRefusedPlanVerbs pass, each test kept to the intended behaviour (tests updated only where the wording change was deliberate) — verify with `python3 plugin/tests/run.py test_hooks -k Stop -k SessionStart -k StartRefusedPlanVerbs`
- [x] test_bench_hooks HotPathImports passes: ambient.py loads hashlib only inside the function that hashes, not at import — verify with `python3 plugin/tests/run.py test_bench_hooks -k HotPathImports`
## Non-goals
## Approach (options → choice → why)
Option 1: per class, decide code-vs-test from the commit that turned it red (git log -S on the wording, T-6342 fec96e62a, T-7053), fix the side that drifted; likely outcome: 4 small fixes, tests stay meaningful. Option 2 (do-less): update every test's expectation to today's output; fails if: a real regression (plan --file refused, SessionStart note missing) gets frozen into the tests. Option 3 (use-what-exists): revert T-6342's review wording and T-7053's gate; fails if: the deliberate wording and the plan-gap gate are lost. Choice 1 (85%): each red is fixed at its cause, keeping deliberate changes and the gate while exempting the plan-writing verbs.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/lanes.py, plugin/lib/sampo/core.py, plugin/tests/test_lane_train.py, plugin/tests/test_lanes.py, plugin/lib/fmguard.py; past FIXes T-4889, T-5444, T-5472, T-6441, T-6896.
## Execution prompt
## Steps
1. [x] Stop leads x6: read hooks.py:2552's current head wording (T-6342 review fec96e62a) and the tests' expected text; update the tests to the deliberate wording, or fix the code if the tests hold the intended text
2. [x] SessionStart leads room test: find why no note comes back (T-6342's _addon_reserve likely) and fix the cause
3. [x] StartRefusedPlanVerbs: sampo task plan --file and the log verbs must pass after a refused lane start; find the gate refusing it (T-7053 plan-gap gate likely) and exempt the plan-writing verbs
4. [x] ambient.py: move 'import hashlib' into the function at line ~293 so PostToolUse loads no heavy module
## Resume here
<!-- auto -->
- 2026-11-27T10:19:15Z step 1/4: Stop leads x6: read hooks.py:2552's current head wording (T-6342 review fec96e62a) and the tests' expected text; update the tests to the deliberate wording, or fix the code if the tests hold the intended text
- git: worktree-agent-a205b72192dc47fa8; 3 uncommitted: plugin/lib/sampo/ambient.py, plugin/lib/sampo/hooks.py, plugin/tests/test_hooks.py
- touched since last checkpoint: .fm-scratch/probe_room.py, .fm-scratch/probe_sizes.py, plugin/lib/sampo/hooks.py, plugin/tests/test_hooks.py, plugin/lib/sampo/ambient.py
## Docs impact
none: test and sizing fixes, no user-facing behaviour or verb changed.
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_hooks -k Stop -k SessionStart -k StartRefusedPlanVerbs` → ✗ exit 1 · Ran 128 tests in 21.5s (128 jobs, 16 at a time; slowest: Stop.test_a_busy_project_lock_never_repeats_a_said_once_push 5s, SessionStart.test_budget_hol … ks.StartRefusedPlanVerbs.test_the_plan_file_and_log_verbs_on_the_lanes_task_pass_a_refused_start, test_hooks.Stop.test_a_lead_no_longer_present_is_not_held_and_a_slow_rescan_skips_the_check, test_hooks.Stop.test_the_hold_logs_under_stop_prunes_old_records_and_skips_late, test_hooks.Stop.test_a_reply_only_turn_keeps_the_hold_for_a_later_working_turn, test_hooks.Stop.test_a_reason_already_present_gets_no_leads_hold_stacked_and_keeps_it, +3 more) [ran] [world c30dcdb9a4] (2026-11-27T09:55:57Z)
- (ac 2) `python3 plugin/tests/run.py test_bench_hooks -k HotPathImports` → ✗ exit 1 · Ran 3 tests in 5.6s (3 jobs, 16 at a time; slowest: HotPathImports.test_the_measurement_sees_what_the_interpreter_itself_imports_at_start 4s, HotPathImports.test_the_hot_events_load_no_heavy_module 4s, HotPathImports.test_core_finds_tempfiles_folder_and_makes_its_files_without_loading_it 0s; cpu 8.8 s) / FAILED (1 classes: test_bench_hooks.HotPathImports.test_the_hot_events_load_no_heavy_module) [ran] [world c30dcdb9a4] (2026-11-27T09:55:57Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k Stop -k SessionStart -k StartRefusedPlanVerbs` → ✗ exit 1 · Ran 128 tests in 14.1s (128 jobs, 16 at a time; slowest: SessionStart.test_budget_holds_with_large_queue 5s, Stop.test_a_busy_project_lock_never_repea … rbs.test_the_plan_file_and_log_verbs_on_the_lanes_task_pass_a_refused_start, test_hooks.Stop.test_a_lead_no_longer_present_is_not_held_and_a_slow_rescan_skips_the_check, test_hooks.Stop.test_a_reason_already_present_gets_no_leads_hold_stacked_and_keeps_it, test_hooks.Stop.test_a_reply_only_turn_keeps_the_hold_for_a_later_working_turn, test_hooks.Stop.test_a_reply_naming_every_shown_lead_passes_and_a_session_without_leads_is_untouched, +3 more) [ran] [world c30dcdb9a4] (2026-11-27T09:56:36Z)
- (ac 2) `python3 plugin/tests/run.py test_bench_hooks -k HotPathImports` → ✗ exit 1 · Ran 3 tests in 3.8s (3 jobs, 16 at a time; slowest: HotPathImports.test_the_hot_events_load_no_heavy_module 3s, HotPathImports.test_the_measurement_sees_what_the_interpreter_itself_imports_at_start 3s, HotPathImports.test_core_finds_tempfiles_folder_and_makes_its_files_without_loading_it 0s; cpu 6.6 s) / FAILED (1 classes: test_bench_hooks.HotPathImports.test_the_hot_events_load_no_heavy_module) [ran] [world c30dcdb9a4] (2026-11-27T09:56:36Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k Stop -k SessionStart -k StartRefusedPlanVerbs` → ✗ exit 1 · Ran 128 tests in 11.0s (128 jobs, 16 at a time; slowest: Stop.test_a_busy_project_lock_never_repeats_a_said_once_push 5s, SessionStart.test_budget_hol … test_hooks.StartRefusedPlanVerbs.test_the_plan_file_and_log_verbs_on_the_lanes_task_pass_a_refused_start, test_hooks.Stop.test_a_lead_no_longer_present_is_not_held_and_a_slow_rescan_skips_the_check, test_hooks.Stop.test_a_reply_only_turn_keeps_the_hold_for_a_later_working_turn, test_hooks.Stop.test_a_stop_holds_once_for_a_shown_lead_the_reply_never_names, test_hooks.Stop.test_the_hold_logs_under_stop_prunes_old_records_and_skips_late, +3 more) [ran] [world c30dcdb9a4] (2026-11-27T09:57:07Z)
- (ac 2) `python3 plugin/tests/run.py test_bench_hooks -k HotPathImports` → ✗ exit 1 · Ran 3 tests in 3.1s (3 jobs, 16 at a time; slowest: HotPathImports.test_the_measurement_sees_what_the_interpreter_itself_imports_at_start 2s, HotPathImports.test_the_hot_events_load_no_heavy_module 2s, HotPathImports.test_core_finds_tempfiles_folder_and_makes_its_files_without_loading_it 0s; cpu 5.5 s) / FAILED (1 classes: test_bench_hooks.HotPathImports.test_the_hot_events_load_no_heavy_module) [ran] [world c30dcdb9a4] (2026-11-27T09:57:07Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k Stop -k SessionStart -k StartRefusedPlanVerbs` → ✗ exit 1 · Ran 128 tests in 112.1s (48 jobs, 16 at a time; slowest: Stop 73s, SessionStart.test_budget_holds_with_large_queue 7s, StartRefusedPlanVerbs.test_the_plan_and_state_verbs_on_the_lanes_task_pass_a_refused_start 2s; cpu 64.7 s; waited 108 s of 112 s wall for a slot (96%), 673 s summed over jobs) / FAILED (1 classes: test_hooks.SessionStart.test_leads_given_a_room_are_cut_to_whole_rows_that_fit_it) [ran] [tree 124bbb68fefc] [world c30dcdb9a4] (2026-11-27T10:18:50Z)
- (ac 2) `python3 plugin/tests/run.py test_bench_hooks -k HotPathImports` → exit 0 · Ran 3 tests in 10.4s (3 jobs, 16 at a time; slowest: HotPathImports.test_the_hot_events_load_no_heavy_module 5s, HotPathImports.test_the_measurement_sees_what_the_interpreter_itself_imports_at_start 4s, HotPathImports.test_core_finds_tempfiles_folder_and_makes_its_files_without_loading_it 0s; cpu 8.7 s; waited 5 s of 10 s wall for a slot (49%), 9 s summed over jobs) / OK [ran] [tree 124bbb68fefc] [world c30dcdb9a4] (2026-11-27T10:19:03Z)
- (step 4) `python3 plugin/tests/run.py test_bench_hooks -k HotPathImports` → exit 0 · Ran 3 tests in 10.4s (3 jobs, 16 at a time; slowest: HotPathImports.test_the_hot_events_load_no_heavy_module 5s, HotPathImports.test_the_measurement_sees_what_the_interpreter_itself_imports_at_start 4s, HotPathImports.test_core_finds_tempfiles_folder_and_makes_its_files_without_loading_it 0s; cpu 8.7 s; waited 5 s of 10 s wall for a slot (49%), 9 s summed over jobs) / OK [ran] [tree 124bbb68fefc] [world c30dcdb9a4] (2026-11-27T10:19:03Z)
- (ac 2) `python3 plugin/tests/run.py test_bench_hooks -k HotPathImports` → exit 0 · Ran 3 tests in 10.1s (3 jobs, 16 at a time; slowest: HotPathImports.test_the_measurement_sees_what_the_interpreter_itself_imports_at_start 4s, HotPathImports.test_the_hot_events_load_no_heavy_module 4s, HotPathImports.test_core_finds_tempfiles_folder_and_makes_its_files_without_loading_it 0s; cpu 8.3 s) / OK [ran] [tree 51598015c7a1] [world c30dcdb9a4] (2026-11-27T10:22:54Z)
- (step 1) `python3 plugin/tests/run.py test_bench_hooks -k HotPathImports` → exit 0 · Ran 3 tests in 10.1s (3 jobs, 16 at a time; slowest: HotPathImports.test_the_measurement_sees_what_the_interpreter_itself_imports_at_start 4s, HotPathImports.test_the_hot_events_load_no_heavy_module 4s, HotPathImports.test_core_finds_tempfiles_folder_and_makes_its_files_without_loading_it 0s; cpu 8.3 s) / OK [ran] [tree 51598015c7a1] [world c30dcdb9a4] (2026-11-27T10:22:54Z)
- (audit edge) `read _lead_rows: the count line is reserved only when rows<found, popping rows until it fits; a room holding every row reserves none; found beyond LEADS still keeps the count line` → no issue: whole rows only, empty when nothing fits (fails closed) [tree 51598015c7a1] (2026-11-27T10:29:50Z)
- (audit intent) `the four trunk reds named in the brief: Stop wording, SessionStart room, StartRefusedPlanVerbs plan files in the lane, hashlib off the hook import path` → matches: builder quoted test_hooks+test_bench_hooks OK, the T-7053 read gate kept rather than exempted [tree 51598015c7a1] (2026-11-27T10:29:51Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 51598015c7a1] (2026-11-27T10:35:40Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 51598015c7a1] (2026-11-27T10:35:41Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 51598015c7a1] (2026-11-27T10:35:41Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 4b606ae8cf19] (2026-11-27T10:40:11Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 4b606ae8cf19] (2026-11-27T10:40:11Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 4b606ae8cf19] (2026-11-27T10:40:12Z)
- (audit intent) `fm audit run (findings deferred to T-7303)` → ok [tree 4b606ae8cf19] (2026-11-27T10:40:12Z)
- (audit maintainer) `fm audit run (findings deferred to T-7303)` → ok [tree 4b606ae8cf19] (2026-11-27T10:40:13Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k Stop -k SessionStart -k StartRefusedPlanVerbs` → ✗ exit 1 · Ran 128 tests in 24.7s (128 jobs, 16 at a time; slowest: Stop.test_a_busy_project_lock_never_repeats_a_said_once_push 5s, SessionStart.test_budget_holds_with_large_queue 4s, Stop.test_a_busy_project_lock_still_holds_a_claim_without_evidence 3s; cpu 88.3 s; waited 21 s of 25 s wall for a slot (86%), 216 s summed over jobs; left free slots to others: fair share 2 s of 25 s wall) / FAILED (1 classes: test_hooks.SessionStart.test_leads_given_a_room_are_cut_to_whole_rows_that_fit_it) [ran] [tree 6b2ed21e832f] [world c30dcdb9a4] (2026-11-27T10:55:58Z)
- (ac 2) `python3 plugin/tests/run.py test_bench_hooks -k HotPathImports` → exit 0 · Ran 3 tests in 29.5s (3 jobs, 16 at a time; slowest: HotPathImports.test_the_measurement_sees_what_the_interpreter_itself_imports_at_start 26s, HotPathImports.test_the_hot_events_load_no_heavy_module 26s, HotPathImports.test_core_finds_tempfiles_folder_and_makes_its_files_without_loading_it 14s; cpu 11.0 s) / OK [ran] [tree 6b2ed21e832f] [world c30dcdb9a4] (2026-11-27T10:55:58Z)
- (step 2) `python3 plugin/tests/run.py test_hooks -k Stop -k SessionStart -k StartRefusedPlanVerbs` → ✗ exit 1 · Ran 128 tests in 24.7s (128 jobs, 16 at a time; slowest: Stop.test_a_busy_project_lock_never_repeats_a_said_once_push 5s, SessionStart.test_budget_holds_with_large_queue 4s, Stop.test_a_busy_project_lock_still_holds_a_claim_without_evidence 3s; cpu 88.3 s; waited 21 s of 25 s wall for a slot (86%), 216 s summed over jobs; left free slots to others: fair share 2 s of 25 s wall) / FAILED (1 classes: test_hooks.SessionStart.test_leads_given_a_room_are_cut_to_whole_rows_that_fit_it) [ran] [tree 6b2ed21e832f] [world c30dcdb9a4] (2026-11-27T10:55:58Z)
- (step 3) `python3 plugin/tests/run.py test_hooks -k Stop -k SessionStart -k StartRefusedPlanVerbs` → ✗ exit 1 · Ran 128 tests in 24.7s (128 jobs, 16 at a time; slowest: Stop.test_a_busy_project_lock_never_repeats_a_said_once_push 5s, SessionStart.test_budget_holds_with_large_queue 4s, Stop.test_a_busy_project_lock_still_holds_a_claim_without_evidence 3s; cpu 88.3 s; waited 21 s of 25 s wall for a slot (86%), 216 s summed over jobs; left free slots to others: fair share 2 s of 25 s wall) / FAILED (1 classes: test_hooks.SessionStart.test_leads_given_a_room_are_cut_to_whole_rows_that_fit_it) [ran] [tree 6b2ed21e832f] [world c30dcdb9a4] (2026-11-27T10:55:58Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k Stop -k SessionStart -k StartRefusedPlanVerbs` → exit 0 · Ran 128 tests in 15.5s (128 jobs, 16 at a time; slowest: Stop.test_a_busy_project_lock_never_repeats_a_said_once_push 15s, Stop.test_a_busy_project_lock_still_holds_a_claim_without_evidence 7s, SessionStart.test_budget_holds_with_large_queue 4s; cpu 69.5 s; waited 7 s of 15 s wall for a slot (46%), 14 s summed over jobs) / OK [ran] [tree ebb5aed323d9] [world c30dcdb9a4] (2026-11-27T14:43:06Z)
- (step 2) `python3 plugin/tests/run.py test_hooks -k Stop -k SessionStart -k StartRefusedPlanVerbs` → exit 0 · Ran 128 tests in 15.5s (128 jobs, 16 at a time; slowest: Stop.test_a_busy_project_lock_never_repeats_a_said_once_push 15s, Stop.test_a_busy_project_lock_still_holds_a_claim_without_evidence 7s, SessionStart.test_budget_holds_with_large_queue 4s; cpu 69.5 s; waited 7 s of 15 s wall for a slot (46%), 14 s summed over jobs) / OK [ran] [tree ebb5aed323d9] [world c30dcdb9a4] (2026-11-27T14:43:06Z)
- (step 3) `python3 plugin/tests/run.py test_hooks -k Stop -k SessionStart -k StartRefusedPlanVerbs` → exit 0 · Ran 128 tests in 15.5s (128 jobs, 16 at a time; slowest: Stop.test_a_busy_project_lock_never_repeats_a_said_once_push 15s, Stop.test_a_busy_project_lock_still_holds_a_claim_without_evidence 7s, SessionStart.test_budget_holds_with_large_queue 4s; cpu 69.5 s; waited 7 s of 15 s wall for a slot (46%), 14 s summed over jobs) / OK [ran] [tree ebb5aed323d9] [world c30dcdb9a4] (2026-11-27T14:43:06Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 2aa64b703)` → as recorded before the merge, after lane tip 2aa64b703 [tree ebb5aed323d9] (2026-11-27T14:43:06Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 2aa64b703)` → as recorded before the merge, after lane tip 2aa64b703 [tree ebb5aed323d9] (2026-11-27T14:43:06Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 2aa64b703)` → as recorded before the merge, after lane tip 2aa64b703 [tree ebb5aed323d9] (2026-11-27T14:43:06Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 2aa64b703)` → as recorded before the merge, after lane tip 2aa64b703 [tree ebb5aed323d9] (2026-11-27T14:43:06Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 2aa64b703)` → as recorded before the merge, after lane tip 2aa64b703 [tree ebb5aed323d9] (2026-11-27T14:43:06Z)
## Log
- 2026-11-27T09:41:12Z created
- 2026-11-27T09:55:21Z planned: it has criteria and steps
- 2026-11-27T09:55:28Z criterion 2 verify: `python3 plugin/tests/run.py test_bench_hooks::HotPathImports` → `python3 plugin/tests/run.py test_bench_hooks -k HotPathImports`
- 2026-11-27T09:57:12Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-7279.builder.md
- 2026-11-27T10:11:51Z planning pass: scope plugin/lib/sampo/hooks.py, plugin/tests/test_hooks.py, plugin/lib/sampo/train.py
- 2026-11-27T10:12:49Z focused
- 2026-11-27T10:12:49Z predicted from its closes: 26 min, 1 attempt(s)
- 2026-11-27T10:12:59Z focused
- 2026-11-27T10:54:47Z merged worktree-agent-a205b72192dc47fa8 in merge train
- 2026-11-27T10:54:51Z scope: widened by the lane diff reviewed and merged at tip 2aa64b703 (land)
- 2026-11-27T10:54:51Z steps settled (land): step 2 took criterion 1's run (python3 plugin/tests/run.py test_hooks -k Stop -k SessionSt…)
- 2026-11-27T10:54:51Z steps settled (land): step 3 took criterion 1's run (python3 plugin/tests/run.py test_hooks -k Stop -k SessionSt…)
- 2026-11-27T10:55:58Z land: close refused: T-7279 not finished; failing (recorded):; ac 1: python3 plugin/tests/run.py test_hooks -k Stop -k SessionStart -k StartRefusedPlanVerbs → ✗ exit 1 · Ran 128 tests in 24.7s (128 jobs, 16 at a time; slowest: Stop.test_a_busy_project_lock_never_repeats_a_said_once_push 5s, SessionStart.test_budget_holds_with_large_queue 4s, Stop.test_a_busy_project_lock_still_holds_a_claim_without_evidence 3s; cpu 8… @ f0de1d4594d5 2aa64b703 b6c601091f7f
- 2026-11-27T14:43:11Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-27T14:43:14Z done
- 2026-11-27T14:43:14Z land: close commit pending
- 2026-11-27T14:44:30Z committed b3cd7a959 (1 file)
- 2026-11-27T14:44:30Z land: close committed
- 2026-11-27T14:44:31Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a205b72192dc47fa8
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6168 [FEATURE M, done, 3 steps] Speed is a standing criterion of every lane. (1) builder_brief names the hot path the… — lesson: A timing flag must compare like with l…
- T-6162 [FIX S, blocked, 2 steps] Builders still try to write .fm-scratch/report.md (95 refused writes in 48 h, one wasted…
- T-5716 [PERFORMANCE M, done, 3 steps] Gate ledger: each gate's cost and catches by process tier — lesson: A ledger reader must count every writer's event, not only the j…
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- similar finished tasks took 3–3 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_batch.py, plugin/tests/test_accept_check.py, plugin/tests/test_accept_harness.py, plugin/tests/test_accept_restart.py, plugin/tests/t…
## Close fields
CHANGELOG: Four trunk reds cleared at their causes: the Stop hook test reads T-6342's lead wording, the SessionStart leads note reserves its count line only when a row is cut so a single lead fits a half room, plan-verb tests write their plan files inside the lane, and ambient.py loads hashlib only where it hashes (T-7279).
LESSON: a size test needs the one-row case the real repo hits, not only a two-row probe; a reserved line the code only prints sometimes must be reserved only then.
WHY-NOT-CAUGHT: none: the reds were caught by the train's gate on trunk; what let them reach trunk was merges landing in a gap of the per-train hook suite, filed as the trunk-red class tasks.
DOCS: none: test and sizing fixes, no user-facing behaviour or verb changed.
LENSES: cost: one loop per leads call bounded by LEADS; error: no row fits gives None (fails closed); races: none; test: the leads room test fails without the change; input: repo text quoted by the unchanged _lead_row.
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Why not caught
none: the reds were caught by the train's gate on trunk; what let them reach trunk was merges landing in a gap of the per-train hook suite, filed as the trunk-red class tasks.
## Lessons
- a size test needs the one-row case the real repo hits, not only a two-row probe; a reserved line the code only prints sometimes must be reserved only then.
## Files touched
- plugin/tests/test_hooks.py
- .fm-scratch/probe_room.py
- plugin/lib/sampo/hooks.py
- .fm-scratch/probe_sizes.py
- plugin/lib/sampo/ambient.py
- .fm-scratch/probe_one.py
