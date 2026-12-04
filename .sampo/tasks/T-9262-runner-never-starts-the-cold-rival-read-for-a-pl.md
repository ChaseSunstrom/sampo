---
id: T-9262
type: FIX
tier: S
status: done
priority: urgent
scope: [plugin/lib/sampo/serve.py, plugin/tests/test_serve.py]
depends_on: []
source: discovered
created: 2026-12-01T05:33:20Z
updated: 2026-12-01T08:20:30Z
asked: derived
builder_model: local
builder_local: jarvis
base: b52c9de6616fc3ec982cafc1820b7f432c540ee4
base_tree: 65396b14bba0875488d756ccb1b0cbc1d59791ca
predict_minutes: 14
predict_attempts: 1
plan0_at: 2026-12-01T06:59:44Z
plan0_scope: [plugin/lib/sampo/serve.py, plugin/tests/test_serve.py]
pilot_for: 2026-12-01T07:28:45Z
review_tree: d5efa6b207f9
deferred_to: T-9296
deferred_tree: 1c178a3847db
reviewed_tip: bd79d46b63e9b3bbbbaff0637999aa6227e4370d
ptier: small
ptier_why: claimed S
accepted_tip: bd79d46b63e9b3bbbbaff0637999aa6227e4370d
accepted_at: 1796110199.9
pilot_outcome: accepted
pilot_reason: 
pilot_done_for: 2026-12-01T07:28:45Z
pilot_done_tip: bd79d46b63e9b3bbbbaff0637999aa6227e4370d
pilot_done_at: 2026-12-01T07:30:00Z
builder_returned: 2026-12-01T07:28:45Z
returned_tip: bd79d46b63e9b3bbbbaff0637999aa6227e4370d
lane_stop: merged 2026-12-01T08:07:47Z
verified: strong
---
# Runner never starts the cold rival read for a planned head held only by one: _fill_plans…
## Raw request
> Runner never starts the cold rival read for a planned head held only by one: _fill_plans skips heads whose _fill_entry is None and _start_cold_read runs only after a fill writes, so tasks planned outside the runner (planner agents, sampo task plan) wait forever (18 queued on 2026-11-30)
## Interpretation
Reading 1 (chosen): the runner's fill pass must start the cold rival read itself for every planned queue head whose only lane gap is 'a cold rival read', because today serve._start_cold_read runs only after _fill_plans writes a plan (serve.py:1390) or plan_heads plans one (serve.py:1429), and _fill_entry returns None for a rival-only head, so a task planned by a planner agent or sampo task plan never gets its read and the runner skips it as 'plan gap' forever (18 queued tasks on 2026-11-30). Reading 2 (ruled out): the lane start should spawn it: the runner never starts a lane for a plan-gap head, so that path never runs for these tasks.
## Assumptions (confidence)
## Acceptance criteria
- [x] A planned head whose only gap is a cold rival read gets one read started by _fill_plans, a second pass within PLAN_RETRY starts none, at most COLD_READS_PER_PASS start per pass, and a head with fillable gaps still goes to the model call — verify with `python3 plugin/tests/run.py test_serve -k cold_read`
## Non-goals
## Approach (options → choice → why)
Option 1: in _fill_plans's head loop, call _start_cold_read(p, b.id, autonomy) for each head whose _fill_entry is None, at most COLD_READS_PER_PASS (4) starts per pass; likely outcome: the read starts on the next pass, its rival lines land, and the next fill answers them, with the existing PLAN_RETRY cool-down stopping repeats. Option 2: a separate sweep in _run_pool over all plan-gap tasks; fails if: it duplicates the head walk and the hold tally, and runs on every pool tick instead of the fill cadence. Option 3: drop the cold-read gap for tasks planned by a planner agent; fails if: it removes the independent check the L and one-way plans need. Choice 1 (85%): smallest change on the path that already owns the cool-down and the marker; the per-pass cap keeps a burst of 20 heads from starting 20 reads at once (the global cap stays T-8376's).
## Risks and rollback
A read that fails leaves the gap, as today; the cool-down retries it after PLAN_RETRY. Fails if the read spawns per head on every pass: the per-pass cap and _COLD_READS cool-down bound it, the test proves it. Undo: revert the loop change; nothing else depends on it.
## Execution prompt
## Steps
1. [x] Red first: test_serve cold_read tests (rival-only head gets lanes._rival_spawn once, stubbed; cool-down; per-pass cap; a fillable head still reaches ask) and sampo task prove them red
2. [x] serve.py _fill_plans: for each head whose _fill_entry is None, _start_cold_read up to COLD_READS_PER_PASS per pass
3. [x] Green: the cold_read tests, then test_serve whole
## Resume here
<!-- auto -->
- 2026-12-01T07:08:06Z step 3/3: Green: the cold_read tests, then test_serve whole
- git: worktree-agent-aeba76c49f7ea13c5; 2 uncommitted: plugin/lib/sampo/serve.py, plugin/tests/test_serve.py
- touched since last checkpoint: plugin/tests/test_serve.py, plugin/lib/sampo/serve.py
## Docs impact
none: not stated by the builder
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_serve -k cold_read` → ✗ exit 1 · Ran 7 tests in 14.4s (3 jobs, 14 at a time; slowest: ColdRead 2s, PlanHeads.test_PlanHeadsRival_a_planned_head_whose_only_gap_is_the_cold_read_starts_it_with_no_fill 0s, PlanHeads.test_PlanHeadsRival_a_started_cold_read_is_not_started_again_until_PLAN_RETRY_passes 0s; cpu 8.1 s) / FAILED (1 classes: test_serve.ColdRead) [ran] [tree d05288b5b835] [world c30dcdb9a4] (2026-12-01T07:00:31Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k cold_read` → ✗ exit 1 · Ran 7 tests in 7.2s (3 jobs, 14 at a time; slowest: ColdRead 2s, PlanHeads.test_PlanHeadsRival_a_started_cold_read_is_not_started_again_until_PLAN_RETRY_passes 1s, PlanHeads.test_PlanHeadsRival_a_planned_head_whose_only_gap_is_the_cold_read_starts_it_with_no_fill 0s; cpu 3.8 s) / FAILED (1 classes: test_serve.ColdRead) [ran] [tree 079887a8c1fe] [world c30dcdb9a4] (2026-12-01T07:00:43Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k cold_read` → exit 0 · Ran 7 tests in 7.4s (3 jobs, 14 at a time; slowest: ColdRead 2s, PlanHeads.test_PlanHeadsRival_a_planned_head_whose_only_gap_is_the_cold_read_starts_it_with_no_fill 0s, PlanHeads.test_PlanHeadsRival_a_started_cold_read_is_not_started_again_until_PLAN_RETRY_passes 0s; cpu 3.6 s) / OK [ran] [tree 0e1879563c0a] [world c30dcdb9a4] (2026-12-01T07:01:12Z)
- (step 2) `python3 plugin/tests/run.py test_serve -k cold_read` → exit 0 · Ran 7 tests in 7.4s (3 jobs, 14 at a time; slowest: ColdRead 2s, PlanHeads.test_PlanHeadsRival_a_planned_head_whose_only_gap_is_the_cold_read_starts_it_with_no_fill 0s, PlanHeads.test_PlanHeadsRival_a_started_cold_read_is_not_started_again_until_PLAN_RETRY_passes 0s; cpu 3.6 s) / OK [ran] [tree 0e1879563c0a] [world c30dcdb9a4] (2026-12-01T07:01:12Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k cold_read` → exit 0 · Ran 7 tests in 4.9s (3 jobs, 14 at a time; slowest: ColdRead 2s, PlanHeads.test_PlanHeadsRival_a_started_cold_read_is_not_started_again_until_PLAN_RETRY_passes 0s, PlanHeads.test_PlanHeadsRival_a_planned_head_whose_only_gap_is_the_cold_read_starts_it_with_no_fill 0s; cpu 3.6 s) / OK [ran] [tree df15dc7b1d8e] [world c30dcdb9a4] (2026-12-01T07:09:31Z)
- (step 3) `python3 plugin/tests/run.py test_serve -k cold_read` → exit 0 · Ran 7 tests in 4.9s (3 jobs, 14 at a time; slowest: ColdRead 2s, PlanHeads.test_PlanHeadsRival_a_started_cold_read_is_not_started_again_until_PLAN_RETRY_passes 0s, PlanHeads.test_PlanHeadsRival_a_planned_head_whose_only_gap_is_the_cold_read_starts_it_with_no_fill 0s; cpu 3.6 s) / OK [ran] [tree df15dc7b1d8e] [world c30dcdb9a4] (2026-12-01T07:09:31Z)
- (step 3) `python3 plugin/tests/run.py test_serve -k cold_read` → exit 0 · Ran 7 tests in 10.1s (3 jobs, 14 at a time; slowest: ColdRead 2s, PlanHeads.test_PlanHeadsRival_a_planned_head_whose_only_gap_is_the_cold_read_starts_it_with_no_fill 0s, PlanHeads.test_PlanHeadsRival_a_started_cold_read_is_not_started_again_until_PLAN_RETRY_passes 0s; cpu 3.8 s; waited 8 s of 10 s wall for a slot (79%), 12 s summed over jobs; left free slots to others: a priority run 3 s of 10 s wall) / OK [ran] [tree df15dc7b1d8e] [world c30dcdb9a4] (2026-12-01T07:13:58Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k cold_read` → exit 0 · Ran 7 tests in 23.6s (3 jobs, 14 at a time; slowest: ColdRead 10s, PlanHeads.test_PlanHeadsRival_a_started_cold_read_is_not_started_again_until_PLAN_RETRY_passes 3s, PlanHeads.test_PlanHeadsRival_a_planned_head_whose_only_gap_is_the_cold_read_starts_it_with_no_fill 2s; cpu 4.4 s; waited 6 s of 24 s wall for a slot (23%), 8 s summed over jobs) / OK [ran] [tree df15dc7b1d8e61a07b01c8a1b3732637df72f808] [world c30dcdb9a4] (2026-12-01T07:15:40Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree df15dc7b1d8e] (2026-12-01T07:17:12Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 1c178a3847db] (2026-12-01T07:19:01Z)
- (audit intent) `fm audit run (findings deferred to T-9296)` → ok [tree 1c178a3847db] (2026-12-01T07:19:01Z)
- (audit self) `sampo:fm-reviewer a65a477c7f80530c4` → approve with nits, 1 finding [tree 1c178a3847db] (2026-12-01T07:19:35Z)
- (audit intent) `sampo:fm-reviewer a65a477c7f80530c4` → approve with nits, 1 finding [tree 1c178a3847db] (2026-12-01T07:19:35Z)
- (audit adversary) `sampo:fm-reviewer a65a477c7f80530c4` → approve with nits, 0 findings [tree 1c178a3847db] (2026-12-01T07:19:35Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k cold_read` → exit 0 · Ran 10 tests in 5.3s (3 jobs, 14 at a time; slowest: ColdRead 4s, PlanHeads.test_PlanHeadsRival_a_planned_head_whose_only_gap_is_the_cold_read_starts_it_with_no_fill 0s, PlanHeads.test_PlanHeadsRival_a_started_cold_read_is_not_started_again_until_PLAN_RETRY_passes 0s; cpu 5.1 s) / OK [ran] [tree d5efa6b207f9479dc1c450e6b28fb411f08911fa] [world c30dcdb9a4] (2026-12-01T07:28:53Z)
- (audit self) `read the round-2 diff fcdc99e133..bd79d46b63: one reads list per _fill_plans pass, _cold_read_within counts only a True start, written heads draw first; builder ran test_serve -k ColdRead red (2 failures) then green, test_serve 223 OK` → no findings: the cap now holds across written and cold-only heads; a refused start costs one cheap check per head, bounded by the head count [tree d5efa6b207f9] (2026-12-01T07:29:02Z)
- (audit intent) `matched the two round-2 findings against the diff: refused starts no longer use the cap (test_cold_read_a_refused_start_does_not_use_up_the_pass_budget), one shared budget with written heads first (shared-budget test)` → both findings fixed as asked [tree d5efa6b207f9] (2026-12-01T07:29:03Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree d5efa6b207f9] (2026-12-01T07:29:54Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree d5efa6b207f9] (2026-12-01T07:29:54Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k cold_read` → exit 0 · Ran 10 tests in 5.7s (10 jobs, 14 at a time; slowest: ColdRead.test_cold_read_written_heads_and_cold_only_heads_share_one_pass_budget 1s, ColdRead.test_cold_read_plan_heads_adds_no_read_beyond_the_fill_pass_cap 1s, ColdRead.test_cold_read_a_refused_start_does_not_use_up_the_pass_budget 1s; cpu 7.2 s) / OK [ran] [tree d1802e428936] [world c30dcdb9a4] (2026-12-01T08:08:12Z)
- (step 1) `python3 plugin/tests/run.py test_serve -k cold_read` → exit 0 · Ran 10 tests in 5.7s (10 jobs, 14 at a time; slowest: ColdRead.test_cold_read_written_heads_and_cold_only_heads_share_one_pass_budget 1s, ColdRead.test_cold_read_plan_heads_adds_no_read_beyond_the_fill_pass_cap 1s, ColdRead.test_cold_read_a_refused_start_does_not_use_up_the_pass_budget 1s; cpu 7.2 s) / OK [ran] [tree d1802e428936] [world c30dcdb9a4] (2026-12-01T08:08:12Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip bd79d46b63)` → as recorded before the merge, after lane tip bd79d46b63 [tree d1802e428936] (2026-12-01T08:08:12Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip bd79d46b63)` → as recorded before the merge, after lane tip bd79d46b63 [tree d1802e428936] (2026-12-01T08:08:12Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip bd79d46b63)` → as recorded before the merge, after lane tip bd79d46b63 [tree d1802e428936] (2026-12-01T08:08:12Z)
## Log
- 2026-12-01T05:33:20Z created
- 2026-12-01T05:33:45Z set type=FIX, tier=S, priority=urgent, scope=['plugin/lib/sampo/serve.py', 'plugin/tests/test_serve.py'], depends_on=['T-9177']
- 2026-12-01T06:52:54Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-9262.builder.md
- 2026-12-01T06:56:29Z set depends_on=[]
- 2026-12-01T06:56:29Z steer: depends_on T-9177 dropped: trunk 0f2da6dde1 already has _fill_plans/_start_cold_read (serve.py:1339,1406); T-9177's tip conflicts with trunk in test_draft_verify.py and sits in changes_asked under another session; T-9262's edit (head loop, _fill_entry None) does not touch T-9177's hunks (entries loop, _plan_into); whichever lands second merges
- 2026-12-01T06:57:01Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-9262.builder.md
- 2026-12-01T06:59:44Z focused
- 2026-12-01T06:59:44Z predicted from its closes: 14 min, 1 attempt(s)
- 2026-12-01T07:00:05Z focused
- 2026-12-01T08:07:47Z merged worktree-agent-aeba76c49f7ea13c5 in merge train
- 2026-12-01T08:08:20Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-12-01T08:08:31Z done
- 2026-12-01T08:08:31Z land: close commit pending
- 2026-12-01T08:20:28Z committed 775f526e0a (1 file)
- 2026-12-01T08:20:29Z land: close committed
- 2026-12-01T08:20:30Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-aeba76c49f7ea13c5
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-7608 [FIX M, done, 7 steps] Runner plan fill: L tasks' Risks gap fillable, and every refused fill entry logged with its reason — lesson: An all-or-nothing pass must na…
- T-9177 [FIX M, active, 3 steps] Runner plan fill leaves heads gapped: missing reply entries never re-asked, a once-started planned task never filled, the idle tally hide…
- research T-7608-review: Verdict:** changes needed. No CRITICAL or HIGH finding was verified. The LOW findings are code-read only, since I could not run git or the tests.…
- decision 2026-11-29: T-7608 step 6: the cold rival read leftover does not block the fill write; the read starts detached after the write
- similar past tasks were M: consider --tier M
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_batch_T6632.py, plugin/tests/test_serve.py
## Measurements
none: not measured by the builder
## Lessons
- none: not stated by the builder
## Files touched
- plugin/tests/test_serve.py
- plugin/lib/sampo/serve.py
