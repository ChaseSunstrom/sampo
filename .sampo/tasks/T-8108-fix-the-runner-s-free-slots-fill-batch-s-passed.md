---
id: T-8108
type: FIX
tier: M
status: done
priority: normal
scope: [plugin/tests/run.py, plugin/commands/backlog.md, plugin/tests/test_run_slots.py, plugin/tests/test_slots.py, plugin/tests/test_batch.py, plugin/tests/test_backlog.py]
depends_on: []
source: user
created: 2026-11-29T17:24:20Z
updated: 2026-11-29T19:23:54Z
asked: derived
planned_by: run-plan
plan_verify: [python3 plugin/tests/run.py test_run_slots test_slots, python3 plugin/tests/run.py test_batch test_backlog]
builder_model: haiku
base: 20d40050e817db5b79f0e97340fb36315b61efd0
base_tree: 62e4df4974029bb2afa6be5671daef34e07ee5e4
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-29T17:30:21Z
plan0_scope: [plugin/tests/run.py, plugin/commands/backlog.md, plugin/tests/test_run_slots.py, plugin/tests/test_slots.py, plugin/tests/test_batch.py, plugin/tests/test_backlog.py]
builder_returned: 2026-11-29T17:56:07Z
returned_tip: 8e33a29bdee0c3dbdd1fea9d31ef945c2690b64a
pilot_for: 2026-11-29T17:56:07Z
review_tree: fb555adddb71
deferred_to: T-8130
deferred_tree: fb555adddb71
reviewed_tip: 5845db9c37c838b19f8a4bfac1a0bf44288b8ff4
ptier: normal
ptier_why: claimed M; 235 changed lines
accepted_tip: 5845db9c37c838b19f8a4bfac1a0bf44288b8ff4
accepted_at: 1795975576.8
pilot_outcome: accepted
pilot_reason: 
pilot_done_for: 2026-11-29T17:56:07Z
pilot_done_tip: dcda1f4109564727aac14744fdf8911703afc1ee
pilot_done_at: 2026-11-29T18:06:17Z
lane_stop: merged 2026-11-29T19:21:57Z
verified: strong
---
# FIX: the runner's free slots fill: _batch's passed-task holds stop starving free tasks, the tally mirrors _batch, the backlog pass plans past room
## Raw request
> FIX: the runner's free slots fill: _batch's passed-task holds stop starving free tasks, the tally mirrors _batch, the backlog pass plans past room
## Interpretation
Reading 1 (chosen): the runner reports '1 slot(s) free, none filled; queue: ... 2 free' for hours because _batch's pool-mode holds widen every task passed over for a running lane by co-change pairs and hubs, so 43 passed tasks cover most of the tree and block the few free ones; _held_back does not model those holds, so its tally says 'free' while nothing can fill; and the backlog plan pass scopes only `room` (1) task per round, which then lands in 'files overlap a lane', so planning never gets ahead. Reading 2 (ruled out): the slot is idle because no task is truly runnable; ruled out because the tally itself names 2 free tasks and 35 plan-gap / 64 no-scope tasks that one planning call could scope.
## Assumptions (confidence)
## Acceptance criteria
- [x] a free task whose files only meet a hub-widened footprint of a task passed over for a running lane fills the free slot, and _held_back never counts as free a task _batch would skip — verify with `python3 plugin/tests/run.py test_serve -k FillStarve`
- [x] the backlog plan pass scopes up to PLAN_MANY_MAX tasks even when one slot is free — verify with `python3 plugin/tests/run.py test_serve -k PlanAhead`
## Non-goals
## Approach (options → choice → why)
Option 1: narrow the hold: a task passed over for a running lane holds only its own scope files (no pair/hub widening) against later tasks, and _held_back mirrors _batch exactly (same hold set, share-aware head test via _passed_hit); likely outcome: free tasks fill, the tally stops lying, order is still kept for tasks whose own files meet a passed task. Option 2: drop holds entirely in pool mode; fails if: two lanes on the same file start out of queue order and conflict at merge (the reason holds exist). Option 3 (do-less): only fix the tally text; fails if: the slot still sits idle, which is the user-visible defect. Use-what-exists: _passed_hit, _hold, _footprint, PLAN_MANY_MAX are already there; plan-ahead reuses _plan_backlog with PLAN_MANY_MAX in place of room. Choice 1 (80%): it fixes the idle slot and the tally with the smallest change and keeps merge-order safety for real file overlaps.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/lanes.py, plugin/lib/sampo/cli.py, docs/map/ops-1.md, plugin/tests/test_run_cache.py, plugin/lib/sampo/train.py; past FIXes T-5386, T-6677, T-6698, T-6896.
## Execution prompt
## Steps
1. [x] red tests: FillStarve (passed-hold hub widening starves a free task; tally says free while nothing fills) and PlanAhead (room=1 scopes only one task)
2. [x] _batch: a task passed over for a running lane holds only its own scope files (no pair/hub widening) against later tasks; _held_back models the same holds and its head-overlap test is share-aware (_passed_hit)
3. [x] _plan_backlog plans up to PLAN_MANY_MAX unplanned heads per round, not room
4. [x] fill refusals: rival answer-count mismatch (T-6841 '9 answers for 8 open rival lines') matches by line id, not count; 'the reply has no entry for it' retries that task alone once
## Resume here
<!-- auto -->
- 2026-11-29T17:45:26Z step 1/4: red tests: FillStarve (passed-hold hub widening starves a free task; tally says free while nothing fills) and PlanAhead (room=1 scopes only one task)
- git: worktree-agent-a5a22c945e021d5eb; 2 uncommitted: plugin/lib/sampo/serve.py, plugin/tests/test_serve.py
- touched since last checkpoint: plugin/tests/test_serve.py, plugin/lib/sampo/serve.py
## Docs impact
none: not stated by the builder
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_serve -k FillStarve` → ✗ exit 1 · run.py: no test matches test_serve with -k FillStarve [ran] [world c30dcdb9a4] (2026-11-29T17:26:09Z)
- (ac 2) `python3 plugin/tests/run.py test_serve -k PlanAhead` → ✗ exit 1 · run.py: no test matches test_serve with -k PlanAhead [ran] [world c30dcdb9a4] (2026-11-29T17:26:09Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k FillStarve` → ✗ exit 1 · run.py: no test matches test_serve with -k FillStarve [ran] [world c30dcdb9a4] (2026-11-29T17:26:32Z)
- (ac 2) `python3 plugin/tests/run.py test_serve -k PlanAhead` → ✗ exit 1 · run.py: no test matches test_serve with -k PlanAhead [ran] [world c30dcdb9a4] (2026-11-29T17:26:32Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k FillStarve` → ✗ exit 1 · Ran 1 tests in 7.4s (1 jobs, 16 at a time; slowest: FillStarve 1s; cpu 5.9 s) / FAILED (1 classes: test_serve.FillStarve) [ran] [tree adbce13c831e] [world c30dcdb9a4] (2026-11-29T17:40:33Z)
- (ac 2) `python3 plugin/tests/run.py test_serve -k PlanAhead` → ✗ exit 1 · Ran 1 tests in 5.3s (1 jobs, 16 at a time; slowest: PlanHeads 1s; cpu 1.8 s) / FAILED (1 classes: test_serve.PlanHeads) [ran] [tree adbce13c831e] [world c30dcdb9a4] (2026-11-29T17:40:40Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k FillStarve` → ✗ exit 1 · Ran 1 tests in 3.9s (1 jobs, 16 at a time; slowest: FillStarve 1s; cpu 1.6 s) / FAILED (1 classes: test_serve.FillStarve) [ran] [tree b9d4d0cdf704] [world c30dcdb9a4] (2026-11-29T17:41:12Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k FillStarve` → exit 0 · Ran 1 tests in 2.4s (1 jobs, 16 at a time; slowest: FillStarve 1s; cpu 1.6 s) / OK [ran] [tree c3a879111ddb] [world c30dcdb9a4] (2026-11-29T17:43:52Z)
- (step 2) `python3 plugin/tests/run.py test_serve -k FillStarve` → exit 0 · Ran 1 tests in 2.4s (1 jobs, 16 at a time; slowest: FillStarve 1s; cpu 1.6 s) / OK [ran] [tree c3a879111ddb] [world c30dcdb9a4] (2026-11-29T17:43:52Z)
- (ac 2) `python3 plugin/tests/run.py test_serve -k PlanAhead` → exit 0 · Ran 1 tests in 2.6s (1 jobs, 16 at a time; slowest: PlanHeads 1s; cpu 1.8 s) / OK [ran] [tree c3a879111ddb] [world c30dcdb9a4] (2026-11-29T17:43:56Z)
- (step 3) `python3 plugin/tests/run.py test_serve -k PlanAhead` → exit 0 · Ran 1 tests in 2.6s (1 jobs, 16 at a time; slowest: PlanHeads 1s; cpu 1.8 s) / OK [ran] [tree c3a879111ddb] [world c30dcdb9a4] (2026-11-29T17:43:56Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k FillStarve` → exit 0 · Ran 1 tests in 1.9s (1 jobs, 16 at a time; slowest: FillStarve 0s; cpu 1.5 s) / OK [ran] [tree d2edc832454e] [world c30dcdb9a4] (2026-11-29T17:44:48Z)
- (step 4) `python3 plugin/tests/run.py test_serve -k FillStarve` → exit 0 · Ran 1 tests in 1.9s (1 jobs, 16 at a time; slowest: FillStarve 0s; cpu 1.5 s) / OK [ran] [tree d2edc832454e] [world c30dcdb9a4] (2026-11-29T17:44:48Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k FillStarve` → exit 0 · Ran 1 tests in 3.2s (1 jobs, 16 at a time; slowest: FillStarve 1s; cpu 1.6 s) / OK [ran] [tree 6f4bb6601be40c152433ceadc47330907d3d606c] [world c30dcdb9a4] (2026-11-29T17:56:25Z)
- (ac 2) `python3 plugin/tests/run.py test_serve -k PlanAhead` → exit 0 · Ran 1 tests in 5.9s (1 jobs, 16 at a time; slowest: PlanHeads 3s; cpu 1.9 s) / OK [ran] [tree 6f4bb6601be40c152433ceadc47330907d3d606c] [world c30dcdb9a4] (2026-11-29T17:56:25Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 6f4bb6601be4] (2026-11-29T18:03:21Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 6f4bb6601be4] (2026-11-29T18:03:21Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree fb555adddb71] (2026-11-29T18:06:06Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree fb555adddb71] (2026-11-29T18:06:07Z)
- (audit intent) `fm audit run (findings deferred to T-8130)` → ok [tree fb555adddb71] (2026-11-29T18:06:07Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k FillStarve` → exit 0 · Ran 1 tests in 2.6s (1 jobs, 16 at a time; slowest: FillStarve 1s; cpu 1.7 s) / OK [ran] [tree ce472cda5dcc] [world c30dcdb9a4] (2026-11-29T19:23:18Z)
- (ac 2) `python3 plugin/tests/run.py test_serve -k PlanAhead` → exit 0 · Ran 1 tests in 2.9s (1 jobs, 16 at a time; slowest: PlanHeads 1s; cpu 1.8 s) / OK [ran] [tree ce472cda5dcc] [world c30dcdb9a4] (2026-11-29T19:23:18Z)
- (step 1) `python3 plugin/tests/run.py test_serve -k FillStarve` → exit 0 · Ran 1 tests in 2.6s (1 jobs, 16 at a time; slowest: FillStarve 1s; cpu 1.7 s) / OK [ran] [tree ce472cda5dcc] [world c30dcdb9a4] (2026-11-29T19:23:18Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 5845db9c37)` → as recorded before the merge, after lane tip 5845db9c37 [tree ce472cda5dcc] (2026-11-29T19:23:18Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 5845db9c37)` → as recorded before the merge, after lane tip 5845db9c37 [tree ce472cda5dcc] (2026-11-29T19:23:18Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 5845db9c37)` → as recorded before the merge, after lane tip 5845db9c37 [tree ce472cda5dcc] (2026-11-29T19:23:18Z)
## Log
- 2026-11-29T17:24:20Z created
- 2026-11-29T17:25:21Z planning pass: wrote interpretation, approach from one model call
- 2026-11-29T17:25:29Z planning pass: scope plugin/tests/run.py, plugin/commands/backlog.md, plugin/tests/test_run_slots.py, plugin/tests/test_slots.py, plugin/tests/test_batch.py, plugin/tests/test_backlog.py
- 2026-11-29T17:26:43Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-8108.builder.md
- 2026-11-29T17:30:21Z focused
- 2026-11-29T17:30:21Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-29T17:30:37Z focused
- 2026-11-29T19:21:57Z merged worktree-agent-a5a22c945e021d5eb in merge train
- 2026-11-29T19:22:49Z scope: widened by the lane diff reviewed and merged at tip 5845db9c37 (land)
- 2026-11-29T19:22:49Z steps settled (land): step 1 took criterion 1's run (python3 plugin/tests/run.py test_serve -k FillStarve)
- 2026-11-29T19:23:25Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-29T19:23:37Z done
- 2026-11-29T19:23:37Z land: close commit pending
- 2026-11-29T19:23:52Z committed 1b7f558b9f (1 file)
- 2026-11-29T19:23:53Z land: close committed
- 2026-11-29T19:23:54Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a5a22c945e021d5eb
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-7608 [FIX M, done, 7 steps] Runner plan fill: L tasks' Risks gap fillable, and every refused fill entry logged with its reason — lesson: An all-or-nothing pass must na…
- T-7119 [FIX M, done, 4 steps] The queue runner fills 2 of 16 slots (2026-11-26 22:03: '3 slots free, none filled; 240… — lesson: A trigger gated on the queue head starve…
- T-7702 [FIX M, done, 2 steps] Runner fills free slots past a file-blocked head or the scan cap; a lane close leaves a whole-suite affected set to the land's gate — lesso…
- decision 2026-11-29: T-7608 step 7: a free slot whose head is file-blocked plans the first unscoped task below it
- similar finished tasks took 2–7 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_backlog.py, plugin/tests/test_board.py, plugin/tests/test_check_progress.py, plugin/tests/test_cost.py, plugin/tests/test_docexamples.py, pl…
## Measurements
none: not measured by the builder
## Why not caught
none: not given by the lane's builder (drafted by the land; no catch-it-earlier follow-up is filed)
## Lessons
- none: not stated by the builder
## Files touched
- plugin/tests/test_serve.py
- plugin/lib/sampo/serve.py
