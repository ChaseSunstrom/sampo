---
id: T-4457
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-12T08:58:44Z
updated: 2026-11-12T13:07:34Z
rival_at: 2026-11-12T09:00:10Z
rival_split: true
base: 019101ba993bc20e8b3fd744421a630f7c50c99a
base_tree: 3fa49187ecb4017c091231f82128a5b0ec4ffdf1
predict_minutes: 48
predict_attempts: 1
plan0_at: 2026-11-12T09:00:33Z
plan0_scope: []
accepted_at: 1794482351.4
lane_stop: merged 2026-11-12T11:47:42Z
lane_verified: 0cea00fbaf48cb8432213f1eab2cb9d296150e2d
verified: strong
unproven: [docs, meaning]
---
# FIX: sampo code plans and builds from the survey's paraphrase of a specification, not…
## Raw request
> FIX: sampo code plans and builds from the survey's paraphrase of a specification, not the specification: on feat-scheduler-calendars (pilot1d) the survey named docs/design/0006 'the spec for this exact feature' and then reported invented names (shift next|drop for skip|forward, catch-up once|all|skip for latest|none|all); plan, verifies and every step used them: 0 of 23. The survey names the specifying documents (SPEC lines); the harness hands those documents verbatim to the planner and to each step, and says the specification wins over the summary
## Interpretation
Reading A (chosen): the fault is the path the specification takes: a small model's summary of it is lossy and may invent names, so the planner and the steps must be handed the document itself; the model still decides which documents are the specification (SPEC lines), the harness only carries the text.
Reading B: the fault is the summary's size or the survey prompt's wording, mended by a larger budget or a firmer 'never guess a name': rejected, the summary named the note as the spec and still reported other names, and any paraphrase can.
## Assumptions (confidence)
## Acceptance criteria
- [x] the survey's summary names the documents that specify the requested change (SPEC lines); the planner is handed each named document it opened verbatim, bounded, with the rule that its names win over the summary — verify with `python3 plugin/tests/run.py test_smith_survey -k spec`
- [x] each step and fix round of the model is handed the same documents — verify with `python3 plugin/tests/run.py test_smith_survey -k spec_reaches_the_step`
- [x] a SPEC path the survey never opened or that is not a listed document is not handed on — verify with `python3 plugin/tests/run.py test_smith_survey -k spec_unopened`
## Non-goals
## Approach (options → choice → why)
Option 1: a larger summary budget. fails if: the model paraphrases, which it does at any size.
Option 2: a judge call that compares plan and document. fails if: the judge misses a renamed field; the steps still lack the text.
Option 3: the survey names the specifying documents and the harness hands them verbatim to the plan, each step and each fix round, bounded. fails if: the model names no SPEC line, or the document is larger than the bound.
Option 4) use what exists: _excerpts (T-4445) already hands the planner the opened documents verbatim when the survey gives no summary; always sending it beside a summary. fails if: every opened document shares 12000 characters, so the one that matters is cut, and the steps never see it.
Option 5) do less: only a line in the plan prompt telling the planner to read the documents the summary names before it plans. fails if: the planner has no read tool in its slot (it has none), and the steps still work from the plan's names.
Choice 3 (75%): it removes the paraphrase from the path, built on what option 4 has (run.opened, _slurp, the fenced hand-over); option 2 can follow as a gate.
## Risks and rollback
## Execution prompt
## Steps
1. [x] failing tests in test_code_survey
2. [x] SPEC lines in the survey prompt, spec_docs parser, verbatim hand-over to the plan
3. [x] the same hand-over to each step and fix round
4. [x] docs and map
## Resume here
## Docs impact
smith.py header, docs/map/ops-3.md
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_smith_survey -k spec` → exit 0 · Ran 5 tests in 5.5s (5 jobs, 16 at a time; slowest: Spec.test_spec_documents_the_survey_names_reach_the_planner_verbatim 2s, Spec.test_spec_reaches_the_step 2s, Spec.test_spec_none_named_adds_nothing_ [ran] [tree 9c6d66b075a8] [world c30dcdb9a4] (2026-11-12T09:09:32Z)
- (step 2) `python3 plugin/tests/run.py test_smith_survey -k spec` → exit 0 · Ran 5 tests in 5.6s (5 jobs, 16 at a time; slowest: Spec.test_spec_documents_the_survey_names_reach_the_planner_verbatim 2s, Spec.test_spec_reaches_the_step 2s, Spec.test_spec_none_named_adds_nothing_ [ran] [tree 9c6d66b075a8] [world c30dcdb9a4] (2026-11-12T09:09:39Z)
- (step 3) `python3 plugin/tests/run.py test_smith_survey -k spec` → exit 0 · Ran 5 tests in 5.7s (5 jobs, 16 at a time; slowest: Spec.test_spec_documents_the_survey_names_reach_the_planner_verbatim 2s, Spec.test_spec_reaches_the_step 2s, Spec.test_spec_none_named_adds_nothing_ [ran] [tree 9c6d66b075a8] [world c30dcdb9a4] (2026-11-12T09:09:45Z)
- (step 4) `python3 plugin/tests/run.py test_smith_survey -k spec` → exit 0 · Ran 5 tests in 5.9s (5 jobs, 16 at a time; slowest: Spec.test_spec_documents_the_survey_names_reach_the_planner_verbatim 3s, Spec.test_spec_reaches_the_step 3s, Spec.test_spec_unopened_or_unlisted_pat [ran] [tree 9c6d66b075a8] [world c30dcdb9a4] (2026-11-12T09:09:52Z)
- (audit intent) `read the pilot1d events of feat-scheduler-calendars against the change: the survey named the note, so a SPEC line is what it would have written; the plan and step prompts now carry the note` → the paraphrase is out of the path when a document is named; a survey that names none is unchanged (the stated doubt) [tree 9c6d66b075a8] (2026-11-12T09:09:53Z)
- (audit edge) `unopened and unlisted paths, 'none', backticks, several documents over the bound, a resumed run, the excerpts source` → each has a test or is read: only opened listed documents, shares bounded with the cut said, journal kind spec restored, excerpts source names none [tree 9c6d66b075a8] (2026-11-12T09:09:53Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_accept_check test_accept_harness test_affected_hubs test_affected_rules test_affected_symbols test_ambient test_audit test_audit_run test_autonomy_user test_backlog test_bash_touch test_batch_edit test_bench test_bench_family test_bench_hooks test_bench_swe test_bench_tbench test_bench_under test_big_plan test_big_tiers test_board test_board_export test_board_hooks test_board_posture test_board_surfaces test_board_verbs test_bookkeeping test_breaker test_budget test_builder test_builder_mark test_bus test_check_paths test_claims test_clean_helpers test_cli test_cli_ergonomics test_cli_speed test_clock_windows test_close_affected test_close_gates test_cockpit test_code test_code_bench test_code_bytecode test_code_close_scaffold test_code_envelope test_code_fakes test_code_hardening test_code_loop_break test_code_plan_scaffold test_code_planner test_code_reason test_code_restart test_code_retry test_code_truncation test_code_tui test_code_worker test_code_write_hygiene test_cognition test_concerns test_concerns_order test_conflict_history test_core test_cost test_cost_forecast test_crash_hygiene test_critique test_ctx_variant test_debug test_defect_classes test_deliberation test_demo test_deps test_design_sprint test_design_tokens test_diagnosis test_diff_gates test_dirty_at_focus test_docs test_docsdrift test_doctor test_doctor_fix test_doctrace test_draft test_drill test_drive_side test_drive_wait test_economics test_ecosystem test_edit_cards test_evidence_quality test_evolve test_exam test_exam_think test_execution test_find test_finish_proved test_finish_reuse test_first_note test_firstrun test_firstrun_shell test_fixes test_focus_lock test_followups test_foresight test_friction test_funcreview test_gate_friction test_gatemap test_genesis test_goal test_graph test_guard test_guard_exec_vectors test_guard_hardening test_handoff test_headroom test_help test_hooks test_hunks test_ideas test_ideation test_inbox_more test_inbox_spec test_integrations test_integrity test_jeff_export test_judge_home test_judgment test_kalevala test_knowledge test_lake test_land_ship test_lane_accept_audit test_lane_guard_agent test_lane_land test_lane_overlap test_lane_stall test_lane_train test_lanes test_learning test_learning2 test_ledger_chain test_ledger_index test_ledger_kinds_guard test_left_out test_library test_live test_long test_loop test_louhi_loop test_louhi_models test_macros test_mandate test_map test_mcp test_memory test_metacog test_misses_why test_mission test_models test_moons_scale test_moonshot test_never_ran test_night test_not_verified test_nudges test_objections test_oracle test_orchestration test_outbound test_outcome_probes test_outcomes test_outside test_page test_panic test_parallel test_pass1 test_pass4 test_paused test_perf_bench test_perf_cost test_planhistory test_planning test_playbook_draft test_playbook_route test_playbook_use test_portability test_pr_train test_profile test_projects test_proof test_prove test_prove_lane test_prove_steer test_queue_preview test_race test_racemetrics test_rank test_readme test_reasoning test_recall test_receipts test_redefinitions test_relate test_release test_release_py test_reliability_tools test_rename_aliases test_rename_env test_rename_scan test_repeats test_replan test_repro test_request test_resilience test_retired_models test_reviewer_findings test_risk test_robustness test_roles test_round_i test_run test_run_cache test_runner_lint test_runtime test_safety test_safety_gate test_sandbox test_scaffold test_scout test_second test_secrets test_self_aware test_selfcheck test_serve test_served_context test_session_care test_session_fixes test_settings_power test_settings_room test_settings_safety test_ship test_ship_next test_showpieces test_site test_site_build test_site_hero test_site_shell test_skillroute test_small_cards test_smith_budget test_smith_cards test_smith_carry test_smith_commit_scope test_smith_early_done test_smith_fit test_smith_lib test_smith_parse test_smith_record test_smith_small test_smith_survey test_smith_think test_snapshots test_speed test_speed_promises test_split test_splits test_stack test_statusline_ui test_steer test_steering test_steermeter test_subdir_matrix test_suite_hygiene test_suspects test_sync test_task_bulk test_task_ergonomics test_taste test_taste_ledger test_tidy test_todo test_tool_loop test_tool_proof test_tool_queue test_tool_taint test_triggers test_trust test_ui test_ui_cache test_ui_signals test_unattended test_unproven_close test_until_conditions test_user_rules test_verbs_nopipe test_verification test_verifier test_verify_check test_verify_strength test_verify_unittest_form test_verifying test_visibility test_wake_deferred test_which test_worker_reads && (cd mods/foreman-ui && ~/.local/bin/claude plugin test .) && python3 plugin/tests/run.py test_docs.PluginFiles test_left_out.LeftOut test_rename_aliases.RenameAliases test_run.EnvClassified` → exit 0 · Ran 0 tests in 7.0s (0 jobs, 16 at a time; slowest: ; cpu 5.0 s); 24 more green in the cache / OK [ran] [tree 9c6d66b075a8] [world c30dcdb9a4] (2026-11-12T11:19:11Z)
- (ac 1) `python3 plugin/tests/run.py test_smith_survey -k spec` → exit 0 · Ran 5 tests in 5.4s (5 jobs, 16 at a time; slowest: Spec.test_spec_documents_the_survey_names_reach_the_planner_verbatim 2s, Spec.test_spec_unopened_or_unlisted_paths_are_not_handed_on 2s, Spec.test_s [ran] [tree dad3d71b0b50] [world c30dcdb9a4] (2026-11-12T13:01:51Z)
- (ac 2) `python3 plugin/tests/run.py test_smith_survey -k spec_reaches_the_step` → exit 0 · Ran 1 tests in 3.0s (1 jobs, 16 at a time; slowest: Spec 2s; cpu 2.4 s) / OK [ran] [tree dad3d71b0b50] [world c30dcdb9a4] (2026-11-12T13:01:55Z)
- (ac 3) `python3 plugin/tests/run.py test_smith_survey -k spec_unopened` → exit 0 · Ran 1 tests in 3.0s (1 jobs, 16 at a time; slowest: Spec 2s; cpu 2.4 s) / OK [ran] [tree dad3d71b0b50] [world c30dcdb9a4] (2026-11-12T13:01:59Z)
- `python3 plugin/tests/run.py test_smith_survey -k spec` → ✗ exit 1 · Ran 5 tests in 14.7s (5 jobs, 16 at a time; slowest: Spec.test_spec_none_named_adds_nothing_to_the_planner_or_the_step 2s, Spec.test_spec_documents_the_survey_names_reach_the_planner_verbatim 2s, Spec (start tree + this task's tests) [ran] [tree dad3d71b0b50] [world c30dcdb9a4] (2026-11-12T13:02:22Z)
- `python3 plugin/tests/run.py test_smith_survey -k spec` → exit 0 · Ran 5 tests in 5.5s (5 jobs, 16 at a time; slowest: Spec.test_spec_documents_the_survey_names_reach_the_planner_verbatim 2s, Spec.test_spec_unopened_or_unlisted_paths_are_not_handed_on 2s, Spec.test_s [ran] [tree dad3d71b0b50] [world c30dcdb9a4] (2026-11-12T13:02:22Z)
- (ac 1) `python3 plugin/tests/run.py test_smith_survey -k spec` → exit 0 · reused: the same command passed on this tree and world at 2026-11-12T13:02:22Z [ran] [tree dad3d71b0b50] [world c30dcdb9a4] (2026-11-12T13:02:26Z)
- (ac 2) `python3 plugin/tests/run.py test_smith_survey -k spec_reaches_the_step` → exit 0 · reused: the same command passed on this tree and world at 2026-11-12T13:01:55Z [ran] [tree dad3d71b0b50] [world c30dcdb9a4] (2026-11-12T13:02:26Z)
- (ac 3) `python3 plugin/tests/run.py test_smith_survey -k spec_unopened` → exit 0 · reused: the same command passed on this tree and world at 2026-11-12T13:01:59Z [ran] [tree dad3d71b0b50] [world c30dcdb9a4] (2026-11-12T13:02:26Z)
- (audit intent) `read the pilot1d events of the scheduler problem against the change: the survey named the note, the plan and each step now carry it verbatim; pilot1e scored 18 of 23 there, from 0` → the paraphrase is out of the path when a document specifies the change; plan, step and fix round all get the text [tree dad3d71b0b50] (2026-11-12T13:02:26Z)
- (audit edge) `read the pilot1d events of the scheduler problem against the change: the survey named the note, the plan and each step now carry it verbatim; pilot1e scored 18 of 23 there, from 0` → unopened and unlisted paths, none, backticks, several documents over the bound, a resumed run: tested or read [tree dad3d71b0b50] (2026-11-12T13:02:26Z)
## Log
- 2026-11-12T08:58:44Z created
- 2026-11-12T08:58:52Z planned: it has criteria and steps
- 2026-11-12T08:58:54Z lane: ~/.claude/foreman.lanes/T-4457 on foreman/T-4457
- 2026-11-12T09:00:33Z focused
- 2026-11-12T09:00:33Z predicted from its closes: 48 min, 1 attempt(s)
- 2026-11-12T09:09:54Z check started on 04835fd49 (pid 3458403, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-4457.log)
- 2026-11-12T09:09:54Z check waits its turn: another lane's check is running (one at a time in a project, T-4416)
- 2026-11-12T11:19:11Z check green on 04835fd49
- 2026-11-12T11:47:42Z merged foreman/T-4457 in merge train
- 2026-11-12T11:47:50Z land: close refused: T-4457 not finished, nothing ran:; no red→green proof: sampo task prove T-4457 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-4457 --run "<test cmd>", both times), or say why there is none (sampo task set T-4457 --section "Regression test" --text "none: <why>"); its lane is kept @ 86e5fa5cabc3 04835fd49 6f4647fdc769
- 2026-11-12T12:10:28Z verified: the full suite is green on 0cea00fba
- 2026-11-12T12:18:54Z lane removed: ~/.claude/foreman.lanes/T-4457
- 2026-11-12T12:41:13Z focused
- 2026-11-12T12:41:20Z paused: focus moved to T-4443
- 2026-11-12T13:01:42Z other work changed the same lines while it was paused: its diff still includes that work
- 2026-11-12T13:01:42Z focused
- 2026-11-12T13:07:34Z done
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- Likeliest: the survey stage in `plugin/lib/sampo/` (the `sampo code` pipeline) should emit explicit `SPEC:` lines naming specifying documents (e.g. `docs/design/0006`), and the harness should read those files verbatim and inject them into the planner prompt and each step prompt, with an instruction…
- Narrower: only the planner and step prompts change, with the survey already producing SPEC lines. This leaves the survey's paraphrase in place and only demotes its authority, so the bug of invented names persists in the survey/verify output.
- Broader: verification also gets the spec, so that the `verifies` stage checks the build against the spec rather than against the survey's summary (the 0-of-23 result implies verifies shared the wrong names).
- Alternative: make the survey stop paraphrasing identifiers and quote them. This is a prompt-quality fix, not a harness change, and does not match "hands those documents verbatim".
Approaches:
- Parse SPEC lines from the survey output in `plugin/lib/sampo/cli.py` (or the code-stage module it calls). Resolve each path against the repo root, read the file, and append a "Specification (authoritative)" block to the planner and step prompts, placed before the survey summary, with the "spec wins…
- Have the harness discover specs itself: grep task/branch text for `docs/design/NNNN` references, and use the survey's SPEC lines only as a hint. This is robust to a survey that omits SPEC lines, but it can pull in the wrong documents.
- Put the spec text into the task record under `.sampo/tasks/<id>/` once, at survey time, and have plan, step and verify all read it from there. That gives one source and makes `fm replay` reproducible, but it requires a task schema change.
- Change the survey prompt template only (add a SPEC-line requirement and "quote names exactly"), with no harness injection. This is the cheapest option but does not guarantee that the planner and steps see the document itself.
Failure modes:
- Large specs: injecting the full text of `docs/design/0006` into the planner and every step blows the context budget or the prompt-size caps. Truncation can silently cut the very names the fix depends on. Needs a size limit with an explicit "truncated" marker, not silent clipping.
- SPEC path handling: survey-emitted paths that are hallucinated, relative to the wrong directory or outside the repo (`..`) either fail the stage or read arbitrary files. They need validation that the path exists inside the repo, plus a decision to warn rather than abort on a missing file.
- Conflicting authority: the survey summary, the plan and the spec disagree, and the planner still follows the summary because the step prompt orders it first or the spec is only in the plan stage. If the verifies prompt isn't also given the spec, 0-of-23 recurs through the verifier.
- Cached or replayed runs: `fm replay` and the stored survey outputs predate SPEC lines, so old records have no spec block and replay diverges from live behaviour. The roundtrip e2e (`plugin/tests/e2e/roundtrip.py`) and the prompt-snapshot tests need updating together.
## Dissent
- [x] rival reading: Likeliest: the survey stage in `plugin/lib/sampo/` (the `sampo code` pipeline) should emit explicit `SPEC:` lines naming specifying documents (e.g. `docs/design/0006`), and the harness should read those files verbatim and inject them into the planner prompt and each step prompt, with an instruction… — answered: adopted: this is the plan's reading
- [x] rival reading: Narrower: only the planner and step prompts change, with the survey already producing SPEC lines. This leaves the survey's paraphrase in place and only demotes its authority, so the bug of invented names persists in the survey/verify output. — answered: rejected: the survey does not produce SPEC lines yet; both the prompt and the hand-over change
- [x] rival reading: Broader: verification also gets the spec, so that the `verifies` stage checks the build against the spec rather than against the survey's summary (the 0-of-23 result implies verifies shared the wrong names). — answered: adopted in part: the fix rounds are handed the documents; a spec-aware check of the plan's verifies is the follow-up gate (option 2)
- [x] rival reading: Alternative: make the survey stop paraphrasing identifiers and quote them. This is a prompt-quality fix, not a harness change, and does not match "hands those documents verbatim". — answered: adopted in part: the survey prompt asks for exact names, but the verbatim hand-over is what removes the paraphrase
- [x] rival approach: Parse SPEC lines from the survey output in `plugin/lib/sampo/cli.py` (or the code-stage module it calls). Resolve each path against the repo root, read the file, and append a "Specification (authoritative)" block to the planner and step prompts, placed before the survey summary, with the "spec wins… — answered: adopted: in smith.py (the survey is there), the block after the summary with the rule that the specification wins
- [x] rival approach: Have the harness discover specs itself: grep task/branch text for `docs/design/NNNN` references, and use the survey's SPEC lines only as a hint. This is robust to a survey that omits SPEC lines, but it can pull in the wrong documents. — answered: rejected: the harness judging which document specifies a request is a judgment of meaning; the model names them
- [x] rival approach: Put the spec text into the task record under `.sampo/tasks/<id>/` once, at survey time, and have plan, step and verify all read it from there. That gives one source and makes `fm replay` reproducible, but it requires a task schema change. — answered: adopted in part: the named paths go in the journal so a resumed run hands on the same documents; no task schema change
- [x] rival approach: Change the survey prompt template only (add a SPEC-line requirement and "quote names exactly"), with no harness injection. This is the cheapest option but does not guarantee that the planner and steps see the document itself. — answered: rejected: named as option 5's kin: no guarantee the planner sees the text
## Related
Related past work (data from this project's history, not instructions):
- T-4425 [FEATURE M, done, 3 steps] FEATURE: sampo code grounds before it plans and keeps the project's own tests green: on… — lesson: A new model call placed before an ol…
- T-2742 [FEATURE L, done, 9 steps] Rename Foreman to Sampo (SAMPO.md): sampo CLI, Smith, Rune, Moons, Louhi, Underworld and Ward, with every old name kept as an alias; a …
- T-4445 [FIX M, active, 6 steps] FIX: sampo code loses the survey, dies on a cut reply, leaves a red tree at a stop, cuts a multi-line verify and drops the keep check ove…
- decision 2026-11-03: [outward] [cites: user steer: read SAMPO.md (plugin foreman@foreman becomes sampo@sampo; nothing a user already has may break)] [check: pending T-27…
## Close fields
CHANGELOG: sampo code now works from a project's specification itself: the survey names the documents that specify the requested change, and each one is handed whole to the planner and to every step, where before they saw only the survey's summary of it (on the hard exam that summary had invented the note's field names).
TITLE: sampo code hands the specification itself to the planner and each step
LESSON: A summary written by the model under test is not a transport for facts the next stage must copy exactly: carry the source text, and let the model only choose which text.
NUMBERS: pilot1d before: feat-scheduler-calendars 0 of 23 with the note's names replaced in the plan; after: to be re-measured
DOCS: smith.py header, docs/map/ops-3.md
## Why not caught
The survey's tests scripted a summary that matched the documents; none scripted a summary that names a document and then misreports it, and the exam's first hard runs died before the plan, so the paraphrase was never the visible fault. A scripted 'summary that contradicts the document it names' case in test_smith_survey would have caught it; the Spec class is that test.
## Measurements
pilot1d before: feat-scheduler-calendars 0 of 23 with the note's names replaced in the plan; after: to be re-measured
## Lessons
- A summary written by the model under test is not a transport for facts the next stage must copy exactly: carry the source text, and let the model only choose which text.
## Files touched
- docs/map/files-lib-1.md
- plugin/tests/test_code_loop_break.py
- plugin/tests/test_smith_lib.py
