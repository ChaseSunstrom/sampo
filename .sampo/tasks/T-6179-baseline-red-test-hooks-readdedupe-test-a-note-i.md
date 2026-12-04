---
id: T-6179
type: FIX
tier: S
status: done
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-23T04:41:42Z
updated: 2026-11-23T05:04:21Z
asked: derived
builder_model: haiku
base: 93934217fb428e1a70f62425a98727a1437fb2d0
base_tree: e0295f67d5ab1ebc8b4d517dd2b28cecdd63800a
predict_minutes: 18
predict_attempts: 1
plan0_at: 2026-11-23T04:42:36Z
plan0_scope: []
builder_returned: 2026-11-23T04:45:44Z
pilot_for: 2026-11-23T04:45:44Z
pilot_done_for: 2026-11-23T04:45:44Z
pilot_done_tip: b67a7e87e9ea0d341d9c0cfeddf53c9dd9791756
pilot_outcome: exception
reviewed_tip: b67a7e87e9ea0d341d9c0cfeddf53c9dd9791756
ptier: trivial
ptier_why: tests only
accepted_tip: b67a7e87e9ea0d341d9c0cfeddf53c9dd9791756
accepted_at: 1795409159.3
lane_stop: merged 2026-11-23T04:57:01Z
verified: strong
---
# Baseline red: test_hooks.ReadDedupe.test_a_note_is_not_kept_for_a_read_the_outline_first_rule_refused fails on trunk
## Raw request
> Baseline red: test_hooks.ReadDedupe.test_a_note_is_not_kept_for_a_read_the_outline_first_rule_refused fails on trunk
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] the ReadDedupe class is green on trunk, with the culprit commit named in the close — verify with `python3 plugin/tests/run.py test_hooks -k ReadDedupe`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] find the culprit (git log -S on the outline-first rule and ReadDedupe since 2026-11-21), fix the code or the stale test
## Resume here
## Docs impact
none: no documentation names the ask-again pass-through
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_hooks -k ReadDedupe` → ✗ exit 1 · Ran 21 tests in 24.0s (21 jobs, 16 at a time; slowest: ReadDedupe.test_the_store_holds_no_more_than_a_few_files_text_and_survives_garbage 2s, ReadDedupe.test_a_compaction_clears_the_session_and_a_subagents_own_does_its_own 1s, ReadDedupe.test_the_off_switch_answers_every_repeat_whole_and_keeps_nothing 1s; cpu 11.2 s; waited 17 s of 24 s wall for a slot (72%), 139 s summed over jobs; left free slots to others: a priority run 2 s of 24 s wall) / FAILED (1 classes: test_hooks.ReadDedupe.test_a_note_is_not_kept_for_a_read_the_outline_first_rule_refused) [ran] [tree 3ed8c7688949] [world c30dcdb9a4] (2026-11-23T04:43:08Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k ReadDedupe` → exit 0 · Ran 21 tests in 7.9s (21 jobs, 16 at a time; slowest: ReadDedupe.test_the_store_holds_no_more_than_a_few_files_text_and_survives_garbage 2s, ReadDedupe.test_a_compaction_clears_the_session_and_a_subagents_own_does_its_own 1s, ReadDedupe.test_another_agent_and_another_session_get_a_full_read 1s; cpu 7.3 s; waited 6 s of 8 s wall for a slot (70%), 55 s summed over jobs) / OK [ran] [tree 5db5e20df8bc] [world c30dcdb9a4] (2026-11-23T04:43:45Z)
- (step 1) `python3 plugin/tests/run.py test_hooks -k ReadDedupe` → exit 0 · Ran 21 tests in 7.9s (21 jobs, 16 at a time; slowest: ReadDedupe.test_the_store_holds_no_more_than_a_few_files_text_and_survives_garbage 2s, ReadDedupe.test_a_compaction_clears_the_session_and_a_subagents_own_does_its_own 1s, ReadDedupe.test_another_agent_and_another_session_get_a_full_read 1s; cpu 7.3 s; waited 6 s of 8 s wall for a slot (70%), 55 s summed over jobs) / OK [ran] [tree 5db5e20df8bc] [world c30dcdb9a4] (2026-11-23T04:43:45Z)
- (step 1) `python3 plugin/tests/run.py test_hooks -k ReadDedupe` → exit 0 · Ran 21 tests in 9.1s (21 jobs, 16 at a time; slowest: ReadDedupe.test_the_store_holds_no_more_than_a_few_files_text_and_survives_garbage 2s, ReadDedupe.test_a_compaction_clears_the_session_and_a_subagents_own_does_its_own 1s, ReadDedupe.test_the_off_switch_answers_every_repeat_whole_and_keeps_nothing 1s; cpu 7.3 s; waited 6 s of 9 s wall for a slot (67%), 58 s summed over jobs) / OK [ran] [tree 5db5e20df8bc] [world c30dcdb9a4] (2026-11-23T04:44:00Z)
- `python3 plugin/tests/run.py test_hooks -k ReadDedupe` → ✗ exit 1 · Ran 21 tests in 24.3s (21 jobs, 16 at a time; slowest: ReadDedupe.test_the_store_holds_no_more_than_a_few_files_text_and_survives_garbage 2s, ReadDedupe.test_a_compaction_clears_the_session_and_a_subagents_own_does_its_own 1s, ReadDedupe.test_the_off_switch_answers_every_repeat_whole_and_keeps_nothing 1s; cpu 12.0 s; waited 15 s of 24 s wall for a slot (63%), 109 s summed over jobs) / FAILED (1 classes: test_hooks.ReadDedupe.test_a_note_is_not_kept_for_a_read_the_outline_first_rule_refused) (start tree: baseline, a test-only repair of a trunk red) [ran] [tree 5db5e20df8bc] [world c30dcdb9a4] (2026-11-23T04:44:43Z)
- `python3 plugin/tests/run.py test_hooks -k ReadDedupe` → exit 0 · Ran 21 tests in 13.8s (21 jobs, 16 at a time; slowest: ReadDedupe.test_the_store_holds_no_more_than_a_few_files_text_and_survives_garbage 2s, ReadDedupe.test_a_compaction_clears_the_session_and_a_subagents_own_does_its_own 1s, ReadDedupe.test_the_off_switch_answers_every_repeat_whole_and_keeps_nothing 1s; cpu 7.4 s; waited 11 s of 14 s wall for a slot (78%), 82 s summed over jobs) / OK [ran] [tree 5db5e20df8bc] [world c30dcdb9a4] (2026-11-23T04:44:43Z)
- (audit intent) `read the report: test-only change, culprit 22dcb0ba6 (T-6125) whose ContextBudget test pins the refusal` → stale assertion updated to the T-6125 rule; ReadDedupe 21 OK; no runtime code changed [tree 5db5e20df8bc] (2026-11-23T04:45:57Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k ReadDedupe` → exit 0 · Ran 21 tests in 7.4s (21 jobs, 16 at a time; slowest: ReadDedupe.test_the_store_holds_no_more_than_a_few_files_text_and_survives_garbage 4s, ReadDedupe.test_a_compaction_clears_the_session_and_a_subagents_own_does_its_own 2s, ReadDedupe.test_the_off_switch_answers_every_repeat_whole_and_keeps_nothing 1s; cpu 7.3 s; left free slots to others: fair share 1 s of 7 s wall) / OK [ran] [tree 723acd5926eb] [world c30dcdb9a4] (2026-11-23T05:00:07Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip b67a7e87e)` → as recorded before the merge, after lane tip b67a7e87e [tree 723acd5926eb] (2026-11-23T05:00:07Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip b67a7e87e)` → as recorded before the merge, after lane tip b67a7e87e [tree 723acd5926eb] (2026-11-23T05:00:07Z)
## Log
- 2026-11-23T04:41:42Z created
- 2026-11-23T04:41:44Z set priority=urgent
- 2026-11-23T04:42:22Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6179.builder.md
- 2026-11-23T04:42:36Z focused
- 2026-11-23T04:42:36Z predicted from its closes: 18 min, 1 attempt(s)
- 2026-11-23T04:45:45Z lane pilot: a git attributes file names a driver: .gitattributes sets merge=sampo-map, which the git config defines (git would run it in the pilot's own calls)
- 2026-11-23T04:57:01Z merged worktree-agent-af0c4ab167cb19f13 in merge train
- 2026-11-23T05:00:11Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-23T05:00:20Z done
- 2026-11-23T05:00:20Z land: close commit pending
- 2026-11-23T05:04:20Z committed 541ba2361 (1 file)
- 2026-11-23T05:04:21Z land: close committed
- 2026-11-23T05:04:21Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-af0c4ab167cb19f13
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5506 [FIX M, done, 3 steps] Trunk is red in five places, which makes every lane's run noisy and starts bisects:… — lesson: A red trunk class that every builder notices…
- T-6157 [FIX S, done, 2 steps] Baseline red: test_lanes.LocalBuilder's two group-kill tests fail on trunk (killpg(424242, SIGKILL) never called through the guarded helper…
- T-6146 [FIX S, active, 2 steps] Baseline red on trunk HEAD (part 3 of T-6129): test_design_lint.Site and test_site_sampo.Tokens (a hand-typed cubic-bezier in the Rune to…
- decision 2026-11-13: Accepted the plugin supply-chain baseline after review: security-guidance 2.0.19 to 2.0.20 from the official marketplace (auto-updated 2026-11-12). …
## Measurements
none: a test-only repair; the class is 21 of 21 green, was 20 of 21.
## Why not caught
Culprit 22dcb0ba6 (T-6125) changed the whole-read refusal to every time and its ContextBudget test pinned that, but its own accept check did not run the ReadDedupe class that still expected the ask-again pass-through; running test_hooks -k ReadDedupe before accept would have caught it.
## Lessons
- When a rule changes a refusal from once to every time, the tests that pinned the old ask-again pass-through fail on the next run: grep the classes that name the refused path before landing the rule.
## Files touched
- plugin/tests/test_hooks.py
