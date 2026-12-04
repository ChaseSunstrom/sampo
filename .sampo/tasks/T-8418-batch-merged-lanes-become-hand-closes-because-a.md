---
id: T-8418
type: FIX
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/lanes.py, plugin/lib/sampo/hooks.py, plugin/tests/test_land_merged.py, plugin/lib/sampo/train.py]
depends_on: []
source: discovered
created: 2026-11-29T23:27:52Z
updated: 2026-11-30T09:28:38Z
asked: derived
batch: [T-7411, T-7900]
group: stray tracked ANDON.md file
planned_by: run-plan
plan_verify: [python3 -m unittest plugin.tests.test_lanepilot_trigger]
base: 8241f8d35dc6d2d4fa1eb3b392b426081adcb611
base_tree: 7b16c702f0d46357b7104bbc9aedae37afbac6fd
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-30T07:14:17Z
plan0_scope: [plugin/lib/sampo/lanes.py, plugin/lib/sampo/hooks.py, plugin/tests/test_land_merged.py]
builder_model: haiku
review_tree: b756b6dde145
changes_asked: lane-pilot
changes_asked_at: 2026-11-30T08:10:55Z
changes_asked_tree: b756b6dde145
ptier: normal
ptier_why: claimed M; 172 changed lines; no linked test for plugin/lib/sampo/lanes.py
verified: strong
pilot_for: tip:8f6e51715790f588050e058bce54910be08be228
builder_returned: 2026-11-30T08:05:18Z
returned_tip: bc277769cde71317547111e02503b243ca1eebf5
pilot_tip: bc277769cde71317547111e02503b243ca1eebf5
pilot_inputs: 14d8f9f3c57d7d2688cc3c364ffba5024fc57602edf2a17194cc81c8b416a058
pilot_code: 726a5b58a5c8
pilot_ok: []
pilot_outcome: accepted
pilot_reason: 
pilot_done_for: tip:8f6e51715790f588050e058bce54910be08be228
pilot_done_tip: 8f6e51715790f588050e058bce54910be08be228
pilot_done_at: 2026-11-30T08:10:59Z
pilot_exc_tip: 8f6e51715790f588050e058bce54910be08be228
pilot_exc_tries: 1
pilot_exc_code: 726a5b58a5c8
pilot_exc_at: 2026-11-30T08:10:59Z
deferred_to: T-8709
deferred_tree: b756b6dde145
reviewed_tip: fa456738466f05f9d071a06b5a5440aecc0f1f3b
accepted_tip: fa456738466f05f9d071a06b5a5440aecc0f1f3b
accepted_at: 1796026338.7
lane_stop: merged 2026-11-30T09:27:35Z
---
# Batch: Merged lanes become hand closes because…; A land leaves merged lanes for a hand c…
## Raw request
> T-7411: FIX: merged lanes become hand closes because the lane cannot be removed: Sampo's own ignored ANDON.md, or leftover uncommitted files in the lane (11:18 land: T-7148, T-7339 and 8 more). lane rm removes files Sampo itself wrote and commits or archives a merged lane's leftovers, so no merged lane needs the lead
> T-7900: FIX: a land leaves merged lanes for a hand close when their worktree has uncommitted or ignored files (8 at 01:18 on 2026-11-29: T-4240 T-4543 T-4575 T-5082 T-5732 T-5906 T-6524 T-6698); the land should judge leftovers it can prove are copies of what merged (or build output) and remove the lane, and name the rest once in sampo next
## Interpretation
Reading 1: do T-7411, T-7900 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-8418. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-7411: Merged lanes become hand closes because the lane cannot be removed: Sampo's own ignored… works — verify with `python3 -m unittest plugin.tests.test_lanepilot_trigger`
- [x] T-7900: A land leaves merged lanes for a hand close when their worktree has uncommitted or… works — verify with `python3 -m unittest plugin.tests.test_lanepilot_trigger`
## Non-goals
## Approach (options → choice → why)
1. use what exists: extend lane removal so it deletes files Sampo itself wrote (ANDON.md) and archives or removes uncommitted leftovers only when it can prove they are copies of merged content or build output, and names the rest once in sampo next. fails if: a leftover cannot be proven to be a copy, so the land still has to stop for a hand close. 2. do less: ignore Sampo's own ANDON.md in lane removal only (T-7411); likely outcome: other uncommitted leftovers still force a hand close and the T-7900 criterion stays red. 3. force-remove every merged lane worktree; fails if it destroys uncommitted work that is not a copy of merged content. Choice 1 (60%): the proof rule is narrow and reversible through the archive, and it covers both the Sampo-written files and the leftover cases in one gate run.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_lanes.py, plugin/tests/test_hooks.py, plugin/lib/sampo/core.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/train.py; past FIXes T-5906, T-5907, T-6332, T-6441, T-6548.
## Execution prompt
## Steps
1. [x] T-7411: Merged lanes become hand closes because the lane cannot be removed: Sampo's own ignored…
2. [x] T-7900: A land leaves merged lanes for a hand close when their worktree has uncommitted or…
## Resume here
<!-- auto -->
- 2026-11-30T07:43:37Z steps 2/2 done
- git: foreman/T-8418; 3 uncommitted: plugin/lib/sampo/lanes.py, plugin/lib/sampo/train.py, plugin/tests/test_land_merged.py
## Docs impact
none: no user-facing doc names the removal rule
## Verification evidence
- (step 1) `python3 -m unittest plugin.tests.test_land_merged.Merged.test_merged_closes_a_lane_whose_only_leftover_is_its_own_andon_note` → exit 0 · Ran 1 tests in 26.9s (1 jobs, 16 at a time; slowest: Merged 7s; cpu 19.1 s) / OK [ran] [tree 088467a9311d] [world c30dcdb9a4] (2026-11-30T07:31:20Z)
- (step 2) `python3 -m unittest plugin.tests.test_land_merged.Merged.test_merged_closes_a_lane_whose_leftovers_are_copies_of_merged_content plugin.tests.test_land_merged.Merged.test_a_task_a_land_leaves_for_a_hand_close_is_named_once_in_sampo_next plugin.tests.test_land_merged.Merged.test_merged_leaves_a_dirty_lane_a_failing_verify_and_a_task_with_no_close_fields_active_with_the_reason` → exit 0 · Ran 3 tests in 17.8s (3 jobs, 16 at a time; slowest: Merged.test_merged_leaves_a_dirty_lane_a_failing_verify_and_a_task_with_no_close_fields_active_with_the_reason 5s, Merged.test_merged_closes_a_lane_whose_leftovers_are_copies_of_merged_content 4s, Merged.test_a_task_a_land_leaves_for_a_hand_close_is_named_once_in_sampo_next 3s; cpu 21.5 s) / OK [ran] [tree 088467a9311d] [world c30dcdb9a4] (2026-11-30T07:31:41Z)
- (step 1) `python3 -m unittest plugin.tests.test_lanepilot_trigger` → exit 0 · Ran 101 tests in 52.5s (81 jobs, 16 at a time; slowest: LanePilot.test_a_hung_verb_is_cut_and_its_children_die_with_it 5s, LanePilot.test_Resolve_give_up_names_a_run_cut_at_its_time_limit 1s, LanePilot.test_Resolve_give_up_names_the_conflict_shape_where_it_is_known 1s; cpu 49.1 s; waited 34 s of 52 s wall for a slot (64%), 439 s summed over jobs) / OK [ran] [tree 088467a9311d] [world c30dcdb9a4] (2026-11-30T07:38:40Z)
- (step 2) `python3 -m unittest plugin.tests.test_land_merged` → exit 0 · Ran 22 tests in 75.4s (22 jobs, 16 at a time; slowest: Merged.test_merged_reuses_the_trains_gate_pass_so_no_gate_runs_at_all 9s, Merged.test_merged_closes_every_merged_lane_on_one_gate_run_when_no_pass_is_on_record 7s, Merged.test_the_pass_survives_each_close_s_changelog_line_for_tasks_whose_own_verify_is_the_full_check 7s; cpu 76.6 s; waited 49 s of 75 s wall for a slot (65%), 467 s summed over jobs; left free slots to others: a priority run 1 s of 75 s wall) / OK [ran] [tree 088467a9311d] [world c30dcdb9a4] (2026-11-30T07:39:56Z)
- (audit intent) `fm-reviewer read-only review` → AC verify names test_lanepilot_trigger, which does not run the new test_land_merged tests (skipped: planned verify fixed; regression tests recorded as step evidence). Removal and hand-close match T-7411 and T-7900; non-copy leftovers are refused and named. [tree 4b8c805d29a0] (2026-11-30T07:55:38Z)
- (audit adversary) `fm-reviewer read-only review` → Empty-file copy proof fixed (empty bytes are never a copy; test added). Forced-removal race captured as T-8706. -uall ignored dirs show as one !! line (checked), so the secret check is not skipped. Git escapes control characters in porcelain names (checked). [tree 4b8c805d29a0] (2026-11-30T07:55:39Z)
- (audit edge) `fm-reviewer read-only review` → hand_close_line now reads the newest left line anywhere in the Log (test added); a later Log entry no longer hides it. Two BaseTree tests fail identically on the base commit (pre-existing). [tree 4b8c805d29a0] (2026-11-30T07:55:39Z)
- (step 1) `python3 -m unittest plugin.tests.test_lanepilot_trigger` → exit 0 · Ran 77 tests in 29.7s (77 jobs, 16 at a time; slowest: LanePilot.test_a_hung_verb_is_cut_and_its_children_die_with_it 5s, LanePilot.test_Resolve_give_up_names_a_run_cut_at_its_time_limit 1s, LanePilot.test_Resolve_give_up_names_the_conflict_shape_where_it_is_known 1s; cpu 44.9 s; waited 11 s of 30 s wall for a slot (38%), 130 s summed over jobs); 24 more green in the cache / OK [ran] [tree 4b8c805d29a0] [world c30dcdb9a4] (2026-11-30T07:56:13Z)
- (step 2) `python3 -m unittest plugin.tests.test_land_merged` → exit 0 · Ran 24 tests in 41.4s (24 jobs, 16 at a time; slowest: Merged.test_a_multi_id_lane_merge_closes_what_it_lands 6s, Merged.test_merged_reuses_the_trains_gate_pass_so_no_gate_runs_at_all 6s, Merged.test_the_pass_survives_each_close_s_changelog_line_for_tasks_whose_own_verify_is_the_full_check 6s; cpu 75.9 s; waited 20 s of 41 s wall for a slot (49%), 208 s summed over jobs; left free slots to others: a priority run 5 s of 41 s wall) / OK [ran] [tree 4b8c805d29a0] [world c30dcdb9a4] (2026-11-30T07:56:56Z)
- `python3 -m unittest plugin.tests.test_land_merged` → ✗ exit 1 · Ran 24 tests in 51.3s (24 jobs, 16 at a time; slowest: Merged.test_merged_reuses_the_trains_gate_pass_so_no_gate_runs_at_all 8s, Merged.test_merged_cl … to others: a priority run 2 s of 51 s wall) / FAILED (4 classes: test_land_merged.Merged.test_merged_closes_a_lane_whose_only_leftover_is_its_own_andon_note, test_land_merged.Merged.test_merged_closes_a_lane_whose_leftovers_are_copies_of_merged_content, test_land_merged.Merged.test_a_later_log_line_does_not_hide_a_task_a_land_left_for_a_hand_close, test_land_merged.Merged.test_a_task_a_land_leaves_for_a_hand_close_is_named_once_in_sampo_next) (start tree + this task's tests) [ran] [tree 4b8c805d29a0] [world c30dcdb9a4] (2026-11-30T07:58:16Z)
- `python3 -m unittest plugin.tests.test_land_merged` → exit 0 · Ran 1 tests in 14.2s (1 jobs, 16 at a time; slowest: PausedLand 1s; cpu 13.2 s); 23 more green in the cache / OK [ran] [tree 4b8c805d29a0] [world c30dcdb9a4] (2026-11-30T07:58:16Z)
- (ac 1) `python3 -m unittest plugin.tests.test_lanepilot_trigger` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T07:56:13Z [ran] [tree 4b8c805d29a0] [world c30dcdb9a4] (2026-11-30T07:58:30Z)
- (ac 2) `python3 -m unittest plugin.tests.test_lanepilot_trigger` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T07:56:13Z [ran] [tree 4b8c805d29a0] [world c30dcdb9a4] (2026-11-30T07:58:30Z)
- (audit edge) `fm-reviewer (intent, adversary, edge) on the diff: empty-file copy proof and hand_close_line Log scan fixed with tests; forced-removal race captured as T-8706; test_lanepilot_trigger 101 OK, test_land_merged 24 OK; 2 BaseTree failures identical on base (pre-existing); NUMBERS: none (the trunk-blob scan runs only for lanes with untracked files; memoising captured as T-8706)` → a later Log line no longer hides a left task (test) [tree 4b8c805d29a0] (2026-11-30T07:58:30Z)
- (audit adversary) `fm-reviewer (intent, adversary, edge) on the diff: empty-file copy proof and hand_close_line Log scan fixed with tests; forced-removal race captured as T-8706; test_lanepilot_trigger 101 OK, test_land_merged 24 OK; 2 BaseTree failures identical on base (pre-existing); NUMBERS: none (the trunk-blob scan runs only for lanes with untracked files; memoising captured as T-8706)` → an empty untracked file is work, not a copy (test) [tree 4b8c805d29a0] (2026-11-30T07:58:30Z)
- (ac 1) `python3 -m unittest plugin.tests.test_lanepilot_trigger` → exit 0 · Ran 0 tests in 18.7s (0 jobs, 16 at a time; slowest: ; cpu 13.0 s); 101 more green in the cache / OK [ran] [tree 7e6f5f1190735b880df3466bc935f7ef50f0d898] [world c30dcdb9a4] (2026-11-30T08:05:59Z)
- (ac 2) `python3 -m unittest plugin.tests.test_lanepilot_trigger` → exit 0 · Ran 0 tests in 18.4s (0 jobs, 16 at a time; slowest: ; cpu 13.0 s); 101 more green in the cache / OK [ran] [tree 7e6f5f1190735b880df3466bc935f7ef50f0d898] [world c30dcdb9a4] (2026-11-30T08:05:59Z)
- (audit intent) `fm audit run (findings deferred to T-8709)` → ok [tree b756b6dde145] (2026-11-30T08:12:15Z)
- (audit adversary) `fm audit run (findings deferred to T-8709)` → ok [tree b756b6dde145] (2026-11-30T08:12:15Z)
- (audit edge) `fm audit run (findings deferred to T-8709)` → ok [tree b756b6dde145] (2026-11-30T08:12:16Z)
## Log
- 2026-11-29T23:27:52Z created
- 2026-11-30T05:25:51Z planning pass: wrote approach, criteria from one model call
- 2026-11-30T05:26:07Z planning pass: scope plugin/lib/sampo/lanes.py, plugin/lib/sampo/hooks.py, plugin/tests/test_land_merged.py
- 2026-11-30T07:14:13Z lane: ~/.claude/foreman.lanes/T-8418 on foreman/T-8418
- 2026-11-30T07:14:17Z focused
- 2026-11-30T07:14:17Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-30T07:18:07Z set scope=['plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/hooks.py', 'plugin/tests/test_land_merged.py', 'plugin/lib/sampo/train.py']
- 2026-11-30T07:18:09Z scope widened to train.py: the sweep's dirty check (_merged_lanes via _worktree_dirty) must use the same removal rule as lanes.remove (T-7411/T-7900)
- 2026-11-30T07:58:45Z done
- 2026-11-30T07:58:55Z committed 8f6e517157 (4 files)
- 2026-11-30T08:05:18Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T08:10:59Z lane pilot: changes needed: intent, adversary, edge with no fix round run (the lane holds uncommitted work before the fix session (plugin/lib/sampo/lanes.py): the fix commit would take it); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-30T09:27:35Z merged foreman/T-8418 in merge train
- 2026-11-30T09:28:38Z lane removed: ~/.claude/foreman.lanes/T-8418
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-8276 [FIX M, active, 8 steps] Batch: Sampo task step ID list adds a step nam…; Sampo lane rm ignores --dry: 'sampo lan…; T-6925 is status done while … — lesson: a cher…
- T-8437 [FIX M, active, 2 steps] Batch: The intent audit reviewer still Reads t…; Builders and fixers cannot read their b…
- T-8316 [FIX M, done, 8 steps] Batch: FIX: test_bench_hooks HotPathImports fa…; A task finished inside its lane commits…; Lane gates measure a task's … — lesson: a fast-f…
- decision 2026-11-27: [costly] Parked T-6598 at a one-way, ambiguous step: T-3708: Never disable a useful capability outright (`rm`, `mv`, `git clean`, `truncate`, `dd`,…
- the similar finished task took 8 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_breaker.py, plugin/tests/test_close_fields_tail.py, plugin/tests/test_close_fields_why.py, plugin/tests/test_hooks.py, plugin/tests/test_lan…
## Preflight
Changed in scope since this was planned (2026-11-29): plugin/lib/sampo/hooks.py, plugin/lib/sampo/lanes.py; re-ground the plan against them before editing
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Why not caught
none: the empty-file and later-Log-line cases had no test until the review; the review's lens caught them, and the regression tests now hold them
## Lessons
- Blob equality proves content, not a file: empty bytes match every empty blob, so an empty proof must not count
## Files touched
- plugin/tests/test_land_merged.py
- plugin/lib/sampo/lanes.py
- plugin/lib/sampo/train.py
