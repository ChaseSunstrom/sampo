---
id: T-9652
type: FIX
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/cost.py, plugin/tests/test_cost.py]
depends_on: []
source: discovered
created: 2026-12-01T19:41:46Z
updated: 2026-12-02T05:41:58Z
asked: derived
builder_model: haiku
builder_local: jarvis
group: cost and spend measurement
base: 02223391172691a67d9c4d6718018bc9361c626a
base_tree: 5c9610a6468b037080265699e02d108dfa09beea
predict_minutes: 16
predict_attempts: 1
plan0_at: 2026-12-02T01:41:08Z
plan0_scope: [plugin/lib/sampo/cost.py, plugin/tests/test_cost.py]
review_tree: ebaf6732b6a4
recoveries: [run_unfinished@2026-12-02T01:50:17Z]
run_kept: ~/.claude/foreman.lanes/T-9652
pilot_for: tip:e2ce0fc96a8e5996eb2e56e73b954102f9d28674
reviewed_tip: dbaf0879ec18d43d49fc71965a244548f314e548
ptier: small
ptier_why: claimed S
accepted_tip: dbaf0879ec18d43d49fc71965a244548f314e548
accepted_at: 1796179411.0
pilot_outcome: accepted
pilot_reason: 
pilot_done_for: tip:e2ce0fc96a8e5996eb2e56e73b954102f9d28674
pilot_done_tip: e2ce0fc96a8e5996eb2e56e73b954102f9d28674
pilot_done_at: 2026-12-02T02:43:38Z
lane_stop: merged 2026-12-02T03:13:45Z
verified: strong
---
# fm cost (plain, no flag) crashes: retry_windows (cost.py:1024) uses an evidence step that is a list as a dict key: TypeError unhashable type list
## Raw request
> fm cost (plain, no flag) crashes: retry_windows (cost.py:1024) uses an evidence step that is a list as a dict key: TypeError unhashable type list
## Interpretation
Reading 1 (chosen): an evidence event whose data.step is a list (several steps at once) must count for each of its steps, and fm cost must not crash. Reading 2 (ruled out): drop list steps; it would lose retry spans for those steps.
## Assumptions (confidence)
## Acceptance criteria
- [x] retry_windows takes an evidence event whose step is a list without raising and opens/closes a span for each step in it — verify with `python3 plugin/tests/run.py test_cost -k RetryWindowsListStep`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] Failing test RetryWindowsListStep in test_cost: a ledger with a failing evidence event on step [1, 2] and a passing one on step 2; retry_windows returns a span for step 2 and does not raise (today: TypeError unhashable type list)
2. [x] In retry_windows (cost.py ~1010), expand a list step into its int steps (one key per step); any other unhashable step becomes str(step); keep the int comparison for dropping earlier failures
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_cost -k RetryWindowsListStep` → ✗ exit 1 · run.py: no test matches test_cost with -k RetryWindowsListStep [ran] [world c30dcdb9a4] (2026-12-01T19:42:07Z)
- (step 1) `python3 plugin/tests/run.py test_cost -k RetryWindowsListStep` → exit 0 · Ran 1 tests in 3.9s (1 jobs, 14 at a time; slowest: RetryWindowsListStep 0s; cpu 1.4 s) / OK [ran] [tree 56c61f87cf39] [world c30dcdb9a4] (2026-12-02T01:48:32Z)
- (step 2) `python3 plugin/tests/run.py test_cost -k RetryWindows -k TurnWaste` → exit 0 · Ran 32 tests in 21.0s (32 jobs, 14 at a time; slowest: TurnWaste.test_turn_waste_watch_covers_the_hook_ms_write_after_the_decision 1s, TurnWaste.test_turn_waste_hook_ran_out_of_its_deadline_writes_no_row_and_logs_the_skipped_part 1s, TurnWaste.test_turn_waste_hook_past_the_watch_that_answers_is_not_a_lost_turn 1s; cpu 8.6 s; waited 18 s of 21 s wall for a slot (85%), 179 s summed over jobs) / OK [ran] [tree 56c61f87cf39] [world c30dcdb9a4] (2026-12-02T01:48:54Z)
- (step 1) `python3 plugin/tests/run.py test_cost -k RetryWindowsListStep` → ✗ exit 1 · Ran 1 tests in 9.3s (1 jobs, 14 at a time; slowest: RetryWindowsListStep 0s; cpu 6.7 s) / FAILED (1 classes: test_cost.RetryWindowsListStep) (start tree + this task's tests) [ran] [tree 56c61f87cf39] [world c30dcdb9a4] (2026-12-02T01:49:21Z)
- (step 1) `python3 plugin/tests/run.py test_cost -k RetryWindowsListStep` → exit 0 · Ran 1 tests in 10.7s (1 jobs, 14 at a time; slowest: RetryWindowsListStep 0s; cpu 1.4 s; waited 8 s of 11 s wall for a slot (77%), 8 s summed over jobs) / OK [ran] [tree 56c61f87cf39] [world c30dcdb9a4] (2026-12-02T01:49:21Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 56c61f87cf39] (2026-12-02T02:41:11Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree ebaf6732b6a4] (2026-12-02T02:42:45Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree ebaf6732b6a4] (2026-12-02T02:42:46Z)
- (ac 1) `python3 plugin/tests/run.py test_cost -k RetryWindowsListStep` → exit 0 · Ran 1 tests in 4.5s (1 jobs, 14 at a time; slowest: RetryWindowsListStep 1s; cpu 1.4 s) / OK [ran] [tree 3d9b8cd81d77] [world c30dcdb9a4] (2026-12-02T03:15:41Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip dbaf0879ec)` → as recorded before the merge, after lane tip dbaf0879ec [tree 3d9b8cd81d77] (2026-12-02T03:15:41Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip dbaf0879ec)` → as recorded before the merge, after lane tip dbaf0879ec [tree 3d9b8cd81d77] (2026-12-02T03:15:41Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip dbaf0879ec)` → as recorded before the merge, after lane tip dbaf0879ec [tree 3d9b8cd81d77] (2026-12-02T03:15:41Z)
## Log
- 2026-12-01T19:41:46Z created
- 2026-12-01T19:42:24Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-9652.builder.md
- 2026-12-02T01:41:04Z lane: ~/.claude/foreman.lanes/T-9652 on foreman/T-9652
- 2026-12-02T01:41:08Z focused
- 2026-12-02T01:41:08Z predicted from its closes: 16 min, 1 attempt(s)
- 2026-12-02T01:41:36Z focused
- 2026-12-02T01:50:06Z builder done: fix committed e2ce0fc96a on foreman/T-9652; red→green proved; test_cost 193 OK; audits and finish left to the main thread (builder)
- 2026-12-02T03:13:45Z merged foreman/T-9652 in merge train
- 2026-12-02T03:15:49Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-12-02T03:15:58Z done
- 2026-12-02T03:15:58Z land: close commit pending
- 2026-12-02T05:41:58Z lane removed: ~/.claude/foreman.lanes/T-9652
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6747 [FEATURE M, blocked, 7 steps] Batch: FEATURE: sampo code's closing look (T-4…; Most machine findings (auditrun, hooks,…; Gate ledger: gates that refu…
- T-6740 [PERFORMANCE M, blocked, 6 steps] Batch: PERF: what still makes one edit rerun h…; PERF: the suite's slowest classes hold …; A lease on cli._build_parser…
- T-6161 [FIX M, active, 3 steps] Reviewers and scouts can search. The agent files list Grep and Glob, which this Claude…
- decision 2026-11-25: [cites: plugin/tests/test_stop_fixes.py] Guard tests for a loop fault's fix are checked by their flags, and the one not-built fix (empty) is the onl…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_cost.py, plugin/tests/test_rename_scan.py, plugin/tests/test_unattended.py
## Files touched
- plugin/lib/sampo/cost.py
- plugin/tests/test_cost.py
