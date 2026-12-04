---
id: T-8429
type: FIX
tier: M
status: done
priority: urgent
scope: [plugin/lib/sampo/budget.py, plugin/tests/test_smith_budget.py, plugin/data/cpu_budget.json, plugin/lib/sampo/loop.py, plugin/tests/test_code_loop_break.py]
depends_on: []
source: discovered
created: 2026-11-29T23:28:04Z
updated: 2026-11-30T03:59:57Z
asked: derived
batch: [T-7581, T-7583]
planned_by: run-plan
plan_verify: [python3 plugin/tests/run.py test_smith_budget, python3 plugin/tests/run.py test_code_loop_break]
lane_branch: foreman/T-8429
base: 02125930595c0c2fbbcc3c3df9fa04e8702f43f7
base_tree: 3637de06aeb9b112ae389784a80ef2c2268dcd34
predict_minutes: 25
predict_attempts: 1
plan0_at: 2026-11-30T03:09:10Z
plan0_scope: [plugin/lib/sampo/budget.py, plugin/tests/test_smith_budget.py, plugin/data/cpu_budget.json, plugin/lib/sampo/loop.py, plugin/tests/test_code_loop_break.py]
builder_model: haiku
review_tree: aac48926877e
ptier: trivial
ptier_why: tests only
verified: strong
unproven: [meaning]
pilot_for: tip:fc2d3f20fe6d5bb4d693b6411a6aa412ba1a83c4
pilot_tip: 7c3f7e268b341fbcea9f5e98ec787bbe1dea9517
pilot_inputs: 195a633e53b97d3e0d3ea0530738ebb6bfee5d008b4992fcb143dbf3e4058a8b
pilot_code: c192014a5c17
pilot_ok: [adversary:7c3f7e268b341fbcea9f5e98ec787bbe1dea9517]
pilot_outcome: exception
pilot_reason: changes needed: intent after 1 fix round (the fix session made no commit (it changed nothing): No edits made. I could not find the card leak the finding describes, and I cannot run tests here to confirm it.- ✗ AC2 (test_code_loop_break ForcedEdit): not run, no shell. Read-only trace of `plugin/lib/s
pilot_done_for: tip:fc2d3f20fe6d5bb4d693b6411a6aa412ba1a83c4
pilot_done_tip: fc2d3f20fe6d5bb4d693b6411a6aa412ba1a83c4
pilot_done_at: 2026-11-30T03:40:43Z
pilot_exc_tip: fc2d3f20fe6d5bb4d693b6411a6aa412ba1a83c4
pilot_exc_tries: 1
pilot_exc_code: c192014a5c17
pilot_exc_at: 2026-11-30T03:40:43Z
builder_returned: 2026-11-30T03:50:18Z
returned_tip: 7c3f7e268b341fbcea9f5e98ec787bbe1dea9517
pilot_escalated: 1 fix round made no commit: intent
---
# Batch: test_smith_budget Looking fails when th…; Baseline red on trunk: test_code_loop_b…
## Raw request
> T-7581: test_smith_budget Looking fails when the local model server truncates the prompt at 5 tokens (fm code: small, T-0001 error)
> T-7583: FIX: Baseline red on trunk: test_code_loop_break ForcedEdit (forced-edit turn offers the card tool; smith.py EXPLORING lists card since T-4177)
## Interpretation
Reading 1: do T-7581, T-7583 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-8429. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-7581: test_smith_budget Looking fails when the local model server truncates the prompt at 5… works — verify with `python3 plugin/tests/run.py test_smith_budget -k Looking`
- [x] T-7583: Baseline red on trunk: test_code_loop_break ForcedEdit (forced-edit turn offers the card… works — verify with `python3 plugin/tests/run.py test_code_loop_break -k ForcedEdit`
## Non-goals
## Approach (options → choice → why)
1. Batch as one: one plan read, one gate run, one review, one commit. Fails if: the budget-test fix and the forced-edit fix share a smith.py change and one breaks the other. Likely outcome: one review covers both, at the lowest cost. 2. Each alone: likely outcome: two gate runs and two commits; a failure stays in its own commit. 3. Use what exists: the test modules named in the brief, run through the listed runner `python3 plugin/tests/run.py <module> -k <keyword>`. Fails if: a module or keyword is missing, so the gate stays red until the test is placed. 4. Do less: fix only the baseline-red forced-edit test. Likely outcome: T-7581 stays open. Choice 1 (60%): the two members are small and both touch the same local test flow, so one plan read and one gate run serve them.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/hooks.py, plugin/lib/sampo/smith.py, plugin/lib/sampo/ideas.py, plugin/lib/sampo/lanes.py, plugin/tests/test_tower.py; past FIXes T-6677.
## Execution prompt
## Steps
1. [x] T-7581: test_smith_budget Looking fails when the local model server truncates the prompt at 5…
2. [x] T-7583: Baseline red on trunk: test_code_loop_break ForcedEdit (forced-edit turn offers the card…
## Resume here
## Docs impact
none: test fixture only; no doc describes the budget fake's token count
## Verification evidence
- (ac 1) `timeout 300 python3 plugin/tests/run.py test_smith_budget -k Looking 2>&1 | tail -60` → exit 0 · Ran 6 tests in 19.5s (6 jobs, 16 at a time; slowest: Looking.test_looking_an_edit_that_applies_resets_the_count 7s, Looking.test_looking_a_run_of_the_test_after_an_edit_resets_the_count 7s, Looking.test_looking_the_same_test_run_again_with_nothing_edited_is_a_look 6s; cpu 34.4 s; waited 7 s of 19 s wall for a slot (35%), 20 s summed over jobs; left free slots to others: a priority run 2 s of 19 s wall) / OK [ran] [tree 3637de06aeb9] [world c30dcdb9a4] (2026-11-30T03:09:55Z)
- (step 1) `timeout 300 python3 plugin/tests/run.py test_smith_budget -k Looking 2>&1 | tail -60` → exit 0 · Ran 6 tests in 19.5s (6 jobs, 16 at a time; slowest: Looking.test_looking_an_edit_that_applies_resets_the_count 7s, Looking.test_looking_a_run_of_the_test_after_an_edit_resets_the_count 7s, Looking.test_looking_the_same_test_run_again_with_nothing_edited_is_a_look 6s; cpu 34.4 s; waited 7 s of 19 s wall for a slot (35%), 20 s summed over jobs; left free slots to others: a priority run 2 s of 19 s wall) / OK [ran] [tree 3637de06aeb9] [world c30dcdb9a4] (2026-11-30T03:09:55Z)
- (ac 2) `timeout 600 python3 plugin/tests/run.py test_code_loop_break -k ForcedEdit 2>&1 | grep -v "^$" | tail -60` → exit 0 · Ran 8 tests in 19.5s (8 jobs, 16 at a time; slowest: ForcedEdit.test_forced_edit_a_routine_the_do_tool_runs_counts_as_a_look_against_the_budget 7s, ForcedEdit.test_forced_edit_one_named_missing_fact_gets_one_targeted_look 4s, ForcedEdit.test_forced_edit_prose_on_the_forced_turn_asks_again_for_the_edit 4s; cpu 22.7 s; waited 15 s of 20 s wall for a slot (76%), 35 s summed over jobs) / OK [ran] [tree 3637de06aeb9] [world c30dcdb9a4] (2026-11-30T03:10:50Z)
- (step 2) `timeout 600 python3 plugin/tests/run.py test_code_loop_break -k ForcedEdit 2>&1 | grep -v "^$" | tail -60` → exit 0 · Ran 8 tests in 19.5s (8 jobs, 16 at a time; slowest: ForcedEdit.test_forced_edit_a_routine_the_do_tool_runs_counts_as_a_look_against_the_budget 7s, ForcedEdit.test_forced_edit_one_named_missing_fact_gets_one_targeted_look 4s, ForcedEdit.test_forced_edit_prose_on_the_forced_turn_asks_again_for_the_edit 4s; cpu 22.7 s; waited 15 s of 20 s wall for a slot (76%), 35 s summed over jobs) / OK [ran] [tree 3637de06aeb9] [world c30dcdb9a4] (2026-11-30T03:10:50Z)
- (step 1) `python3 plugin/tests/run.py test_smith_budget -k Looking` → exit 0 · Ran 7 tests in 17.0s (7 jobs, 16 at a time; slowest: Looking.test_looking_a_run_of_the_test_after_an_edit_resets_the_count 7s, Looking.test_looking_the_same_test_run_again_with_nothing_edited_is_a_look 7s, Looking.test_looking_an_edit_that_applies_resets_the_count 6s; cpu 33.5 s; waited 10 s of 17 s wall for a slot (62%), 27 s summed over jobs) / OK [ran] [tree 8c8e5d3f68b6] [world c30dcdb9a4] (2026-11-30T03:14:16Z)
- (step 2) `python3 plugin/tests/run.py test_code_loop_break -k ForcedEdit` → exit 0 · Ran 8 tests in 18.9s (8 jobs, 16 at a time; slowest: ForcedEdit.test_forced_edit_a_routine_the_do_tool_runs_counts_as_a_look_against_the_budget 7s, ForcedEdit.test_forced_edit_an_edit_that_does_not_apply_is_told_and_the_loop_goes_on 4s, ForcedEdit.test_forced_edit_a_model_that_would_explore_forever_still_ends_with_an_edit 4s; cpu 23.3 s; waited 14 s of 19 s wall for a slot (76%), 60 s summed over jobs; left free slots to others: a priority run 11 s of 19 s wall) / OK [ran] [tree 8c8e5d3f68b6] [world c30dcdb9a4] (2026-11-30T03:14:40Z)
- (step 1) `python3 plugin/tests/run.py test_smith_budget -k long_looks` → ✗ exit 1 · run.py: no test matches test_smith_budget with -k long_looks (start tree: baseline, a test-only repair of a trunk red) [ran] [tree 8c8e5d3f68b6] [world c30dcdb9a4] (2026-11-30T03:15:08Z)
- (step 1) `python3 plugin/tests/run.py test_smith_budget -k long_looks` → exit 0 · Ran 1 tests in 8.4s (1 jobs, 16 at a time; slowest: Looking 7s; cpu 5.9 s) / OK [ran] [tree 8c8e5d3f68b6] [world c30dcdb9a4] (2026-11-30T03:15:08Z)
- (audit adversary) `sampo:fm-reviewer a1366847409b8f3ff` → approve with nits, 0 findings [tree 8c8e5d3f68b6] (2026-11-30T03:16:36Z)
- (step 1) `python3 plugin/tests/run.py test_smith_budget` → exit 0 · Ran 15 tests in 75.0s (15 jobs, 16 at a time; slowest: Progress.test_progress_a_failed_forced_turn_gives_half_the_budget_back_so_a_diagnosis_is_not_cut 9s, Untouched.test_untouched_a_cloud_run_explores_freely_after_an_edit 9s, Looking.test_looking_a_run_that_changes_a_file_does_not_count 8s; cpu 98.5 s; waited 39 s of 75 s wall for a slot (52%), 251 s summed over jobs; left free slots to others: a priority run 4 s of 75 s wall) / OK (start tree: baseline, a test-only repair of a trunk red) [ran] [tree 8c8e5d3f68b6] [world c30dcdb9a4] (2026-11-30T03:16:46Z)
- (step 1) `python3 plugin/tests/run.py test_smith_budget` → exit 0 · Ran 0 tests in 13.1s (0 jobs, 16 at a time; slowest: ; cpu 10.2 s); 16 more green in the cache / OK [ran] [tree 8c8e5d3f68b6] [world c30dcdb9a4] (2026-11-30T03:16:46Z)
- (audit intent) `read the test-only diff against both criteria (reviewer pass, research T-8429-review)` → ok: T-7581 fixture fix sound; T-7583 already met (forced turn offers edit/write/done, card accepted on turn 1). test_smith_budget 16/16 OK; test_code_loop_break ForcedEdit 8/8 OK [tree 8c8e5d3f68b6] (2026-11-30T03:17:02Z)
- (audit adversary) `test-only change: no product code, subprocess, path or sink touched; fixture reports len(json of request)//4, never under the guard's content-only count, so it cannot hide a real truncation (smith.py check_truncated, T-1404); test_code_truncation pins the guard with explicit in-values` → ok [tree 8c8e5d3f68b6] (2026-11-30T03:17:02Z)
- (ac 1) `python3 plugin/tests/run.py test_smith_budget -k Looking` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T03:14:16Z [ran] [tree 8c8e5d3f68b6] [world c30dcdb9a4] (2026-11-30T03:18:11Z)
- (ac 2) `python3 plugin/tests/run.py test_code_loop_break -k ForcedEdit` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T03:14:40Z [ran] [tree 8c8e5d3f68b6] [world c30dcdb9a4] (2026-11-30T03:18:11Z)
- `python3 plugin/tests/run.py test_smith_budget && python3 plugin/tests/run.py test_code_loop_break` → exit 0 · Ran 30 tests in 24.1s (30 jobs, 16 at a time; slowest: ForcedEdit.test_forced_edit_a_routine_the_do_tool_runs_counts_as_a_look_against_the_budget 7s, Carry.test_carry_it_is_bounded_and_the_oldest_facts_go_first 5s, Stats.test_stats_a_resumed_run_adds_up_what_the_first_run_counted 4s; cpu 96.5 s; waited 8 s of 24 s wall for a slot (33%), 42 s summed over jobs) / OK [ran] [tree 8c8e5d3f68b6] [world c30dcdb9a4] (2026-11-30T03:18:11Z)
- (audit intent) `intent + adversary reviewed (fm-reviewer pass, research T-8429-review); both criteria rerun green` → ok — T-7581 fixture fix sound, T-7583 already met (ran: ForcedEdit 8/8) [tree 8c8e5d3f68b6] (2026-11-30T03:18:11Z)
- (audit adversary) `intent + adversary reviewed (fm-reviewer pass, research T-8429-review); both criteria rerun green` → ok — test-only, guard untouched, count never under content-only count [tree 8c8e5d3f68b6] (2026-11-30T03:18:11Z)
- (audit self) `intent + adversary reviewed (fm-reviewer pass, research T-8429-review); both criteria rerun green` → no findings [tree 8c8e5d3f68b6] (2026-11-30T03:18:11Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree aac48926877e] (2026-11-30T03:37:52Z)
- (ac 1) `python3 plugin/tests/run.py test_smith_budget -k Looking` → exit 0 · Ran 7 tests in 17.7s (7 jobs, 16 at a time; slowest: Looking.test_looking_the_same_test_run_again_with_nothing_edited_is_a_look 7s, Looking.test_looking_a_run_that_changes_a_file_does_not_count 7s, Looking.test_looking_an_edit_that_applies_resets_the_count 6s; cpu 37.6 s; waited 6 s of 18 s wall for a slot (33%), 18 s summed over jobs; left free slots to others: a priority run 1 s of 18 s wall) / OK [ran] [tree aac48926877e5d556b1c3254cf776353b0fb9caa] [world c30dcdb9a4] (2026-11-30T03:50:44Z)
- (ac 2) `python3 plugin/tests/run.py test_code_loop_break -k ForcedEdit` → exit 0 · Ran 8 tests in 6.4s (8 jobs, 16 at a time; slowest: ForcedEdit.test_forced_edit_a_routine_the_do_tool_runs_counts_as_a_look_against_the_budget 5s, ForcedEdit.test_forced_edit_an_edit_that_does_not_apply_is_told_and_the_loop_goes_on 3s, ForcedEdit.test_forced_edit_a_model_that_would_explore_forever_still_ends_with_an_edit 3s; cpu 22.1 s) / OK [ran] [tree aac48926877e5d556b1c3254cf776353b0fb9caa] [world c30dcdb9a4] (2026-11-30T03:50:44Z)
- (audit adversary) `fm audit run (cached verdict)` → ok [tree aac48926877e] (2026-11-30T03:50:50Z)
## Log
- 2026-11-29T23:28:04Z created
- 2026-11-30T02:47:13Z planning pass: wrote approach, criteria from one model call
- 2026-11-30T02:47:32Z planning pass: scope plugin/lib/sampo/budget.py, plugin/tests/test_smith_budget.py, plugin/data/cpu_budget.json, plugin/lib/sampo/loop.py, plugin/tests/test_code_loop_break.py
- 2026-11-30T03:09:08Z lane: ~/.claude/foreman.lanes/T-8429 on foreman/T-8429
- 2026-11-30T03:09:10Z focused
- 2026-11-30T03:09:10Z predicted from its closes: 25 min, 1 attempt(s)
- 2026-11-30T03:09:23Z focused
- 2026-11-30T03:17:22Z scope: plugin/tests/test_zz_probe_t8429.py was a throwaway repro probe created and deleted in this lane; nothing kept
- 2026-11-30T03:18:52Z done
- 2026-11-30T03:19:01Z committed fc2d3f20fe (2 files)
- 2026-11-30T03:40:44Z lane pilot: changes needed: intent after 1 fix round (the fix session left a git-ignored file (ANDON.md): never committed, but read by the review and the checks); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-30T03:50:18Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T03:59:57Z lane removed: ~/.claude/foreman.lanes/T-8429 (branch foreman/T-8429 kept: not merged)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6712 [FEATURE S, done, 2 steps] Batch: Catch it earlier (T-3929): no test ran …; Catch it earlier (T-4445): the survey, …
- T-6837 [FEATURE M, blocked, 7 steps] Batch: Measure per-class test-cache misses by …; Measure the share of hook calls that fa…; Measure how much of the buil…
- T-6797 [CLEAN M, blocked, 2 steps] Batch: Wrapper sets outside the guard drift fr…; fastbuild.corpus and test_fast_equiv ke… — lesson: a flag after any wrapper hides the…
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- the similar finished task took 2 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_agents.py, plugin/tests/test_ambient.py, plugin/tests/test_audit.py, plugin/tests/test_audit_run.py, plugin/tests/test_away.py, plugin/tests…
## Regression test
red seen before the fixture change: test_looking_long_looks_grow_the_prompt_and_the_server_read_it_all_so_it_is_no_truncation failed with 'the model's server truncated the prompt at 5 tokens (about 2291 sent)'; green after. sampo task prove reports it vacuous because a test-only change swaps no production code, so the start tree already has the fixed fixture
## Why not caught
test_code_truncation pins the guard, but no budget test had a long history; test_looking_long_looks_grow_the_prompt... now covers it
## Lessons
- a fake server that always reports 5 prompt tokens reads as a truncating server once history grows past the guard's floor: a fixture must report the size it read
## Files touched
- plugin/tests/test_zz_probe_t8429.py
- plugin/tests/test_smith_budget.py
