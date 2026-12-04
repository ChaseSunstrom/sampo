---
id: T-8057
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-29T15:23:28Z
updated: 2026-11-29T16:53:16Z
asked: derived
base: 192a26ae453215eb490a8f22e150e40fd73a562c
base_tree: 03a4c250d9fde298f5ff24988fa58965403886e2
review_tree: b664c8cfd6ea
changes_asked: a22a0f75ea498c751
changes_asked_at: 2026-11-29T16:03:15Z
changes_asked_tree: b664c8cfd6ea
reviewed_tip: 5bb7d6946c67dd9907325fd8db439e0dadcf08c6
ptier: normal
ptier_why: claimed M; 228 changed lines
accepted_tip: 5bb7d6946c67dd9907325fd8db439e0dadcf08c6
accepted_at: 1795968872.5
lane_stop: merged 2026-11-29T16:43:46Z
verified: strong
---
# FIX: the runner fills its free slots: plan fills show the repo's own verify commands and read dissent answers leniently, a head whose only gap is the cold rival read starts that read, and _batch's past-overlap honours the big-file share
## Raw request
> FIX: the runner fills its free slots: plan fills show the repo's own verify commands and read dissent answers leniently, a head whose only gap is the cold rival read starts that read, and _batch's past-overlap honours the big-file share
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] a fill prompt carries verify commands that ran in this repo, and a reply's 'Adopted - …' dissent is written — verify with `python3 plugin/tests/run.py test_serve -k PlanHeadsFill`
- [x] a planned head whose only gap is the cold rival read starts the read with no fill written — verify with `python3 plugin/tests/run.py test_serve -k PlanHeadsRival`
- [x] a task sharing a big file with a passed task still batches past it — verify with `python3 plugin/tests/run.py test_serve -k UnlandedShare`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] failing tests for the four starvation causes in test_serve
2. [x] serve.py: verify examples in PLAN_FILL_SYSTEM prompt, lenient dissent, cold read for rival-only heads, share-aware past overlap
3. [x] run test_serve test_run_slots test_parallel
## Resume here
## Docs impact
none: the lane's commits change no docs file (drafted by the land)
## Verification evidence
- `python3 plugin/tests/run.py test_serve -k PlanHeadsFill` → exit 0 · Ran 9 tests in 9.1s (9 jobs, 16 at a time; slowest: PlanHeads.test_PlanHeadsFill_one_bad_entry_costs_only_its_own_task_and_a_failed_call_keeps_every_gap 1s, PlanHeads.test_PlanHeadsFill_an_L_task_with_a_Risks_gap_is_filled_by_the_one_reply_and_its_Risks_section_is_written 0s, PlanHeads.test_PlanHeadsFill_a_reply_that_keeps_a_TODO_or_too_few_options_writes_nothing_and_keeps_the_gap 0s; cpu 9.4 s) / OK (start tree: baseline, a test-only repair of a trunk red) [ran] [tree 37cb73fd7e53] [world c30dcdb9a4] (2026-11-29T15:50:27Z)
- `python3 plugin/tests/run.py test_serve -k PlanHeadsFill` → ✗ exit 1 · Ran 11 tests in 4.8s (11 jobs, 16 at a time; slowest: PlanHeads.test_PlanHeadsFill_a_loosely_worded_dissent_answer_is_written_in_its_plain_form 1s, PlanHeads.test_PlanHeadsFill_one_bad_entry_costs_only_its_own_task_and_a_failed_call_keeps_every_gap 1s, PlanHeads.test_PlanHeadsFill_a_reply_that_keeps_a_TODO_or_too_few_options_writes_nothing_and_keeps_the_gap 0s; cpu 4.5 s) / FAILED (2 classes: test_serve.PlanHeads.test_PlanHeadsFill_a_loosely_worded_dissent_answer_is_written_in_its_plain_form, test_serve.PlanHeads.test_PlanHeadsFill_the_fill_and_scope_prompts_name_the_repos_own_verify_forms) [ran] [tree 37cb73fd7e53] [world c30dcdb9a4] (2026-11-29T15:50:27Z)
- `python3 plugin/tests/run.py test_serve -k PlanHeadsRival` → exit 0 · Ran 5 tests in 8.8s (5 jobs, 16 at a time; slowest: PlanHeads.test_PlanHeadsRival_a_fill_whose_only_leftover_is_the_cold_rival_read_writes_the_plan_and_starts_the_read 0s, PlanHeads.test_PlanHeadsRival_a_read_that_cannot_start_says_so 0s, PlanHeads.test_PlanHeadsRival_open_rival_lines_are_answered_by_the_next_fill_reply_and_the_task_is_freed 0s; cpu 8.2 s) / OK (start tree: baseline, a test-only repair of a trunk red) [ran] [tree 37cb73fd7e53] [world c30dcdb9a4] (2026-11-29T15:50:43Z)
- `python3 plugin/tests/run.py test_serve -k PlanHeadsRival` → ✗ exit 1 · Ran 6 tests in 4.7s (6 jobs, 16 at a time; slowest: PlanHeads.test_PlanHeadsRival_a_reply_answering_fewer_lines_than_are_open_writes_nothing 0s, PlanHeads.test_PlanHeadsRival_a_read_whose_start_raises_still_reports_the_written_plan 0s, PlanHeads.test_PlanHeadsRival_a_fill_whose_only_leftover_is_the_cold_rival_read_writes_the_plan_and_starts_the_read 0s; cpu 3.2 s) / FAILED (1 classes: test_serve.PlanHeads.test_PlanHeadsRival_a_planned_head_whose_only_gap_is_the_cold_read_starts_it_with_no_fill) [ran] [tree 37cb73fd7e53] [world c30dcdb9a4] (2026-11-29T15:50:43Z)
- `python3 plugin/tests/run.py test_serve -k UnlandedShare` → exit 0 · Ran 5 tests in 11.3s (1 jobs, 16 at a time; slowest: UnlandedShare 4s; cpu 9.2 s) / OK (start tree: baseline, a test-only repair of a trunk red) [ran] [tree 37cb73fd7e53] [world c30dcdb9a4] (2026-11-29T15:51:08Z)
- `python3 plugin/tests/run.py test_serve -k UnlandedShare` → ✗ exit 1 · Ran 7 tests in 11.7s (1 jobs, 16 at a time; slowest: UnlandedShare 5s; cpu 4.7 s) / FAILED (1 classes: test_serve.UnlandedShare) [ran] [tree 37cb73fd7e53] [world c30dcdb9a4] (2026-11-29T15:51:08Z)
- `python3 plugin/tests/run.py test_serve -k PlanHeadsFill` → ✗ exit 1 · Ran 11 tests in 12.6s (11 jobs, 16 at a time; slowest: PlanHeads.test_PlanHeadsFill_one_bad_entry_costs_only_its_own_task_and_a_failed_call_keeps_ever … st_PlanHeadsFill_an_L_task_with_a_Risks_gap_is_filled_by_the_one_reply_and_its_Risks_section_is_written 0s, PlanHeads.test_PlanHeadsFill_an_M_task_with_no_readings_or_options_is_planned_by_the_pass_then_scoped 0s; cpu 9.5 s) / FAILED (2 classes: test_serve.PlanHeads.test_PlanHeadsFill_a_loosely_worded_dissent_answer_is_written_in_its_plain_form, test_serve.PlanHeads.test_PlanHeadsFill_the_fill_and_scope_prompts_name_the_repos_own_verify_forms) (start tree + this task's tests) [ran] [tree b664c8cfd6ea] [world c30dcdb9a4] (2026-11-29T15:58:17Z)
- `python3 plugin/tests/run.py test_serve -k PlanHeadsFill` → exit 0 · Ran 11 tests in 6.4s (11 jobs, 16 at a time; slowest: PlanHeads.test_PlanHeadsFill_one_bad_entry_costs_only_its_own_task_and_a_failed_call_keeps_every_gap 1s, PlanHeads.test_PlanHeadsFill_an_L_task_with_a_Risks_gap_is_filled_by_the_one_reply_and_its_Risks_section_is_written 0s, PlanHeads.test_PlanHeadsFill_a_reply_that_keeps_a_TODO_or_too_few_options_writes_nothing_and_keeps_the_gap 0s; cpu 4.8 s) / OK [ran] [tree b664c8cfd6ea] [world c30dcdb9a4] (2026-11-29T15:58:17Z)
- `python3 plugin/tests/run.py test_serve -k PlanHeadsRival` → ✗ exit 1 · Ran 6 tests in 10.7s (6 jobs, 16 at a time; slowest: PlanHeads.test_PlanHeadsRival_open_rival_lines_are_answered_by_the_next_fill_reply_and_the_task_is_freed 1s, PlanHeads.test_PlanHeadsRival_a_read_whose_start_raises_still_reports_the_written_plan 1s, PlanHeads.test_PlanHeadsRival_a_reply_answering_fewer_lines_than_are_open_writes_nothing 0s; cpu 8.4 s) / FAILED (1 classes: test_serve.PlanHeads.test_PlanHeadsRival_a_planned_head_whose_only_gap_is_the_cold_read_starts_it_with_no_fill) (start tree + this task's tests) [ran] [tree b664c8cfd6ea] [world c30dcdb9a4] (2026-11-29T15:58:34Z)
- `python3 plugin/tests/run.py test_serve -k PlanHeadsRival` → exit 0 · Ran 6 tests in 4.3s (6 jobs, 16 at a time; slowest: PlanHeads.test_PlanHeadsRival_a_reply_answering_fewer_lines_than_are_open_writes_nothing 0s, PlanHeads.test_PlanHeadsRival_open_rival_lines_are_answered_by_the_next_fill_reply_and_the_task_is_freed 0s, PlanHeads.test_PlanHeadsRival_a_read_that_cannot_start_says_so 0s; cpu 3.2 s) / OK [ran] [tree b664c8cfd6ea] [world c30dcdb9a4] (2026-11-29T15:58:34Z)
- `python3 plugin/tests/run.py test_serve -k UnlandedShare` → ✗ exit 1 · Ran 7 tests in 14.9s (1 jobs, 16 at a time; slowest: UnlandedShare 4s; cpu 9.5 s) / FAILED (1 classes: test_serve.UnlandedShare) (start tree + this task's tests) [ran] [tree b664c8cfd6ea] [world c30dcdb9a4] (2026-11-29T15:58:58Z)
- `python3 plugin/tests/run.py test_serve -k UnlandedShare` → exit 0 · Ran 7 tests in 6.2s (1 jobs, 16 at a time; slowest: UnlandedShare 5s; cpu 4.6 s) / OK [ran] [tree b664c8cfd6ea] [world c30dcdb9a4] (2026-11-29T15:58:58Z)
- (step 1) `python3 plugin/tests/run.py test_serve -k UnlandedShare` → exit 0 · Ran 7 tests in 6.5s (1 jobs, 16 at a time; slowest: UnlandedShare 5s; cpu 4.7 s) / OK [ran] [tree b664c8cfd6ea] [world c30dcdb9a4] (2026-11-29T15:59:28Z)
- (step 2) `python3 plugin/tests/run.py test_serve -k PlanHeads` → exit 0 · Ran 34 tests in 10.7s (34 jobs, 16 at a time; slowest: PlanHeads.test_PlanHeadsRun_a_free_slot_pass_makes_one_planning_call_for_all_its_heads 4s, PlanHeads.test_PlanHeadsRun_a_task_the_reply_leaves_out_waits_out_the_run_and_the_rest_run 4s, PlanHeads.test_PlanHeadsBacklog_a_free_slot_with_no_head_plans_the_unscoped_backlog_up_to_its_slots_and_PLAN_MANY_MAX 1s; cpu 20.9 s; waited 9 s of 11 s wall for a slot (83%), 79 s summed over jobs) / OK [ran] [tree b664c8cfd6ea] [world c30dcdb9a4] (2026-11-29T15:59:40Z)
- (step 3) `python3 plugin/tests/run.py test_serve test_run_slots test_parallel` → exit 0 · Ran 152 tests in 87.6s (133 jobs, 16 at a time; slowest: Parallel.test_no_new_lane_while_the_unmerged_ones_are_at_the_cap 17s, Parallel.test_a_task_on_the_same_files_waits_for_the_pending_merge 12s, Parallel.test_a_pool_starts_the_next_task_as_soon_as_any_lane_ends 11s; cpu 209.9 s; waited 62 s of 88 s wall for a slot (71%), 656 s summed over jobs); 133 more green in the cache / OK [ran] [tree b664c8cfd6ea] [world c30dcdb9a4] (2026-11-29T16:01:09Z)
- (step 3) `python3 plugin/tests/run.py test_serve test_run_slots test_parallel` → exit 0 · Ran 165 tests in 271.8s (137 jobs, 16 at a time; slowest: Parallel.test_no_new_lane_while_the_unmerged_ones_are_at_the_cap 17s, Parallel.test_a_dependent_waits_for_the_merge_not_just_the_session 11s, Parallel.test_a_pool_starts_the_next_task_as_soon_as_any_lane_ends 11s; cpu 214.9 s; waited 252 s of 272 s wall for a slot (93%), 3343 s summed over jobs; left free slots to others: a priority run 54 s of 272 s wall); 121 more green in the cache / OK [ran] [tree b066f613ef1d] [world c30dcdb9a4] (2026-11-29T16:13:46Z)
- (step 2) `python3 plugin/tests/run.py test_serve -k PlanHeads` → exit 0 · Ran 35 tests in 24.4s (35 jobs, 16 at a time; slowest: PlanHeads.test_PlanHeadsRun_a_task_the_reply_leaves_out_waits_out_the_run_and_the_rest_run 4s, PlanHeads.test_PlanHeadsRun_a_free_slot_pass_makes_one_planning_call_for_all_its_heads 3s, PlanHeads.test_PlanHeadsBacklog_a_free_slot_with_no_head_plans_the_unscoped_backlog_up_to_its_slots_and_PLAN_MANY_MAX 2s; cpu 21.8 s; waited 23 s of 24 s wall for a slot (92%), 288 s summed over jobs) / OK [ran] [tree b066f613ef1d] [world c30dcdb9a4] (2026-11-29T16:14:11Z)
- (audit intent) `re-read the 4 starvation causes against the diff at 5bb7d6946c: verify forms named in both prompts, loose dissent normalised, cold read retried for rival-only heads, big shared files batch past passed heads` → all four causes addressed with a red-then-green test each; review fixes keep the intent [tree b066f613ef1d] (2026-11-29T16:14:21Z)
- (audit adversary) `fm-reviewer adversary pass on 37fb65ca5c, then its 3 findings fixed test-first in 5bb7d6946c: both-verb dissent refused, cmd_for_log redaction, PLAN_RETRY backoff on cold-read restarts` → HIGH (adopt-or-reject written as adopted) fixed and pinned by 5 negative cases; LOW redaction now via cmd_for_log with a -u user:pw test; MEDIUM paid respawn loop bounded to one per PLAN_RETRY [tree b066f613ef1d] (2026-11-29T16:14:22Z)
- (audit edge) `edge cases: empty/echoed template dissent, a reason that names the verb, start refused (False) retried next pass, lost start retried after PLAN_RETRY, passed holders at SHARE_LANES still hold` → each pinned by a test; test_serve test_run_slots test_parallel 165 OK, test_evidence_quality OK [tree b066f613ef1d] (2026-11-29T16:14:22Z)
- (audit intent) `diff at 5bb7d6946c read against the four causes` → all four addressed, tests red then green [tree b066f613ef1d] (2026-11-29T16:14:29Z)
- (audit adversary) `reviewer findings fixed test-first` → HIGH/LOW/MEDIUM fixed and pinned [tree b066f613ef1d] (2026-11-29T16:14:30Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k PlanHeadsFill` → exit 0 · Ran 11 tests in 2.9s (11 jobs, 16 at a time; slowest: PlanHeads.test_PlanHeadsFill_the_fill_and_scope_prompts_name_the_repos_own_verify_forms 1s, PlanHeads.test_PlanHeadsFill_a_loosely_worded_dissent_answer_is_written_in_its_plain_form 1s, PlanHeads.test_PlanHeadsFill_an_L_task_with_a_Risks_gap_is_filled_by_the_one_reply_and_its_Risks_section_is_written 1s; cpu 5.5 s) / OK [ran] [tree fb23997ea2f7] [world c30dcdb9a4] (2026-11-29T16:44:21Z)
- (ac 2) `python3 plugin/tests/run.py test_serve -k PlanHeadsRival` → exit 0 · Ran 7 tests in 2.1s (7 jobs, 16 at a time; slowest: PlanHeads.test_PlanHeadsRival_open_rival_lines_are_answered_by_the_next_fill_reply_and_the_task_is_freed 1s, PlanHeads.test_PlanHeadsRival_a_fill_whose_only_leftover_is_the_cold_rival_read_writes_the_plan_and_starts_the_read 1s, PlanHeads.test_PlanHeadsRival_a_read_that_cannot_start_says_so 1s; cpu 3.8 s) / OK [ran] [tree fb23997ea2f7] [world c30dcdb9a4] (2026-11-29T16:44:21Z)
- (ac 3) `python3 plugin/tests/run.py test_serve -k UnlandedShare` → exit 0 · Ran 7 tests in 2.6s (7 jobs, 16 at a time; slowest: UnlandedShare.test_a_share_tally_names_the_held_tasks_the_picks_would_refuse 1s, UnlandedShare.test_a_big_file_is_shared_by_up_to_share_lanes_and_the_next_task_on_it_waits 1s, UnlandedShare.test_passed_holders_that_fill_share_lanes_still_hold_the_big_file 1s; cpu 5.9 s) / OK [ran] [tree fb23997ea2f7] [world c30dcdb9a4] (2026-11-29T16:44:21Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 5bb7d6946c)` → as recorded before the merge, after lane tip 5bb7d6946c [tree fb23997ea2f7] (2026-11-29T16:44:21Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 5bb7d6946c)` → as recorded before the merge, after lane tip 5bb7d6946c [tree fb23997ea2f7] (2026-11-29T16:44:21Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 5bb7d6946c)` → as recorded before the merge, after lane tip 5bb7d6946c [tree fb23997ea2f7] (2026-11-29T16:44:21Z)
## Log
- 2026-11-29T15:23:28Z created
- 2026-11-29T15:23:35Z lane: ~/.claude/foreman.lanes/T-8057 on foreman/T-8057
- 2026-11-29T16:43:46Z merged foreman/T-8057 in merge train
- 2026-11-29T16:44:26Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-29T16:44:32Z done
- 2026-11-29T16:44:32Z land: close commit pending
- 2026-11-29T16:53:13Z committed f97fe0b015 (1 file)
- 2026-11-29T16:53:16Z land: close committed
- 2026-11-29T16:53:16Z lane removed: ~/.claude/foreman.lanes/T-8057
## Follow-ups captured
## Why not caught
none: not given by the lane's builder (drafted by the land; no catch-it-earlier follow-up is filed)
## Lessons
- none: not given by the lane's builder (drafted by the land; its code is on trunk)
## Files touched
- plugin/lib/sampo/serve.py
- plugin/tests/test_serve.py
