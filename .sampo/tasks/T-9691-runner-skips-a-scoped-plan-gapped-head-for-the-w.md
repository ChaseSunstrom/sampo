---
id: T-9691
type: FIX
tier: M
status: done
priority: urgent
scope: [plugin/lib/sampo/serve.py, plugin/tests/test_serve.py]
depends_on: []
source: discovered
created: 2026-12-01T21:57:38Z
updated: 2026-12-02T16:22:11Z
asked: derived
base: befaa293af89e2197b415480a19ca99d36554097
base_tree: aa5dd7662552e404be809b368eb2e79e41b373d0
predict_minutes: 44
predict_attempts: 1
plan0_at: 2026-12-01T23:51:53Z
plan0_scope: [plugin/lib/sampo/serve.py, plugin/tests/test_serve.py]
builder_model: haiku
review_tree: e86e93453eaa
changes_asked: abd01da5a61d2b048
changes_asked_at: 2026-12-02T01:24:19Z
changes_asked_tree: e86e93453eaa
ptier: normal
ptier_why: claimed M; 137 changed lines
verified: ok
dead_ask_said: 088b01f5563dd92a40e1f518d660bca59992bd44
reviewed_tip: c8a7ce379a053b0bdb4ed1cae2712ed35044c2dd
accepted_tip: c8a7ce379a053b0bdb4ed1cae2712ed35044c2dd
accepted_at: 1796207574.7
pilot_outcome: accepted
pilot_reason: 
lane_stop: merged 2026-12-02T16:19:43Z
lane_stop_tip: c8a7ce379a053b0bdb4ed1cae2712ed35044c2dd
run_kept: ~/.claude/foreman.lanes/T-9691
recoveries: [run_unfinished@2026-12-02T00:31:01Z]
---
# Runner skips a scoped plan-gapped head for the whole run (L cold rival reads, fillable gaps) and prints 'needs S/M' instead of its gap
## Raw request
> Runner skips a scoped plan-gapped head for the whole run (L cold rival reads, fillable gaps) and prints 'needs S/M' instead of its gap
## Interpretation
Reading 1 (taken): a scoped planned head held by a lane gap (an L cold read, a Criteria or Steps gap a fill could write) is skipped for the whole run: the pool keeps it out of gapped because _replan_due treats every scoped id in gapped as due at once (T-7148's shortcut for a task scoped after its gap), so putting it there would replan it every tick; and _plan_group / _plan_backlog never take scoped tasks, so their fills and cold reads start only when they head the queue. Meanwhile the slot idles. The fix: a lane-gapped head waits PLAN_RETRY in gapped whatever its scope, its line names its real gap, and the backlog pass fills scoped tasks too. Reading 2 (ruled out): drop the scope shortcut from _replan_due; ruled out because a task a person scopes after its no-scope gap should still go at once.
## Assumptions (confidence)
## Acceptance criteria
- [x] A scoped planned head with a lane gap goes into gapped (not skipped for the whole run), is not replanned before PLAN_RETRY, is replanned after it, and its pool line names its real gap, never 'needs S/M, planned, a scope, nothing pending' — verify with `python3 plugin/tests/run.py test_serve -k ScopedGapRetry`
- [x] A task with no scope when gapped and scoped later is still due at once (T-7148's shortcut kept) — verify with `python3 plugin/tests/run.py test_serve -k ScopedGapRetry`
- [x] _plan_group admits a scoped planned task whose gaps a fill holds or whose only gap is the cold rival read, and still refuses a scoped task with an approval or Undo gap — verify with `python3 plugin/tests/run.py test_serve -k ScopedGapRetry`
## Non-goals
## Approach (options → choice → why)
1. Remember the scope at gap time: the pool records each lane-gapped id in a set (scoped_at_gap) beside gapped; _replan_due applies the scope shortcut only to ids not in it, so those wait PLAN_RETRY; the lane-gap branch adds scoped heads to gapped and prints c.gap_line(_lane_gaps(...)[0]) instead of the 'needs S/M' default; _plan_group admits scoped planned lane-tier tasks whose _fill_entry is non-None or whose only gap is the cold rival read, cheap filters (tier, status, waits_on_user, open deps) first; likely outcome: scoped L heads fill in the background and their slots go to the next task. 2. Store (time, kind) tuples in gapped and key the shortcut on kind == 'scope'; fails if: other readers of gapped (retry_note, tests) expect a float. 3. Re-check _lane_gaps on skipped heads each tick and release them once clear; fails if: a _lane_gaps call per skipped head per tick costs more than the slots it frees. 4. Do less: only the _plan_group change; fails if: a head skipped for the run stays skipped after its gap fills. 5. Use what exists: _fill_entry already says which gaps a fill writes, _cold_read_within already starts the cold rival read from the pass budget, _plan_backlog already runs the group off the critical path, and PLAN_RETRY already times a gapped retry; option 1 only widens who they admit, no new gap reader; fails if: _fill_entry's tier/status guard rejects scoped tasks for another reason, so read it first. Choice 1 built on 5 (75%).
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/lanes.py, plugin/tests/test_parallel.py, CHANGELOG.md, plugin/lib/sampo/cli.py, plugin/lib/sampo/hooks.py; past FIXes T-6399, T-6409, T-6412, T-6444, T-6480.
## Execution prompt
## Steps
1. [x] Failing tests in test_serve class ScopedGapRetry on a fixture project: a scoped planned M head with a Criteria gap; _replan_due with a fake clock before and after PLAN_RETRY; the pool line text; _plan_group over a scoped fillable task and a scoped approval-gap task
2. [x] serve.py: scoped_at_gap beside gapped in the pool, the lane-gap branch adding scoped heads with their real gap line, _replan_due's shortcut skipping scoped_at_gap ids, _plan_group admitting fillable scoped tasks
## Resume here
<!-- auto -->
- 2026-12-02T01:23:03Z steps 2/2 done
- git: foreman/T-9691; 0 uncommitted
## Docs impact
none: not stated by the builder
## Verification evidence
- (ac 1) `timeout 900 python3 plugin/tests/run.py test_serve -k ScopedGapRetry 2>&1 | tail -80` → ✗ exit 1 · Ran 4 tests in 6.1s (1 jobs, 14 at a time; slowest: ScopedGapRetry 1s; cpu 5.8 s) / FAILED (1 classes: test_serve.ScopedGapRetry) [ran] [tree ace8745b6706] [world c30dcdb9a4] (2026-12-01T23:53:37Z)
- (ac 2) `timeout 900 python3 plugin/tests/run.py test_serve -k ScopedGapRetry 2>&1 | tail -80` → ✗ exit 1 · Ran 4 tests in 6.1s (1 jobs, 14 at a time; slowest: ScopedGapRetry 1s; cpu 5.8 s) / FAILED (1 classes: test_serve.ScopedGapRetry) [ran] [tree ace8745b6706] [world c30dcdb9a4] (2026-12-01T23:53:37Z)
- (ac 3) `timeout 900 python3 plugin/tests/run.py test_serve -k ScopedGapRetry 2>&1 | tail -80` → ✗ exit 1 · Ran 4 tests in 6.1s (1 jobs, 14 at a time; slowest: ScopedGapRetry 1s; cpu 5.8 s) / FAILED (1 classes: test_serve.ScopedGapRetry) [ran] [tree ace8745b6706] [world c30dcdb9a4] (2026-12-01T23:53:37Z)
- (ac 1) `timeout 900 python3 plugin/tests/run.py test_serve -k ScopedGapRetry 2>&1 | tail -40` → exit 0 · Ran 5 tests in 2.1s (1 jobs, 14 at a time; slowest: ScopedGapRetry 1s; cpu 1.9 s) / OK [ran] [tree 96502a80c019] [world c30dcdb9a4] (2026-12-01T23:54:30Z)
- (ac 2) `timeout 900 python3 plugin/tests/run.py test_serve -k ScopedGapRetry 2>&1 | tail -40` → exit 0 · Ran 5 tests in 2.1s (1 jobs, 14 at a time; slowest: ScopedGapRetry 1s; cpu 1.9 s) / OK [ran] [tree 96502a80c019] [world c30dcdb9a4] (2026-12-01T23:54:30Z)
- (ac 3) `timeout 900 python3 plugin/tests/run.py test_serve -k ScopedGapRetry 2>&1 | tail -40` → exit 0 · Ran 5 tests in 2.1s (1 jobs, 14 at a time; slowest: ScopedGapRetry 1s; cpu 1.9 s) / OK [ran] [tree 96502a80c019] [world c30dcdb9a4] (2026-12-01T23:54:30Z)
- (step 2) `timeout 900 python3 plugin/tests/run.py test_serve -k ScopedGapRetry 2>&1 | tail -40` → exit 0 · Ran 5 tests in 2.1s (1 jobs, 14 at a time; slowest: ScopedGapRetry 1s; cpu 1.9 s) / OK [ran] [tree 96502a80c019] [world c30dcdb9a4] (2026-12-01T23:54:30Z)
- (step 1) `python3 plugin/tests/run.py test_serve -k ScopedGapRetry` → exit 0 · Ran 5 tests in 2.1s (1 jobs, 14 at a time; slowest: ScopedGapRetry 1s; cpu 1.9 s) / OK [ran] [tree 96502a80c019] [world c30dcdb9a4] (2026-12-01T23:55:20Z)
- (step 2) `python3 plugin/tests/run.py test_serve` → exit 0 · Ran 2 tests in 8.1s (2 jobs, 14 at a time; slowest: Served 1s, Checks 0s; cpu 7.3 s); 249 more green in the cache / OK [ran] [tree 96502a80c019] [world c30dcdb9a4] (2026-12-01T23:55:29Z)
- `python3 plugin/tests/run.py test_serve -k ScopedGapRetry` → ✗ exit 1 · Ran 5 tests in 5.4s (1 jobs, 14 at a time; slowest: ScopedGapRetry 1s; cpu 5.2 s) / FAILED (1 classes: test_serve.ScopedGapRetry) (start tree + this task's tests) [ran] [tree 96502a80c019] [world c30dcdb9a4] (2026-12-01T23:55:52Z)
- `python3 plugin/tests/run.py test_serve -k ScopedGapRetry` → exit 0 · Ran 5 tests in 2.1s (1 jobs, 14 at a time; slowest: ScopedGapRetry 1s; cpu 1.9 s) / OK [ran] [tree 96502a80c019] [world c30dcdb9a4] (2026-12-01T23:55:52Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k ScopedGapRetry` → OK: Ran 5 tests (2026-12-01T23:55:55Z)
- (ac 2) `python3 plugin/tests/run.py test_serve -k ScopedGapRetry` → OK: Ran 5 tests (2026-12-01T23:55:55Z)
- (ac 3) `python3 plugin/tests/run.py test_serve -k ScopedGapRetry` → OK: Ran 5 tests (2026-12-01T23:55:56Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k ScopedGapRetry 2>&1 | tail -n 30` → exit 0 · Ran 6 tests in 3.4s (1 jobs, 14 at a time; slowest: ScopedGapRetry 2s; cpu 2.8 s) / OK [ran] [tree 207e26b9e52d] [world c30dcdb9a4] (2026-12-01T23:59:58Z)
- (ac 2) `python3 plugin/tests/run.py test_serve -k ScopedGapRetry 2>&1 | tail -n 30` → exit 0 · Ran 6 tests in 3.4s (1 jobs, 14 at a time; slowest: ScopedGapRetry 2s; cpu 2.8 s) / OK [ran] [tree 207e26b9e52d] [world c30dcdb9a4] (2026-12-01T23:59:58Z)
- (ac 3) `python3 plugin/tests/run.py test_serve -k ScopedGapRetry 2>&1 | tail -n 30` → exit 0 · Ran 6 tests in 3.4s (1 jobs, 14 at a time; slowest: ScopedGapRetry 2s; cpu 2.8 s) / OK [ran] [tree 207e26b9e52d] [world c30dcdb9a4] (2026-12-01T23:59:58Z)
- (audit intent) `fm-reviewer pass (intent/adversary/edge) found 1 HIGH (backlog-path scoped member replanned every wake) + 1 MEDIUM (no backlog-path test) + 1 LOW (only first held gap named); all fixed and tested: ScopedGapRetry 6 OK, test_serve 241 OK exit 0` → criteria 1-3 each proven by a ScopedGapRetry test [tree 207e26b9e52d] (2026-12-02T00:01:16Z)
- (audit adversary) `fm-reviewer pass (intent/adversary/edge) found 1 HIGH (backlog-path scoped member replanned every wake) + 1 MEDIUM (no backlog-path test) + 1 LOW (only first held gap named); all fixed and tested: ScopedGapRetry 6 OK, test_serve 241 OK exit 0` → scoped member the backlog fill cannot write waits PLAN_RETRY, not the next wake [tree 207e26b9e52d] (2026-12-02T00:01:16Z)
- (audit edge) `fm-reviewer pass (intent/adversary/edge) found 1 HIGH (backlog-path scoped member replanned every wake) + 1 MEDIUM (no backlog-path test) + 1 LOW (only first held gap named); all fixed and tested: ScopedGapRetry 6 OK, test_serve 241 OK exit 0` → Undo/approval gap still refused in _plan_group; multi-gap reason counts the rest [tree 207e26b9e52d] (2026-12-02T00:01:16Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k ScopedGapRetry` → exit 0 · Ran 6 tests in 2.1s (1 jobs, 14 at a time; slowest: ScopedGapRetry 1s; cpu 1.9 s) / OK [ran] [tree e86e93453eaa0decc23568ea682fa866f63733b2] [world c30dcdb9a4] (2026-12-02T00:01:52Z)
- (ac 2) `python3 plugin/tests/run.py test_serve -k ScopedGapRetry` → exit 0 · Ran 6 tests in 2.1s (1 jobs, 14 at a time; slowest: ScopedGapRetry 1s; cpu 1.9 s) / OK [ran] [tree e86e93453eaa0decc23568ea682fa866f63733b2] [world c30dcdb9a4] (2026-12-02T00:01:52Z)
- (ac 3) `python3 plugin/tests/run.py test_serve -k ScopedGapRetry` → exit 0 · Ran 6 tests in 2.0s (1 jobs, 14 at a time; slowest: ScopedGapRetry 1s; cpu 1.8 s) / OK [ran] [tree e86e93453eaa0decc23568ea682fa866f63733b2] [world c30dcdb9a4] (2026-12-02T00:01:52Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree e86e93453eaa] (2026-12-02T00:04:31Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree e86e93453eaa] (2026-12-02T00:04:32Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree e86e93453eaa] (2026-12-02T00:04:32Z)
- (ac 1) `timeout 900 python3 plugin/tests/run.py test_serve -k ScopedGapRetry 2>&1 | tail -30` → exit 0 · Ran 7 tests in 8.7s (1 jobs, 14 at a time; slowest: ScopedGapRetry 5s; cpu 3.9 s) / OK [ran] [tree 42abd13c4416] [world c30dcdb9a4] (2026-12-02T01:26:01Z)
- (ac 2) `timeout 900 python3 plugin/tests/run.py test_serve -k ScopedGapRetry 2>&1 | tail -30` → exit 0 · Ran 7 tests in 8.7s (1 jobs, 14 at a time; slowest: ScopedGapRetry 5s; cpu 3.9 s) / OK [ran] [tree 42abd13c4416] [world c30dcdb9a4] (2026-12-02T01:26:01Z)
- (ac 3) `timeout 900 python3 plugin/tests/run.py test_serve -k ScopedGapRetry 2>&1 | tail -30` → exit 0 · Ran 7 tests in 8.7s (1 jobs, 14 at a time; slowest: ScopedGapRetry 5s; cpu 3.9 s) / OK [ran] [tree 42abd13c4416] [world c30dcdb9a4] (2026-12-02T01:26:01Z)
- (audit edge) `ran test_serve ScopedGapRetry and OneWorkerPerLane on the merged lane tip c8a7ce379a; HeldStartWaits compared on trunk` → 8 tests OK; HeldStartWaits red on trunk too (0 != 1 after 125 s), not from this lane [tree 8cc47484cfde] (2026-12-02T10:32:41Z)
- (audit intent) `read the serve.py diff against the merge base: _run_pool, _replan_due, _skip_reason, _lane_gap_admitted` → a scoped head a lane gap holds is gapped and planned again after PLAN_RETRY instead of skipped for the whole run, and its skip line names the lane gap; matches the task's ask [tree 8cc47484cfde] (2026-12-02T10:32:42Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip c8a7ce379a)` → as recorded before the merge, after lane tip c8a7ce379a [tree 5ad6a2e0d8b3] (2026-12-02T16:20:28Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip c8a7ce379a)` → as recorded before the merge, after lane tip c8a7ce379a [tree 5ad6a2e0d8b3] (2026-12-02T16:20:28Z)
## Log
- 2026-12-01T21:57:38Z created
- 2026-12-01T22:06:06Z set priority=urgent
- 2026-12-01T23:51:51Z lane: ~/.claude/foreman.lanes/T-9691 on foreman/T-9691
- 2026-12-01T23:51:53Z focused
- 2026-12-01T23:51:53Z predicted from its closes: 44 min, 1 attempt(s)
- 2026-12-01T23:52:03Z focused
- 2026-12-01T23:54:34Z hypothesis: a scoped planned head held by a lane gap hits the permanent skip in the run's lane-gap branch (scoped heads never enter gapped, so _replan_due never frees them); fixed by scoped_at_gap + _lane_gap_admitted + _skip_reason. Red before the change: 4 of 4 failed (TypeError on _replan_due, permanent skip, group missing the fillable head).
- 2026-12-02T00:01:24Z done
- 2026-12-02T00:01:30Z committed 47e3f15f8c (3 files)
- 2026-12-02T00:01:44Z fm run: its session returned; the lane pilot reviews it
- 2026-12-02T00:05:09Z land: parked: its change lands in plugin/tests/test_serve.py::test_a_kept_lane_whose_task_is_blocked_is_listed_after_the_quiet_window (task T-9685 (session 7fb31ee3)), plugin/tests/test_serve.py::test_a_kept_lane_whose_worker_exited_is_not_finished_by_the_quiet_window (task T-9685 (session 7fb31ee3)), plugin/tes…
- 2026-12-02T12:04:12Z land: parked: its change lands in plugin/lib/sampo/serve.py::_plan_backlog (task T-10017 (session a49d0ede)), plugin/lib/sampo/serve.py::_plan_group (task T-10017 (session a49d0ede)), plugin/tests/test_serve.py::test_PlanBacklog_a_scoped_task_held (task T-10017 (session a49d0ede)), plugin/tests/test_serve.py::te…
- 2026-12-02T16:19:43Z merged foreman/T-9691 in merge train
- 2026-12-02T16:20:42Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-12-02T16:21:18Z done
- 2026-12-02T16:21:18Z land: close commit pending
- 2026-12-02T16:22:09Z land: close committed
- 2026-12-02T16:22:11Z lane removed: ~/.claude/foreman.lanes/T-9691
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-9177 [FIX M, active, 3 steps] Runner plan fill leaves heads gapped: missing reply entries never re-asked, a once-started planned task never filled, the idle tally hide…
- T-7608 [FIX M, done, 7 steps] Runner plan fill: L tasks' Risks gap fillable, and every refused fill entry logged with its reason — lesson: An all-or-nothing pass must na…
- T-9305 [FIX M, done, 5 steps] Runner planning pass rewrites the scope of a task whose plan already set one: T-9304 got… — lesson: A plan's scope is the task's only when …
- decision 2026-11-27: T-7054: a queued task a planning pass cannot scope (or no lane can take) is skipped for the run, in serve and non-serve pools, so the pool goes on
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_batch_T6632.py, plugin/tests/test_serve.py
## Why not caught
the lane-gap branch skipped scoped heads for the run and no test covered the planning-pass fallthrough: the default 'needs S/M' line was never asserted against a real gap
## Lessons
- A shortcut keyed on 'scoped' must check why the task is gapped before it skips the wait; scoped-before-gap and scoped-after-gap need different due times
- none: not stated by the builder
## Files touched
- plugin/lib/sampo/serve.py
- plugin/tests/test_serve.py
## Measurements
none: not measured by the builder
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
