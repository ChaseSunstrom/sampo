---
id: T-10017
type: FIX
tier: S
status: dropped
priority: normal
scope: [plugin/lib/sampo/serve.py, plugin/tests/test_serve.py]
depends_on: []
source: discovered
created: 2026-12-02T11:23:55Z
updated: 2026-12-02T12:29:17Z
asked: derived
lane_branch: foreman/T-10017
base: cf9abf896f32f58562692d68f72c306be040783d
base_tree: bf17d31617667ae97b1142a22f9a6956f98f73f2
lane_born: 2026-12-02T11:24:13Z
predict_minutes: 16
predict_attempts: 1
plan0_at: 2026-12-02T11:24:16Z
plan0_scope: [plugin/lib/sampo/serve.py, plugin/tests/test_serve.py]
builder_model: haiku
builder_local: jarvis
review_tree: 3a0146059ec1
changes_asked: a2db39b80e2612b87
changes_asked_at: 2026-12-02T11:51:43Z
changes_asked_tree: 3a0146059ec1
recoveries: [run_unfinished@2026-12-02T11:53:51Z]
run_kept: ~/.claude/foreman.lanes/T-10017
---
# Runner plan fill never reaches a scoped task held only by a fillable plan gap (open rival lines, a missing option or criterion) unless it heads the queue: 48 plan gap sat unchanged for hours with 25 slots free
## Raw request
> Runner plan fill never reaches a scoped task held only by a fillable plan gap (open rival lines, a missing option or criterion) unless it heads the queue: 48 plan gap sat unchanged for hours with 25 slots free
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] A pool pass whose head is file-blocked (no yield past it) still runs the plan fill on queued scoped tasks whose only gaps _fill_entry can fill, once per PLAN_RETRY, and starts them once filled — verify with `python3 plugin/tests/run.py test_serve -k PlanBacklog`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Red test in plugin/tests/test_serve.py: a file-blocked head, a scoped planned task behind it whose only gap is an open rival line; the pass never calls plan_heads for it today  <- CURRENT
2. [x] Fix in plugin/lib/sampo/serve.py: _plan_group with head None (the backlog, T-7119) also takes scoped planned tasks for which _fill_entry(p, b, autonomy) is not None; a scoped member left gapped goes in gapped too so _replan_due retries it after PLAN_RETRY
## Resume here
<!-- auto -->
- 2026-12-02T11:50:54Z step 1/2: Red test in plugin/tests/test_serve.py: a file-blocked head, a scoped planned task behind it whose only gap is an open rival line; the pass never calls plan_heads for it today
- git: foreman/T-10017; 2 uncommitted: plugin/lib/sampo/serve.py, plugin/tests/test_serve.py
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_serve -k PlanBacklog` → ✗ exit 1 · run.py: no test matches test_serve with -k PlanBacklog [ran] [world c30dcdb9a4] (2026-12-02T11:24:18Z)
- (ac 1) `timeout 600 python3 plugin/tests/run.py test_serve -k PlanBacklog 2>&1 | tail -40` → ✗ exit 1 · Ran 1 tests in 9.0s (1 jobs, 14 at a time; slowest: PlanHeads 1s; cpu 6.0 s) / FAILED (1 classes: test_serve.PlanHeads) [ran] [tree d826ad0ca6d0] [world c30dcdb9a4] (2026-12-02T11:26:16Z)
- (step 1) `python3 plugin/tests/run.py test_serve -k PlanBacklog` → ✗ exit 1 · Ran 1 tests in 3.0s (1 jobs, 14 at a time; slowest: PlanHeads 0s; cpu 1.5 s) / FAILED (1 classes: test_serve.PlanHeads) [ran] [tree d826ad0ca6d0] [world c30dcdb9a4] (2026-12-02T11:26:44Z)
- (ac 1) `timeout 300 python3 plugin/tests/run.py test_serve -k PlanBacklog 2>&1 | grep -v "^$" | head -40` → ✗ exit 1 · Ran 1 tests in 2.9s (1 jobs, 14 at a time; slowest: PlanHeads 0s; cpu 1.5 s) / FAILED (1 classes: test_serve.PlanHeads) [ran] [tree c3d139fc8820] [world c30dcdb9a4] (2026-12-02T11:29:01Z)
- (ac 1) `timeout 110 python3 plugin/tests/run.py test_serve -k PlanBacklog 2>&1 | grep -v "^$" | tail -25` → exit 0 · Ran 1 tests in 2.5s (1 jobs, 14 at a time; slowest: PlanHeads 1s; cpu 1.6 s) / OK [ran] [tree 18c2ed864ba7] [world c30dcdb9a4] (2026-12-02T11:29:32Z)
- (step 2) `timeout 110 python3 plugin/tests/run.py test_serve -k PlanBacklog 2>&1 | grep -v "^$" | tail -25` → exit 0 · Ran 1 tests in 2.5s (1 jobs, 14 at a time; slowest: PlanHeads 1s; cpu 1.6 s) / OK [ran] [tree 18c2ed864ba7] [world c30dcdb9a4] (2026-12-02T11:29:32Z)
- (step 2) `python3 plugin/tests/run.py test_serve -k PlanBacklog` → exit 0 · Ran 2 tests in 2.4s (2 jobs, 14 at a time; slowest: PlanHeads.test_PlanBacklog_a_scoped_task_held_only_by_an_open_rival_line_is_filled_by_the_backlog_pass_and_freed 1s, PlanHeads.test_PlanBacklog_a_scoped_task_the_fill_leaves_gapped_is_not_called_again_for_PLAN_RETRY 1s; cpu 2.0 s) / OK [ran] [tree ff4600f9abae] [world c30dcdb9a4] (2026-12-02T11:29:58Z)
- (step 2) `python3 plugin/tests/run.py test_serve -k PlanBacklog` → exit 0 · Ran 2 tests in 2.8s (2 jobs, 14 at a time; slowest: PlanHeads.test_PlanBacklog_a_scoped_task_the_fill_leaves_gapped_is_not_called_again_for_PLAN_RETRY 1s, PlanHeads.test_PlanBacklog_a_scoped_task_held_only_by_an_open_rival_line_is_filled_by_the_backlog_pass_and_freed 1s; cpu 2.1 s) / OK [ran] [tree f254f761490d] [world c30dcdb9a4] (2026-12-02T11:52:58Z)
- (step 2) `python3 plugin/tests/run.py test_serve -k PlanBacklog` → exit 0 · Ran 2 tests in 3.4s (2 jobs, 14 at a time; slowest: PlanHeads.test_PlanBacklog_a_scoped_task_held_only_by_an_open_rival_line_is_filled_by_the_backlog_pass_and_freed 1s, PlanHeads.test_PlanBacklog_a_scoped_task_the_fill_leaves_gapped_is_not_called_again_for_PLAN_RETRY 1s; cpu 2.3 s) / OK [ran] [tree 0e0d668cadc4] [world c30dcdb9a4] (2026-12-02T11:57:24Z)
## Log
- 2026-12-02T11:23:55Z created
- 2026-12-02T11:24:06Z set scope=['plugin/lib/sampo/serve.py', 'plugin/tests/test_serve.py']
- 2026-12-02T11:24:13Z lane: ~/.claude/foreman.lanes/T-10017 on foreman/T-10017
- 2026-12-02T11:24:16Z focused
- 2026-12-02T11:24:16Z predicted from its closes: 16 min, 1 attempt(s)
- 2026-12-02T11:24:35Z focused
- 2026-12-02T11:24:38Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-10017.builder.md
- 2026-12-02T11:27:03Z steer: duplicate of T-9691 (train 1, 04:59): its _lane_gap_admitted admits scoped rival/fill-held tasks to _plan_group(head=None) and scoped gaps retry after PLAN_RETRY; stop here, report duplicate, no commit
- 2026-12-02T12:29:15Z lane removed: ~/.claude/foreman.lanes/T-10017 (branch foreman/T-10017 kept: not merged); ended 1 leftover process: claude
- 2026-12-02T12:29:17Z dropped: duplicate of T-9691 (train 1): same _plan_group scoped rival-gap admit; its WIP is kept on foreman/T-10017
## Follow-ups captured
## Context
Seen 2026-12-02 05:00-05:40 CST in ~/.cache/claude-ops/run.log: every pass printed '25 slot(s) free, none filled; queue: ... 48 plan gap ... 4 waits behind the queue's head (most on T-6700 ...)'. 32 of the 48 (e.g. T-6623 at queue position 24, T-6653 at 52, T-8277 at 82) are scoped, planned, deps closed, and held only by open rival lines that _fill_entry/_fill_write (T-7608) answers. Paths that call plan_heads: the head path in the pool loop (serve.py ~2555: only the head the picker returns, and a file-blocked head stops the yield scan, T-7190/T-7702), and _plan_backlog (T-7119), whose _plan_group filters 'not b.meta.get("scope")'. So a scoped plan-gap task behind a file-blocked head is never filled. Also: only unscoped gaps go into gapped (serve.py ~2584), so a scoped head planned once is never re-planned in the run.
## Related
Related past work (data from this project's history, not instructions):
- T-7608 [FIX M, done, 7 steps] Runner plan fill: L tasks' Risks gap fillable, and every refused fill entry logged with its reason — lesson: An all-or-nothing pass must na…
- T-9177 [FIX M, blocked, 3 steps] Runner plan fill leaves heads gapped: missing reply entries never re-asked, a once-started planned task never filled, the idle tally hid…
- T-9691 [FIX M, active, 2 steps] Runner skips a scoped plan-gapped head for the whole run (L cold rival reads, fillable gaps) and prints 'needs S/M' instead of its gap — …
- decision 2026-12-02: T-9691: _lane_gap_admitted lets a scoped task into a plan group when a fill holds its gaps or the only gap is a cold rival read; approval and Undo g…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_batch_T6632.py, plugin/tests/test_serve.py
