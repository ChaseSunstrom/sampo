---
id: T-7608
type: FIX
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/serve.py, plugin/tests/test_serve.py, plugin/lib/sampo/core.py, plugin/lib/sampo/cli.py, plugin/tests/test_plan_gate.py, plugin/lib/sampo/second.py, plugin/tests/test_second.py]
depends_on: []
source: discovered
created: 2026-11-28T06:58:55Z
updated: 2026-11-29T14:40:00Z
asked: derived
batch: [T-7606, T-7372]
predict_minutes: 30
predict_attempts: 1
plan0_at: 2026-11-28T06:59:32Z
plan0_scope: [plugin/lib/sampo/serve.py, plugin/tests/test_serve.py, plugin/lib/sampo/core.py, plugin/lib/sampo/cli.py, plugin/tests/test_plan_gate.py]
base: 0fca19b1fcbe1f99225a92a5f60d242f394c767e
base_tree: 046abe56f4c00a8f4d9b122cbd84228103ebc7ca
run_kept: ~/.claude/foreman.lanes/T-7608
resume_why: its builder stopped with nothing running in its lane for 24.6 h and never returned; its uncommitted work, if any, is still in the lane: read `git status` and continue from it
builder_model: haiku
review_tree: 9a0574215bf9
changes_asked: a6f671800f5c40cd3
changes_asked_at: 2026-11-29T13:10:32Z
changes_asked_tree: 9a0574215bf9
ptier: normal
ptier_why: claimed M; 6 files; 377 changed lines; no linked test for plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, plugin/lib/sampo/second.py, 1 left out
reviewed_tip: b16cd4c9996efaa90e98de15bdc574c037b10fd6
accepted_tip: b16cd4c9996efaa90e98de15bdc574c037b10fd6
accepted_at: 1795958132.8
lane_stop: merged 2026-11-29T14:15:53Z
verified: strong
---
# Runner plan fill: L tasks' Risks gap fillable, and every refused fill entry logged with its reason
## Raw request
> T-7606: Runner never plans L tasks: their Risks and rollback gap is not a fill field, so _fill_entry skips every L head and the planning pass scopes 0 of 8 while 4-9 slots sit free (63 L tasks blocked)
> T-7372: Plan fill writes nothing for most gapped heads and never says why: _fill_plans swallows every refusal (serve.py:1052,1083)
## Interpretation
Reading 1 (chosen): the runner's planning pass (serve._fill_plans) must be able to plan an L head, whose gaps include Risks and rollback, in the same one Haiku call it already makes for M heads, and every entry the write gate refuses must say why on the task and once in the run output. Reading 2 (ruled out): drop the Risks gap for runner-planned L tasks; it weakens every L plan to unstarve the queue.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-7606: an L planned task whose gaps are Interpretation, Approach and Risks and rollback is filled by one planning-pass reply, ends with no plan gaps and has its Risks and rollback section written — verify with `python3 plugin/tests/run.py test_serve -k PlanHeadsFill`
- [x] T-7606: sampo task plan --file takes a risks field and refuses a TODO mark in it — verify with `python3 plugin/tests/run.py test_plan_gate`
- [x] T-7372: a fill entry the gate refuses logs its reason on the task and in the run's output — verify with `python3 plugin/tests/run.py test_serve -k PlanHeadsFill`
- [x] a head whose only plan gap left is the rival read gets its plan written and a rival read started; open rival lines are answered by the next fill reply — verify with `python3 plugin/tests/run.py test_serve -k PlanHeadsRival`
- [x] a free head that waits on a running lane's files no longer stops the pool from planning the unscoped tasks below it — verify with `python3 plugin/tests/run.py test_serve -k PlanHeadsRun`
## Non-goals
## Approach (options → choice → why)
1) risks as a fifth fill field through gap_field, plan_skeleton, FILL_FIELDS, the fill prompt, the fill write, _plan_into and plan_file: likely outcome: L heads fill in the same call, 63 blocked L tasks become plannable. 2) do less: drop the L Risks gap when the runner plans: fails if: L plans lose their rollback thinking, the close check at cli 4392 then flags each. 3) use what exists: plan_autofill writes a canned Risks line: fails if: fake content passes the gate and reviewers read it as real. 4) let the session plan it at lane start: fails if: the lane-start gate refuses a gapped plan, so the head never starts. Choice 1 (80%): the smallest change that keeps the gate honest; T-7372 logging rides along because a refused L fill would otherwise stay silent.
## Risks and rollback
A model reply that writes a thin Risks line passes: the gate still checks no TODO mark is left and every other gap is closed. A refusal log per pass could flood a brief: one log line per refusal per pass, and a head that failed waits PLAN_RETRY 1800 s. Rollback: revert the merge; briefs keep any Risks text written, which is valid plan content.
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/lanes.py, plugin/lib/sampo/hooks.py, plugin/tests/test_evidence_quality.py, plugin/tests/test_audit.py, plugin/lib/sampo/train.py; past FIXes T-5444, T-6399, T-6409, T-6412, T-6444.
## Execution prompt
## Steps
1. [x] T-7606: test first: a FillPlans test for an L head with the Risks gap and a plan_gate test for a risks field, both red
2. [x] T-7606: risks as a fill field through gap_field, plan_skeleton, FILL_FIELDS, PLAN_FILL_SYSTEM, _fill_values, the fill write, _plan_into and plan_file
3. [x] measure with the lane's code on the real queue (read-only probe): fillable tasks before and after
4. [x] T-7372: test first: a reply whose criteria name an unrunnable verify, and one that leaves a gap, each log the refusal reason on the brief and print it once
5. [x] T-7372: record the reason per task (task log line + one run line); keep the run going
6. [x] rival: test first, then the fill writes past a rival-only leftover, starts the read detached, answers open lines through a dissent field (one resolver shared with sampo task dissent), and the replan frees a task once its read lands
7. [x] root cause B: test first, then a free-slot planning pass plans the unscoped tasks when no batch fills and no pass ran this wake
## Resume here
<!-- auto -->
- 2026-11-29T08:03:45Z steps 7/7 done
- git: foreman/T-7608; 6 uncommitted: plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, plugin/lib/sampo/second.py, plugin/lib/sampo/serve.py, plugin/tests/test_plan_gate.py, plugin/tests/test_serve.py
- touched since last checkpoint: plugin/tests/test_serve.py, plugin/lib/sampo/serve.py
## Docs impact
none: internal to the planning pass
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_serve -k PlanHeadsFill` → ✗ exit 1 · Ran 6 tests in 1.4s (6 jobs, 16 at a time; slowest: PlanHeads.test_PlanHeadsFill_one_bad_entry_costs_only_its_own_task_and_a_failed_call_keeps_every_g … est_PlanHeadsFill_an_L_reply_whose_Risks_still_holds_a_TODO_writes_nothing 0s, PlanHeads.test_PlanHeadsFill_a_reply_that_keeps_a_TODO_or_too_few_options_writes_nothing_and_keeps_the_gap 0s; cpu 2.5 s) / FAILED (2 classes: test_serve.PlanHeads.test_PlanHeadsFill_an_L_reply_whose_Risks_still_holds_a_TODO_writes_nothing, test_serve.PlanHeads.test_PlanHeadsFill_an_L_task_with_a_Risks_gap_is_filled_by_the_one_reply_and_its_Risks_section_is_written) [ran] [tree 54fefb197c97] [world c30dcdb9a4] (2026-11-29T07:46:24Z)
- (step 2) `python3 plugin/tests/run.py test_serve -k PlanHeads && python3 plugin/tests/run.py test_plan_gate` → exit 0 · Ran 0 tests in 8.1s (0 jobs, 16 at a time; slowest: ; cpu 7.7 s); 50 more green in the cache / OK [ran] [tree 862a141b8e6f] [world c30dcdb9a4] (2026-11-29T07:47:26Z)
- (step 3) `PYTHONPATH=plugin/lib python3 ~/.cache/claude-ops/T-7608-probe/probe.py ~/.claude/foreman` → exit 0 · {"root": "~/.claude/foreman.lanes/T-7608", "planned_L_M": 604, "counts": {"L:fillable": 72, "no_gap": 378, "M:fillable": 139, "L:not_fillable": 2, "S:fillable": 2, "M:not_fillable": 11}, "blocking_field_counts": {"other": 2, "rival": 13, "criteria": 1}} [ran] [tree 862a141b8e6f] [world c30dcdb9a4] (2026-11-29T07:48:02Z)
- (ac 2) `timeout 900 python3 plugin/tests/run.py test_plan_gate 2>&1 | grep -E "^(FAIL|ERROR|Ran|OK|FAILED)" | head -5` → exit 0 · Ran 0 tests in 13.7s (0 jobs, 16 at a time; slowest: ; cpu 12.4 s); 50 more green in the cache / OK [ran] [tree 56684ddc1320] [world c30dcdb9a4] (2026-11-29T07:50:48Z)
- (step 4) `timeout 900 python3 plugin/tests/run.py test_plan_gate 2>&1 | grep -E "^(FAIL|ERROR|Ran|OK|FAILED)" | head -5` → exit 0 · Ran 0 tests in 13.7s (0 jobs, 16 at a time; slowest: ; cpu 12.4 s); 50 more green in the cache / OK [ran] [tree 56684ddc1320] [world c30dcdb9a4] (2026-11-29T07:50:48Z)
- (ac 4) `timeout 900 python3 plugin/tests/run.py test_serve -k PlanHeadsRival 2>&1 | grep -E "^(FAIL|ERROR|Ran|OK|FAILED)|Error" | head -12` → ✗ exit 1 · Ran 1 test in 0.279s / FAILED (failures=1) [ran] [tree 596ad837b099] [world c30dcdb9a4] (2026-11-29T07:52:36Z)
- (ac 5) `timeout 600 python3 plugin/tests/run.py test_serve -k PlanHeadsRun 2>&1 | tail -25` → exit 0 · Ran 2 tests in 7.2s (2 jobs, 16 at a time; slowest: PlanHeads.test_PlanHeadsRun_a_free_slot_pass_makes_one_planning_call_for_all_its_heads 4s, PlanHeads.test_PlanHeadsRun_a_task_the_reply_leaves_out_waits_out_the_run_and_the_rest_run 3s; cpu 9.4 s) / OK [ran] [tree a83d1590019b] [world c30dcdb9a4] (2026-11-29T07:56:28Z)
- (step 5) `timeout 600 python3 plugin/tests/run.py test_serve -k PlanHeadsRun 2>&1 | tail -25` → exit 0 · Ran 2 tests in 7.2s (2 jobs, 16 at a time; slowest: PlanHeads.test_PlanHeadsRun_a_free_slot_pass_makes_one_planning_call_for_all_its_heads 4s, PlanHeads.test_PlanHeadsRun_a_task_the_reply_leaves_out_waits_out_the_run_and_the_rest_run 3s; cpu 9.4 s) / OK [ran] [tree a83d1590019b] [world c30dcdb9a4] (2026-11-29T07:56:28Z)
- (ac 5) `timeout 600 python3 plugin/tests/run.py test_serve -k PlanHeadsRun 2>&1 | grep -E "Error|FAIL|Ran|OK" | head -12` → ✗ exit 1 · Ran 3 tests in 3.7s (3 jobs, 16 at a time; slowest: PlanHeads.test_PlanHeadsRun_a_free_slot_pass_makes_one_planning_call_for_all_its_heads 3s, PlanHeads.test_PlanHeadsRun_a_task_the_reply_leaves_out_waits_out_the_run_and_the_rest_run 2s, PlanTarget 0s; cpu 8.6 s) / FAILED (1 classes: test_serve.PlanTarget) [ran] [tree d53b2a9ab819] [world c30dcdb9a4] (2026-11-29T07:57:43Z)
- (step 7) `python3 plugin/tests/run.py test_serve -k PlanHeadsRun` → exit 0 · Ran 3 tests in 3.4s (3 jobs, 16 at a time; slowest: PlanHeads.test_PlanHeadsRun_a_free_slot_pass_makes_one_planning_call_for_all_its_heads 2s, PlanHeads.test_PlanHeadsRun_a_task_the_reply_leaves_out_waits_out_the_run_and_the_rest_run 2s, PlanTarget 0s; cpu 8.4 s) / OK [ran] [tree 48c93ce06764] [world c30dcdb9a4] (2026-11-29T08:01:08Z)
- (step 1) `python3 plugin/tests/run.py test_serve -k PlanHeadsFill` → exit 0 · Ran 8 tests in 1.7s (8 jobs, 16 at a time; slowest: PlanHeads.test_PlanHeadsFill_one_bad_entry_costs_only_its_own_task_and_a_failed_call_keeps_every_gap 0s, PlanHeads.test_PlanHeadsFill_a_reply_that_keeps_a_TODO_or_too_few_options_writes_nothing_and_keeps_the_gap 0s, PlanHeads.test_PlanHeadsFill_an_L_reply_whose_Risks_still_holds_a_TODO_writes_nothing 0s; cpu 3.3 s) / OK [ran] [tree 48c93ce06764] [world c30dcdb9a4] (2026-11-29T08:01:14Z)
- (step 5) `python3 plugin/tests/run.py test_serve -k PlanHeadsFill` → exit 0 · Ran 8 tests in 1.7s (8 jobs, 16 at a time; slowest: PlanHeads.test_PlanHeadsFill_one_bad_entry_costs_only_its_own_task_and_a_failed_call_keeps_every_gap 1s, PlanHeads.test_PlanHeadsFill_an_L_task_with_a_Risks_gap_is_filled_by_the_one_reply_and_its_Risks_section_is_written 0s, PlanHeads.test_PlanHeadsFill_a_fill_the_gate_refuses_logs_its_reason_on_the_task_and_names_it_once_in_the_gap 0s; cpu 3.3 s) / OK [ran] [tree 48c93ce06764] [world c30dcdb9a4] (2026-11-29T08:01:17Z)
- (step 6) `python3 plugin/tests/run.py test_serve -k PlanHeadsRival` → exit 0 · Ran 3 tests in 2.0s (3 jobs, 16 at a time; slowest: PlanHeads.test_PlanHeadsRival_open_rival_lines_are_answered_by_the_next_fill_reply_and_the_task_is_freed 0s, PlanHeads.test_PlanHeadsRival_a_reply_answering_fewer_lines_than_are_open_writes_nothing 0s, PlanHeads.test_PlanHeadsRival_a_fill_whose_only_leftover_is_the_cold_rival_read_writes_the_plan_and_starts_the_read 0s; cpu 2.1 s) / OK [ran] [tree 48c93ce06764] [world c30dcdb9a4] (2026-11-29T08:01:20Z)
- (step 2) `python3 plugin/tests/run.py test_plan_gate` → exit 0 · Ran 0 tests in 12.8s (0 jobs, 16 at a time; slowest: ; cpu 12.0 s); 50 more green in the cache / OK [ran] [tree 48c93ce06764] [world c30dcdb9a4] (2026-11-29T08:01:37Z)
- (step 4) `python3 plugin/tests/run.py test_serve -k PlanHeadsFill` → exit 0 · Ran 8 tests in 3.1s (8 jobs, 16 at a time; slowest: PlanHeads.test_PlanHeadsFill_one_bad_entry_costs_only_its_own_task_and_a_failed_call_keeps_every_gap 0s, PlanHeads.test_PlanHeadsFill_an_L_task_with_a_Risks_gap_is_filled_by_the_one_reply_and_its_Risks_section_is_written 0s, PlanHeads.test_PlanHeadsFill_an_M_task_with_no_readings_or_options_is_planned_by_the_pass_then_scoped 0s; cpu 3.5 s) / OK [ran] [tree 48c93ce06764] [world c30dcdb9a4] (2026-11-29T08:01:41Z)
- (audit adversary) `/security-review` → No findings at confidence 8+. Reviewed the fill path (serve._fill_entry/_fill_values/_fill_plans/_log_refusal, _start_cold_read, _plan_target), second.resolve_dissent, lanes._rival_spawn, cli._plan_into/plan_file. Model text lands only in plan prose (risks, approach, dissent answers) and task logs; criteria verify commands stay on the existing _refuse_unrunnable gate. The spawn is argv (no shell), ids come from the brief set, not the reply. Note below threshold: a planner reply can mark rival objections adopted/rejected; by design (criterion 4), not reported. [tree df19f1debe0f] (2026-11-29T08:04:50Z)
- (audit intent) `fm-reviewer intent pass on the criteria` → The fill writes the L Risks gap, logs each refused fill reason on its task, answers open rival lines in the fill reply, and plans the first unscoped task below a file-blocked head. Its Intent finding (stale _fill_entry docstring) is fixed; criteria 1-5 re-run green after the fix. [tree df19f1debe0f] (2026-11-29T08:05:34Z)
- (audit edge) `fm-reviewer edge pass, then fixes` → Its edge finding: the refusal log's except clause swallowed its failure silently; fixed to print a warning to stderr. PlanHeadsFill refusal test asserts plan_refused is logged, not task_plan (red before, green after). Full test_serve after the fixes: 83 tests ran, OK, exit 0, plus 70 from cache. [tree df19f1debe0f] (2026-11-29T08:05:35Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k PlanHeadsFill` → exit 0 · Ran 8 tests in 1.2s (8 jobs, 16 at a time; slowest: PlanHeads.test_PlanHeadsFill_one_bad_entry_costs_only_its_own_task_and_a_failed_call_keeps_every_gap 0s, PlanHeads.test_PlanHeadsFill_an_L_task_with_a_Risks_gap_is_filled_by_the_one_reply_and_its_Risks_section_is_written 0s, PlanHeads.test_PlanHeadsFill_an_M_task_with_no_readings_or_options_is_planned_by_the_pass_then_scoped 0s; cpu 2.8 s) / OK [ran] [tree df19f1debe0f] [world c30dcdb9a4] (2026-11-29T08:06:25Z)
- (ac 2) `python3 plugin/tests/run.py test_plan_gate` → exit 0 · Ran 0 tests in 12.6s (0 jobs, 16 at a time; slowest: ; cpu 12.1 s); 50 more green in the cache / OK [ran] [tree df19f1debe0f] [world c30dcdb9a4] (2026-11-29T08:06:25Z)
- (ac 3) `python3 plugin/tests/run.py test_serve -k PlanHeadsFill` → exit 0 · Ran 8 tests in 1.2s (8 jobs, 16 at a time; slowest: PlanHeads.test_PlanHeadsFill_one_bad_entry_costs_only_its_own_task_and_a_failed_call_keeps_every_gap 0s, PlanHeads.test_PlanHeadsFill_an_L_task_with_a_Risks_gap_is_filled_by_the_one_reply_and_its_Risks_section_is_written 0s, PlanHeads.test_PlanHeadsFill_an_M_task_with_no_readings_or_options_is_planned_by_the_pass_then_scoped 0s; cpu 2.8 s) / OK [ran] [tree df19f1debe0f] [world c30dcdb9a4] (2026-11-29T08:06:25Z)
- (ac 4) `python3 plugin/tests/run.py test_serve -k PlanHeadsRival` → exit 0 · Ran 3 tests in 2.3s (3 jobs, 16 at a time; slowest: PlanHeads.test_PlanHeadsRival_open_rival_lines_are_answered_by_the_next_fill_reply_and_the_task_is_freed 0s, PlanHeads.test_PlanHeadsRival_a_fill_whose_only_leftover_is_the_cold_rival_read_writes_the_plan_and_starts_the_read 0s, PlanHeads.test_PlanHeadsRival_a_reply_answering_fewer_lines_than_are_open_writes_nothing 0s; cpu 2.1 s) / OK [ran] [tree df19f1debe0f] [world c30dcdb9a4] (2026-11-29T08:06:25Z)
- (ac 5) `python3 plugin/tests/run.py test_serve -k PlanHeadsRun` → exit 0 · Ran 3 tests in 4.8s (3 jobs, 16 at a time; slowest: PlanHeads.test_PlanHeadsRun_a_free_slot_pass_makes_one_planning_call_for_all_its_heads 3s, PlanHeads.test_PlanHeadsRun_a_task_the_reply_leaves_out_waits_out_the_run_and_the_rest_run 3s, PlanTarget 1s; cpu 9.7 s) / OK [ran] [tree df19f1debe0f] [world c30dcdb9a4] (2026-11-29T08:06:25Z)
- (audit edge) `intent, edge and adversary recorded after the last change; criteria 1-5 re-run green (PlanHeadsFill 8, PlanHeadsRival 3, PlanHeadsRun 3, test_plan_gate exit 0 from cache); full test_serve 83 ok. NUMBERS: read-only probe on the lane's code: 72 of 74 queued L heads with plan gaps are fillable (M 139, S 2)` → the refusal log warns on stderr instead of swallowing its failure [tree df19f1debe0f] (2026-11-29T08:06:25Z)
- (audit adversary) `intent, edge and adversary recorded after the last change; criteria 1-5 re-run green (PlanHeadsFill 8, PlanHeadsRival 3, PlanHeadsRun 3, test_plan_gate exit 0 from cache); full test_serve 83 ok. NUMBERS: read-only probe on the lane's code: 72 of 74 queued L heads with plan gaps are fillable (M 139, S 2)` → /security-review found nothing at confidence 8+; planner text stays prose gated by the existing criteria check [tree df19f1debe0f] (2026-11-29T08:06:25Z)
- (step 7) `python3 plugin/tests/run.py test_serve test_plan_gate test_second` → exit 0 · Ran 8 tests in 32.9s (6 jobs, 16 at a time; slowest: Reviewed 4s, Served 1s, SecondComplaintDeeper 0s; cpu 31.8 s); 295 more green in the cache / OK · ran in lane ../foreman.lanes/T-7608 [ran] [tree 9a0574215bf9] [world c30dcdb9a4] (2026-11-29T13:07:29Z)
- `python3 plugin/tests/run.py test_serve -k PlanHeadsFill -k PlanHeadsRival` → ✗ exit 1 · Ran 14 tests in 8.5s (14 jobs, 16 at a time; slowest: PlanHeads.test_PlanHeadsFill_one_bad_entry_costs_only_its_own_task_and_a_failed_call_keeps_every … rites_the_plan_and_starts_the_read, test_serve.PlanHeads.test_PlanHeadsFill_an_L_task_with_a_Risks_gap_is_filled_by_the_one_reply_and_its_Risks_section_is_written, test_serve.PlanHeads.test_PlanHeadsRival_a_read_that_cannot_start_says_so, test_serve.PlanHeads.test_PlanHeadsRival_a_read_whose_start_raises_still_reports_the_written_plan, test_serve.PlanHeads.test_PlanHeadsRival_a_reply_answering_fewer_lines_than_are_open_writes_nothing, +4 more) (start tree + this task's tests) [ran] [tree 8601b2465d25] [world c30dcdb9a4] (2026-11-29T13:15:13Z)
- `python3 plugin/tests/run.py test_serve -k PlanHeadsFill -k PlanHeadsRival` → exit 0 · Ran 14 tests in 3.4s (14 jobs, 16 at a time; slowest: PlanHeads.test_PlanHeadsFill_one_bad_entry_costs_only_its_own_task_and_a_failed_call_keeps_every_gap 0s, PlanHeads.test_PlanHeadsRival_a_fill_whose_only_leftover_is_the_cold_rival_read_writes_the_plan_and_starts_the_read 0s, PlanHeads.test_PlanHeadsRival_a_read_whose_start_raises_still_reports_the_written_plan 0s; cpu 5.4 s) / OK [ran] [tree 8601b2465d25] [world c30dcdb9a4] (2026-11-29T13:15:13Z)
- (audit intent) `read each criterion against the merged diff and trunk` → criteria 1-4 met in the lane (risks filled through _plan_into/plan_file, open rival lines answered by the next fill via second.resolve_dissent, cold read started after the write, refusals logged); criterion 5 (the backlog order) is met by trunk's T-7119 _plan_backlog, which the merge kept [tree 8601b2465d25] (2026-11-29T13:15:23Z)
- (audit adversary) `fm-reviewer pass on the diff (research T-7608-review), round 2 by me on b16cd4c999` → no critical or high; a model-written verify's escapes now pass through c.plain before stdout, the log and the gap text (test_PlanHeadsFill_a_refusal_reason_is_plain_text); the planner answering its own dissent is a logged design decision, follow-up T-7921 [tree 8601b2465d25] (2026-11-29T13:15:24Z)
- (audit edge) `spawn raising, spawn refusing, a reply answering fewer rival lines than are open, one bad entry among good ones` → a raising or refused _rival_spawn keeps the written plan in the pass's report and warns on stderr (two new tests); a short rival answer writes nothing; one bad entry costs only its own task [tree 8601b2465d25] (2026-11-29T13:15:24Z)
- (audit maintainer) `read the whole lane diff against foreman/build (6 files, +263/-43)` → the Dissent resolver moved into second.resolve_dissent and both callers use it, not a copy; risks rides the same _plan_into path as interpretation and approach; _start_cold_read returns True/False/None with a docstring saying which; no new knob [tree 8601b2465d25] (2026-11-29T13:15:25Z)
- (audit intent) `criteria against the merged diff` → met; criterion 5 by trunk's T-7119 [tree 8601b2465d25] (2026-11-29T13:15:31Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip b16cd4c999)` → as recorded before the merge, after lane tip b16cd4c999 [tree b53573d59e82] (2026-11-29T14:16:05Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip b16cd4c999)` → as recorded before the merge, after lane tip b16cd4c999 [tree b53573d59e82] (2026-11-29T14:16:05Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip b16cd4c999)` → as recorded before the merge, after lane tip b16cd4c999 [tree b53573d59e82] (2026-11-29T14:16:05Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip b16cd4c999)` → as recorded before the merge, after lane tip b16cd4c999 [tree b53573d59e82] (2026-11-29T14:16:05Z)
## Log
- 2026-11-28T06:58:55Z created
- 2026-11-28T06:59:30Z set scope=['plugin/lib/sampo/serve.py', 'plugin/tests/test_serve.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/cli.py', 'plugin/tests/test_plan_gate.py']
- 2026-11-28T06:59:32Z focused
- 2026-11-28T06:59:32Z predicted from its closes: 30 min, 1 attempt(s)
- 2026-11-28T07:00:09Z set status=planned
- 2026-11-28T07:00:12Z lane: ~/.claude/foreman.lanes/T-7608 on foreman/T-7608
- 2026-11-28T07:25:44Z steer: widened to root cause B (a free but file-blocked head stalls the planning pass, so unscoped tasks past the first group are never planned) and to the rival gap (the runner never spawns a rival read nor answers its open lines); the user's ask: fixed means on trunk, loaded by the runner and its metric moved
- 2026-11-28T07:25:49Z set scope=['plugin/lib/sampo/serve.py', 'plugin/tests/test_serve.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/cli.py', 'plugin/tests/test_plan_gate.py', 'plugin/lib/sampo/second.py', 'plugin/tests/test_second.py']
- 2026-11-28T07:26:22Z focused
- 2026-11-29T07:44:40Z focused
- 2026-11-29T07:49:56Z follow-ups settled: f-c2738f64 x
- 2026-11-29T08:05:53Z follow-ups settled: f-62022068 captured T-7920
- 2026-11-29T08:05:54Z follow-ups settled: f-4a3ce226 captured T-7921
- 2026-11-29T08:11:50Z blocked: Gate not clean: the affected-test run (11 plan-touching modules, 1765 tests) has 6 failing classes in test_lanes (LaneStart lock timeout, Lanes builder edit binding, RecoverAfterStop, BuilderChores multiedit conflict, DerivedChangelog) and test_private_sink_inventory (target walk). Their assertions are lane trailers, changelog derivation, lock and sink code; lanes.py and test_lanes.py are not in the diff, but a clean-HEAD baseline could not be run here (the guard blocks runs outside the lane). The change stays uncommitted in the lane; full gate or a baseline is needed before finish.
- 2026-11-29T12:56:37Z unblocked
- 2026-11-29T13:13:47Z scope: cli.py (_plan_into/plan_file take the risks key), core.py (skeleton asks for risks), second.py (resolve_dissent shared with the pass) and test_plan_gate.py are the fill's write path and its tests
- 2026-11-29T14:15:53Z merged foreman/T-7608 in merge train
- 2026-11-29T14:16:15Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-29T14:16:23Z done
- 2026-11-29T14:16:23Z land: close commit pending
- 2026-11-29T14:39:59Z committed bfee728703 (1 file)
- 2026-11-29T14:39:59Z land: close committed
- 2026-11-29T14:40:00Z lane removed: ~/.claude/foreman.lanes/T-7608
## Follow-ups captured
- [x] FIX: the lead's whole-file leases from a focus outlive its work and block runner workers: at 01:45 2026-11-29 session e43fecc5 (the lead) still held whole-file leases on core.py, cli.py, serve.py, second.py and 3 test files under T-7608 (a task… (f-c2738f64 folded) — whole text: audits/T-7608.finding-c2738f64.md
- [captured T-7920] FEATURE: T-7608 follow-up: cap the rival reads a pass can start at once (lanes._rival_spawn has no global cap; _start_cold_read runs up to 8 per write) (f-62022068 folded)
- [captured T-7921] FEATURE: T-7608 follow-up: the rival text is interpolated into the planning prompt (serve.py _fill_prompt); its adopted:/rejected: lines are the model's own (f-4a3ce226 folded)
## Related
Related past work (data from this project's history, not instructions):
- T-7606 [FIX M, planned, 3 steps] Runner never plans L tasks: their Risks and rollback gap is not a fill field, so _fill_entry skips every L head and the planning pass sc…
- T-7053 [FEATURE M, done, 4 steps] Sampo run picks an M task whose brief lacks Interpretation or a use-what-exists Approach… — lesson: A pool gate needs the same predicat…
- T-7372 [FIX S, planned, 2 steps] Plan fill writes nothing for most gapped heads and never says why: _fill_plans swallows every refusal (serve.py:1052,1083)
- decision 2026-11-27: T-7054: a pool pass plans its free slots' heads in one batched call (cap 8), not one call per head
- the similar finished task took 4 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_check.py, plugin/tests/test_affected_hubs.py, plugin/tests/test_affected_symbols.py, plugin/tests/test_batch_T6632.py, plugin/tests/t…
## Why not caught
PlanTarget: a planned head on a running lane's files yields the unscoped task below it
## Close fields
CHANGELOG: The runner's planning pass now fills L plans' Risks and rollback, answers open cold-read lines from the same fill reply, and starts the cold rival read a planned task waits on, so gapped L and M tasks get scoped instead of held in silence; a refused fill or a read that can't start says why.
TITLE: Planning pass fills risks, answers rival lines and starts cold reads (T-7608)
LESSON: An all-or-nothing pass must name each gap it leaves; a silent 'writes nothing while any gap remains' starved 100+ tasks for days.
NUMBERS: before: the runner's queue line at 06:40 read 56 no scope and 34 plan gap with 4 of 6 slots idle; after: read from the same line once the runner loads this merge
DOCS: none: internal to the planning pass
WHY-NOT-CAUGHT: no test planned an L task with a Risks gap or a cold-read gap through plan_heads, and the pass logged nothing when a fill left a gap, so 'held: plan gap' looked like normal waiting
## Measurements
before: the runner's queue line at 06:40 read 56 no scope and 34 plan gap with 4 of 6 slots idle; after: read from the same line once the runner loads this merge
## Lessons
- An all-or-nothing pass must name each gap it leaves; a silent 'writes nothing while any gap remains' starved 100+ tasks for days.
## Plan gaps
- failed first: step 1 T-7606: test first: a FillPlans test for an L head with the Risks gap and a plan_gate test for a ri…
## Files touched
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/core.py
- plugin/lib/sampo/second.py
- plugin/lib/sampo/serve.py
- plugin/tests/test_plan_gate.py
- plugin/tests/test_serve.py
