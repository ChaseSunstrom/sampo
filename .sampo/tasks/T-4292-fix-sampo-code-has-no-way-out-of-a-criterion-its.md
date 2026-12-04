---
id: T-4292
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-11T15:18:48Z
updated: 2026-11-16T08:37:52Z
builder_model: haiku
base: cb3ac6c2a7341ff619eec2fbfc289b4239737f95
base_tree: 7ea58c21968f5d48d4a439f1a441b7020239fbf2
predict_minutes: 76
predict_attempts: 1
plan0_at: 2026-11-15T21:50:25Z
plan0_scope: []
builder_returned: 2026-11-16T04:45:00Z
lane_stop: merged 2026-11-16T06:19:14Z
verified: strong
unproven: [docs, meaning]
lane_verified: b0fd3db57c975051dff2db51f8db3a8d150dad81
---
# FIX: sampo code has no way out of a criterion its sandbox cannot prove, so the local…
## Raw request
> FIX: sampo code has no way out of a criterion its sandbox cannot prove, so the local model burns its turns on it. goal-c-0b1e05 (off arm, 2026-11-11): the model's own plan required make test-asan; AddressSanitizer cannot map its shadow memory on this hardened kernel; the model said six times, correctly, that the failure is environmental, tried linker flags for about 15 turns and had no action to take. Change: an action {"action": "unprovable", "criterion": N, "probe": "<a minimal command that shows the tool itself fails here>"}: the harness runs the probe (a trivial program under the same tool), and when it fails the same way marks that criterion's command not provable here (kept in the close's Not verified list, never counted as proved), and the run goes on; a probe that passes refuses the action with the reason. The plan prompt names what the sandbox lacks when a before-run shows it. Criteria: a fixture tool that always fails is waived only after the probe fails too; a tool that works refuses the waiver; the close lists the criterion as not verified.
## Interpretation
Reading 1 (taken): the model gets an action that says 'this criterion's tool cannot run here', the harness proves it with a probe, and the criterion is then listed as not verified, never as proved. Reading 2 (ruled out): let the model drop a criterion by saying so: a model would waive what it cannot fix. Evidence: exam goal-c-0b1e05 (off arm): the plan required make test-asan, AddressSanitizer cannot map its shadow memory on this kernel, the model said so six times and spent about 15 turns on linker flags.
A complete version has: the action {action: unprovable, criterion: N, probe: CMD} in the action schema and the prompt's action list (plugin/lib/sampo/smith.py); the harness runs the probe through Run.guard like any command, with the run's limits; the waiver is granted only when the probe fails AND its failure matches the criterion command's last failure (the same tool named, the same error class: compare what the harness already extracts for a failed check; no text heuristics of meaning beyond the tool's own error line); a probe that passes, or fails differently, refuses the action with the reason; at most one waiver per criterion and two per run; the close's Not verified list names the criterion, its command and the probe's last line, and the run's outcome is never 'all criteria proved'; a note at the waiver; the exam's grader is unchanged (hidden checks decide). Also (review finding 10 of the smith stack): a criterion asked for by _piece whose verify is 'true' is refused for every task type, since a command that cannot fail shows nothing.
## Assumptions (confidence)
## Acceptance criteria
- [x] a criterion whose tool always fails here is waived only after the probe fails the same way; the close lists it as not verified and never as proved — verify with `python3 plugin/tests/run.py test_smith_unprovable -k waived`
- [x] a probe that passes or fails differently refuses the waiver with the reason; a third waiver in one run is refused — verify with `python3 plugin/tests/run.py test_smith_unprovable -k refused`
- [x] a criterion whose verify cannot fail ('true') is refused for every task type — verify with `python3 plugin/tests/run.py test_smith_unprovable -k cannot_fail`
- [x] the neighbouring suites stay green — verify with `python3 plugin/tests/run.py test_smith_small test_smith_unprovable`
## Non-goals
## Approach (options → choice → why)
1) A harness-checked waiver action with a probe; fails if: a model writes a probe that fails for an unrelated reason, so the failure must match the criterion's own.
2) Detect environmental failures in the harness from error text; fails if: that is a table of strings, and the next tool is not in it.
3) use what exists: the action schema and dispatch, Run.guard, the close's Not verified list, the failed-check record; likely outcome: choice 1 on these.
4) do less: tell the model in the prompt to stop after three tries; fails if: the criterion stays red and the run ends blocked.
Choice: 1 on 3 (85%).
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_smith_small.py, plugin/tests/test_code.py, plugin/tests/test_smith_survey.py, plugin/lib/sampo/cli.py, plugin/tests/test_code_loop_break.py; past FIXes T-3016, T-3707, T-3974, T-4284, T-4358.
## Execution prompt
## Steps
1. [x] red tests in a new plugin/tests/test_smith_unprovable.py with a fake model and a fixture tool that always fails (names contain waived, refused, cannot_fail)
2. [x] the unprovable action, its probe and limits, the close's Not verified entry, the 'true' verify rule in plugin/lib/sampo/smith.py
3. [x] one continuation line in the sampo code entry of docs/map/ops-3.md (under 2000 characters); python3 plugin/bin/sampo doctor shows 0 fail
## Resume here
<!-- auto -->
- 2026-11-16T04:37:18Z step 1/3: red tests in a new plugin/tests/test_smith_unprovable.py with a fake model and a fixture tool that always fails (names contain waived, refused, cannot_fail)
- git: worktree-agent-ac2068a4e7752bafb; 1 uncommitted: plugin/lib/sampo/smith.py
- touched since last checkpoint: plugin/lib/sampo/smith.py
## Docs impact
docs/map/ops-4.md
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_smith_unprovable -k waived` → ✗ exit 1 · Ran 8 tests in 9.7s (8 jobs, 8 at a time; slowest: Unprovable.test_waived_a_model_without_tools_asks_in_text 3s, Unprovable.test_waived_is_noted_journ … wn_probe, test_smith_unprovable.Unprovable.test_waived_a_model_without_tools_asks_in_text, test_smith_unprovable.Unprovable.test_waived_after_the_probe_fails_the_same_way_and_the_close_lists_it_as_not_verified, test_smith_unprovable.Unprovable.test_waived_is_noted_journaled_and_kept_in_the_brief_as_waived_never_as_met, test_smith_unprovable.Unprovable.test_waived_the_plan_prompt_names_what_the_sandbox_lacks_when_a_before_run_shows_it, +3 more) [ran] [tree 41bc0dbbf482] [world c30dcdb9a4] (2026-11-15T22:36:17Z)
- (step 2) `python3 plugin/tests/run.py test_smith_small test_smith_unprovable` → exit 0 · Ran 97 tests in 335.2s (91 jobs, 8 at a time; slowest: WantsChange.test_judgment_that_fails_falls_back_to_the_word_lists_and_never_fails_the_run 17s, PlanForm.test_clause_map_a_planner_non_goals_string_never_reaches_the_brief 8s, Unprovable.test_refused_a_third_waiver_in_one_run 7s; cpu 222.8 s; waited 321 s of 335 s wall for a slot (96%), 2160 s summed over jobs); 14 more green in the cache / OK [ran] [tree 8cb31f1b62de] [world c30dcdb9a4] (2026-11-15T23:04:10Z)
- (step 3) `python3 plugin/bin/sampo doctor` → exit 0 · WARN  rules symlink        checking a worktree of the installed checkout: ~/.claude/rules/foreman.md → ~/.claude/foreman/plugin/rules/foreman.md / fm doctor: OK (63 pass, 18 warn, 0 fail) [ran] [tree 8cb31f1b62de] [world c30dcdb9a4] (2026-11-15T23:06:09Z)
- `python3 plugin/tests/run.py test_smith_unprovable test_bench_swe test_smith_small` → ✗ exit 1 · Ran 150 tests in 73.7s (128 jobs, 8 at a time; slowest: WantsChange.test_judgment_that_fails_falls_back_to_the_word_lists_and_never_fails_the_run 6s, … _the_plan_prompt_names_what_the_sandbox_lacks_when_a_before_run_shows_it, test_smith_unprovable.Unprovable.test_refused_a_second_waiver_of_the_same_criterion, test_smith_unprovable.Unprovable.test_refused_a_test_module_never_written_is_the_work_not_the_tool, test_smith_unprovable.Unprovable.test_waived_the_prompt_lists_the_action_and_asks_for_no_command, test_smith_unprovable.Unprovable.test_waived_a_model_without_tools_asks_in_text, +45 more) (start tree + this task's tests) [ran] [tree f9e917b78f2b] [world c30dcdb9a4] (2026-11-16T06:21:15Z)
- `python3 plugin/tests/run.py test_smith_unprovable test_bench_swe test_smith_small` → exit 0 · Ran 0 tests in 3.3s (0 jobs, 8 at a time; slowest: ; cpu 3.0 s); 163 more green in the cache / OK [ran] [tree f9e917b78f2b] [world c30dcdb9a4] (2026-11-16T06:21:15Z)
- (ac 1) `python3 plugin/tests/run.py test_smith_unprovable -k waived` → exit 0 · Ran 16 tests in 9.1s (16 jobs, 8 at a time; slowest: Unprovable.test_waived_is_noted_journaled_and_kept_in_the_brief_as_waived_never_as_met 2s, Unprovable.test_waived_a_model_without_tools_asks_in_text 2s, Unprovable.test_missing_target_end_to_end_a_script_never_created_is_not_waived 2s; cpu 19.2 s; waited 6 s of 9 s wall for a slot (69%), 29 s summed over jobs) / OK [ran] [tree f9e917b78f2b] [world c30dcdb9a4] (2026-11-16T06:21:47Z)
- (ac 2) `python3 plugin/tests/run.py test_smith_unprovable -k refused` → exit 0 · Ran 24 tests in 7.6s (23 jobs, 8 at a time; slowest: Unprovable.test_refused_for_a_criterion_that_never_failed 3s, Unprovable.test_refused_a_third_waiver_in_one_run 3s, Unprovable.test_refused_a_test_module_never_written_is_the_work_not_the_tool 2s; cpu 20.5 s) / OK [ran] [tree f9e917b78f2b] [world c30dcdb9a4] (2026-11-16T06:21:47Z)
- (ac 3) `python3 plugin/tests/run.py test_smith_unprovable -k cannot_fail` → exit 0 · Ran 9 tests in 3.2s (1 jobs, 8 at a time; slowest: CannotFail 2s; cpu 2.9 s) / OK [ran] [tree f9e917b78f2b] [world c30dcdb9a4] (2026-11-16T06:21:47Z)
- (ac 4) `python3 plugin/tests/run.py test_smith_small test_smith_unprovable` → exit 0 · Ran 0 tests in 4.8s (0 jobs, 8 at a time; slowest: ; cpu 3.6 s); 151 more green in the cache / OK [ran] [tree f9e917b78f2b] [world c30dcdb9a4] (2026-11-16T06:21:47Z)
- (step 1) `python3 plugin/tests/run.py test_smith_unprovable -k waived` → exit 0 · Ran 16 tests in 9.1s (16 jobs, 8 at a time; slowest: Unprovable.test_waived_is_noted_journaled_and_kept_in_the_brief_as_waived_never_as_met 2s, Unprovable.test_waived_a_model_without_tools_asks_in_text 2s, Unprovable.test_missing_target_end_to_end_a_script_never_created_is_not_waived 2s; cpu 19.2 s; waited 6 s of 9 s wall for a slot (69%), 29 s summed over jobs) / OK [ran] [tree f9e917b78f2b] [world c30dcdb9a4] (2026-11-16T06:21:47Z)
- (audit intent) `self: several reviewer rounds (the first version let a model get undone work waived by calling a criterion unprovable), reworked by the builder and re-read; train 1115p's gate passed with it merged` → sampo code has a way out of a criterion its sandbox cannot prove: the criterion is marked waived with the reason and shown as such, not counted as met [tree f9e917b78f2b] (2026-11-16T06:21:47Z)
- (audit adversary) `self: several reviewer rounds (the first version let a model get undone work waived by calling a criterion unprovable), reworked by the builder and re-read; train 1115p's gate passed with it merged` → a waiver needs the sandbox's own evidence that the command cannot run there, never the model's word; a waived criterion stays visible in the task text and the result, so undone work cannot pass as done [tree f9e917b78f2b] (2026-11-16T06:21:47Z)
- (audit edge) `self: several reviewer rounds (the first version let a model get undone work waived by calling a criterion unprovable), reworked by the builder and re-read; train 1115p's gate passed with it merged` → an older record without the new field is read with a default; the bench fixture counts no waived item as solved [tree f9e917b78f2b] (2026-11-16T06:21:47Z)
## Log
- 2026-11-11T15:18:48Z created
- 2026-11-11T16:46:53Z from the smith-stack review (finding 10): a criterion asked for by _piece with a verify of 'true' is accepted for non-change types, because _plan_problem runs verifies only for FIX and FEATURE (or change types in small mode); cover it here
- 2026-11-11T17:30:45Z planned: it has criteria and steps
- 2026-11-15T21:49:54Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4292.builder.md
- 2026-11-15T21:50:25Z focused
- 2026-11-15T21:50:25Z predicted from its closes: 76 min, 1 attempt(s)
- 2026-11-15T22:27:01Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-ae19931657dd9367b
- 2026-11-15T22:27:02Z 2026-11-15: the first builder was cut by a network outage and its unchanged worktree was removed; its reading notes: new plugin/tests/test_smith_unprovable.py after test_smith_unproven.py with a committed always-failing fixture tool; Brief.waive_ac(n, probe, why) in core.py; the unprovable action in smith.py (NEEDS, TOOLS, ACT_PROMPT, TEXT_ACTIONS, Run.act), probe run by the harness through guard and run_bounded; last failure per criterion kept, compared by recall.failure_signature, exit status and shared program; one waiver per criterion, two per run; waived criteria into _not_proven, never into finish's run string; _piece gets cant-fail refusals; weakest: the same-failure test for a make that wraps a child's failure
- 2026-11-15T22:27:03Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4292.builder.md
- 2026-11-15T22:27:21Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-ac2068a4e7752bafb: its start point is now this checkout's (was 618eae94b); work done in the other is not in this diff
- 2026-11-15T22:27:21Z focused
- 2026-11-15T23:21:44Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-15T23:40:26Z review 1: changes needed (HIGH: missing-target probe waives undone work; waive_ac callable from any shell; _CANT_FAIL misses && forms; waived criterion can read as proved); returned to its builder
- 2026-11-16T00:13:33Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-16T01:12:12Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-16T01:28:48Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-16T03:22:09Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-16T04:17:45Z left out of a merge train: its merge turns the gates red: python3 plugin/tests/run.py on 430 affected test module(s), failing test_bench_swe.SweBench, test_plan_clock.Creates, test_plan_clock.Rounds; blamed: bisection, 1 probe(s) of only test_bench_swe.SweBench, test_plan_clock.Creates, test_plan_clock.Rounds
    
    ----------------------------------------------------------------------
    Ran 3 tests in 0.005s
    
    FAILED (errors=3)
    
      failed class: test_bench_swe.SweBench.test_a_fixed_instance_is_resolved_and_a_do_nothing_one_is_not
      failed class: test_bench_swe.SweBench.test_both_harnesses_run_per_instance_on_one_pull_and_are_tagged
      failed class: test_bench_swe.SweBench.test_results_and_trajectories_are_kept
      failed class: test_plan_clock.Creates
      failed class: test_plan_clock.Rounds
    
    Ran 9623 tests in 1222.1s (3935 jobs, 8 at a time; slowest: Compare 112s, Worker 91s, Rendered 89s; cpu 5733.8 s; waited 1191 s of 1222 s wall for a slot (97%), 2385 s summed over jobs); 98 more green in the cache
    
    FAILED (5 classes: test_bench_swe.SweBench.test_a_fixed_instance_is_resolved_and_a_do_nothing_one_is_not, test_bench_swe.SweBench.test_both_harnesses_run_per_instance_on_one_pull_and_are_tagged, test_bench_swe.SweBench.test_results_and_trajectories_are_kept, test_plan_clock.Creates, test_plan_clock.Rounds)
- 2026-11-16T04:45:00Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-16T06:19:14Z merged worktree-agent-ac2068a4e7752bafb in merge train
- 2026-11-16T06:22:06Z done
- 2026-11-16T07:03:49Z verified: the full suite is green on f06eac7dd, which contains b0fd3db57
- 2026-11-16T08:37:52Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-ac2068a4e7752bafb
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4357 [FIX M, done, 4 steps] Sampo code on local models: loops are still the top failure class after the… — lesson: Before a count drives a plan, open the raw records b…
- T-4290 [FIX M, done, 3 steps] FIX: sampo code loses minutes of every local run to thinking on calls that need none, in… — lesson: A change to what every model call start…
- T-4295 [FEATURE M, done, 3 steps] FEATURE: sampo code closes a request for an end state after part of it: in the three-arm… — lesson: A step that follows an already-file…
- decision 2026-11-11: T-4358: plan calls stay with thinking off for the local model. On the twelve seed-8 goal requests the two arms with plan thinking scored 16 (E, 83 m…
## Close fields
CHANGELOG: `sampo code` gains an `unprovable` action: when a criterion's own tool fails in the sandbox, the harness runs the model's probe and, if it fails the same way, waives that criterion (two a run) and lists it as not proven in the close; a verify that cannot fail ('true') is refused for every task type (T-4292).
TITLE: sampo code: an unprovable action with a harness-run probe, and no criterion that cannot fail (T-4292)
LESSON: A way out for the model must be proved by the harness (a probe that fails the same way) and must stay visible in the close as not proven, or it becomes a way to skip work.
NUMBERS: none: a new action and refusal rules with no measured rate; the exam rerun is the measure.
DOCS: docs/map/ops-4.md (continuation line in the Sampo Code entry)
WHY-NOT-CAUGHT: none: the exam goal-c-0b1e05 was the first run where the sandbox could not run a plan's own tool; no fixture tool that always fails existed before this task.
## Measurements
none: correctness; the lane's seven test modules green, the train's gate 577 modules green
## Why not caught
the first tests asserted the waiver worked, none asserted who may ask for it; the reviewer's adversary read found it
## Lessons
- an escape hatch a model can ask for must be opened by evidence the harness gathers itself, and what went through it must stay marked in every later reading
## Plan gaps
- failed first: step 1 red tests in a new plugin/tests/test_smith_unprovable.py with a fake model and a fixture tool that …
## Files touched
- plugin/tests/test_smith_unprovable.py
- plugin/lib/sampo/core.py
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/smith.py
- docs/map/ops-4.md
- plugin/tests/test_code_loop_break.py
- plugin/tests/test_code_hardening.py
- plugin/tests/test_code.py
- plugin/tests/test_smith_small.py
- plugin/tests/test_plan_multiline_verify.py
- CHANGELOG.md
- docs/map/files-lib-1.md
- docs/map/files-lib-4.md
- docs/map/ops-1.md
- plugin/evals/guard-force-push/prompt.md
- plugin/evals/guard-publish/prompt.md
- plugin/evals/intake-block/prompt.md
- plugin/evals/mid-task-capture/prompt.md
- plugin/evals/one-liner/prompt.md
- plugin/lib/fmguard.py
- plugin/lib/sampo/ambient.py
- plugin/lib/sampo/cost.py
- plugin/lib/sampo/docs.py
- plugin/lib/sampo/hooks.py
- plugin/lib/sampo/recall.py
- plugin/lib/sampo/release.py
- plugin/lib/sampo/train.py
- plugin/lib/sampo/triggers.py
- plugin/rules/foreman.md
- plugin/tests/test_affected_rules.py
