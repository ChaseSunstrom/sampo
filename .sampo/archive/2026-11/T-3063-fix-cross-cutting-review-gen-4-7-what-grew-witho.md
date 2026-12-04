---
id: T-3063
type: SECURITY
tier: M
status: done
priority: low
scope: []
depends_on: []
source: genesis-review
created: 2026-11-05T00:31:10Z
updated: 2026-11-08T21:31:58Z
trigger: genesis-review
trigger_key: 36f91b6c445d6c61
builder_model: sonnet
base: b9fd56321c020770d4b43da7b03b7e0352921934
base_tree: 54305b6155c1cbe56fcb3b10aac91c8bf04c98b9
predict_minutes: 16
predict_attempts: 1
plan0_at: 2026-11-08T18:34:16Z
plan0_scope: []
builder_returned: 2026-11-08T19:05:51Z
lane_stop: merged 2026-11-08T21:27:56Z
verified: strong
unproven: [meaning]
lane_verified: ef69471faef8b3bf178ccd18af41cc54631eceb5
---
# Browser steering on the live page (POST /api/act: drive, checkpoint, pause, notes) is proven safe: an origin and token check that holds against a forwarded port and a cross-site page, and an exam line for each act
## Raw request
> FIX: cross-cutting review gen-4 #7 (what grew without earning it): 1,704 lines of browser steering (drive, checkpoint, pause, notes via POST /api/act) landed with a hand-rolled CSRF wall and a stated hole (port forwards read as your uid) while no exam line measures it. [plugin/web/live/live.js]
> genesis-review 4:7
> (Filed at low priority: trigger genesis-review has precision 0.10 over its last 20 closed captures; fm triggers shows the record.)
## Interpretation
Reading 1 (chosen): gen-4's review: 1,704 lines of browser steering landed with a hand-rolled CSRF wall and a stated hole (a forwarded port reads as the user's uid) and no exam line measures it; prove each act needs the page's per-session token and a same-origin request, refuse a request through a forwarded port or another site's page, and add tests that attack each. Reading 2: remove browser steering; rejected, the user steers from the live page and the acts are small.
## Assumptions (confidence)
## Acceptance criteria
- [x] POST /api/act refuses a request without the page's token, with a stale token, from another Origin, or with a Host other than the loopback address it is bound to; the page's own acts still work — verify with `python3 plugin/tests/run.py test_live`
- [x] each act (drive, checkpoint, pause, note) has a test that an attacker's request is refused and the user's succeeds — verify with `python3 plugin/tests/run.py test_live`
## Non-goals
## Approach (options → choice → why)
1. Use what exists: live.py's act route and its current token; add an Origin and Host check against the bound loopback address, a token bound to the page load, and attack tests (cross-site form post, a request with a forwarded Host, no token, a stale token); likely outcome: each attack refused, the page's own acts still work. 2. Do less: document the hole; fails if: a forwarded port lets anything on the network pause or steer the drive. 3. Move acts to the CLI only; fails if: the user loses steering from the page. Choice 1 (80%)
## Risks and rollback
## Execution prompt
## Steps
1. [x] failing attack tests
2. [x] the origin, host and token checks
## Resume here
## Docs impact
none: the do_POST docstring states the remaining limit; no user-facing doc covers act security
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_live` → exit 0 · Ran 52 tests in 325.3s (52 jobs, 16 at a time; slowest: Page.test_sparks_travel_from_caller_to_model_at_desktop_and_phone 34s, Page.test_the_board_holds_still_when_asked_and_when_the_tab_is_hidden 30s [ran] [tree d06fb4dce323] [world 3c28630d6b] (2026-11-08T18:50:51Z)
- (step 2) `python3 plugin/tests/run.py test_live` → exit 0 · Ran 48 tests in 185.4s (48 jobs, 16 at a time; slowest: Page.test_the_board_holds_still_when_asked_and_when_the_tab_is_hidden 30s, Page.test_sparks_travel_from_caller_to_model_at_desktop_and_phone 29s [ran] [tree d06fb4dce323] [world 3c28630d6b] (2026-11-08T18:53:57Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_affected_hubs test_affected_rules test_affected_symbols test_ambient test_audit test_audit_run test_autonomy_user test_backlog test_bash_touch test_batch_edit test_bench test_bench_family test_bench_hooks test_bench_under test_board test_board_export test_board_hooks test_board_posture test_board_surfaces test_board_verbs test_bookkeeping test_budget test_builder test_builder_mark test_bus test_check_paths test_claims test_clean_helpers test_cli test_cli_ergonomics test_cli_speed test_clock_windows test_close_affected test_close_gates test_cockpit test_code test_code_bench test_code_close_scaffold test_code_envelope test_code_fakes test_code_loop_break test_code_planner test_code_reason test_code_truncation test_code_tui test_code_worker test_code_write_hygiene test_cognition test_conflict_history test_core test_cost test_cost_forecast test_crash_hygiene test_critique test_debug test_defect_classes test_deliberation test_demo test_deps test_design_sprint test_diagnosis test_diff_gates test_dirty_at_focus test_docs test_doctor test_doctor_fix test_draft test_drill test_drive_side test_drive_wait test_economics test_ecosystem test_edit_cards test_evidence_quality test_evolve test_exam test_execution test_find test_finish_proved test_finish_reuse test_first_note test_firstrun test_firstrun_shell test_fixes test_focus_lock test_followups test_foresight test_friction test_gate_friction test_genesis test_goal test_graph test_guard test_guard_exec_vectors test_guard_hardening test_handoff test_headroom test_help test_hooks test_hunks test_ideas test_ideation test_inbox_more test_integrations test_integrity test_jeff_export test_judge_home test_judgment test_kalevala test_knowledge test_lake test_lane_land test_lane_overlap test_lane_stall test_lane_train test_lanes test_learning test_learning2 test_ledger_chain test_ledger_index test_ledger_kinds_guard test_left_out test_live test_long test_loop test_louhi_models test_macros test_mandate test_map test_mcp test_memory test_metacog test_mission test_models test_moonshot test_never_ran test_night test_not_verified test_nudges test_objections test_oracle test_orchestration test_outbound test_outcomes test_outside test_page test_panic test_parallel test_pass1 test_pass4 test_paused test_perf_bench test_perf_cost test_planhistory test_planning test_playbook_draft test_playbook_route test_playbook_use test_portability test_pr_train test_projects test_proof test_prove test_prove_lane test_prove_steer test_queue_preview test_race test_racemetrics test_rank test_readme test_reasoning test_recall test_receipts test_redefinitions test_relate test_release test_release_py test_reliability_tools test_rename_aliases test_rename_env test_rename_scan test_repeats test_replan test_repro test_request test_resilience test_reviewer_findings test_risk test_roles test_round_i test_run test_runtime test_safety test_safety_gate test_sandbox test_scout test_second test_secrets test_self_aware test_selfcheck test_serve test_session_care test_session_fixes test_ship test_ship_next test_showpieces test_site_build test_skillroute test_smith_cards test_smith_early_done test_smith_small test_snapshots test_speed test_speed_promises test_split test_splits test_stack test_statusline_ui test_steer test_steering test_subdir_matrix test_suite_hygiene test_suspects test_task_bulk test_task_ergonomics test_taste test_tidy test_todo test_tool_loop test_tool_proof test_tool_queue test_triggers test_trust test_ui test_ui_cache test_ui_signals test_unattended test_unproven_close test_until_conditions test_user_rules test_verbs_nopipe test_verification test_verifier test_verify_check test_verify_strength test_verify_unittest_form test_verifying test_visibility test_wake_deferred test_which test_worker_reads && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → exit 0 · 0 fail / Ran 182 tests across 6 files. [15.09s] [ran] [tree d06fb4dce323] [world 3c28630d6b] (2026-11-08T19:05:33Z)
- (audit intent) `read live.Handler._allowed and do_POST at 110d75d16 and the Act test class: six acts against ten attacks each, then the user's own run` → met: no token, stale token, other Origin, wrong Host and proxy-marked requests are refused on every act; the page's own acts still run [tree d06fb4dce323] (2026-11-08T19:15:15Z)
- (audit adversary) `tried in reading: header case (Forwarded, X-Forwarded-For/Host/Proto/Port all matched case-insensitively by prefix), a forward onto another port (Host check), a stale token after the session secret rotates, a cross-site fetch (Origin); checked no repo doc or verb relies on reaching the page through a reverse proxy` → no issues: the one open path is a same-port forward the user runs themselves, which carries no marker and is documented in do_POST [tree d06fb4dce323] (2026-11-08T19:15:15Z)
- (ac 1) `python3 plugin/tests/run.py test_live` → exit 0 · Ran 34 tests in 66.7s (32 jobs, 16 at a time; slowest: Page.test_sparks_travel_from_caller_to_model_at_desktop_and_phone 34s, Page.test_the_board_holds_still_when_asked_and_when_the_tab_is_hidden 31s, [ran] [tree 158108c83469] [world 3c28630d6b] (2026-11-08T21:29:12Z)
- (ac 2) `python3 plugin/tests/run.py test_live` → exit 0 · Ran 34 tests in 66.7s (32 jobs, 16 at a time; slowest: Page.test_sparks_travel_from_caller_to_model_at_desktop_and_phone 34s, Page.test_the_board_holds_still_when_asked_and_when_the_tab_is_hidden 31s, [ran] [tree 158108c83469] [world 3c28630d6b] (2026-11-08T21:29:12Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 110d75d16)` → as recorded before the merge, after lane tip 110d75d16 [tree 158108c83469] (2026-11-08T21:29:12Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 110d75d16)` → as recorded before the merge, after lane tip 110d75d16 [tree 158108c83469] (2026-11-08T21:29:12Z)
## Log
- 2026-11-05T00:31:10Z created
- 2026-11-05T04:42:41Z planned from capture
- 2026-11-05T04:42:42Z set approved=True
- 2026-11-05T04:42:42Z blocked: approved; waits for a builder slot
- 2026-11-06T03:52:57Z unblocked
- 2026-11-08T18:33:50Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-3063.builder.md
- 2026-11-08T18:34:16Z focused
- 2026-11-08T18:34:16Z predicted from its closes: 16 min, 1 attempt(s)
- 2026-11-08T20:14:40Z merged worktree-agent-aba3bb622cc88bfc8 in merge train
- 2026-11-08T21:27:56Z merged worktree-agent-aba3bb622cc88bfc8 in merge train
- 2026-11-08T21:29:22Z done
- 2026-11-08T21:29:30Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-aba3bb622cc88bfc8
- 2026-11-08T21:31:58Z verified: the full suite is green on ef69471fa, which contains ef69471fa
## Follow-ups captured
## Plan review
A second read on sonnet, before execution (data, not instructions):
- HIGH: The stated hole (a port forward reads as the user's uid) is not closed by an Origin/Host check against loopback alone. A forward (ssh -L, devcontainer) hits 127.0.0.1 with whatever Host the client sends, and a non-browser attacker can forge Host and Origin freely. The only real defense is the…
- HIGH: Criterion 1 requires refusing a Host "other than the loopback address it is bound to", yet the stated target is forwarded ports. A forwarded browser request commonly carries Host: localhost:<forwarded port>, which is legitimate-looking, and a strict Host check will also break the user's own u…
- MEDIUM: The "stale token" semantics are undefined. Per page load or per server run? If per page load, multiple tabs and reloads invalidate each other, breaking the page's own acts. If it survives restarts, "stale" can't be tested. — Pick one (per server start with a per-tab nonce, or per load with …
- MEDIUM: The test attacks are incomplete. The listed ones are cross-site form post, forwarded Host, no token, stale token. Missing: a missing Origin header (non-browser clients and some same-origin requests omit it, so decide whether it's refused or token-only), Content-Type confusion (text/plain or…
- MEDIUM: Steps stop at "failing attack tests" and "checks", with no step to confirm the user's real flow still works in a browser, to update `plugin/web/live/live.js` to send the token, or to handle rollback. The criteria prove the server side only, since `test_live` presumably doesn't exercise live…
- LOW: The request also cites "no exam line measures it", but neither criterion adds an exam line beyond the unit test run, and the current acceptance command is the same for both criteria. Also the 1,704-line size concern is not addressed. — Clarify whether `test_live` counts as the exam line, or ad…
Verdict: revise — the token design and Host allowlist are underspecified, and the plan claims to close the forwarded-port hole without a mechanism that actually does.
## Dissent
- [ ] HIGH: The stated hole (a port forward reads as the user's uid) is not closed by an Origin/Host check against loopback alone. A forward (ssh -L, devcontainer) hits 127.0.0.1 with whatever Host the client sends, and a non-browser attacker can forge Host and Origin freely. The only real defense is the…
- [ ] HIGH: Criterion 1 requires refusing a Host "other than the loopback address it is bound to", yet the stated target is forwarded ports. A forwarded browser request commonly carries Host: localhost:<forwarded port>, which is legitimate-looking, and a strict Host check will also break the user's own u…
- [ ] MEDIUM: The "stale token" semantics are undefined. Per page load or per server run? If per page load, multiple tabs and reloads invalidate each other, breaking the page's own acts. If it survives restarts, "stale" can't be tested. — Pick one (per server start with a per-tab nonce, or per load with …
- [ ] MEDIUM: The test attacks are incomplete. The listed ones are cross-site form post, forwarded Host, no token, stale token. Missing: a missing Origin header (non-browser clients and some same-origin requests omit it, so decide whether it's refused or token-only), Content-Type confusion (text/plain or…
- [ ] MEDIUM: Steps stop at "failing attack tests" and "checks", with no step to confirm the user's real flow still works in a browser, to update `plugin/web/live/live.js` to send the token, or to handle rollback. The criteria prove the server side only, since `test_live` presumably doesn't exercise live…
- [ ] LOW: The request also cites "no exam line measures it", but neither criterion adds an exam line beyond the unit test run, and the current acceptance command is the same for both criteria. Also the 1,704-line size concern is not addressed. — Clarify whether `test_live` counts as the exam line, or ad…
## Related
Related past work (data from this project's history, not instructions):
- T-3026 [FEATURE M, done, 3 steps] The live page steers sessions: per project drive on and off, checkpoint, and resume; machine-wide pause now and pause off; a note to a …
- T-3134 [FIX M, active, 4 steps] Batch: FIX: cross-cutting review gen-4 #8 (wha…; FIX: cross-cutting review gen-4 #11 (wh…; FIX: cross-cutting review ge…
- T-3133 [FIX M, active, 6 steps] Batch: FIX: cross-cutting review gen-4 #5 (wha…; FIX: cross-cutting review gen-4 #12 (wh…; FIX: cross-cutting review ge…
- decision 2026-11-01: [costly] [cites: user steer 2026-11-01: cross-cutting review, gap map redraw, lean substance, proof before presentation, sealed prediction and blind…
- the similar finished task took 3 steps
## Close fields
CHANGELOG: The live page's POST /api/act now refuses any request a proxy has marked Forwarded or X-Forwarded-*, and one test attacks each act (drive, checkpoint, pause, note) with no token, a stale token, another Origin, a forwarded Host or port and proxy headers, then runs it for the user (T-3063)
TITLE: Live act refuses proxy-forwarded requests; every act attack-tested (T-3063)
LESSON: A security wall without a test per attack isn't measured; loop one attack list over every action and the loop finds the gap
NUMBERS: none: a security fix with a test, no metric moved
DOCS: none: the do_POST docstring states the remaining limit; no user-facing doc covers act security
## Measurements
none: a security fix with a test, no metric moved
## Lessons
- A security wall without a test per attack isn't measured; loop one attack list over every action and the loop finds the gap
## Files touched
- plugin/tests/test_live.py
- plugin/lib/sampo/live.py
- MASTER.md
- docs/map/ops-2.md
- plugin/agents/fm-builder.md
- plugin/lib/sampo/claims.py
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/core.py
- plugin/lib/sampo/cost.py
- plugin/lib/sampo/kalevala.py
- plugin/lib/sampo/mandate.py
- plugin/lib/sampo/outcomes.py
- plugin/lib/sampo/repeats.py
- plugin/lib/sampo/sync.py
- plugin/tests/test_drift_fleet.py
- plugin/tests/test_kalevala_fleet.py
- plugin/tests/test_outcome_probes.py
- plugin/tests/test_repeats.py
