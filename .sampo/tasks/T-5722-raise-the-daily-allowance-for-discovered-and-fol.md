---
id: T-5722
type: FIX
tier: S
status: done
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-22T07:02:13Z
updated: 2026-11-22T08:05:21Z
builder_model: haiku
base: 91d6c91699e50cc4dc1a9b07e3f2feea4774b8a8
base_tree: 0ab6f6078ba0d104f4f3b22bacfc5291b4bbeabd
predict_minutes: 29
predict_attempts: 1
plan0_at: 2026-11-22T07:02:51Z
plan0_scope: []
builder_returned: 2026-11-22T07:10:12Z
reviewed_tip: 86d5d60590212304de9c1c899928a2a43c2d1244
accepted_at: 1795331472.7
lane_stop: merged 2026-11-22T08:00:13Z
verified: strong
---
# Raise the daily allowance for discovered and followup captures; a trigger budget the user sets can raise it as well as cap it
## Raw request
> Raise the daily allowance for discovered and followup captures; a trigger budget the user sets can raise it as well as cap it
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] allowance() returns 40 for a clean discovered record, and a user budget of 60 raises it to 60 — verify with `python3 plugin/tests/run.py test_discovered_fold`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] In plugin/lib/sampo/triggers.py set DAILY_MAX = 40 and make allowance() and the matching line near :779 use a user-set budget as the allowance both ways (budget wins when set), with a test for the raise and the cap
## Resume here
## Docs impact
none: no doc states the allowance number; the triggers.py docstrings and header comment carry the rule
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_discovered_fold` → ✗ exit 1 · Ran 41 tests in 54.8s (41 jobs, 16 at a time; slowest: Fold.test_a_hosts_follow_ups_must_each_be_settled_before_it_closes 1s, Fold.test_every_way_a_host_is_closed_unread_files_its_items_as_captures 1s, Fold.test_a_followup_item_is_appended_folded_and_held_like_a_discovered_one 1s; cpu 17.2 s; waited 46 s of 55 s wall for a slot (84%), 333 s summed over jobs) / FAILED (1 classes: test_discovered_fold.Fold.test_items_over_the_allowance_are_held_shown_and_filed_best_first_next_day) [ran] [tree 85de5b9e3e7d] [world c30dcdb9a4] (2026-11-22T07:06:18Z)
- (step 1) `python3 plugin/tests/run.py test_discovered_fold` → exit 0 · Ran 41 tests in 53.3s (41 jobs, 16 at a time; slowest: Fold.test_every_way_a_host_is_closed_unread_files_its_items_as_captures 1s, Fold.test_a_hosts_follow_ups_must_each_be_settled_before_it_closes 1s, Fold.test_the_state_line_counts_what_was_folded_appended_and_held_today 1s; cpu 22.0 s; waited 41 s of 53 s wall for a slot (77%), 523 s summed over jobs) / OK [ran] [tree 3f4015e14d38] [world c30dcdb9a4] (2026-11-22T07:07:28Z)
- (step 1) `python3 plugin/tests/run.py test_triggers` → exit 0 · Ran 20 tests in 29.8s (5 jobs, 16 at a time; slowest: Triggers 4s, TriggerTable 1s, TriggersTool 1s; cpu 11.8 s; waited 9 s of 30 s wall for a slot (29%), 17 s summed over jobs) / OK [ran] [tree 3f4015e14d38] [world c30dcdb9a4] (2026-11-22T07:08:02Z)
- (ac 1) `python3 plugin/tests/run.py test_discovered_fold` → exit 0 · Ran 0 tests in 6.6s (0 jobs, 16 at a time; slowest: ; cpu 5.3 s); 41 more green in the cache / OK [ran] [tree 3f4015e14d38] [world c30dcdb9a4] (2026-11-22T07:08:22Z)
- `python3 plugin/tests/run.py test_discovered_fold` → ✗ exit 1 · Ran 41 tests in 29.2s (41 jobs, 16 at a time; slowest: Fold.test_a_hosts_follow_ups_must_each_be_settled_before_it_closes 1s, Fold.test_an_item_naming … y_way_a_host_is_closed_unread_files_its_items_as_captures 1s; cpu 21.1 s; waited 14 s of 29 s wall for a slot (50%), 131 s summed over jobs) / FAILED (3 classes: test_discovered_fold.Fold.test_the_replay_allows_the_budget_the_user_sets_both_ways, test_discovered_fold.Fold.test_a_clean_record_allows_forty_and_a_budget_the_user_sets_raises_it_to_sixty, test_discovered_fold.Fold.test_a_budget_the_user_sets_wins_over_a_learned_allowance_both_ways) (start tree + this task's tests) [ran] [tree 3f4015e14d38] [world c30dcdb9a4] (2026-11-22T07:09:09Z)
- `python3 plugin/tests/run.py test_discovered_fold` → exit 0 · Ran 0 tests in 9.9s (0 jobs, 16 at a time; slowest: ; cpu 5.5 s); 41 more green in the cache / OK [ran] [tree 3f4015e14d38] [world c30dcdb9a4] (2026-11-22T07:09:09Z)
- (step 1) `python3 plugin/tests/run.py test_discovered_fold` → exit 0 · Ran 41 tests in 27.8s (41 jobs, 16 at a time; slowest: Fold.test_every_way_a_host_is_closed_unread_files_its_items_as_captures 1s, Fold.test_the_state_line_counts_what_was_folded_appended_and_held_today 1s, Fold.test_a_hosts_follow_ups_must_each_be_settled_before_it_closes 1s; cpu 21.2 s; waited 15 s of 28 s wall for a slot (53%), 133 s summed over jobs) / OK [ran] [tree bff582e20b51] [world c30dcdb9a4] (2026-11-22T07:09:54Z)
- (audit intent) `read diff against criteria` → DAILY_MAX 40; a user budget replaces the learned allowance both ways, in allowance() and the replay [tree bff582e20b51] (2026-11-22T07:11:10Z)
- (audit edge) `checked tests and prove` → raise, cap and override tests; prove: fails without, passes with [tree bff582e20b51] (2026-11-22T07:11:11Z)
- (ac 1) `python3 plugin/tests/run.py test_discovered_fold` → exit 0 · Ran 41 tests in 7.6s (41 jobs, 16 at a time; slowest: Fold.test_every_way_a_host_is_closed_unread_files_its_items_as_captures 1s, Fold.test_a_hosts_follow_ups_must_each_be_settled_before_it_closes 1s, Fold.test_a_dropped_or_deferred_host_files_its_appended_items_as_captures 0s; cpu 16.0 s) / OK [ran] [tree c5839733c9ea] [world c30dcdb9a4] (2026-11-22T08:04:57Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 86d5d6059)` → as recorded before the merge, after lane tip 86d5d6059 [tree c5839733c9ea] (2026-11-22T08:04:57Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 86d5d6059)` → as recorded before the merge, after lane tip 86d5d6059 [tree c5839733c9ea] (2026-11-22T08:04:57Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 86d5d6059)` → as recorded before the merge, after lane tip 86d5d6059 [tree c5839733c9ea] (2026-11-22T08:04:57Z)
## Log
- 2026-11-22T07:02:13Z created
- 2026-11-22T07:02:24Z set priority=urgent
- 2026-11-22T07:02:27Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5722.builder.md
- 2026-11-22T07:02:51Z focused
- 2026-11-22T07:02:51Z predicted from its closes: 29 min, 1 attempt(s)
- 2026-11-22T07:10:12Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-22T08:00:13Z merged worktree-agent-a1913cc3c548ea70c in merge train
- 2026-11-22T08:05:04Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T08:05:10Z done
- 2026-11-22T08:05:10Z land: close commit pending
- 2026-11-22T08:05:19Z committed 028fc1072 (1 file)
- 2026-11-22T08:05:20Z land: close committed
- 2026-11-22T08:05:21Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a1913cc3c548ea70c
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4743 [FIX M, done, 1 steps] The 'discovered' trigger floods a project's inbox: in kith 335 filed, 179 still open, 61… — lesson: a filing rule that keys on type splits …
- research T-4743-review: return to builder
- T-5480 [PERFORMANCE M, planned, 4 steps] The queue stops growing as fast as it shrinks: a low review finding or follow-up is…
- decision 2026-10-31: Raise the fm budget daily cap (now $40/day, $35 per command) so Genesis cold reads and exam arms can run today? It resets at local midnight otherwis…
- similar past tasks were M: consider --tier M
- the similar finished task took 1 steps
## Close fields
CHANGELOG: Discovered and followup captures file up to 40 a day on a clean record (was 12), and a budget the user sets is their allowance, raising it or capping it (T-5722).
TITLE: Raise the discovered and followup daily allowance to 40; a user budget raises or caps it (T-5722)
LESSON: A user's override that can only lower a learned default is a ceiling, not a setting: let the explicit value replace the default both ways, and test both directions.
NUMBERS: clean-record daily allowance for discovered captures: 12 → 40 (allowance() in test_discovered_fold)
DOCS: none: no doc states the allowance number; the triggers.py docstrings and header comment carry the rule
## Measurements
clean-record daily allowance for discovered captures: 12 → 40 (allowance() in test_discovered_fold)
## Lessons
- A user's override that can only lower a learned default is a ceiling, not a setting: let the explicit value replace the default both ways, and test both directions.
## Plan gaps
- failed first: step 1 In plugin/lib/sampo/triggers.py set DAILY_MAX = 40 and make allowance() and the matching line near …
## Files touched
- plugin/tests/test_discovered_fold.py
- plugin/lib/sampo/triggers.py
