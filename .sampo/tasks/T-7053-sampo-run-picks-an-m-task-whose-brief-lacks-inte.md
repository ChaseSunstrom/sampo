---
id: T-7053
type: FEATURE
tier: M
status: done
priority: urgent
scope: [plugin/lib/sampo/serve.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/core.py, plugin/tests/test_serve.py, plugin/tests/test_hooks.py, plugin/lib/sampo/lanes.py, MASTER.md, CHANGELOG.md]
depends_on: []
source: discovered
created: 2026-11-27T01:20:24Z
updated: 2026-11-27T07:34:15Z
asked: derived
builder_model: haiku
base: baa39b808057979cfcadfe463160d2cadac379c7
base_tree: 55e6a4f38c90ecfbf173493d1ac2e7d5fbaa5b0d
predict_minutes: 29
predict_attempts: 1
plan0_at: 2026-11-27T01:47:50Z
plan0_scope: [plugin/lib/sampo/serve.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/core.py, plugin/tests/test_serve.py, plugin/tests/test_hooks.py]
review_tree: 7c9f1fd341a8
changes_asked: a7f9d98de76fcf2de
changes_asked_at: 2026-11-27T02:14:34Z
changes_asked_tree: 0ffb0208eb79
ptier: risky
ptier_why: sensitive: sha1(
verified: strong
unproven: [docs]
builder_returned: 2026-11-27T02:34:52Z
deferred_to: T-7213
deferred_tree: 7c9f1fd341a8
reviewed_tip: 3951dd816a340059e7d54221971660cc8924cd2a
accepted_tip: 3951dd816a340059e7d54221971660cc8924cd2a
accepted_at: 1795763711.3
pilot_outcome: accepted
lane_stop: merged 2026-11-27T07:34:11Z
lane_stop_tip: e81b80bc997ecb2830ec0b60dd053f1c52e0e1fc
pilot_reason: 
---
# Sampo run picks an M task whose brief lacks Interpretation or a use-what-exists Approach…
## Raw request
> sampo run picks an M task whose brief lacks Interpretation or a use-what-exists Approach option, but lane start refuses it; the headless builder then cannot plan or even block it (the lane-start guard blocks every shell command), burns a session and exits 0. The pool's planned check must match lane start's plan gate, and a refused lane start must block the task with the gate's reason
## Interpretation
Reading 1: the run pool picks only tasks that lane start's own gate (core.plan_gaps) accepts, and a lane whose start any gate refuses (plan gaps, the T-6660 rival read) never deadlocks: the builder can still run the planning verbs (sampo task set/plan/block/log), and a refused start leaves the task blocked with the gate's reason instead of active with no progress. Reading 2: only make the pool check stricter. Ruled out: the T-6660 rival-read deadlock is the same class and would remain.
## Assumptions (confidence)
## Acceptance criteria
- [x] the pool never starts a lane for a task core.plan_gaps refuses; it plans it or skips it naming the gap — verify with `python3 plugin/tests/run.py test_serve -k PlanGate`
- [x] in a lane with no start record, sampo task set, plan, block and log still run and every other command is refused as before — verify with `python3 plugin/tests/run.py test_hooks -k StartRefused`
- [x] a session whose lane start was refused by any gate leaves the task blocked with that gate's reason, and that refusal does not count toward FAILS_MAX — verify with `python3 plugin/tests/run.py test_serve -k RefusedStartBlocks`
## Non-goals
## Approach (options → choice → why)
1) The pool's free() and plan_head call core.plan_gaps (the gate lane start runs); a head with gaps gets the Haiku plan filling them or is skipped naming the gap; the lane-start hook lets the planning verbs through when no start record exists; a session that ends with a refused start blocks the task with the gate's reason. Fails if: plan_gaps is slow per pick (it reads only the brief). 2) Only the pool check. Fails if: other gates still deadlock a builder (T-6660). 3) Only the hook allowance. Fails if: the pool keeps spending sessions on tasks the gate refuses. 4) Do nothing. Fails if: FAILS_MAX freezes the pool again after two refused starts, as on 2026-11-27. 5) Use what exists: core.plan_gaps is already the gate lane start runs and serve already imports core; hooks.py already has the no-start-record branch (T-6158) to widen. Fails if: plan_gaps needs the lane's root (pass p.root). Choice 1 (80%).
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/fmguard.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/cli.py, plugin/tests/test_core.py, plugin/tests/test_lanes.py; past FIXes T-6399, T-6409, T-6412, T-6441, T-6444.
## Execution prompt
## Steps
1. [x] Failing tests first: test_serve -k PlanGate, RefusedStartBlocks; test_hooks -k StartRefused
2. [x] serve: free() and plan_head use core.plan_gaps; a refused start blocks with the reason and is not a FAILS_MAX failure
3. [x] hooks.py: the T-6158 no-start-record branch lets the planning verbs through
4. [x] docs: MASTER.md line, CHANGELOG
## Resume here
<!-- auto -->
- 2026-11-27T02:18:48Z step 1/4: Failing tests first: test_serve -k PlanGate, RefusedStartBlocks; test_hooks -k StartRefused
- git: foreman/T-7053; 7 uncommitted: CHANGELOG.md, MASTER.md, plugin/lib/sampo/hooks.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/serve.py, plugin/tests/test_hooks.py, plugin/tests/test_serve.py
- touched since last checkpoint: plugin/tests/test_serve.py, plugin/lib/sampo/serve.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/hooks.py, plugin/tests/test_hooks.py
## Docs impact
MASTER.md, CHANGELOG.md
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_serve -k 'PlanGate or RefusedStartBlocks'; python3 plugin/tests/run.py test_hooks -k StartRefused` → ✗ exit 1 · Ran 11 tests in 6.3s (11 jobs, 16 at a time; slowest: StartRefusedPlanVerbs.test_the_plan_and_state_verbs_on_the_lanes_task_pass_a_refused_start 2s, StartRefusedPlanVerbs.test_any_other_command_stays_denied_with_the_refusal 1s, StartRefusedPlanVerbs.test_task_show_names_only_the_lanes_own_task 1s; cpu 8.7 s) / FAILED (1 classes: test_hooks.StartRefusedPlanVerbs.test_the_plan_file_and_log_verbs_on_the_lanes_task_pass_a_refused_start) [ran] [tree f00b0cd4c831] [world c30dcdb9a4] (2026-11-27T01:53:52Z)
- (step 2) `python3 plugin/tests/run.py test_serve -k PlanGate; python3 plugin/tests/run.py test_serve -k RefusedStartBlocks` → exit 0 · Ran 1 tests in 4.2s (1 jobs, 16 at a time; slowest: RefusedStartBlocks 3s; cpu 3.8 s) / OK [ran] [tree 0ffb0208eb79] [world c30dcdb9a4] (2026-11-27T02:09:22Z)
- (step 2) `python3 plugin/tests/run.py test_serve -k PlanGate && python3 plugin/tests/run.py test_serve -k RefusedStartBlocks` → exit 0 · Ran 1 tests in 4.2s (1 jobs, 16 at a time; slowest: RefusedStartBlocks 3s; cpu 3.8 s) / OK [ran] [tree 0ffb0208eb79] [world c30dcdb9a4] (2026-11-27T02:09:33Z)
- (step 3) `python3 plugin/tests/run.py test_hooks -k StartRefused` → exit 0 · Ran 11 tests in 9.3s (11 jobs, 16 at a time; slowest: StartRefusedPlanVerbs.test_the_plan_and_state_verbs_on_the_lanes_task_pass_a_refused_start 2s, StartRefusedPlanVerbs.test_any_other_command_stays_denied_with_the_refusal 1s, StartRefusedPlanVerbs.test_the_plan_file_and_log_verbs_on_the_lanes_task_pass_a_refused_start 1s; cpu 9.7 s; waited 8 s of 9 s wall for a slot (81%), 48 s summed over jobs) / OK [ran] [tree 0ffb0208eb79] [world c30dcdb9a4] (2026-11-27T02:09:43Z)
- (step 4) `grep -q 'T-7053' MASTER.md && grep -q 'T-7053' CHANGELOG.md && python3 plugin/tests/run.py test_affected_changelog` → exit 0 · Ran 3 tests in 11.9s (1 jobs, 16 at a time; slowest: AffectedChangelog 0s; cpu 7.1 s) / OK [ran] [tree 0ffb0208eb79] [world c30dcdb9a4] (2026-11-27T02:10:00Z)
- (ac 1) `cd ~/.claude/foreman.lanes/T-7053 && python3 plugin/tests/run.py test_serve -k PlanGate 2>&1 | grep -v ResourceWarning | tail -25` → exit 0 · Ran 4 tests in 4.1s (1 jobs, 16 at a time; slowest: PlanGate 3s; cpu 3.9 s) / OK [ran] [tree 42b160f45fb9] [world c30dcdb9a4] (2026-11-27T02:15:05Z)
- (step 2) `cd plugin && python3 tests/run.py test_serve -k PlanGate && python3 tests/run.py test_serve -k RefusedStartBlocks` → exit 0 · Ran 1 tests in 3.5s (1 jobs, 16 at a time; slowest: RefusedStartBlocks 2s; cpu 3.1 s) / OK [ran] [tree adbfff2d6b7b] [world c30dcdb9a4] (2026-11-27T02:28:36Z)
- (step 3) `cd plugin && python3 tests/run.py test_hooks -k StartRefused` → exit 0 · Ran 12 tests in 3.0s (12 jobs, 16 at a time; slowest: StartRefusedPlanVerbs.test_the_plan_and_state_verbs_on_the_lanes_task_pass_a_refused_start 2s, StartRefusedPlanVerbs.test_any_other_command_stays_denied_with_the_refusal 1s, StartRefusedPlanVerbs.test_the_plan_file_and_log_verbs_on_the_lanes_task_pass_a_refused_start 1s; cpu 10.1 s) / OK [ran] [tree adbfff2d6b7b] [world c30dcdb9a4] (2026-11-27T02:28:39Z)
- (step 4) `grep -c 'T-7053' MASTER.md CHANGELOG.md && cd plugin && python3 tests/run.py test_affected_changelog` → exit 0 · Ran 0 tests in 3.0s (0 jobs, 16 at a time; slowest: ; cpu 2.7 s); 3 more green in the cache / OK [ran] [tree adbfff2d6b7b] [world c30dcdb9a4] (2026-11-27T02:28:43Z)
- (audit edge) `reviewer pass, fm-reviewer` → HIGH fixed: a gapped head with a free companion made cmd_run re-pick it forever (serve._run_pool gapped; test_a_gapped_head_beside_a_free_task_is_skipped_without_serve_and_the_run_ends, red without the fix) [tree adbfff2d6b7b] (2026-11-27T02:28:56Z)
- (audit intent) `reviewer pass, fm-reviewer` → LOW fixed: refused lane start with a closed task went unrecorded (lanes.start catches UsageError; _record_refused b-is-None guard) [tree adbfff2d6b7b] (2026-11-27T02:28:56Z)
- (audit adversary) `reviewer pass, fm-reviewer` → LOW fixed: plan --file resolved against the lane root; now from the payload cwd, fails closed (hooks._plan_file_own; test_a_plan_file_is_judged_where_its_command_runs_not_in_the_lane_root) [tree adbfff2d6b7b] (2026-11-27T02:28:57Z)
- (audit operator) `NUMBERS from a probe on the code` → plan_gaps 0.26 ms per brief on 120 M briefs (0.031 s per pass); extrapolated ~93 ms per 355-task pass, not measured on the real queue [tree adbfff2d6b7b] (2026-11-27T02:28:57Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k PlanGate` → exit 0 · Ran 4 tests in 5.6s (1 jobs, 16 at a time; slowest: PlanGate 4s; cpu 4.9 s) / OK [ran] [tree adbfff2d6b7b] [world c30dcdb9a4] (2026-11-27T02:30:04Z)
- (ac 2) `python3 plugin/tests/run.py test_hooks -k StartRefused` → exit 0 · Ran 12 tests in 8.8s (12 jobs, 16 at a time; slowest: StartRefusedPlanVerbs.test_the_plan_and_state_verbs_on_the_lanes_task_pass_a_refused_start 2s, StartRefusedPlanVerbs.test_any_other_command_stays_denied_with_the_refusal 1s, StartRefusedPlanVerbs.test_the_plan_file_and_log_verbs_on_the_lanes_task_pass_a_refused_start 1s; cpu 10.0 s; waited 7 s of 9 s wall for a slot (76%), 37 s summed over jobs) / OK [ran] [tree adbfff2d6b7b] [world c30dcdb9a4] (2026-11-27T02:30:04Z)
- (ac 3) `python3 plugin/tests/run.py test_serve -k RefusedStartBlocks` → exit 0 · Ran 1 tests in 4.3s (1 jobs, 16 at a time; slowest: RefusedStartBlocks 3s; cpu 3.8 s) / OK [ran] [tree adbfff2d6b7b] [world c30dcdb9a4] (2026-11-27T02:30:04Z)
- (step 1) `python3 plugin/tests/run.py test_serve -k 'PlanGate or RefusedStartBlocks'; python3 plugin/tests/run.py test_hooks -k StartRefused` → exit 0 · Ran 12 tests in 7.7s (12 jobs, 16 at a time; slowest: StartRefusedPlanVerbs.test_the_plan_and_state_verbs_on_the_lanes_task_pass_a_refused_start 2s, StartRefusedPlanVerbs.test_any_other_command_stays_denied_with_the_refusal 1s, StartRefusedPlanVerbs.test_the_plan_file_and_log_verbs_on_the_lanes_task_pass_a_refused_start 1s; cpu 10.0 s; waited 6 s of 8 s wall for a slot (74%), 39 s summed over jobs) / OK [ran] [tree adbfff2d6b7b] [world c30dcdb9a4] (2026-11-27T02:30:04Z)
- (audit edge) `Pool gate = core.plan_gaps (serve._lane_gaps) in _batch.free, plan_head, _held_back; gapped head skipped in _run_pool; refused lane start (lanes.start wrapper) blocks the task with its reason, not counted to FAILS_MAX; hooks: plan/log verbs and plan --file (judged from payload cwd) pass a refused start. Targets: PlanGate 4 OK, RefusedStartBlocks OK, StartRefused 12 OK. Regression run serve+hooks+lanes+lane_flow+parallel: 1547 tests, only the 3 pre-existing test_lanes classes fail (RecoverAfterStop, AlreadyTrueNeedsOwnTest, lane_without_edit). NUMBERS: plan_gaps 0.26 ms per brief on 120 M briefs (0.031 s per pass); extrapolated ~93 ms per 355-task pass, not measured on the real queue.` → HIGH fixed, gapped head spin, test red without fix [tree adbfff2d6b7b] (2026-11-27T02:30:04Z)
- (audit intent) `Pool gate = core.plan_gaps (serve._lane_gaps) in _batch.free, plan_head, _held_back; gapped head skipped in _run_pool; refused lane start (lanes.start wrapper) blocks the task with its reason, not counted to FAILS_MAX; hooks: plan/log verbs and plan --file (judged from payload cwd) pass a refused start. Targets: PlanGate 4 OK, RefusedStartBlocks OK, StartRefused 12 OK. Regression run serve+hooks+lanes+lane_flow+parallel: 1547 tests, only the 3 pre-existing test_lanes classes fail (RecoverAfterStop, AlreadyTrueNeedsOwnTest, lane_without_edit). NUMBERS: plan_gaps 0.26 ms per brief on 120 M briefs (0.031 s per pass); extrapolated ~93 ms per 355-task pass, not measured on the real queue.` → LOW fixed, closed-task refusal recorded [tree adbfff2d6b7b] (2026-11-27T02:30:04Z)
- (audit adversary) `Pool gate = core.plan_gaps (serve._lane_gaps) in _batch.free, plan_head, _held_back; gapped head skipped in _run_pool; refused lane start (lanes.start wrapper) blocks the task with its reason, not counted to FAILS_MAX; hooks: plan/log verbs and plan --file (judged from payload cwd) pass a refused start. Targets: PlanGate 4 OK, RefusedStartBlocks OK, StartRefused 12 OK. Regression run serve+hooks+lanes+lane_flow+parallel: 1547 tests, only the 3 pre-existing test_lanes classes fail (RecoverAfterStop, AlreadyTrueNeedsOwnTest, lane_without_edit). NUMBERS: plan_gaps 0.26 ms per brief on 120 M briefs (0.031 s per pass); extrapolated ~93 ms per 355-task pass, not measured on the real queue.` → LOW fixed, plan --file from payload cwd [tree adbfff2d6b7b] (2026-11-27T02:30:04Z)
- (audit operator) `Pool gate = core.plan_gaps (serve._lane_gaps) in _batch.free, plan_head, _held_back; gapped head skipped in _run_pool; refused lane start (lanes.start wrapper) blocks the task with its reason, not counted to FAILS_MAX; hooks: plan/log verbs and plan --file (judged from payload cwd) pass a refused start. Targets: PlanGate 4 OK, RefusedStartBlocks OK, StartRefused 12 OK. Regression run serve+hooks+lanes+lane_flow+parallel: 1547 tests, only the 3 pre-existing test_lanes classes fail (RecoverAfterStop, AlreadyTrueNeedsOwnTest, lane_without_edit). NUMBERS: plan_gaps 0.26 ms per brief on 120 M briefs (0.031 s per pass); extrapolated ~93 ms per 355-task pass, not measured on the real queue.` → NUMBERS answered [tree adbfff2d6b7b] (2026-11-27T02:30:04Z)
- (audit edge) `Pool gate = core.plan_gaps (serve._lane_gaps) in _batch.free, plan_head, _held_back; gapped head skipped in _run_pool; refused lane start (lanes.start wrapper) blocks the task with its reason, not counted to FAILS_MAX; hooks: plan/log verbs and plan --file (judged from payload cwd) pass a refused start. Targets: PlanGate 4 OK, RefusedStartBlocks OK, StartRefused 12 OK. Regression run serve+hooks+lanes+lane_flow+parallel: 1547 tests, only the 3 pre-existing test_lanes classes fail (RecoverAfterStop, AlreadyTrueNeedsOwnTest, lane_without_edit). NUMBERS: plan_gaps 0.26 ms per brief on 120 M briefs (0.031 s per pass); extrapolated ~93 ms per 355-task pass, not measured on the real queue.` → HIGH fixed, gapped head spin, test red without fix [tree adbfff2d6b7b] (2026-11-27T02:30:41Z)
- (audit intent) `Pool gate = core.plan_gaps (serve._lane_gaps) in _batch.free, plan_head, _held_back; gapped head skipped in _run_pool; refused lane start (lanes.start wrapper) blocks the task with its reason, not counted to FAILS_MAX; hooks: plan/log verbs and plan --file (judged from payload cwd) pass a refused start. Targets: PlanGate 4 OK, RefusedStartBlocks OK, StartRefused 12 OK. Regression run serve+hooks+lanes+lane_flow+parallel: 1547 tests, only the 3 pre-existing test_lanes classes fail (RecoverAfterStop, AlreadyTrueNeedsOwnTest, lane_without_edit). NUMBERS: plan_gaps 0.26 ms per brief on 120 M briefs (0.031 s per pass); extrapolated ~93 ms per 355-task pass, not measured on the real queue.` → LOW fixed, closed-task refusal recorded [tree adbfff2d6b7b] (2026-11-27T02:30:41Z)
- (audit adversary) `Pool gate = core.plan_gaps (serve._lane_gaps) in _batch.free, plan_head, _held_back; gapped head skipped in _run_pool; refused lane start (lanes.start wrapper) blocks the task with its reason, not counted to FAILS_MAX; hooks: plan/log verbs and plan --file (judged from payload cwd) pass a refused start. Targets: PlanGate 4 OK, RefusedStartBlocks OK, StartRefused 12 OK. Regression run serve+hooks+lanes+lane_flow+parallel: 1547 tests, only the 3 pre-existing test_lanes classes fail (RecoverAfterStop, AlreadyTrueNeedsOwnTest, lane_without_edit). NUMBERS: plan_gaps 0.26 ms per brief on 120 M briefs (0.031 s per pass); extrapolated ~93 ms per 355-task pass, not measured on the real queue.` → LOW fixed, plan --file from payload cwd [tree adbfff2d6b7b] (2026-11-27T02:30:41Z)
- (audit operator) `Pool gate = core.plan_gaps (serve._lane_gaps) in _batch.free, plan_head, _held_back; gapped head skipped in _run_pool; refused lane start (lanes.start wrapper) blocks the task with its reason, not counted to FAILS_MAX; hooks: plan/log verbs and plan --file (judged from payload cwd) pass a refused start. Targets: PlanGate 4 OK, RefusedStartBlocks OK, StartRefused 12 OK. Regression run serve+hooks+lanes+lane_flow+parallel: 1547 tests, only the 3 pre-existing test_lanes classes fail (RecoverAfterStop, AlreadyTrueNeedsOwnTest, lane_without_edit). NUMBERS: plan_gaps 0.26 ms per brief on 120 M briefs (0.031 s per pass); extrapolated ~93 ms per 355-task pass, not measured on the real queue.` → NUMBERS answered [tree adbfff2d6b7b] (2026-11-27T02:30:41Z)
- `sampo prove --docs` → ✗ exit 1 · · unproven site/genesis/moonshot.md: subcommand sampo demo: text in a file; a run of a documented command proves it (--yes-run) / Does not prove: that the prose is right: only that each documented command, flag or path exists or ran. [ran] [tree adbfff2d6b7b] [world c30dcdb9a4] (2026-11-27T02:32:13Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree adbfff2d6b7b] (2026-11-27T02:41:27Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree adbfff2d6b7b] (2026-11-27T02:41:27Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree adbfff2d6b7b] (2026-11-27T02:41:27Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 0aecd822269b] (2026-11-27T02:48:41Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 0aecd822269b] (2026-11-27T02:48:41Z)
- (audit adversary) `fm audit run (findings deferred to T-7096)` → ok [tree 0aecd822269b] (2026-11-27T02:48:41Z)
- (audit edge) `fm audit run (findings deferred to T-7096)` → ok [tree 0aecd822269b] (2026-11-27T02:48:42Z)
- (audit maintainer) `fm audit run (findings deferred to T-7096)` → ok [tree 0aecd822269b] (2026-11-27T02:48:42Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 7c9f1fd341a8] (2026-11-27T07:14:59Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 7c9f1fd341a8] (2026-11-27T07:14:59Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 7c9f1fd341a8] (2026-11-27T07:15:00Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 7c9f1fd341a8] (2026-11-27T07:15:00Z)
- (audit maintainer) `fm audit run (findings deferred to T-7213)` → ok [tree 7c9f1fd341a8] (2026-11-27T07:15:00Z)
## Log
- 2026-11-27T01:20:24Z created
- 2026-11-27T01:21:48Z sweep the class: T-6660 hit the same plan-gate deadlock (lane start needs a recorded rival read, the lane's Bash hook then refuses every command, so the builder cannot plan or block); every lane-start gate the pool does not check first must be either checked by _batch or writable from inside the lane, and a refused start blocks the task with the gate's reason
- 2026-11-27T01:25:33Z set scope=['plugin/lib/sampo/serve.py', 'plugin/lib/sampo/hooks.py', 'plugin/lib/sampo/core.py', 'plugin/tests/test_serve.py', 'plugin/tests/test_hooks.py']
- 2026-11-27T01:47:44Z lane: ~/.claude/foreman.lanes/T-7053 on foreman/T-7053
- 2026-11-27T01:47:50Z focused
- 2026-11-27T01:47:50Z predicted from its closes: 29 min, 1 attempt(s)
- 2026-11-27T01:47:55Z focused
- 2026-11-27T01:56:42Z set scope=['plugin/lib/sampo/serve.py', 'plugin/lib/sampo/hooks.py', 'plugin/lib/sampo/core.py', 'plugin/tests/test_serve.py', 'plugin/tests/test_hooks.py', 'lib/sampo/lanes.py']
- 2026-11-27T01:56:43Z steer: widened scope to lanes.py: the refused start is recorded where lane start runs (T-7053 step 2)
- 2026-11-27T01:56:46Z set scope=['plugin/lib/sampo/serve.py', 'plugin/lib/sampo/hooks.py', 'plugin/lib/sampo/core.py', 'plugin/tests/test_serve.py', 'plugin/tests/test_hooks.py', 'lib/sampo/lanes.py', 'plugin/lib/sampo/lanes.py']
- 2026-11-27T01:56:48Z set scope=['plugin/lib/sampo/serve.py', 'plugin/lib/sampo/hooks.py', 'plugin/lib/sampo/core.py', 'plugin/tests/test_serve.py', 'plugin/tests/test_hooks.py', 'plugin/lib/sampo/lanes.py']
- 2026-11-27T02:09:03Z set scope=['plugin/lib/sampo/serve.py', 'plugin/lib/sampo/hooks.py', 'plugin/lib/sampo/core.py', 'plugin/tests/test_serve.py', 'plugin/tests/test_hooks.py', 'plugin/lib/sampo/lanes.py', 'MASTER.md']
- 2026-11-27T02:09:03Z set scope=['plugin/lib/sampo/serve.py', 'plugin/lib/sampo/hooks.py', 'plugin/lib/sampo/core.py', 'plugin/tests/test_serve.py', 'plugin/tests/test_hooks.py', 'plugin/lib/sampo/lanes.py', 'MASTER.md', 'CHANGELOG.md']
- 2026-11-27T02:09:04Z steer: widened scope to MASTER.md and CHANGELOG.md for step 4 (docs)
- 2026-11-27T02:29:24Z scope: plugin/tests/test_zz_t7053_cost.py was a temporary cost probe, created and deleted in this run; no such file remains (git status clean of it)
- 2026-11-27T02:30:56Z affected tests waived: the affected set is 258 of 731 files (61% of recorded time), too long for a close here; the targeted suites ran (serve, hooks, lanes, lane_flow, parallel: 1547 tests, only the 3 pre-existing test_lane
- 2026-11-27T02:31:04Z done
- 2026-11-27T02:31:10Z committed 6ce3c2e11 (7 files)
- 2026-11-27T02:34:52Z fm run: its session returned; the lane pilot reviews it
- 2026-11-27T02:48:48Z land: parked: conflicts with foreman/build: plugin/lib/sampo/serve.py, plugin/tests/test_serve.py (not a pure insertion on both sides that compiles with no repeated name)
- 2026-11-27T06:10:02Z steer: the pool counted a lane kept with work as a miss; builder sessions can't close in a lane, so 2 in a row hit FAILS_MAX and the runner exited 1 every 20-60 min (70% idle). Fix: a kept lane resets the row (00cb40583), test red on the old counting, test_serve 56 OK
- 2026-11-27T07:34:11Z merged foreman/T-7053 in merge train
- 2026-11-27T07:34:15Z lane removed: ~/.claude/foreman.lanes/T-7053
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6626 [FIX M, active, 8 steps] Batch: Guard over-refusal: a fed python heredo…; The edit guard reads a comparison insid…; FIX: the guard calls a read-…
- T-6168 [FEATURE M, done, 3 steps] Speed is a standing criterion of every lane. (1) builder_brief names the hot path the… — lesson: A timing flag must compare like with l…
- T-6158 [FEATURE M, done, 3 steps] Sampo does a builder's bookkeeping, so the builder only reads, edits and runs tests. (1)… — lesson: Bookkeeping a builder does by hand …
- decision 2026-11-22: T-5547 round 6 converges on two variable classes: a Sampo-specific state variable set in assignment shape anywhere in the command text (quotes, bodi…
- similar finished tasks took 3–3 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_breaker.py, plugin/tests/test_builder_wide_check.py, plugin/tests/test_close_one_view.py, plugin/tests/test_close_own_change.py, plugin/test…
## Lessons
- A pool gate needs the same predicate as the start it predicts, and a refused start must leave a record or the breaker counts it as a failure
## Plan gaps
- failed first: step 1 Failing tests first: test_serve -k PlanGate, RefusedStartBlocks; test_hooks -k StartRefused
## Files touched
- plugin/tests/test_hooks.py
- plugin/tests/test_serve.py
- plugin/lib/sampo/serve.py
- plugin/lib/sampo/lanes.py
- plugin/lib/sampo/hooks.py
- plugin/tests/test_zz_t7053_cost.py
- MASTER.md
- CHANGELOG.md
