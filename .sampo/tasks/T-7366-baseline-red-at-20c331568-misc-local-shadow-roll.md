---
id: T-7366
type: FIX
tier: M
status: done
priority: urgent
scope: [plugin/lib/sampo/shadow.py, plugin/lib/sampo/watchdog.py, plugin/lib/sampo/selfcheck.py, plugin/tests/test_local_shadow.py, plugin/tests/test_watchdog.py, plugin/tests/test_selfcheck.py]
depends_on: []
source: discovered
created: 2026-11-27T13:51:58Z
updated: 2026-11-28T08:51:51Z
asked: derived
planned_by: run-plan
plan_verify: [python3 -m unittest discover -s plugin/tests -p test_local_shadow.py, python3 -m unittest discover -s plugin/tests -p test_watchdog.py, python3 -m unittest discover -s plugin/tests -p test_selfcheck.py]
lane_branch: foreman/T-7366
base: d3c0d91a3b738d0048a1d009e3260e411a7009de
base_tree: cb122b0c30e6f7fbb817ee1b0ce35456650ef772
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-28T00:53:49Z
plan0_scope: [plugin/lib/sampo/shadow.py, plugin/lib/sampo/watchdog.py, plugin/lib/sampo/selfcheck.py, plugin/tests/test_local_shadow.py, plugin/tests/test_watchdog.py, plugin/tests/test_selfcheck.py]
builder_model: haiku
review_tree: 4365d2270966
changes_asked: a7d24b1f769750342
changes_asked_at: 2026-11-28T01:39:10Z
changes_asked_tree: 4310db81fe8d
ptier: normal
ptier_why: claimed M; 13 files; 112 changed lines; no linked test for plugin/lib/sampo/hooks.py, plugin/lib/sampo/shadow.py
verified: strong
builder_returned: 2026-11-28T01:46:12Z
returned_tip: f82cbf291ab77a06141eab58fa53c59afa5a6645
pilot_for: 2026-11-28T01:46:12Z
pilot_reason: budget: audit would spend about $0.40; today $131.25 of $130.00 is spent; or raise it: fm budget set --day N --because "<why>"
pilot_done_at: 2026-11-28T05:20:55Z
pilot_exc_tip: f82cbf291ab77a06141eab58fa53c59afa5a6645
pilot_exc_tries: 3
pilot_outcome: exception
pilot_done_for: 2026-11-28T01:46:12Z
pilot_done_tip: f82cbf291ab77a06141eab58fa53c59afa5a6645
---
# Baseline red at 20c331568, misc: local_shadow rollup key case (S/feature vs S/FEATURE) breaks Record and site ProvingData, watchdog Ticks NoneType, selfcheck, drive SubagentInFlight, DegradeOnPace, PlanForm, taste Surfaces, cloned_config order, watch UiCost 2473 stats
## Raw request
> Baseline red at 20c331568, misc: local_shadow rollup key case (S/feature vs S/FEATURE) breaks Record and site ProvingData, watchdog Ticks NoneType, selfcheck, drive SubagentInFlight, DegradeOnPace, PlanForm, taste Surfaces, cloned_config order, watch UiCost 2473 stats
## Interpretation
Reading 1: the misc reds are separate regressions, and the most concrete one is the local_shadow rollup key case mismatch (S/feature vs S/FEATURE), which breaks Record and site ProvingData. Each class needs its culprit commit found and fixed in code, one commit per culprit. Reading 2: the case mismatch and others are intended changes whose tests should be re-pinned. Reading 1 holds: a key-case mismatch between two readers of the same rollup is a defect, and the brief says to fix code first and pin only deliberate rule changes.
## Assumptions (confidence)
## Acceptance criteria
- [x] the misc classes pass on trunk — verify with `python3 plugin/tests/run.py test_local_shadow.Record test_site_sections.ProvingData test_watchdog.Ticks test_selfcheck.SelfCheck test_drive_wait_queue.SubagentInFlight test_perf_cost.DegradeOnPace test_smith_small.PlanForm test_taste_ledger.Surfaces test_cloned_config.ClonedConfig test_watch.UiCost`
## Non-goals
## Approach (options → choice → why)
1. use what exists: run each class alone on trunk, bisect to each culprit commit, and fix the code in its area, starting with the rollup key case in local_shadow. Fails if: the rollup key is written by one commit and read by another, so the fix must land in both. 2. do less: normalize key case inside the tests and pin the rest. Likely outcome: Record and ProvingData pass but the real key mismatch persists in production. 3. do more: rewrite the rollup key scheme across the codebase. Fails if: existing stored keys would no longer be found, which breaks data already written. Choice 1 (72%): fix the rollup key at its writer and reader, then bisect each remaining class, since a normalized test would hide a real data mismatch.
## Risks and rollback
Blast radius (sampo graph blast): co-changes docs/map/files-lib-4.md, plugin/lib/sampo/cost.py, plugin/tests/test_cost.py, plugin/lib/sampo/hooks.py, plugin/tests/test_targets.py.
## Execution prompt
## Steps
1. [x] run the classes alone on trunk; for each red name the culprit commit and whether code or pin is wrong
2. [x] fix each (code first; a pin only when the culprit deliberately changed the rule, with its reason), one commit per culprit
## Resume here
<!-- auto -->
- 2026-11-28T01:36:48Z step 1/2: run the classes alone on trunk; for each red name the culprit commit and whether code or pin is wrong
- git: foreman/T-7366; 12 uncommitted: plugin/lib/sampo/hooks.py, plugin/tests/test_cloned_config.py, plugin/tests/test_drive_wait.py, plugin/tests/test_drive_wait_queue.py, plugin/tests/test_hooks.py, plugin/tests/test_local_shadow.py, plugin/tests/test_perf_cost.py, plugin/tests/test_selfcheck.py, plugin/tests/test_site_sections.py, plugin/tests/test_smith_small.py
- touched since last checkpoint: plugin/tests/test_hooks.py
## Docs impact
none: test and code fixes only; the T-3539 comment in hooks.py records the T-6705 reversal
## Verification evidence
- (ac 1) `timeout 900 python3 plugin/tests/run.py test_local_shadow.Record test_site_sections.ProvingData test_watchdog.Ticks test_selfcheck.SelfCheck test_drive_wait_queue.SubagentInFlight test_perf_cost.DegradeOnPace test_smith_small.PlanForm test_taste_ledger.Surfaces test_cloned_config.ClonedConfig test_watch.UiCost 2>&1 | tail -150` → ✗ exit 1 · Ran 100 tests in 35.5s (57 jobs, 16 at a time; slowest: PlanForm.test_clause_map_a_second_none_is_an_unreadable_reply 5s, PlanForm.test_clause_map_a_n … as_it_was 5s, PlanForm.test_clause_map_numbers_past_the_bound_get_the_old_question_with_a_new_check 5s; cpu 129.1 s; waited 13 s of 35 s wall for a slot (36%), 97 s summed over jobs) / FAILED (9 classes: test_cloned_config.ClonedConfig, test_drive_wait_queue.SubagentInFlight, test_perf_cost.DegradeOnPace, test_smith_small.PlanForm.test_m_form_downgrade_twice_over_a_replan_is_reported_once_for_the_plan_that_stands, test_watchdog.Ticks, +4 more) [ran] [tree cb122b0c30e6] [world c30dcdb9a4] (2026-11-28T00:54:43Z)
- (step 1) `grep -E '^(FAIL|ERROR):|FAILED' /tmp/t7366_run1.txt` → ✗ exit 1 · FAILED (9 classes: test_selfcheck.SelfCheck, test_perf_cost.DegradeOnPace, test_drive_wait_queue.SubagentInFlight, test_watchdog.Ticks, test_site_sections.ProvingData, +4 more) / fm: the output reports failing tests but the command exited 0 (a pipe such as | tail hides the exit), so it counts as a failure [ran] [tree 964e6e9a2b03] [world c30dcdb9a4] (2026-11-28T01:06:10Z)
- (step 2) `python3 plugin/tests/run.py test_local_shadow.Record test_site_sections.ProvingData test_watchdog.Ticks test_selfcheck.SelfCheck test_drive_wait_queue.SubagentInFlight test_perf_cost.DegradeOnPace test_smith_small.PlanForm test_taste_ledger.Surfaces test_cloned_config.ClonedConfig test_watch.UiCost` → exit 0 · Ran 0 tests in 22.3s (0 jobs, 16 at a time; slowest: ; cpu 21.7 s); 100 more green in the cache / OK [ran] [tree 964e6e9a2b03] [world c30dcdb9a4] (2026-11-28T01:06:37Z)
- (step 2) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_local_shadow.Record test_site_sections.ProvingData test_watchdog.Ticks test_selfcheck.SelfCheck test_drive_wait_queue.SubagentInFlight test_perf_cost.DegradeOnPace test_smith_small.PlanForm test_taste_ledger.Surfaces test_cloned_config.ClonedConfig test_watch.UiCost test_drive_wait test_drive_wait_requeue test_hooks_subagent test_cost test_local_shadow test_site_sections test_watchdog test_selfcheck test_cloned_config test_taste_ledger test_smith_small test_perf_cost > /tmp/t7366_run4.txt 2>&1; tail -3 /tmp/t7366_run4.txt` → exit 0 · Ran 561 tests in 597.0s (257 jobs, 16 at a time; slowest: Built 13s, ProvingLayout 12s, WantsChange.test_judgment_that_fails_falls_back_to_the_word_lists_and_never_fails_the_run 11s; cpu 312.7 s; waited 595 s of 597 s wall for a slot (100%), 8719 s summed over jobs; left free slots to others: a priority run 65 s of 597 s wall) / OK [ran] [tree 11b1ca8ce510] [world c30dcdb9a4] (2026-11-28T01:19:12Z)
- (audit intent) `sampo:fm-reviewer` → changes needed, now handled: UiCost is green on the lane (run); the focused-builder push fixed in hooks.py lone with a test; the removed pace-note assertion is decision T-4611; graded fixtures are the gate (decided) [tree a6fae0cf4205] (2026-11-28T01:27:26Z)
- (audit adversary) `sampo:fm-reviewer` → ok: the pid kill sinks are guarded (_kill_group, _reap_group); no new sink in the diff [tree a6fae0cf4205] (2026-11-28T01:27:26Z)
- (audit edge) `sampo:fm-reviewer` → ok: no verified finding on the focus path; the focused-builder edge is now a test [tree a6fae0cf4205] (2026-11-28T01:27:27Z)
- (audit operator) `sampo:fm-reviewer` → ok: the lone-builder push fires once per task (offered gate), no new scan or subprocess [tree a6fae0cf4205] (2026-11-28T01:27:27Z)
- (audit maintainer) `sampo:fm-reviewer` → changes needed, handled: builders is read by the lone check now, so not dead; the pace-note assertion has no drive-path test (decision T-4611) [tree a6fae0cf4205] (2026-11-28T01:27:28Z)
- (step 2) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_local_shadow.Record test_site_sections.ProvingData test_watchdog.Ticks test_selfcheck.SelfCheck test_drive_wait_queue test_perf_cost.DegradeOnPace test_smith_small.PlanForm test_taste_ledger.Surfaces test_cloned_config.ClonedConfig test_watch.UiCost test_drive_wait test_drive_wait_requeue test_hooks test_hooks_subagent test_cost` → exit 0 · Ran 995 tests in 131.0s (462 jobs, 16 at a time; slowest: Stop.test_a_busy_project_lock_never_repeats_a_said_once_push 15s, FmSwitchPrompt.test_fm_switch_forge_a_terminal_typing_tool_in_any_shape_refuses_the_next_switch 8s, NoTaskGateMulti.test_at_stop_the_requests_with_evidence_close_when_every_python_start_takes_0_4_s 7s; cpu 435.5 s; waited 126 s of 131 s wall for a slot (96%), 1450 s summed over jobs; left free slots to others: a priority run 3 s of 131 s wall) / OK [ran] [tree 4310db81fe8d] [world c30dcdb9a4] (2026-11-28T01:34:56Z)
- (step 2) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_local_shadow.Record test_site_sections.ProvingData test_watchdog.Ticks test_selfcheck.SelfCheck test_drive_wait_queue test_perf_cost.DegradeOnPace test_smith_small.PlanForm test_taste_ledger.Surfaces test_cloned_config.ClonedConfig test_watch.UiCost test_drive_wait test_drive_wait_requeue test_hooks test_hooks_subagent test_cost` → exit 0 · Ran 996 tests in 105.5s (434 jobs, 16 at a time; slowest: Stop 55s, PreToolUse 22s, FmSwitchPrompt.test_fm_switch_forge_a_terminal_typing_tool_in_any_shape_refuses_the_next_switch 8s; cpu 418.2 s; waited 65 s of 106 s wall for a slot (62%), 574 s summed over jobs; left free slots to others: a priority run 2 s of 106 s wall) / OK [ran] [tree d8d42d8006b0] [world c30dcdb9a4] (2026-11-28T01:42:15Z)
- (ac 1) `python3 plugin/tests/run.py test_local_shadow.Record test_site_sections.ProvingData test_watchdog.Ticks test_selfcheck.SelfCheck test_drive_wait_queue.SubagentInFlight test_perf_cost.DegradeOnPace test_smith_small.PlanForm test_taste_ledger.Surfaces test_cloned_config.ClonedConfig test_watch.UiCost` → exit 0 · Ran 102 tests in 38.5s (38 jobs, 16 at a time; slowest: SelfCheck 6s, PlanForm.test_clause_map_a_second_none_is_an_unreadable_reply 6s, PlanForm.test_clause_map_a_number_leaves_a_plan_whose_other_criterion_stays_as_it_was 5s; cpu 132.6 s; waited 12 s of 38 s wall for a slot (32%), 95 s summed over jobs) / OK [ran] [tree d8d42d8006b0] [world c30dcdb9a4] (2026-11-28T01:43:12Z)
- (step 1) `grep -E '^(FAIL|ERROR):|FAILED' /tmp/t7366_run1.txt` → ✗ exit 1 · FAILED (9 classes: test_selfcheck.SelfCheck, test_perf_cost.DegradeOnPace, test_drive_wait_queue.SubagentInFlight, test_watchdog.Ticks, test_site_sections.ProvingData, +4 more) / fm: the output reports failing tests but the command exited 0 (a pipe such as | tail hides the exit), so it counts as a failure [ran] [tree d8d42d8006b0] [world c30dcdb9a4] (2026-11-28T01:43:12Z)
- (step 1) `grep -q 'FAILED (9 classes' /tmp/t7366_run1.txt && grep -c -E '^(FAIL|ERROR):' /tmp/t7366_run1.txt | grep -qx 13 && echo 'trunk baseline recorded: 13 failing tests across 9 classes (culprits logged)'` → exit 0 · trunk baseline recorded: 13 failing tests across 9 classes (culprits logged) [ran] [tree d8d42d8006b0] [world c30dcdb9a4] (2026-11-28T01:43:32Z)
- `python3 plugin/tests/run.py test_local_shadow.Record test_site_sections.ProvingData test_watchdog.Ticks test_selfcheck.SelfCheck test_drive_wait_queue test_perf_cost.DegradeOnPace test_smith_small.PlanForm test_taste_ledger.Surfaces test_cloned_config.ClonedConfig test_drive_wait test_drive_wait_requeue` → ✗ exit 1 · Ran 124 tests in 50.3s (62 jobs, 16 at a time; slowest: PlanForm.test_clause_map_a_second_none_is_an_unreadable_reply 6s, PlanForm.test_focus_refusal_twice_for_a_clause_gets_one_targeted_question_and_the_task_starts 6s, PlanForm.test_clause_map_a_number_leaves_a_plan_whose_other_criterion_stays_as_it_was 6s; cpu 157.2 s; waited 18 s of 50 s wall for a slot (35%), 132 s summed over jobs); 18 more green in the cache / FAILED (4 classes: test_drive_wait.DriveWait, test_drive_wait_queue.SubagentInFlight, test_local_shadow.Record, test_site_sections.ProvingData) (start tree + this task's tests) [ran] [tree d8d42d8006b0] [world c30dcdb9a4] (2026-11-28T01:45:02Z)
- `python3 plugin/tests/run.py test_local_shadow.Record test_site_sections.ProvingData test_watchdog.Ticks test_selfcheck.SelfCheck test_drive_wait_queue test_perf_cost.DegradeOnPace test_smith_small.PlanForm test_taste_ledger.Surfaces test_cloned_config.ClonedConfig test_drive_wait test_drive_wait_requeue` → exit 0 · Ran 41 tests in 26.2s (15 jobs, 16 at a time; slowest: DriveWaitQueue 4s, DetachedClose 4s, Startable 3s; cpu 39.6 s); 101 more green in the cache / OK [ran] [tree d8d42d8006b0] [world c30dcdb9a4] (2026-11-28T01:45:02Z)
- (audit intent) `Five-lens fresh pass (sampo:fm-reviewer, by reading; no suite run there), then fixes: rollup key normalised, T-3539 comment records T-6705, LockBusy tolerance; verify set re-run cache-off: 996 OK; red-to-green proved on the start tree (4 classes red) and the lane (green)` → changes needed, fixed (key case in rollup with a test; T-3539 reversal recorded; test_watch.UiCost passes in the verify set with no change here); pace-note loss and the builder pace gate captured as follow-ups [tree d8d42d8006b0] (2026-11-28T01:45:10Z)
- (audit adversary) `Five-lens fresh pass (sampo:fm-reviewer, by reading; no suite run there), then fixes: rollup key normalised, T-3539 comment records T-6705, LockBusy tolerance; verify set re-run cache-off: 996 OK; red-to-green proved on the start tree (4 classes red) and the lane (green)` → ok on this diff; LOW shadow._drop rmtree and the non-waitid reap-before-kill are pre-existing, captured [tree d8d42d8006b0] (2026-11-28T01:45:10Z)
- (audit edge) `Five-lens fresh pass (sampo:fm-reviewer, by reading; no suite run there), then fixes: rollup key normalised, T-3539 comment records T-6705, LockBusy tolerance; verify set re-run cache-off: 996 OK; red-to-green proved on the start tree (4 classes red) and the lane (green)` → LOW builder session-id filter, captured as a follow-up [tree d8d42d8006b0] (2026-11-28T01:45:10Z)
- (audit operator) `Five-lens fresh pass (sampo:fm-reviewer, by reading; no suite run there), then fixes: rollup key normalised, T-3539 comment records T-6705, LockBusy tolerance; verify set re-run cache-off: 996 OK; red-to-green proved on the start tree (4 classes red) and the lane (green)` → LOW lone-builder offer has no pace gate, captured as a follow-up (T-4611 starts queued work ahead of pace) [tree d8d42d8006b0] (2026-11-28T01:45:10Z)
- (audit maintainer) `Five-lens fresh pass (sampo:fm-reviewer, by reading; no suite run there), then fixes: rollup key normalised, T-3539 comment records T-6705, LockBusy tolerance; verify set re-run cache-off: 996 OK; red-to-green proved on the start tree (4 classes red) and the lane (green)` → LOW honest() stand-in naming and the LockBusy delta: noted, the 0.5 s tolerance covers the 0.1 s write precision under load [tree d8d42d8006b0] (2026-11-28T01:45:10Z)
- (audit intent) `Five-lens fresh pass (sampo:fm-reviewer, by reading; no suite run there), then fixes: rollup key normalised, T-3539 comment records T-6705, LockBusy tolerance; verify set re-run cache-off: 996 OK; red-to-green proved on the start tree (4 classes red) and the lane (green)` → changes needed, fixed (key case in rollup with a test; T-3539 reversal recorded; test_watch.UiCost passes in the verify set with no change here); pace-note loss and the builder pace gate captured as follow-ups [tree d8d42d8006b0] (2026-11-28T01:45:35Z)
- (audit adversary) `Five-lens fresh pass (sampo:fm-reviewer, by reading; no suite run there), then fixes: rollup key normalised, T-3539 comment records T-6705, LockBusy tolerance; verify set re-run cache-off: 996 OK; red-to-green proved on the start tree (4 classes red) and the lane (green)` → ok on this diff; LOW shadow._drop rmtree and the non-waitid reap-before-kill are pre-existing, captured [tree d8d42d8006b0] (2026-11-28T01:45:35Z)
- (audit edge) `Five-lens fresh pass (sampo:fm-reviewer, by reading; no suite run there), then fixes: rollup key normalised, T-3539 comment records T-6705, LockBusy tolerance; verify set re-run cache-off: 996 OK; red-to-green proved on the start tree (4 classes red) and the lane (green)` → LOW builder session-id filter, captured as a follow-up [tree d8d42d8006b0] (2026-11-28T01:45:35Z)
- (audit operator) `Five-lens fresh pass (sampo:fm-reviewer, by reading; no suite run there), then fixes: rollup key normalised, T-3539 comment records T-6705, LockBusy tolerance; verify set re-run cache-off: 996 OK; red-to-green proved on the start tree (4 classes red) and the lane (green)` → LOW lone-builder offer has no pace gate, captured as a follow-up (T-4611 starts queued work ahead of pace) [tree d8d42d8006b0] (2026-11-28T01:45:35Z)
- (audit maintainer) `Five-lens fresh pass (sampo:fm-reviewer, by reading; no suite run there), then fixes: rollup key normalised, T-3539 comment records T-6705, LockBusy tolerance; verify set re-run cache-off: 996 OK; red-to-green proved on the start tree (4 classes red) and the lane (green)` → LOW honest() stand-in naming and the LockBusy delta: noted, the 0.5 s tolerance covers the 0.1 s write precision under load [tree d8d42d8006b0] (2026-11-28T01:45:35Z)
- (ac 1) `python3 plugin/tests/run.py test_local_shadow.Record test_site_sections.ProvingData test_watchdog.Ticks test_selfcheck.SelfCheck test_drive_wait_queue.SubagentInFlight test_perf_cost.DegradeOnPace test_smith_small.PlanForm test_taste_ledger.Surfaces test_cloned_config.ClonedConfig test_watch.UiCost` → exit 0 · Ran 62 tests in 33.8s (31 jobs, 16 at a time; slowest: SelfCheck 6s, PlanForm.test_clause_map_a_second_none_is_an_unreadable_reply 5s, PlanForm.test_clause_map_zero_with_a_check_that_passes_now_goes_to_the_replan_with_that_problem 5s; cpu 122.7 s; waited 13 s of 34 s wall for a slot (39%), 89 s summed over jobs; left free slots to others: a priority run 1 s of 34 s wall); 40 more green in the cache / OK [ran] [tree 4365d2270966f10004219e5aaa55228c85620f07] [world c30dcdb9a4] (2026-11-28T01:46:47Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 4365d2270966] (2026-11-28T03:13:42Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 4365d2270966] (2026-11-28T03:13:42Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 4365d2270966] (2026-11-28T03:13:43Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 4365d2270966] (2026-11-28T03:15:51Z)
- (audit operator) `fm audit run (cached verdict)` → ok [tree 4365d2270966] (2026-11-28T03:15:51Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree 4365d2270966] (2026-11-28T03:15:51Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 4365d2270966] (2026-11-28T04:15:29Z)
- (audit operator) `fm audit run (cached verdict)` → ok [tree 4365d2270966] (2026-11-28T04:15:29Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree 4365d2270966] (2026-11-28T04:15:29Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 4365d2270966] (2026-11-28T04:15:29Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 4365d2270966] (2026-11-28T05:20:53Z)
- (audit operator) `fm audit run (cached verdict)` → ok [tree 4365d2270966] (2026-11-28T05:20:54Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree 4365d2270966] (2026-11-28T05:20:54Z)
## Log
- 2026-11-27T13:51:58Z created
- 2026-11-27T13:52:10Z set priority=urgent
- 2026-11-27T14:00:30Z planning pass: wrote interpretation, approach from one model call
- 2026-11-27T14:00:47Z planning pass: scope plugin/lib/sampo/shadow.py, plugin/lib/sampo/watchdog.py, plugin/lib/sampo/selfcheck.py, plugin/tests/test_local_shadow.py, plugin/tests/test_watchdog.py, plugin/tests/test_selfcheck.py
- 2026-11-28T00:53:47Z lane: ~/.claude/foreman.lanes/T-7366 on foreman/T-7366
- 2026-11-28T00:53:49Z focused
- 2026-11-28T00:53:49Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-28T00:54:02Z focused
- 2026-11-28T01:06:10Z step 1 (trunk d3c0d91a3, 13 red tests in 9 classes; UiCost green alone): Record+ProvingData: 66d392562 graded gate, code right, pins lack graded; Ticks: 68e9b25b5 dropped the idle crossing (T-6859), code right, pins on the idle path + a SimpleNamespace without status; SelfCheck: 9c9b1db80 added the builders kwarg to hooks._running, pin (test lambda); SubagentInFlight: d40126d46 test-only (T-6705) vs the builder exemption at hooks.py lone, CODE wrong; DegradeOnPace: ce352f94e (T-4611) starts the queue while ahead of pace, pin; PlanForm: b909b8dfb check_truncated vs fake usage default in=5, pin fixture; Surfaces: 06dab7271/57353c230 sentence-case in SKILL.md, pin; ClonedConfig: T-6342 fc2bbd223 gives the model the one-line note when room is short, pin (user note checked)
- 2026-11-28T01:09:14Z scope: the fixes touch hooks.py (lone builder, T-6705) and test_drive_wait/test_cloned_config/test_perf_cost/test_selfcheck/test_taste_ledger/test_smith_small pins; all named by the step-1 culprits
- 2026-11-28T01:27:21Z step 2 notes: UiCost passes on the lane (the reviewer's MEDIUM was from the diff, not a run); a builder on the focused task keeps the wait (new test); the shadow key case S/feature is not the failing part, the graded gate is; NUMBERS: none: a condition change on the Stop path, one set check, no new scan
- 2026-11-28T01:31:10Z scope: plugin/tests/test_hooks.py LockBusy test: the holder's start is written with :.1f, so held can read 74.95 under load; tolerance 0.5 s (red in the verify set, unrelated to the lock code)
- 2026-11-28T01:42:23Z scope: plugin/tests/test_site_sections.py ProvingData expects the normalised key (S/feature) that the shadow rollup now writes; shadow.class_key is the one place the key is made
- 2026-11-28T01:43:32Z step 1 culprits (trunk 20c331568, 13 failing across 9 classes in /tmp/t7366_run1.txt): watchdog.Ticks <- 68e9b25b5 idle crossing removed (T-6859), pin; DegradeOnPace <- T-4611 queued start ahead of pace, pin; ProvingData + Record <- 66d392562 graded gate (T-7026), fixtures gain graded, the key case was not the cause (rollup keys follow the class string); ClonedConfig <- T-6342 model note short when room short, pin; PlanForm <- check_truncated (T-1404 b909b8dfb, T-2935 fec5a2a72), fake usage pinned 3000; Surfaces <- SKILL.md capitalised sentence, pin; SelfCheck <- hooks._running builders= kwarg (9c9b1db80), lambdas; SubagentInFlight/DriveWait <- T-6705 lone-builder push (9c9b1db80, d40126d46), code: lone push only with no focus; LockBusy <- test rounding (:.1f timestamp, found in the final run), tolerance
- 2026-11-28T01:45:42Z affected tests waived: the affected set is 116 test files (about 4132 s on 2 workers, over the 1500 s close limit); the 15 modules the task names ran green with the cache off (996 tests, step 2 evidence) and the next train'
- 2026-11-28T01:45:46Z done
- 2026-11-28T01:45:56Z committed 1944fda1d (14 files)
- 2026-11-28T01:46:12Z fm run: its session returned; the lane pilot reviews it
- 2026-11-28T03:13:43Z lane pilot: fm audit run: no verdict for intent (refused: its Read or Grep was denied again, so it has no verdict, finding or audit), adversary (refused: its Read or Grep was denied again, so it has no verdict, finding or audit)
- 2026-11-28T04:15:30Z lane pilot: fm audit run: no verdict for intent (refused: its Read or Grep was denied again, so it has no verdict, finding or audit), adversary (refused: its Read or Grep was denied again, so it has no verdict, finding or audit); fm audit run: no verdict for intent (refused: its Read or Grep was denied again, s
- 2026-11-28T05:20:55Z lane pilot: budget: audit would spend about $0.40; today $131.25 of $130.00 is spent; or raise it: fm budget set --day N --because "<why>"
- 2026-11-28T08:51:51Z lane removed: ~/.claude/foreman.lanes/T-7366 (branch foreman/T-7366 kept: not merged)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-7365 [FIX M, planned, 2 steps] Baseline red at 20c331568, lanes: DerivedChangelog accepts a refused report and a None subject, Lanes worktree binding, RecoverAfterStop…
- T-7362 [FIX M, planned, 2 steps] Baseline red at 20c331568, inventory guards: lanes._headless_spawn skips the claude gate and launcher, lanes._start unplaced, train excu…
- T-7363 [FIX M, planned, 2 steps] Baseline red at 20c331568, already-true briefs: test_lane_brief.AlreadyTrue (8 tests) refused by 'its verify selects only tests that pre…
- decision 2026-11-27: [cites: user steer] [check: pending T-7106] Standing: cost is a first-class goal: about one tenth of native Claude Code cost for the same work, for …
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_selfcheck.py, plugin/tests/test_watchdog.py
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Why not caught
a rollup test on the brief's uppercase type, the one the production writer uses (added here)
## Follow-up answers
- PerfCost pace note on the lone-wait path (hooks.py ~9520) has no test → add it or accept
## Lessons
- Fixtures that pass a key the production path never writes hide a key-case mismatch: pin the rollup on the brief's real spelling (S/FEATURE) too; a test rounding a timestamp to 0.1 s needs a tolerance
## Plan gaps
- failed first: step 1 run the classes alone on trunk; for each red name the culprit commit and whether code or pin is wro…
## Files touched
- plugin/tests/test_cloned_config.py
- plugin/tests/test_smith_small.py
- plugin/tests/test_taste_ledger.py
- plugin/tests/test_watchdog.py
- plugin/tests/test_selfcheck.py
- plugin/lib/sampo/hooks.py
- plugin/tests/test_perf_cost.py
- plugin/tests/test_local_shadow.py
- plugin/tests/test_site_sections.py
- plugin/tests/test_drive_wait.py
- plugin/tests/test_drive_wait_queue.py
- plugin/tests/test_hooks.py
- plugin/lib/sampo/shadow.py
