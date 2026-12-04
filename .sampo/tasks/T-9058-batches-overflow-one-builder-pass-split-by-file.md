---
id: T-9058
type: FIX
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/split.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/train.py, plugin/bin/sampo, plugin/tests/test_batch.py, plugin/lib/sampo/lanes.py]
depends_on: []
source: discovered
created: 2026-11-30T20:31:18Z
updated: 2026-12-01T03:20:33Z
asked: derived
plan_verify: [python3 -m unittest discover -s plugin/tests -p test_bench_swe.py, sampo research show brainstorm-20261130-intelligence]
base: cf3e79618ab20b8626c38939343e62e6405e23af
base_tree: e80888cd6be227f1f47d730a88f2ee0a7034fa3a
predict_minutes: 12
predict_attempts: 1
plan0_at: 2026-11-30T20:32:32Z
plan0_scope: [plugin/lib/sampo/split.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/train.py, plugin/bin/sampo]
builder_model: haiku
review_tree: a0e0b37db576
changes_asked: a68a23e39e712b79f
changes_asked_at: 2026-11-30T20:47:37Z
changes_asked_tree: 39b9dcb307f3
ptier: small
ptier_why: claimed S
verified: strong
pilot_for: tip:a9dd0dec77dc373b43e57bff7dc17b976d8a6c26
deferred_to: T-9072
deferred_tree: e56cc463b915
reviewed_tip: 3fe4337c70aef7f64410a498f1b6c9eda5891fe3
accepted_tip: 3fe4337c70aef7f64410a498f1b6c9eda5891fe3
accepted_at: 1796090361.2
pilot_outcome: accepted
pilot_reason: 
pilot_done_for: tip:a9dd0dec77dc373b43e57bff7dc17b976d8a6c26
pilot_done_tip: a9dd0dec77dc373b43e57bff7dc17b976d8a6c26
pilot_done_at: 2026-11-30T21:05:13Z
lane_stop: merged 2026-12-01T03:20:25Z
lane_stop_tip: 121ca9d2c83f50eb3a3344db4dbcdfff1e2b86bf
recoveries: [run_unfinished@2026-12-01T01:50:25Z]
builder_returned: 2026-12-01T01:57:07Z
returned_tip: 3fe4337c70aef7f64410a498f1b6c9eda5891fe3
---
# Batches overflow one builder pass: split by file and size, and a verb to remove a member
## Raw request
> Batches overflow one builder pass: split by file and size, and a verb to remove a member
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] sampo batch refuses or splits a batch whose brief passes the 8000-char cap (T-9032: 18.5k chars, 1 of 8 members done) into groups by shared file — verify with `python3 plugin/tests/run.py test_batch -k split_oversize`
- [x] sampo batch ID --drop T-N removes one member and returns it to the queue — verify with `python3 plugin/tests/run.py test_batch -k drop_member`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] Red tests
2. [x] Split on oversize by file; --drop verb
3. [x] Green: test_batch whole
## Resume here
<!-- auto -->
- 2026-11-30T20:39:00Z step 1/3: Red tests
- git: foreman/T-9058; 3 uncommitted: plugin/lib/sampo/cli.py, plugin/lib/sampo/lanes.py, plugin/tests/test_batch.py
- touched since last checkpoint: plugin/tests/test_batch.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/lanes.py
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_batch -k split_oversize -k drop_member` → exit 0 · Ran 5 tests in 4.2s (5 jobs, 16 at a time; slowest: BatchSplitAndDrop.test_drop_member_refuses_a_task_that_is_not_in_the_batch 1s, BatchSplitAndDrop.test_drop_member_takes_one_member_back_to_the_queue 1s, BatchSplitAndDrop.test_split_oversize_batch_splits_into_groups_by_shared_file 1s; cpu 4.4 s) / OK [ran] [tree 9a4adb73a2b6] [world c30dcdb9a4] (2026-11-30T20:41:04Z)
- (step 2) `python3 plugin/tests/run.py test_batch -k split_oversize -k drop_member -k brief_ready` → exit 0 · Ran 15 tests in 7.4s (6 jobs, 16 at a time; slowest: BriefReadyBatches 5s, BatchSplitAndDrop.test_drop_member_takes_one_member_back_to_the_queue 1s, BatchSplitAndDrop.test_drop_member_refuses_a_task_that_is_not_in_the_batch 1s; cpu 8.9 s; waited 5 s of 7 s wall for a slot (70%), 14 s summed over jobs; left free slots to others: a priority run 2 s of 7 s wall) / OK [ran] [tree 9a4adb73a2b6] [world c30dcdb9a4] (2026-11-30T20:41:12Z)
- (step 3) `python3 plugin/tests/run.py test_batch` → exit 0 · Ran 2 tests in 14.9s (2 jobs, 16 at a time; slowest: Review 1s, NavNudge 0s; cpu 13.9 s); 56 more green in the cache / OK [ran] [tree 9a4adb73a2b6] [world c30dcdb9a4] (2026-11-30T20:41:28Z)
- (step 3) `python3 -m unittest discover -s plugin/tests -p test_bench_swe.py` → exit 0 · Ran 18 tests in 7.423s / OK [ran] [tree 9a4adb73a2b6] [world c30dcdb9a4] (2026-11-30T20:41:52Z)
- (step 3) `sampo research show brainstorm-20261130-intelligence` → exit 0 · - Public text names models by family and size only. / **What the lenses should produce:** concrete mechanisms, each with where it plugs into Sampo (which verb or stage: brief, build, review, fix, select, land), the outcome it moves, the evidence, the cost math, and the cheapest experiment that would kill it. [ran] [tree 9a4adb73a2b6] [world c30dcdb9a4] (2026-11-30T20:41:53Z)
- (ac 1) `python3 plugin/tests/run.py test_batch -k split_oversize` → ✗ exit 1 · Ran 2 tests in 8.9s (2 jobs, 16 at a time; slowest: BatchSplitAndDrop.test_split_oversize_batch_splits_into_groups_by_shared_file 1s, BatchSplitAndDrop.test_split_oversize_batch_leaves_a_member_with_no_shared_file_as_its_own_task 1s; cpu 7.9 s) / FAILED (2 classes: test_batch.BatchSplitAndDrop.test_split_oversize_batch_splits_into_groups_by_shared_file, test_batch.BatchSplitAndDrop.test_split_oversize_batch_leaves_a_member_with_no_shared_file_as_its_own_task) (start tree + this task's tests) [ran] [tree 9a4adb73a2b6] [world c30dcdb9a4] (2026-11-30T20:42:14Z)
- (ac 1) `python3 plugin/tests/run.py test_batch -k split_oversize` → exit 0 · Ran 2 tests in 3.5s (2 jobs, 16 at a time; slowest: BatchSplitAndDrop.test_split_oversize_batch_splits_into_groups_by_shared_file 1s, BatchSplitAndDrop.test_split_oversize_batch_leaves_a_member_with_no_shared_file_as_its_own_task 1s; cpu 2.5 s) / OK [ran] [tree 9a4adb73a2b6] [world c30dcdb9a4] (2026-11-30T20:42:14Z)
- (ac 2) `python3 plugin/tests/run.py test_batch -k drop_member` → ✗ exit 1 · Ran 3 tests in 11.7s (3 jobs, 16 at a time; slowest: BatchSplitAndDrop.test_drop_member_refuses_a_task_that_is_not_in_the_batch 1s, BatchSplitAndDrop.test_drop_member_takes_one_member_back_to_the_queue 1s, BatchSplitAndDrop.test_drop_member_refuses_when_fewer_than_two_would_remain 1s; cpu 8.3 s) / FAILED (3 classes: test_batch.BatchSplitAndDrop.test_drop_member_takes_one_member_back_to_the_queue, test_batch.BatchSplitAndDrop.test_drop_member_refuses_a_task_that_is_not_in_the_batch, test_batch.BatchSplitAndDrop.test_drop_member_refuses_when_fewer_than_two_would_remain) (start tree + this task's tests) [ran] [tree 9a4adb73a2b6] [world c30dcdb9a4] (2026-11-30T20:42:32Z)
- (ac 2) `python3 plugin/tests/run.py test_batch -k drop_member` → exit 0 · Ran 3 tests in 3.4s (3 jobs, 16 at a time; slowest: BatchSplitAndDrop.test_drop_member_takes_one_member_back_to_the_queue 1s, BatchSplitAndDrop.test_drop_member_refuses_a_task_that_is_not_in_the_batch 1s, BatchSplitAndDrop.test_drop_member_refuses_when_fewer_than_two_would_remain 1s; cpu 3.1 s) / OK [ran] [tree 9a4adb73a2b6] [world c30dcdb9a4] (2026-11-30T20:42:32Z)
- (step 3) `python3 plugin/tests/run.py test_batch` → exit 0 · Ran 57 tests in 32.9s (48 jobs, 16 at a time; slowest: Sub 2s, Related 2s, Batch.test_the_host_closing_closes_its_members 2s; cpu 54.3 s; waited 10 s of 33 s wall for a slot (29%), 105 s summed over jobs); 2 more green in the cache / OK [ran] [tree 39b9dcb307f3] [world c30dcdb9a4] (2026-11-30T20:43:29Z)
- (ac 1) `python3 plugin/tests/run.py test_batch -k split_oversize` → ✗ exit 1 · Ran 2 tests in 17.6s (1 jobs, 16 at a time; slowest: BatchSplitAndDrop 2s; cpu 7.4 s; waited 8 s of 18 s wall for a slot (45%), 8 s summed over jobs) / FAILED (1 classes: test_batch.BatchSplitAndDrop) (start tree + this task's tests) [ran] [tree 39b9dcb307f3] [world c30dcdb9a4] (2026-11-30T20:44:00Z)
- (ac 1) `python3 plugin/tests/run.py test_batch -k split_oversize` → exit 0 · Ran 2 tests in 10.3s (1 jobs, 16 at a time; slowest: BatchSplitAndDrop 1s; cpu 2.4 s; waited 7 s of 10 s wall for a slot (72%), 7 s summed over jobs) / OK [ran] [tree 39b9dcb307f3] [world c30dcdb9a4] (2026-11-30T20:44:00Z)
- (step 2) `python3 plugin/tests/run.py test_batch -k brief_ready_does_not` → exit 0 · Ran 1 tests in 3.8s (1 jobs, 16 at a time; slowest: BriefReadyBatches 1s; cpu 2.0 s) / OK [ran] [tree 39b9dcb307f3] [world c30dcdb9a4] (2026-11-30T20:44:05Z)
- (step 3) `python3 plugin/tests/run.py test_batch test_finished_lanes_batch test_brief_refusal_whole test_brief_cited_files` → exit 0 · Ran 2 tests in 24.7s (2 jobs, 16 at a time; slowest: Review 1s, NavNudge 1s; cpu 15.0 s; waited 9 s of 25 s wall for a slot (37%), 11 s summed over jobs); 80 more green in the cache / OK [ran] [tree 0442e5821085] [world c30dcdb9a4] (2026-11-30T20:52:05Z)
- (step 3) `python3 plugin/tests/run.py test_batch` → exit 0 · Ran 2 tests in 27.7s (2 jobs, 16 at a time; slowest: Review 1s, NavNudge 1s; cpu 15.0 s; waited 12 s of 28 s wall for a slot (45%), 23 s summed over jobs); 59 more green in the cache / OK [ran] [tree 0442e5821085] [world c30dcdb9a4] (2026-11-30T20:52:40Z)
- (audit intent) `fm-reviewer, one pass` → 2 MEDIUM + 3 LOW found; all fixed: --suggest --apply splits past the cap, --drop keeps host plan_verify, title refusal, message wording; tests added [tree 0442e5821085] (2026-11-30T20:52:40Z)
- (audit adversary) `fm-reviewer, one pass` → MEDIUM depends_on not rebuilt on drop: fixed (kept members' deps minus kept ids), test_drop_member_keeps_the_host_verify_and_the_dropped_members_dependency; no auth, crypto, secrets or exec surface added [tree 0442e5821085] (2026-11-30T20:52:41Z)
- (audit self) `self pass after the review fixes` → diff re-read; the scope widened for lanes.py and test_batch.py is logged; NUMBERS: none: batch verbs run on an operator command, the gate adds one char sum per candidate group, no hot-path timing changed [tree 0442e5821085] (2026-11-30T20:52:41Z)
- (ac 1) `python3 plugin/tests/run.py test_batch -k split_oversize` → exit 0 · Ran 2 tests in 2.8s (1 jobs, 16 at a time; slowest: BatchSplitAndDrop 1s; cpu 2.4 s) / OK [ran] [tree 0442e5821085] [world c30dcdb9a4] (2026-11-30T20:53:41Z)
- (ac 2) `python3 plugin/tests/run.py test_batch -k drop_member` → exit 0 · Ran 4 tests in 4.0s (1 jobs, 16 at a time; slowest: BatchSplitAndDrop 3s; cpu 3.4 s) / OK [ran] [tree 0442e5821085] [world c30dcdb9a4] (2026-11-30T20:53:41Z)
- (audit edge) `self + intent + adversary: fm-reviewer one pass (2 MEDIUM, 3 LOW) all fixed with tests; test_batch green (59 cached + 2 live), test_finished_lanes_batch, test_brief_refusal_whole, test_brief_cited_files green; planning checks: test_bench_swe 18 OK; research show brainstorm-20261130-intelligence exit 0` → oversize suggest/apply, all-alone split, drop of the depended-on member, title with split all covered by tests [tree 0442e5821085] (2026-11-30T20:53:41Z)
- (audit self) `self + intent + adversary: fm-reviewer one pass (2 MEDIUM, 3 LOW) all fixed with tests; test_batch green (59 cached + 2 live), test_finished_lanes_batch, test_brief_refusal_whole, test_brief_cited_files green; planning checks: test_bench_swe 18 OK; research show brainstorm-20261130-intelligence exit 0` → no findings [tree 0442e5821085] (2026-11-30T20:53:41Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree c4da9b2af890] (2026-11-30T21:03:16Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree e56cc463b915] (2026-11-30T21:05:10Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree e56cc463b915] (2026-11-30T21:05:10Z)
- (audit adversary) `fm audit run (findings deferred to T-9072)` → ok [tree e56cc463b915] (2026-11-30T21:05:11Z)
- (ac 1) `python3 plugin/tests/run.py test_batch -k split_oversize` → exit 0 · Ran 2 tests in 5.4s (1 jobs, 16 at a time; slowest: BatchSplitAndDrop 1s; cpu 5.1 s) / OK [ran] [tree e56cc463b9158120ad1114742d56d0117d617495] [world c30dcdb9a4] (2026-11-30T21:06:59Z)
- (ac 2) `python3 plugin/tests/run.py test_batch -k drop_member` → exit 0 · Ran 4 tests in 2.6s (1 jobs, 16 at a time; slowest: BatchSplitAndDrop 2s; cpu 2.4 s) / OK [ran] [tree e56cc463b9158120ad1114742d56d0117d617495] [world c30dcdb9a4] (2026-11-30T21:06:59Z)
- (step 3) `python3 plugin/tests/run.py test_batch test_finished_lanes_batch test_brief_refusal_whole test_brief_cited_files test_lane_train` → exit 0 · Ran 4 tests in 22.9s (4 jobs, 14 at a time; slowest: ReviewBeforeTrain 2s, Review 1s, NavNudge 1s; cpu 17.0 s); 315 more green in the cache / OK [ran] [tree a0e0b37db576] [world c30dcdb9a4] (2026-12-01T01:55:45Z)
- (audit self) `self: the merge of foreman/build (3fe4337c70) brings the lane onto trunk with no conflicts; the red_after_merge park was the cli.py::main lease held by T-9140, now closed; test_batch, test_finished_lanes_batch, test_brief_refusal_whole, test_brief_cited_files, test_lane_train: 291 tests OK; planning verify test_bench_swe 18 OK; research show brainstorm-20261130-intelligence exit 0` → no findings [tree a0e0b37db576] (2026-12-01T01:56:09Z)
- (ac 1) `python3 plugin/tests/run.py test_batch -k split_oversize` → exit 0 · Ran 2 tests in 3.0s (1 jobs, 14 at a time; slowest: BatchSplitAndDrop 1s; cpu 2.3 s) / OK [ran] [tree a0e0b37db5769bb80fe2e08d9f53a1897a35c116] [world c30dcdb9a4] (2026-12-01T01:57:16Z)
- (ac 2) `python3 plugin/tests/run.py test_batch -k drop_member` → exit 0 · Ran 4 tests in 4.0s (1 jobs, 14 at a time; slowest: BatchSplitAndDrop 2s; cpu 3.2 s) / OK [ran] [tree a0e0b37db5769bb80fe2e08d9f53a1897a35c116] [world c30dcdb9a4] (2026-12-01T01:57:16Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree a0e0b37db576] (2026-12-01T01:59:17Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree a0e0b37db576] (2026-12-01T01:59:17Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree a0e0b37db576] (2026-12-01T01:59:17Z)
## Log
- 2026-11-30T20:31:18Z created
- 2026-11-30T20:32:12Z planning pass: scope plugin/lib/sampo/split.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/train.py, plugin/bin/sampo
- 2026-11-30T20:32:30Z lane: ~/.claude/foreman.lanes/T-9058 on foreman/T-9058
- 2026-11-30T20:32:32Z focused
- 2026-11-30T20:32:32Z predicted from its closes: 12 min, 1 attempt(s)
- 2026-11-30T20:32:47Z focused
- 2026-11-30T20:36:02Z set scope=['plugin/lib/sampo/split.py', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/train.py', 'plugin/bin/sampo', 'plugin/tests/test_batch.py']
- 2026-11-30T20:38:50Z set scope=['plugin/lib/sampo/split.py', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/train.py', 'plugin/bin/sampo', 'plugin/tests/test_batch.py', 'plugin/lib/sampo/lanes.py']
- 2026-11-30T20:38:50Z scope widened to plugin/lib/sampo/lanes.py and plugin/tests/test_batch.py: the lane brief --ready batch gate must refuse a host past OWN_CAP, and the split/drop tests live beside test_batch
- 2026-11-30T20:54:05Z done
- 2026-11-30T20:54:16Z committed a9dd0dec77 (4 files)
- 2026-11-30T21:06:50Z fm run: its session returned; the lane pilot reviews it
- 2026-12-01T01:27:06Z land: parked: its change lands in plugin/lib/sampo/cli.py::main (task T-9140 (session d23594b7)), which another lane's builder leases: wait for that lane to land or return, then the train takes it
- 2026-12-01T01:56:02Z scope: CHANGELOG.md changed only by the merge of foreman/build into the lane (3fe4337c70), which took trunk's entries; the lane adds no CHANGELOG line of its own beyond the close line
- 2026-12-01T01:56:36Z done
- 2026-12-01T01:57:07Z fm run: its session returned; the lane pilot reviews it
- 2026-12-01T03:20:25Z merged foreman/T-9058 in merge train
- 2026-12-01T03:20:33Z lane removed: ~/.claude/foreman.lanes/T-9058
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6740 [PERFORMANCE M, blocked, 6 steps] Batch: PERF: what still makes one edit rerun h…; PERF: the suite's slowest classes hold …; A lease on cli._build_parser…
- T-6707 [FIX M, blocked, 8 steps] Batch: FIX: a builder's empty worktree is remo…; The Stop hook nags about missing verifi…; FIX: a land run never retrie…
- T-7045 [FEATURE M, blocked, 4 steps] Pipeline verbs run from a promoted last-known-good build, not the live checkout — lesson: A re-exec gate keyed on an env var breaks …
- decision 2026-11-30: [costly] [confidence: 80%] T-6606: block the 8-item batch rather than run it as one lane pass; its members T-3041, T-3465, T-3764, T-4110, T-4114, T…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_batch.py, plugin/tests/test_accept_check.py, plugin/tests/test_accept_harness.py, plugin/tests/test_accept_restart.py, plugin/tests/t…
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Files touched
- plugin/tests/test_batch.py
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/lanes.py
- CHANGELOG.md
