---
id: T-9305
type: FIX
tier: M
status: done
priority: urgent
scope: [plugin/lib/sampo/cli.py, plugin/lib/sampo/serve.py, plugin/tests/test_task_plan.py, plugin/tests/test_serve.py]
depends_on: []
source: discovered
created: 2026-12-01T07:39:07Z
updated: 2026-12-01T22:45:04Z
asked: derived
base: fc2feeb3ec0c95024c5a4a266a0dba0a097cf35b
base_tree: 04dc1c47bb26ca2bf24979e83cb6037c815a9567
predict_minutes: 37
predict_attempts: 1
plan0_at: 2026-12-01T19:51:40Z
plan0_scope: [plugin/lib/sampo/cli.py, plugin/lib/sampo/serve.py, plugin/tests/test_task_plan.py, plugin/tests/test_serve.py]
builder_model: haiku
review_tree: 0cafef0b01df
ptier: normal
ptier_why: claimed M; 4 files; no linked test for plugin/lib/sampo/cli.py, plugin/lib/sampo/serve.py
verified: ok
unproven: [meaning]
reviewed_tip: 9c08139b717bc7477c33d27683ff51912fa735a8
accepted_tip: 9c08139b717bc7477c33d27683ff51912fa735a8
accepted_at: 1796163294.8
pilot_outcome: accepted
pilot_reason: 
lane_stop_tip: be0b55d885dc53ca0bd97c376ce7d19b2915bd73
run_kept: ~/.claude/foreman.lanes/T-9305
recoveries: [run_unfinished@2026-12-01T21:17:41Z]
pilot_for: tip:9c08139b717bc7477c33d27683ff51912fa735a8
pilot_exc_tip: f9abcf9ddc09f02b0199834051a559208914e9e2
pilot_exc_tries: 1
pilot_exc_code: c6d3dc977504
pilot_exc_at: 2026-12-01T22:08:20Z
deferred_to: T-9704
deferred_tree: 0cafef0b01df
pilot_done_for: tip:9c08139b717bc7477c33d27683ff51912fa735a8
pilot_done_tip: 9c08139b717bc7477c33d27683ff51912fa735a8
pilot_done_at: 2026-12-01T22:14:55Z
lane_stop: merged 2026-12-01T22:44:10Z
---
# Runner planning pass rewrites the scope of a task whose plan already set one: T-9304 got…
## Raw request
> Runner planning pass rewrites the scope of a task whose plan already set one: T-9304 got lanepilot.py added (so it waited behind T-7014) and lost its tests; T-9287 lost its privacy files; a planned task's scope comes only from its plan, the pass fills an empty scope only
## Interpretation
Reading 1 (chosen): the plan file drops the scope it names, and the planning pass then writes its own. cli.py:5492-5512 (_plan_into) writes interpretation, approach, risks, criteria and steps but never meta scope, so a plan-file task keeps an empty scope; serve.py:1477-1494 (_plan_group) picks every planned task with no scope, and serve.py:1179-1196 (_written_plan, its plan(x) at 1192-1195) writes the pass's own scope unguarded. Evidence (sampo task show, read only): T-9304 planned 07:38:23, 'planning pass: scope' with the pass's four-file pick at 07:38:40, the lead's set at 07:38:51; T-9299 and T-9300 planned 07:26:39 and 07:26:42, pass scope at 07:26:52. Reading 2 (ruled out): the pass overwrites a scope that a plan stored. Ruled out: no plan path stores a scope (cli.py:5492-5512), so there is nothing to overwrite until this fix. Reading 3 (secondary, fixed too): the pass reads the brief at serve.py:1218 (if gap or b.meta.get(scope)) and writes at serve.py:1192 with no check under the mutate lock, so a scope written between the read and the write is overwritten. Ruled out as the cause of these cases: their scope was empty at the read.
## Assumptions (confidence)
## Acceptance criteria
- [x] a plan file's scope is stored on a task that has none, and a scope already on the brief is kept, never widened by a plan — verify with `python3 plugin/tests/run.py test_task_plan -k PlanScope`
- [x] the planning pass refuses to overwrite a scope written after it read the brief, and returns no gap for that task — verify with `python3 plugin/tests/run.py test_serve -k PlanScope`
## Non-goals
## Approach (options → choice → why)
Option 1: use what exists: cli._scope_paths (cli.py:350) normalises the entry's scope, _plan_into writes it under plan_file's batch lock when the brief has none, and the pass's own mutate re-reads the brief's scope under the lock and writes nothing when one stands; likely outcome: a plan's scope stands in every case, and a pass that read the brief before a plan is refused with nothing written. Option 2: do less: only guard the pass (serve.py:1192 plan(x) refuses to write when a scope stands) and leave plan_file dropping the plan's scope; fails if: every plan-file task with no scope still gets the pass's own scope, which is the T-9299, T-9300 and T-9287 pattern. Option 3: mark a plan-file task as planned_by plan and have the pass skip any task with that mark; fails if: a plan without a scope key still gets the pass's scope, and the mark must be read in two places (serve.py and the lane start). Choice 1 (80%): the plan's own scope is the one thing the pass cannot judge, so storing it at plan time and refusing the pass's write under the lock fixes the drop and the race in one place, with the pass selection unchanged.
## Risks and rollback
T-9304 edits _next_runnable (serve.py:437), free() (serve.py:891) and _held_back (serve.py:1537); T-9294 edits _head_hold (serve.py:973) and its use in _batch. This change touches only _written_plan (serve.py:1179-1196) and _plan_into and plan_file in cli.py (5492-5606), so no hunk overlaps. A plan that names a scope for a task that already has one keeps the brief's scope and logs what it named: a widening needs task set scope, never a plan. The plan path does not check that the named paths are tracked files (the pass did, against _plan_files); a wrong path shows at lane start (_lane_gaps) and in the scope drift check, not silently. A plan-file entry whose scope is not a list of strings is refused with the other type problems, so no half-written plan. The guard's PolicyError is caught in _written_plan and returns '' (the task has a scope now), so the pass goes on. Tests run only by name (test_task_plan -k PlanScope, test_serve -k PlanScope), never the whole suite (the machine is loaded).
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/lanes.py, CHANGELOG.md, plugin/lib/sampo/core.py, plugin/tests/test_audit.py, plugin/tests/test_lanes.py; past FIXes T-6188, T-6399, T-6409, T-6412, T-6444.
## Execution prompt
## Steps
1. [x] Red first: the new PlanScope tests in plugin/tests/test_task_plan.py and plugin/tests/test_serve.py red on the start tree; sampo task prove
2. [x] cli.py _plan_into (cli.py:5492-5512): when the entry has a scope list and the brief has none, meta scope is set to cli._scope_paths of it and a log line 'plan: scope ...' is written; when the brief has one, it is kept and the log names what the plan named
3. [x] cli.py plan_file (cli.py:5514-5606): a scope that is not a list of strings is one more refusal in its problems list, as the other type checks are
4. [x] serve.py _written_plan (serve.py:1179-1196): plan(x) raises PolicyError when x.meta scope stands at the write; the caller catches that one error and returns '' (the task is scoped now)
5. [x] Run only the new tests by name, then sampo check --affected; no whole suite
## Resume here
<!-- auto -->
- 2026-12-01T21:40:19Z steps 5/5 done
- git: foreman/T-9305; 0 uncommitted
- touched since last checkpoint: plugin/tests/test_serve.py, plugin/lib/sampo/serve.py, plugin/tests/test_task_plan.py, plugin/lib/sampo/cli.py
- failures met: - audit missing: adversary or edge or maintainer or operator (recorded audits predate the…
## Docs impact
none: not stated by the builder
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_task_plan -k PlanScope` → ✗ exit 1 · Ran 3 tests in 7.1s (1 jobs, 14 at a time; slowest: TaskPlanFile 1s; cpu 1.7 s) / FAILED (1 classes: test_task_plan.TaskPlanFile) [ran] [tree e2b72bea2207] [world c30dcdb9a4] (2026-12-01T19:53:27Z)
- (step 1) `python3 plugin/tests/run.py test_serve -k PlanScope` → ✗ exit 1 · Ran 1 tests in 3.2s (1 jobs, 14 at a time; slowest: PlanScope 0s; cpu 1.5 s) / FAILED (1 classes: test_serve.PlanScope) [ran] [tree e2b72bea2207] [world c30dcdb9a4] (2026-12-01T19:53:34Z)
- (step 1) `python3 plugin/tests/run.py test_task_plan -k PlanScope` → exit 0 · Ran 3 tests in 2.5s (1 jobs, 14 at a time; slowest: TaskPlanFile 1s; cpu 1.8 s) / OK [ran] [tree 82eb53813d67] [world c30dcdb9a4] (2026-12-01T19:54:04Z)
- (step 1) `python3 plugin/tests/run.py test_serve -k PlanScope` → exit 0 · Ran 1 tests in 2.0s (1 jobs, 14 at a time; slowest: PlanScope 0s; cpu 1.4 s) / OK [ran] [tree 82eb53813d67] [world c30dcdb9a4] (2026-12-01T19:54:07Z)
- (step 2) `python3 plugin/tests/run.py test_task_plan -k PlanScope` → exit 0 · Ran 3 tests in 2.6s (1 jobs, 14 at a time; slowest: TaskPlanFile 1s; cpu 1.7 s) / OK [ran] [tree 82eb53813d67] [world c30dcdb9a4] (2026-12-01T19:54:24Z)
- (step 3) `python3 plugin/tests/run.py test_task_plan -k PlanScope` → exit 0 · Ran 3 tests in 2.5s (1 jobs, 14 at a time; slowest: TaskPlanFile 1s; cpu 1.7 s) / OK [ran] [tree 82eb53813d67] [world c30dcdb9a4] (2026-12-01T19:54:29Z)
- (step 4) `python3 plugin/tests/run.py test_serve -k PlanScope` → exit 0 · Ran 1 tests in 1.9s (1 jobs, 14 at a time; slowest: PlanScope 0s; cpu 1.4 s) / OK [ran] [tree 82eb53813d67] [world c30dcdb9a4] (2026-12-01T19:54:33Z)
- (step 5) `python3 plugin/tests/run.py test_task_plan` → exit 0 · Ran 0 tests in 6.3s (0 jobs, 14 at a time; slowest: ; cpu 4.4 s); 14 more green in the cache / OK [ran] [tree 82eb53813d67] [world c30dcdb9a4] (2026-12-01T19:57:25Z)
- (step 5) `python3 plugin/tests/run.py test_plan_gate test_serve -k Plan` → exit 0 · Ran 51 tests in 98.0s (49 jobs, 14 at a time; slowest: PlanAnswerNoKeyError 6s, PlanHeads.test_PlanHeadsRun_a_free_slot_pass_makes_one_planning_call_for_all_its_heads 4s, PlanGate.test_a_gapped_head_beside_a_free_task_is_skipped_without_serve_and_the_run_ends 4s; cpu 38.6 s; waited 95 s of 98 s wall for a slot (97%), 934 s summed over jobs; left free slots to others: a priority run 2 s of 98 s wall) / OK [ran] [tree 82eb53813d67] [world c30dcdb9a4] (2026-12-01T19:59:04Z)
- (ac 1) `python3 plugin/tests/run.py test_task_plan -k PlanScope` → OK: 3 tests (2026-12-01T19:59:08Z)
- (ac 2) `python3 plugin/tests/run.py test_serve -k PlanScope` → OK: 1 test (2026-12-01T19:59:09Z)
- (step 5) `python3 plugin/tests/run.py test_task_plan test_serve -k PlanScope` → exit 0 · Ran 5 tests in 2.9s (2 jobs, 14 at a time; slowest: TaskPlanFile 1s, PlanScope 0s; cpu 2.1 s) / OK [ran] [tree 5e8b19f5850c] [world c30dcdb9a4] (2026-12-01T20:04:14Z)
- (step 5) `python3 plugin/tests/run.py test_plan_gate test_serve -k Plan` → exit 0 · Ran 51 tests in 270.3s (49 jobs, 14 at a time; slowest: PlanAnswerNoKeyError 5s, PlanHeads.test_PlanHeadsRun_a_free_slot_pass_makes_one_planning_call_for_all_its_heads 4s, PlanGate.test_a_gapped_head_beside_a_free_task_is_skipped_without_serve_and_the_run_ends 3s; cpu 42.8 s; waited 268 s of 270 s wall for a slot (99%), 2895 s summed over jobs; left free slots to others: a priority run 6 s of 270 s wall) / OK [ran] [tree 5e8b19f5850c] [world c30dcdb9a4] (2026-12-01T20:08:47Z)
- `python3 plugin/tests/run.py test_task_plan -k PlanScope` → ✗ exit 1 · Ran 4 tests in 9.1s (1 jobs, 14 at a time; slowest: TaskPlanFile 1s; cpu 7.2 s) / FAILED (1 classes: test_task_plan.TaskPlanFile) (start tree + this task's tests) [ran] [tree 5e8b19f5850c] [world c30dcdb9a4] (2026-12-01T20:09:05Z)
- `python3 plugin/tests/run.py test_task_plan -k PlanScope` → exit 0 · Ran 4 tests in 2.6s (1 jobs, 14 at a time; slowest: TaskPlanFile 1s; cpu 1.8 s) / OK [ran] [tree 5e8b19f5850c] [world c30dcdb9a4] (2026-12-01T20:09:05Z)
- (ac 2) `python3 plugin/tests/run.py test_serve -k PlanScope` → ✗ exit 1 · Ran 1 tests in 10.8s (1 jobs, 14 at a time; slowest: PlanScope 0s; cpu 6.9 s) / FAILED (1 classes: test_serve.PlanScope) (start tree + this task's tests) [ran] [tree 5e8b19f5850c] [world c30dcdb9a4] (2026-12-01T20:09:24Z)
- (ac 2) `python3 plugin/tests/run.py test_serve -k PlanScope` → exit 0 · Ran 1 tests in 2.3s (1 jobs, 14 at a time; slowest: PlanScope 0s; cpu 1.5 s) / OK [ran] [tree 5e8b19f5850c] [world c30dcdb9a4] (2026-12-01T20:09:24Z)
- (audit intent) `sampo:fm-reviewer pass` → met by reading: scope stored only when the brief has none; kept otherwise, the log names what the plan named (cli.py _plan_into) [tree 5e8b19f5850c] (2026-12-01T20:09:37Z)
- (audit adversary) `sampo:fm-reviewer pass` → MEDIUM newline in a plan scope written into front matter: fixed (plan_file refuses control characters, test_PlanScopeLines); pass catch-all narrowed to its own _Scoped error [tree 5e8b19f5850c] (2026-12-01T20:09:38Z)
- (audit edge) `sampo:fm-reviewer pass` → lock held across check and write; batch refusal writes nothing; null, empty and [] count as no scope; non-list scope refuses the file [tree 5e8b19f5850c] (2026-12-01T20:09:39Z)
- (audit edge) `3 red→green proofs (test_task_plan -k PlanScope, test_serve -k PlanScope); test_task_plan 15 OK; test_plan_gate + test_serve -k Plan 51 OK; sampo:fm-reviewer intent/adversary/edge pass; NUMBERS: none: added work runs once per plan entry, no hook, loop, subprocess or scan` → batch refusal writes nothing; null, empty and [] count as no scope [tree 5e8b19f5850c] (2026-12-01T20:10:02Z)
- (ac 1) `python3 plugin/tests/run.py test_task_plan -k PlanScope` → exit 0 · Ran 4 tests in 2.7s (1 jobs, 14 at a time; slowest: TaskPlanFile 1s; cpu 1.8 s) / OK [ran] [tree ed0607ec3cfa3f829c5a5b065130fa619756103f] [world c30dcdb9a4] (2026-12-01T20:14:27Z)
- (ac 2) `python3 plugin/tests/run.py test_serve -k PlanScope` → exit 0 · Ran 1 tests in 2.1s (1 jobs, 14 at a time; slowest: PlanScope 0s; cpu 1.4 s) / OK [ran] [tree ed0607ec3cfa3f829c5a5b065130fa619756103f] [world c30dcdb9a4] (2026-12-01T20:14:27Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree ed0607ec3cfa] (2026-12-01T20:16:42Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree ed0607ec3cfa] (2026-12-01T20:16:42Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree ed0607ec3cfa] (2026-12-01T20:16:43Z)
- (step 5) `python3 plugin/tests/run.py test_serve -k PlanScope` → exit 0 · Ran 1 tests in 2.0s (1 jobs, 14 at a time; slowest: PlanScope 0s; cpu 1.4 s) / OK [ran] [tree a0082bdec084] [world c30dcdb9a4] (2026-12-01T21:33:26Z)
- (step 5) `python3 plugin/tests/run.py test_task_plan -k PlanScope` → exit 0 · Ran 4 tests in 2.4s (1 jobs, 14 at a time; slowest: TaskPlanFile 1s; cpu 1.8 s) / OK [ran] [tree a0082bdec084] [world c30dcdb9a4] (2026-12-01T21:33:30Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree a0082bdec084] (2026-12-01T21:37:12Z)
- (audit intent) `sampo:fm-reviewer abd32756acb749686` → approve with nits, 1 finding [tree a0082bdec084] (2026-12-01T21:37:20Z)
- (audit edge) `sampo:fm-reviewer abd32756acb749686` → approve with nits, 2 findings [tree a0082bdec084] (2026-12-01T21:37:20Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 69fb615b57af] (2026-12-01T21:39:15Z)
- (step 5) `python3 plugin/tests/run.py test_task_plan -k PlanScope` → exit 0 · Ran 5 tests in 4.4s (1 jobs, 14 at a time; slowest: TaskPlanFile 1s; cpu 2.0 s) / OK [ran] [tree 0cafef0b01df] [world c30dcdb9a4] (2026-12-01T21:40:14Z)
- (step 5) `python3 plugin/tests/run.py test_serve -k PlanScope` → exit 0 · Ran 2 tests in 2.3s (1 jobs, 14 at a time; slowest: PlanScope 0s; cpu 1.5 s) / OK [ran] [tree 0cafef0b01df] [world c30dcdb9a4] (2026-12-01T21:41:10Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 0cafef0b01df] (2026-12-01T22:14:45Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 0cafef0b01df] (2026-12-01T22:14:45Z)
- (audit intent) `fm audit run (findings deferred to T-9704)` → ok [tree 0cafef0b01df] (2026-12-01T22:14:46Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 9c08139b71)` → as recorded before the merge, after lane tip 9c08139b71 [tree a99c5676c418] (2026-12-01T22:44:27Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 9c08139b71)` → as recorded before the merge, after lane tip 9c08139b71 [tree a99c5676c418] (2026-12-01T22:44:27Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 9c08139b71)` → as recorded before the merge, after lane tip 9c08139b71 [tree a99c5676c418] (2026-12-01T22:44:27Z)
## Log
- 2026-12-01T07:39:07Z created
- 2026-12-01T07:41:40Z set scope=['plugin/lib/sampo/cli.py', 'plugin/lib/sampo/serve.py', 'plugin/tests/test_task_plan.py', 'plugin/tests/test_serve.py']
- 2026-12-01T19:51:37Z lane: ~/.claude/foreman.lanes/T-9305 on foreman/T-9305
- 2026-12-01T19:51:40Z focused
- 2026-12-01T19:51:40Z predicted from its closes: 37 min, 1 attempt(s)
- 2026-12-01T19:52:00Z focused
- 2026-12-01T20:10:18Z done
- 2026-12-01T20:10:30Z committed fb222de02f (5 files)
- 2026-12-01T20:14:16Z fm run: its session returned; the lane pilot reviews it
- 2026-12-01T21:16:54Z land: parked: its change lands in plugin/tests/test_serve.py::setUp (task T-9204 (session 9c33efbc)), which another lane's builder leases: wait for that lane to land or return, then the train takes it
- 2026-12-01T21:41:02Z blocked: AC1 (a plan file's scope is stored on a task that has none) contradicts a1f5f89318, the automated fix round, which made plan scope log-only; the lead must amend AC1 or reverse that commit. Lease park already fixed in f9abcf9ddc; serve gap and bare-string log fixed in 701da9997a and 9c08139b71.
- 2026-12-01T22:44:10Z merged foreman/T-9305 in merge train
- 2026-12-01T22:44:40Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-12-01T22:44:46Z done
- 2026-12-01T22:44:46Z land: close commit pending
- 2026-12-01T22:45:03Z land: close committed
- 2026-12-01T22:45:04Z lane removed: ~/.claude/foreman.lanes/T-9305
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-7608 [FIX M, done, 7 steps] Runner plan fill: L tasks' Risks gap fillable, and every refused fill entry logged with its reason — lesson: An all-or-nothing pass must na…
- T-9177 [FIX M, active, 3 steps] Runner plan fill leaves heads gapped: missing reply entries never re-asked, a once-started planned task never filled, the idle tally hide…
- T-8299 [PERFORMANCE M, active, 7 steps] Batch: PERF: a lane's audits are voided by a m…; Hidden automations: every chore Sampo d…; A task closed inside its lan… — lesson…
- decision 2026-12-01: T-6585: the plan-missing-criterion refusal already lets sampo task show and sampo task ac through; no hook change
- the similar finished task took 7 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_check.py, plugin/tests/test_affected_hubs.py, plugin/tests/test_affected_symbols.py, plugin/tests/test_baseline_close.py, plugin/test…
## Preflight
Changed in scope since this was planned (2026-12-01): plugin/lib/sampo/cli.py, plugin/lib/sampo/serve.py, plugin/tests/test_serve.py; re-ground the plan against them before editing
## Why not caught
test_task_plan PlanScope: a plan file scope on a task with none; test_serve PlanScope: a scope written after the pass read the brief
## Lessons
- A plan's scope is the task's only when the brief has none, and a write after the pass read the brief stands: the planning pass must re-check under the lock, not trust its read
- none: not stated by the builder
## Plan gaps
- failed first: step 1 Red first: the new PlanScope tests in plugin/tests/test_task_plan.py and plugin/tests/test_serve.py…
## Files touched
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/serve.py
- plugin/tests/test_serve.py
- plugin/tests/test_task_plan.py
## Measurements
none: not measured by the builder
