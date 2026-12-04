---
id: T-4524
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: self
created: 2026-11-12T20:57:34Z
updated: 2026-11-14T01:02:19Z
builder_model: haiku
base: 108dca46816535112ecc193888247ac3954852f4
base_tree: df84b596fe994a8372750371e344a0384c8aae77
predict_minutes: 40
predict_attempts: 1
plan0_at: 2026-11-12T22:19:36Z
plan0_scope: []
builder_returned: 2026-11-12T22:58:27Z
lane_stop: merged 2026-11-13T04:38:44Z
lane_stop_tip: 9a02b432588bad92b63b11f4bce8647f4f0a1c73
lane_verified: 8f5336f2c946dce483fb68cbda7783ceb711504a
verified: strong
unproven: [docs]
---
# FIX: the kith session stopped with 'nothing is queued; Phase 2 when you want it'…
## Raw request
> FIX: the kith session stopped with 'nothing is queued; Phase 2 when you want it' although the user's request was to implement a multi-phase plan (PLAN.md) under full autonomy, and its concern 'implementing the plan' was still open with no task. The drive's empty-queue line told it to explore and stop. With an open concern or request that names a plan document with phases not yet built, the drive's next action is to queue the next phase's tasks (sampo big / intake from the plan), never 'say so and stop'; a reply that offers the next phase 'when you want it' under full autonomy is refused by the Stop hook as stopping to ask
## Interpretation
Reading 1 (taken): the kith session was told 'start implementing the plan' (PLAN.md, phases 0 to N) under full autonomy; it queued one phase at a time and when the queue emptied the drive said 'the queue is empty: use the product as its user does ... if it all holds, say so and stop', so it stopped with 'Phase 2 when you want it' and the user asked 'Why did kith stop again'. The concern 'implementing the plan' was open with no task. So an empty queue is not the end while the request's own plan document has parts no finished task covers: the next action is to queue that part. Reading 2 (ruled out): queue the whole plan at intake: a 10-phase plan planned up front goes stale, and the plan itself gates later phases on earlier ones.
A complete version has: the concern or request records the plan document; a reader of what is left (phases/sections against done tasks); the drive's next action; the Stop hook's refusal of 'when you want it' under full autonomy; any project; nothing on the hook path that calls a model.
## Assumptions (confidence)
## Acceptance criteria
- [x] with drive on and an empty queue, a project that has an open user concern or request naming a plan document with parts not yet built gets 'queue the next part of <document>' as the drive's next action, not 'say so and stop' — verify with `python3 plugin/tests/run.py test_drive_plan_left`
- [x] under full autonomy the Stop hook refuses a final reply that offers the next phase for later while that plan has parts left, and names the action — verify with `python3 plugin/tests/run.py test_drive_plan_left -k offer`
## Non-goals
## Approach (options → choice → why)
1. Use what exists: the concerns ledger already links the request to its tasks and sampo big already plans phased work; add the plan-document link and a 'left' reader, and change the drive's empty-queue branch. likely outcome: two small functions and one branch; fails if: the plan's phases cannot be told apart in the document (then the action names the document and asks the session to queue what is left, which is still right).
2. Do less: only change the empty-queue text to 'check the request's plan for unbuilt parts first'. likely outcome: helps a careful session; fails if: the session reads 'say so and stop' as before, since nothing is checked.
3. Turn every multi-phase request into a GIANT task at intake (sampo big). likely outcome: phases become milestones that the drive already walks; fails if: the request is a short line pointing at a file, as here, and intake does not read the file.
Choice 1 (80%): it fixes the stop where it happened and works for requests intake did not expand; option 3 is the better long-term shape and is captured with the T-4219 tiers.
## Risks and rollback
Blast radius (sampo graph blast): co-changes CHANGELOG.md, plugin/lib/fmcli.py, plugin/lib/fmgenesis.py, plugin/lib/sampo/cli.py, docs/map/files-lib-3.md; past FIXes T-2430, T-2439, T-2449, T-2474, T-2482.
## Execution prompt
## Steps
1. [x] failing tests in plugin/tests/test_drive_plan_left.py: empty queue + open concern linked to a plan file with an unbuilt phase -> next action queues that phase; all phases built or no plan file -> today's line; the stop check under full autonomy
2. [x] find the drive's empty-queue line and the Stop hook's reply checks; record on the request's concern the plan document it names (a path in the user's words that exists in the repo); what is 'left' = the document's phases or sections with no done task linked to them, read from the briefs, with no model call on the hook path
3. [x] docs map line; MASTER.md row for the drive
## Resume here
<!-- auto -->
- 2026-11-12T22:54:48Z step 1/3: failing tests in plugin/tests/test_drive_plan_left.py: empty queue + open concern linked to a plan file with an unbuilt phase -> next action queues that phase; all phases built or no plan file -> today's line; the stop check under full autonomy
- git: worktree-agent-a136bfcf81a61afa3; 3 uncommitted: plugin/lib/sampo/concerns.py, plugin/lib/sampo/hooks.py, plugin/tests/test_drive_plan_left.py
- touched since last checkpoint: plugin/lib/sampo/steermeter.py, docs/map/ops-3.md, MASTER.md, plugin/lib/sampo/hooks.py, plugin/lib/sampo/concerns.py, plugin/tests/test_drive_plan_left.py
## Docs impact
MASTER.md (drive row); docs/map/ops-3.md (plan left)
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_drive_plan_left` → ✗ exit 1 · Ran 8 tests in 6.2s (2 jobs, 8 at a time; slowest: DrivePlanLeft 0s, OfferPlanLeft 0s; cpu 3.6 s) / FAILED (2 classes: test_drive_plan_left.DrivePlanLeft, test_drive_plan_left.OfferPlanLeft) [ran] [tree 507d2be07979] [world c30dcdb9a4] (2026-11-12T22:25:01Z)
- (step 2) `python3 plugin/tests/run.py test_drive_plan_left` → ✗ exit 1 · Ran 8 tests in 4.8s (2 jobs, 8 at a time; slowest: DrivePlanLeft 3s, OfferPlanLeft 2s; cpu 3.9 s) / FAILED (2 classes: test_drive_plan_left.DrivePlanLeft, test_drive_plan_left.OfferPlanLeft) [ran] [tree 18f08800ac05] [world c30dcdb9a4] (2026-11-12T22:26:01Z)
- (ac 1) `python3 plugin/tests/run.py test_drive_plan_left 2>&1 | head -c 6000` → ✗ exit 1 · Ran 8 tests in 7.3s (2 jobs, 8 at a time; slowest: DrivePlanLeft 3s, OfferPlanLeft 2s; cpu 5.8 s) / FAILED (1 classes: test_drive_plan_left.OfferPlanLeft) [ran] [tree 85f5675e3545] [world c30dcdb9a4] (2026-11-12T22:26:17Z)
- (step 2) `python3 plugin/tests/run.py test_drive_plan_left test_concerns test_concerns_order test_steermeter test_drive_side` → exit 0 · Ran 15 tests in 124.7s (3 jobs, 8 at a time; slowest: DrivePlanLeft 3s, Booked 1s, OrderKey 0s; cpu 7.3 s; waited 159 s for a slot); 73 more green in the cache / OK [ran] [tree c2f552631bd5] [world c30dcdb9a4] (2026-11-12T22:31:21Z)
- (ac 2) `python3 plugin/tests/run.py test_drive_plan_left -k offer 2>&1 | tail -n 3` → exit 0 · Ran 4 tests in 7.2s (1 jobs, 8 at a time; slowest: OfferPlanLeft 5s; cpu 1.8 s) / OK [ran] [tree 1fbd79706c85] [world c30dcdb9a4] (2026-11-12T22:32:55Z)
- (step 3) `python3 plugin/tests/run.py test_drive_plan_left -k offer 2>&1 | tail -n 3` → exit 0 · Ran 4 tests in 7.2s (1 jobs, 8 at a time; slowest: OfferPlanLeft 5s; cpu 1.8 s) / OK [ran] [tree 1fbd79706c85] [world c30dcdb9a4] (2026-11-12T22:32:55Z)
- (step 3) `python3 plugin/tests/run.py test_drive_plan_left -k offer` → exit 0 · Ran 4 tests in 4.5s (1 jobs, 8 at a time; slowest: OfferPlanLeft 3s; cpu 1.7 s) / OK [ran] [tree 1fbd79706c85] [world c30dcdb9a4] (2026-11-12T22:33:02Z)
- (step 2) `python3 plugin/tests/run.py test_hooks` → exit 0 · Ran 292 tests in 316.7s (242 jobs, 8 at a time; slowest: NoTaskGateMulti.test_at_stop_the_requests_with_evidence_close_when_every_python_start_takes_0_4_s 8s, SessionStart.test_budget_holds_with_large [ran] [tree 1fbd79706c85] [world c30dcdb9a4] (2026-11-12T22:45:57Z)
- (ac 1) `python3 plugin/tests/run.py test_drive_plan_left 2>&1 | tail -n 30` → exit 0 · Ran 9 tests in 10.1s (2 jobs, 8 at a time; slowest: DrivePlanLeft 4s, OfferPlanLeft 3s; cpu 6.9 s) / OK [ran] [tree b69276fc12f3] [world c30dcdb9a4] (2026-11-12T22:55:40Z)
- (ac 2) `python3 plugin/tests/run.py test_drive_plan_left -k offer 2>&1 | tail -n 5` → exit 0 · Ran 3 tests in 2.9s (1 jobs, 8 at a time; slowest: OfferPlanLeft 2s; cpu 1.5 s) / OK [ran] [tree b69276fc12f3] [world c30dcdb9a4] (2026-11-12T22:55:45Z)
- (step 3) `python3 plugin/tests/run.py test_drive_plan_left` → exit 0 · Ran 5 tests in 11.1s (1 jobs, 8 at a time; slowest: OfferPlanLeft 3s; cpu 5.2 s); 4 more green in the cache / OK [ran] [tree 5a75858ab8b9] [world c30dcdb9a4] (2026-11-12T22:56:39Z)
- (audit intent) `read the hooks.py and concerns.py diff against kith's two stops at a phase boundary` → the drained-queue branch asks plan_next first and names the document and part; under full autonomy the Stop hook refuses once per part while one is left [tree 30ea2410d6c9] (2026-11-12T22:58:45Z)
- (audit edge) `read plan_next for no plan file, all phases built, a path outside the repo and a look-alike file name` → each returns nothing and today's line stands; an absolute or escaping path is refused; NEWPLAN.md does not match PLAN.md [tree 30ea2410d6c9] (2026-11-12T22:58:46Z)
- (audit adversary) `asked whether the gate can loop a session or read meaning from text` → it fires once per session, document and part and never on a hook continuation; no word list reads the reply; no model call on the hook path [tree 30ea2410d6c9] (2026-11-12T22:58:46Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_accept_check test_accept_harness test_affected_hubs test_affected_rules test_affected_symbols test_ambient test_audit test_audit_run test_autonomy_user test_backlog test_bash_touch test_batch test_batch_edit test_bench test_bench_family test_bench_hooks test_bench_under test_big_plan test_big_run test_big_tiers test_big_turn test_board test_board_export test_board_hooks test_board_posture test_board_surfaces test_board_verbs test_bookkeeping test_breaker test_budget test_builder test_builder_mark test_bus test_check_paths test_claims test_clean_helpers test_cli test_cli_ergonomics test_cli_speed test_clock_windows test_close_affected test_close_gates test_cockpit test_code test_code_bench test_code_bytecode test_code_close_scaffold test_code_envelope test_code_fakes test_code_hardening test_code_loop_break test_code_planner test_code_reason test_code_restart test_code_truncation test_code_tui test_code_worker test_code_write_hygiene test_cognition test_concerns test_concerns_order test_conflict_history test_core test_cost test_cost_forecast test_crash_hygiene test_critique test_debug test_defect_classes test_deliberation test_demo test_deps test_design_sprint test_design_surfaces test_design_tokens test_diagnosis test_diff_gates test_dirty_at_focus test_docexamples test_docs test_docsdrift test_doctor test_doctor_fix test_doctrace test_draft test_drill test_drive_plan_left test_drive_side test_drive_wait test_economics test_ecosystem test_edit_cards test_evidence_quality test_evolve test_exam test_execution test_fast_equiv test_find test_finish_proved test_finish_reuse test_first_note test_firstrun test_firstrun_shell test_fixes test_focus_lock test_followups test_foresight test_friction test_funcreview test_gate_friction test_gatemap test_genesis test_goal test_graph test_guard test_guard_exec_vectors test_guard_hardening test_handoff test_headroom test_help test_hooks test_hunks test_ideas test_ideation test_inbox_more test_inbox_spec test_integrations test_integrity test_jeff_export test_judge_home test_judgment test_kalevala test_knowledge test_lake test_land_ship test_lane_accept_audit test_lane_guard_agent test_lane_land test_lane_overlap test_lane_stall test_lane_train test_lanes test_learning test_learning2 test_ledger_chain test_ledger_index test_ledger_kinds_guard test_left_out test_library test_live test_long test_loop test_louhi_models test_macros test_mandate test_map test_mcp test_memory test_metacog test_migrate test_misses_why test_mission test_models test_moons_scale test_moonshot test_never_ran test_night test_not_verified test_nudges test_objections test_oracle test_orchestration test_outbound test_outcome_probes test_outcomes test_outline_first test_outside test_page test_panic test_parallel test_pass1 test_pass4 test_paused test_perf_bench test_perf_cost test_planhistory test_planning test_playbook_draft test_playbook_route test_playbook_use test_portability test_pr_train test_projects test_proof test_prove test_prove_lane test_prove_steer test_queue_preview test_race test_racemetrics test_rank test_readme test_reaper test_reasoning test_recall test_receipts test_redefinitions test_relate test_release test_release_py test_reliability_tools test_rename_aliases test_rename_env test_rename_scan test_repeats test_replan test_repro test_request test_research_rigor test_resilience test_reviewer_findings test_risk test_robustness test_roles test_round_i test_run test_run_cache test_runtime test_safety test_safety_gate test_scaffold test_scout test_second test_secrets test_self_aware test_selfcheck test_serve test_session_care test_session_files test_session_fixes test_ship test_ship_next test_showpieces test_site test_site_build test_site_hero test_site_shell test_skillroute test_small_cards test_smith_adversary test_smith_budget test_smith_cards test_smith_carry test_smith_commit_scope test_smith_early_done test_smith_lib test_smith_look test_smith_parse test_smith_small test_smith_survey test_smith_think test_smith_unproven test_smith_verify test_snapshots test_speed test_speed_promises test_split test_splits test_stack test_statusline_ui test_steer test_steering test_steermeter test_subdir_matrix test_suite_hygiene test_suspects test_sync test_task_bulk test_task_ergonomics test_taste test_taste_more test_tidy test_todo test_tool_loop test_tool_proof test_tool_queue test_triggers test_trust test_ui test_ui_cache test_ui_signals test_unattended test_unproven_close test_until_conditions test_user_rules test_verbs_nopipe test_verification test_verifier test_verify_check test_verify_strength test_verify_unittest_form test_verifying test_visibility test_wake_deferred test_which test_worker_reads && (cd mods/foreman-ui && ~/.local/bin/claude plugin test .) && python3 plugin/tests/run.py test_docs.PluginFiles test_left_out.LeftOut test_rename_aliases.RenameAliases test_run.EnvClassified` → ✗ exit 1 · test_bench_swe.SweBench.test_both_harnesses_run_per_instance_on_one_pull_and_are_tagged, test_bench_swe.SweBench.test_a_fixed_instance_is_resolved_and_a_do_nothing_one_is_not, test_bench_swe.SweBench.test_pulls_an_image_it_lacks_and_removes_it_after_but_keeps_one_it_found, test_bench_swe.SweBench.test_results_and_trajectories_are_kept, test_bench_swe.SweBench.test_a_reasoning_budget_failure_is_its_own_class, test_bench_swe.SweBench.test_the_prompt_goes_through_smiths_own_phase, test_bench_swe.SweBench.test_a_failed_pull_is_an_unresolved_instance_not_a_crash, test_docs.MasterShape · [ran] [tree 30ea2410d6c9] [world c30dcdb9a4] (2026-11-13T00:38:11Z)
- (audit intent) `read the hooks.py and concerns.py diff against kith's two stops at a phase boundary, and the MASTER.md count fix at tip b6d5a95bd` → the drained-queue branch asks plan_next first and names the document and part; the map table counts the new note; test_docs green in the lane [tree df84b596fe99] (2026-11-13T03:36:00Z)
- (audit edge) `read plan_next for no plan file, all phases built, a path outside the repo and a look-alike file name` → each returns nothing and today's line stands; an absolute or escaping path is refused [tree df84b596fe99] (2026-11-13T03:36:00Z)
- (audit adversary) `asked whether the gate can loop a session or read meaning from text` → it fires once per session, document and part and never on a hook continuation; no word list reads the reply [tree df84b596fe99] (2026-11-13T03:36:00Z)
- (ac 1) `python3 plugin/tests/run.py test_drive_plan_left` → exit 0 · Ran 0 tests in 1.5s (0 jobs, 8 at a time; slowest: ; cpu 1.2 s); 9 more green in the cache / OK [ran] [tree e740cc9500ba] [world c30dcdb9a4] (2026-11-14T01:01:48Z)
- (ac 2) `python3 plugin/tests/run.py test_drive_plan_left -k offer` → exit 0 · Ran 5 tests in 2.2s (1 jobs, 8 at a time; slowest: OfferPlanLeft 2s; cpu 1.9 s) / OK [ran] [tree e740cc9500ba] [world c30dcdb9a4] (2026-11-14T01:01:48Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip b6d5a95bd)` → as recorded before the merge, after lane tip b6d5a95bd [tree e740cc9500ba] (2026-11-14T01:01:48Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip b6d5a95bd)` → as recorded before the merge, after lane tip b6d5a95bd [tree e740cc9500ba] (2026-11-14T01:01:48Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip b6d5a95bd)` → as recorded before the merge, after lane tip b6d5a95bd [tree e740cc9500ba] (2026-11-14T01:01:48Z)
## Log
- 2026-11-12T20:57:34Z created
- 2026-11-12T22:17:46Z planned: it has criteria and steps
- 2026-11-12T22:17:49Z set status=planned
- 2026-11-12T22:17:54Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4524.builder.md
- 2026-11-12T22:19:36Z focused
- 2026-11-12T22:19:36Z predicted from its closes: 40 min, 1 attempt(s)
- 2026-11-12T22:46:09Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-12T22:56:50Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-12T22:58:47Z check started on 9a02b4325 (pid 1032397, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-4524.log)
- 2026-11-12T22:58:47Z check waits its turn: another lane's check is running (one at a time in a project, T-4416)
- 2026-11-12T23:34:49Z left out of a merge train: its merge turns the gates red: python3 plugin/tests/run.py on 306 affected test module(s), failing test_docs.MasterShape; blamed: its diff touches what test_docs tests
      File "/tmp/sampo-train-dlkohjrn/plugin/tests/test_docs.py", line 1157, in test_master_sections_are_grouped_folded_and_keep_every_note
        self.assertEqual(len(re.findall(r"(?m)^- ", body)), int(count), f"{g}: the map table's count")
        ~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: 7 != 6 : Night, drive and autonomy: the map table's count
    
    ----------------------------------------------------------------------
    Ran 2 tests in 0.005s
    
    FAILED (failures=1)
    
      failed class: test_docs.MasterShape
    
    Ran 5523 tests in 1697.7s (3308 jobs, 8 at a time; slowest: Rendered 127s, Page.test_sparks_travel_from_caller_to_model_at_desktop_and_phone 41s, LeanKindGateHookDelay 35s; cpu 3747.8 s; waited 7187 s for a slot); 2375 more green in the cache; joined 2 (15 tests green in a run beside this one)
    
    FAILED (1 classes: test_docs.MasterShape)
- 2026-11-12T23:34:50Z land: parked: its merge turns the gates red: python3 plugin/tests/run.py on 306 affected test module(s), failing test_docs.MasterShape; blamed: its diff touches what test_docs tests
      File "/tmp/sampo-train-dlkohjrn/plugin/tests/test_docs.py", line 1157, in test_master_sections_are_grouped_folded_and_keep_ev…
- 2026-11-13T00:38:11Z its lane's check is red: test_bench_swe.SweBench test_docs.MasterShape (tip 9a02b4325; no retry until the tip moves)
- 2026-11-13T02:42:03Z left out of a merge train: its merge turns the gates red: python3 plugin/tests/run.py on 471 affected test module(s), failing test_docs.MasterShape, test_docs.PluginFiles, test_run.EnvClassified; blamed: bisection, 2 probe(s) of only test_docs.MasterShape, test_docs.PluginFiles, test_run.EnvClassified
        ~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: 7 != 6 : Night, drive and autonomy: the map table's count
    
    ----------------------------------------------------------------------
    Ran 2 tests in 0.005s
    
    FAILED (failures=1)
    
      failed class: test_run.EnvClassified
      failed class: test_docs.PluginFiles
      failed class: test_docs.MasterShape
    
    Ran 2705 tests in 394.7s (1529 jobs, 8 at a time; slowest: Rendered 123s, LeanKindGateHookDelay 39s, ExamGen.test_exists_parts_and_trigger_scenarios_render_check_and_grade 34s; cpu 2028.1 s); 6514 more green in the cache
    
    FAILED (3 classes: test_run.EnvClassified, test_docs.PluginFiles, test_docs.MasterShape)
- 2026-11-13T04:38:44Z merged worktree-agent-a136bfcf81a61afa3 in merge train
- 2026-11-13T05:00:28Z verified: the full suite is green on 4932fd85d, which contains 8f5336f2c
- 2026-11-14T01:02:05Z done
- 2026-11-14T01:02:09Z committed f7b866c93 (1 file)
- 2026-11-14T01:02:19Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a136bfcf81a61afa3
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4295 [FEATURE M, done, 3 steps] FEATURE: sampo code closes a request for an end state after part of it: in the three-arm… — lesson: A step that follows an already-file…
- T-4357 [FIX M, done, 4 steps] Sampo code on local models: loops are still the top failure class after the… — lesson: Before a count drives a plan, open the raw records b…
- T-4152 [FIX M, active, 3 steps] FIX: the budget gate denied subagents 'while usage is ahead of pace' 9 times against the…
- decision 2026-11-03: [revisited: keep going with everything else] [cites: user steer 2026-11-03: make sure to keep going with everything else when done] [check: python3 …
- similar finished tasks took 3–4 steps
## Close fields
CHANGELOG: The drive queues the next part of an open request's plan instead of stopping at an empty queue, and under full autonomy the Stop hook refuses a final reply once per part while one is left (T-4524)
TITLE: The drive queues the next part of a plan the request names (T-4524)
LESSON: an empty queue is not the end of a request: the drive checks the work the user asked for, and a gate keys on structure (session, document, part), never on a word list over the reply.
NUMBERS: kith, 2026-11-12: the session stopped twice at a phase boundary with later phases unbuilt and the user asked why.
DOCS: MASTER.md (drive row); docs/map/ops-3.md (plan left)
## Why not caught
none: the drive's empty-queue tests only had projects whose whole request was already tasks; none had a request pointing at a plan document with parts no task covered
## Measurements
kith, 2026-11-12: the session stopped twice at a phase boundary with later phases unbuilt and the user asked why.
## Lessons
- an empty queue is not the end of a request: the drive checks the work the user asked for, and a gate keys on structure (session, document, part), never on a word list over the reply.
## Plan gaps
- failed first: step 1 failing tests in plugin/tests/test_drive_plan_left.py: empty queue + open concern linked to a plan …
- failed first: step 2 find the drive's empty-queue line and the Stop hook's reply checks; record on the request's concern…
## Files touched
- plugin/tests/test_drive_plan_left.py
- plugin/lib/sampo/concerns.py
- plugin/lib/sampo/steermeter.py
- plugin/lib/sampo/hooks.py
- docs/map/ops-3.md
- MASTER.md
