---
id: T-3730
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-07T22:11:36Z
updated: 2026-11-08T20:43:58Z
rival_at: 2026-11-07T22:12:26Z
rival_split: true
builder_model: haiku
base: cf502ccf83f955af9239a092d563cbdf15f9d967
base_tree: 41ca6f3232427b45628078ecd11651dbf33ec9d6
predict_minutes: 4
predict_attempts: 1
plan0_at: 2026-11-07T22:13:12Z
plan0_scope: []
base_note: Calibration: this plan states Choice 75% where FEATURE M closes (679) held on the first finish 98% of the time: 23 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
builder_returned: 2026-11-07T23:59:18Z
lane_stop: merged 2026-11-08T03:18:22Z
lane_verified: cb4682378e1c54e5d144fc2bd52ac063fe35b87c
verified: strong
unproven: [docs, meaning, ui-unshot]
---
# The live Board shows every Sampo project and session at once: an All mode merging each project's lanes, merges and loops (coloured and labelled by project, chips to filter), default when more than one project is live; plus new picture panels: SESSIONS, ASKS, SHIP & CI, USAGE, GUARD
## Raw request
> The live Board shows every Sampo project and session at once: an All mode merging each project's lanes, merges and loops (coloured and labelled by project, chips to filter), default when more than one project is live; plus new picture panels: SESSIONS, ASKS, SHIP & CI, USAGE, GUARD
## Interpretation
Reading 1 (chosen): one Board that shows everything on the machine at once. Each panel holds items from every project, each tagged and coloured by its project, with project chips to filter down to one. The user said: "I can't view all sampo projects/instances at the same time on the board view" and "add more stuff to it". Reading 2 (ruled out): small multiples, one mini-board per project stacked. At nine panels per project that is the crowding the user rejected, and it is unreadable past three projects.
## Assumptions (confidence)
## Acceptance criteria
- [x] GET /api/state?project=all returns every non-sensitive project's lanes, queue, train and loop, each item tagged with its project, plus the machine-wide fields once; a sensitive project gives its name only — verify with `python3 plugin/tests/run.py test_live`
- [x] the Board in All mode draws every project's lanes, merges and loops at once, coloured and labelled by project, with chips that filter, and opens in All when more than one project has a live session or open work — verify with `python3 plugin/tests/run.py test_live_page test_board`
- [x] an All snapshot with every project here builds within budget: other projects refresh at most every 10 s from a per-project cache; numbers before and after in the report — verify with `python3 plugin/tests/run.py test_live`
## Non-goals
## Approach (options → choice → why)
1) An All mode: the server merges each project's board fields from a per-project cache (other projects every 10 s), tags each item with its project, and builds the machine-wide fields (CPU, GPU, models, sessions) once; panels colour by project, and chips filter. Likely: one look at everything for about one build's cost. Fails if: every project's build runs on every 2 s poll and costs CPU, so cache and stagger them. 2) Small multiples per project. Fails if: 9×N panels crowd and turn unreadable past 3 projects. 3) Use what exists: the classic view's machine rail (live.machine(): sessions and projects) beside the Board. Likely: cheap. Fails if: the rail is a list, not pictures, and the panels still show one project. 4) Do less: the Board's existing #project switcher. Fails if: it is still one project at a time, the user's complaint. Choice 1 (75%), reusing 3's machine() data for SESSIONS and the chips.
## Risks and rollback
## Execution prompt
The new panels are T-3731's, not this task's. Keep every panel a picture. In All mode, colour each item by its project, from a stable palette keyed on the slug, and put a small project tag on pills and boxes. Sensitive projects show their name and nothing else. Measure the snapshot build with 1, 2 and every project, before and after.
## Steps
1. [x] failing tests for the three criteria
2. [x] live.py: an all-projects snapshot (per-project cached builds tagged by project, machine fields once, sensitive names only)
3. [x] board.js: All mode, project colours and chips, the default rule; every existing panel takes items from several projects
4. [x] QA screenshots against the reference, render and build numbers
## Resume here
<!-- auto -->
- 2026-11-07T23:42:38Z steps 4/4 done
- git: worktree-agent-ac19a8db3b82bb24a; 1 uncommitted: plugin/web/live/board.js
- touched since last checkpoint: .fm-scratch/serve_all.py, plugin/web/live/board.js
## Docs impact
none: no new lib module, so MASTER.md and the docs map are unchanged
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_board test_live -k all` → exit 0 · Ran 16 tests in 148.8s (11 jobs, 16 at a time; slowest: Page.test_sparks_travel_from_caller_to_model_at_desktop_and_phone 30s, BoardPostureBench 5s, Page.test_the_board_opens_in_all_when_two_projects_ [ran] [tree 41d4f4a77d2f] [world 2f1906870a] (2026-11-07T22:52:12Z)
- (step 2) `python3 plugin/tests/run.py test_live -k all` → exit 0 · Ran 12 tests in 499.0s (7 jobs, 16 at a time; slowest: Page.test_sparks_travel_from_caller_to_model_at_desktop_and_phone 36s, Snapshot 2s, Serve.test_all_builds_other_projects_at_most_every_ten_second [ran] [tree 3006dbc13a88] [world 2f1906870a] (2026-11-07T23:00:34Z)
- (step 3) `python3 plugin/tests/run.py test_live_page -k opens_in_all` → exit 0 · Ran 1 tests in 132.4s (1 jobs, 16 at a time; slowest: Page 2s) / OK [ran] [tree 998990b7a868] [world 2f1906870a] (2026-11-07T23:02:48Z)
- (step 4) `cat .fm-scratch/after.txt` → exit 0 · all warm (cached) ms: 5 / all, base snapshot expired, slices cached ms: 55 [ran] [tree 998990b7a868] [world 2f1906870a] (2026-11-07T23:02:49Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_affected_hubs test_affected_rules test_affected_symbols test_agents test_ambient test_audit test_audit_run test_autonomy_user test_backlog test_bash_touch test_batch_edit test_bench test_bench_family test_bench_hooks test_bench_under test_board test_board_export test_board_hooks test_board_posture test_board_surfaces test_board_verbs test_bookkeeping test_budget test_builder test_builder_mark test_bus test_check_paths test_claims test_clean_helpers test_cli test_cli_ergonomics test_cli_speed test_clock_windows test_close_affected test_close_gates test_cockpit test_code test_code_bench test_code_close_scaffold test_code_envelope test_code_fakes test_code_loop_break test_code_planner test_code_reason test_code_truncation test_code_tui test_code_worker test_code_write_hygiene test_cognition test_conflict_history test_context_tax test_contract test_core test_cost test_cost_forecast test_crash_hygiene test_critique test_debug test_defect_classes test_deliberation test_demo test_deps test_design_sprint test_design_surfaces test_design_tokens test_diagnosis test_diff_gates test_dirty_at_focus test_docs test_doctor test_doctor_fix test_draft test_drill test_drive_side test_drive_wait test_economics test_ecosystem test_edit_cards test_evidence_quality test_evolve test_exam test_execution test_find test_finish_proved test_finish_reuse test_first_note test_firstrun test_firstrun_shell test_fixes test_focus_lock test_followups test_foresight test_friction test_gate_friction test_genesis test_goal test_graph test_guard test_guard_exec_vectors test_guard_hardening test_handoff test_help test_hooks test_hunks test_ideas test_ideation test_inbox_more test_instruments test_integrations test_integrity test_jeff_export test_judge_home test_judgment test_kalevala test_knowledge test_lake test_lane_land test_lane_stall test_lane_train test_lanes test_learning test_learning2 test_ledger_chain test_ledger_index test_ledger_kinds_guard test_left_out test_library test_live test_live_page test_long test_loop test_louhi_models test_mandate test_map test_mcp test_memory test_metacog test_mission test_models test_moonshot test_motion_verify test_never_ran test_night test_not_verified test_nudges test_oracle test_orchestration test_outbound test_outcomes test_outside test_page test_panic test_parallel test_pass1 test_pass4 test_paused test_perf_bench test_perf_cost test_planhistory test_planning test_playbook_check test_playbook_draft test_playbook_machinery test_playbook_route test_playbook_use test_portability test_pr_train test_profile test_projects test_prompt_lock test_proof test_prove test_prove_steer test_queue_preview test_race test_rank test_reasoning test_recall test_receipts test_redefinitions test_relate test_release test_release_py test_reliability_tools test_rename_aliases test_rename_env test_rename_scan test_repeats test_replan test_repro test_request test_resilience test_reviewer_findings test_rewind test_risk test_robustness test_roles test_round_f test_round_g test_round_i test_run test_runtime test_safety test_safety_gate test_sampo_spelling test_sandbox test_scaffold test_scout test_second test_secrets test_self_aware test_selfcheck test_serve test_session_care test_session_fixes test_ship test_ship_next test_showpieces test_site_build test_skillroute test_smith_cards test_smith_early_done test_smith_small test_smoke test_smoke_profiles test_snapshots test_speed test_speed_promises test_split test_splits test_stack test_stale test_statusline_ui test_steer test_steering test_subdir_matrix test_suite_hygiene test_suspects test_sync test_task_bulk test_task_ergonomics test_taste test_tidy test_todo test_tool_loop test_tool_proof test_tool_queue test_tool_taint test_triggers test_trust test_ui test_ui_cache test_ui_signals test_unattended test_unproven_close test_until_conditions test_user_rules test_verbs_nopipe test_verification test_verifier test_verify_check test_verify_strength test_verify_unittest_form test_verifying test_visibility test_wake_deferred test_which test_worker_reads && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → ✗ exit 1 · test_code_worker.Routing, test_cli.Completion, test_hooks.GatePipe, test_judgment.BaseRateNote, test_prove_steer.ProveSteer, test_reaper.TimeoutWithoutProc, test_roles.Noticed, test_second.LensSkills, test_suspects.Suspects, test_live.JobProgress, test_live.Act.test_a_body_over_the_cap_is_refused, test_live.Act.test_a_failing_verb_is_reported_and_logged, test_live.Act.test_a_note_to_a_session_with_no_project_is_refused, test_live.Act.test_a_real_drive_off_changes_the_project, test_live.Act.test_a_timeout_kills_the_whole_process_group, test_live.Act.test_every_refusal_runs_nothing_ev [ran] [tree 998990b7a868] [world 2f1906870a] (2026-11-07T23:36:37Z)
- (step 1) `python3 plugin/tests/run.py test_board` → exit 0 · Ran 0 tests in 2.8s (0 jobs, 16 at a time; slowest: ); 48 more green in the cache / OK [ran] [tree ba490800ab52] [world 3c28630d6b] (2026-11-07T23:52:21Z)
- (audit self) `merged foreman/build (T-3715's still-frame default met T-3730's all_snaps parameter in watch(); kept both); test_live_page and test_board green after the merge (89 tests)` → no issues [tree 3e966a992e05] (2026-11-08T02:37:20Z)
- (audit intent) `unchanged by the merge: the live Board shows every Sampo project and session` → no issues [tree 3e966a992e05] (2026-11-08T02:37:25Z)
- (audit intent) `diffed the landed merge cb4682378 against its first parent against the three criteria: live.snapshot_all serves /api/state and /api/stream with project=all, tags queue, lanes, trains and loops by project, adds machine-wide fields once and gives a sensitive project name-only rows; board.js and live.js add the project chips and open in All when more than one project has a live session or open work; _slice caches other projects ALL_S=10 s (test_all_builds_other_projects_at_most_every_ten_seconds); the 30606 ms to 1362 ms cold-build numbers in the Close fields are in the brief` → no issues [tree 281b9f00f686] (2026-11-08T04:24:54Z)
- (audit edge) `read snapshot_all and _slice: a failing part_lanes/part_train/part_loop for one project is caught and leaves that project empty instead of failing the snapshot; an unknown slug still 404s (test_all_streams_and_an_unknown_slug_is_still_404); a sensitive project in the registry adds no items (test asserts its slug is absent from queue, lanes, board); the chip bar disables private chips and keeps the filter state in boardOff; one gap: when the server's own project is sensitive its other base fields stay in the response` → no issues; follow-up T-3830: see below [tree 281b9f00f686] (2026-11-08T04:24:54Z)
- (audit edge) `read snapshot_all and _slice in live.py: a failing part_lanes/part_train/part_loop for one project is caught and leaves that project empty instead of failing the snapshot; an unknown slug still 404s (test_all_streams_and_an_unknown_slug_is_still_404); a sensitive project in the registry adds no items (test asserts its slug is absent from queue, lanes, board); the chip bar disables private chips and keeps filter state in boardOff; one gap: when the server's own project is sensitive its other base fields stay in the response` → no issues; follow-up T-3834: snapshot_all leaks a sensitive server project's other fields (minor) [tree 281b9f00f686] (2026-11-08T04:25:00Z)
- (audit edge) `Read git diff M^1 M (live.py snapshot_all/_slice, board.js chips); ran test_live test_board test_live_page via suite` → clean: slug 'all' routed before resolve(); sensitive projects (other than the server's own, as in single view) are name-only rows with disabled chips; chip DOM built with textContent/createTextNode, no innerHTML; slice cached 10 s. Nit only: all-view base dict keeps the default project's machine-wide fields, same exposure as its own single view [tree 2e10ced241f2] (2026-11-08T15:38:00Z)
- (audit intent) `Re-read merged diff cb468237 (live.snapshot_all/_slice/_tag, /api/state and /api/stream with project=all routed before resolve(), board.js All mode chips and colours, live.js, tests in test_live/test_board/test_live_page) against the three criteria` → no issues: All mode draws every non-sensitive project's queue, lanes, trains and loops tagged by project, cached per slice [tree 5c36e2e359fd] (2026-11-08T17:58:20Z)
- (audit adversary) `Tried the exposure paths of the new project=all endpoint (HTTP server): all_projects() is the same set /api/machine already serves; a sensitive project yields only slug, name and sensitive:true and is skipped before any slice build; slug 'all' is handled before resolve() so no path or slug is joined to a filesystem path; stream uses the same STREAMS_MAX cap; per-project part_* failures are caught; json only, no exec or fetch. Residual: the default project's own snapshot fields are still the base (already served at its own /api/state)` → no issues: held, no new data leaves that the machine view and per-project state did not already serve [tree 5c36e2e359fd] (2026-11-08T17:58:20Z)
- (audit edge) `Failure of part_lanes/part_train/part_loop for one project leaves it empty not failing; null slice parts handled via 'or []' and 'if sl[train]'; default project reuses the base snapshot (built once); unknown slug still 404; ran test_live and test_board` → no issues [tree 5c36e2e359fd] (2026-11-08T17:58:20Z)
- (ac 1) `python3 plugin/tests/run.py test_live` → exit 0 · Ran 33 tests in 79.8s (33 jobs, 16 at a time; slowest: Page.test_the_board_holds_still_when_asked_and_when_the_tab_is_hidden 31s, Page.test_sparks_travel_from_caller_to_model_at_desktop_and_phone 27s, [ran] [tree c76e3c16f3fa] [world 3c28630d6b] (2026-11-08T20:43:36Z)
- (ac 2) `python3 plugin/tests/run.py test_live_page test_board` → exit 0 · Ran 53 tests in 75.3s (34 jobs, 16 at a time; slowest: Page.test_sparks_travel_from_caller_to_model_at_desktop_and_phone 42s, Page.test_the_board_holds_still_when_asked_and_when_the_tab_is_hidden 31s, [ran] [tree c76e3c16f3fa] [world 3c28630d6b] (2026-11-08T20:43:36Z)
- (ac 3) `python3 plugin/tests/run.py test_live` → exit 0 · Ran 33 tests in 79.8s (33 jobs, 16 at a time; slowest: Page.test_the_board_holds_still_when_asked_and_when_the_tab_is_hidden 31s, Page.test_sparks_travel_from_caller_to_model_at_desktop_and_phone 27s, [ran] [tree c76e3c16f3fa] [world 3c28630d6b] (2026-11-08T20:43:36Z)
- `fm prove --infra` → exit 0 · pass     setup-plugins.sh [shellcheck] / infra: 5 passed, 0 failed, 0 unproven [ran] [tree c76e3c16f3fa] [world 3c28630d6b] (2026-11-08T20:43:36Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip b36caa511)` → as recorded before the merge, after lane tip b36caa511 [tree c76e3c16f3fa] (2026-11-08T20:43:36Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip b36caa511)` → as recorded before the merge, after lane tip b36caa511 [tree c76e3c16f3fa] (2026-11-08T20:43:36Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip b36caa511)` → as recorded before the merge, after lane tip b36caa511 [tree c76e3c16f3fa] (2026-11-08T20:43:36Z)
## Log
- 2026-11-07T22:11:36Z created
- 2026-11-07T22:12:07Z set tier=M
- 2026-11-07T22:12:57Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-3730.builder.md
- 2026-11-07T22:13:12Z focused
- 2026-11-07T22:13:12Z predicted from its closes: 4 min, 1 attempt(s)
- 2026-11-07T22:16:41Z focused
- 2026-11-07T23:36:59Z close fields from the foreman:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-07T23:52:31Z close fields kept: a later report from foreman:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-07T23:59:18Z close fields kept: a later report from foreman:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-08T03:18:22Z merged worktree-agent-ac19a8db3b82bb24a in merge train
- 2026-11-08T03:19:33Z verified: the full suite is green on 3d198acb6, which contains cb4682378
- 2026-11-08T17:58:20Z close-prep: re-recorded intent, adversary, edge audits after merge; Docs impact none
- 2026-11-08T20:43:52Z done
- 2026-11-08T20:43:58Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-ac19a8db3b82bb24a
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- **Web Board UI (likeliest):** extend the live Board page (`plugin/templates/web/index.html` plus whatever serves its data) with an "All" mode that merges every project's lanes/merges/loops, colours and labels items by project, shows filter chips, defaults to All when more than one project is live, …
- **Board in `mods/foreman-ui`:** the "Board" is the React/TSX UI in `mods/foreman-ui` (tested by `foreman-ui.test.tsx`), and the change lives there, with the data layer unchanged.
- **Terminal Board:** the Board is a CLI/TUI view rendered via `fm` (`plugin/lib/fmcli.py`, `plugin/lib/sampo/cli.py`), and "panels" are text sections.
- **Design-only deliverable:** the "picture panels" are illustrated mockups in `design/sampo/index.html` or `design/site/12-forge-illustrated/`, not live code.
Approaches:
- **Server aggregates, client renders:** add a multi-project aggregation function (in `plugin/lib/sampo/` or `fmcore.py`) that enumerates live projects and returns lanes/merges/loops tagged with a project id. Expose it as one Board JSON payload, plus per-panel data sourced from existing modules (`fma…
- **Client-side fan-out:** keep the server per-project and have `index.html` fetch every live project's Board endpoint, then merge, colour and filter in JS. This is less backend change, but the merge logic is duplicated and harder to test through `plugin/tests/run.py`.
- **One panel per module:** build each panel as an independent renderer fed by its own endpoint, landing All mode first and then the panels one at a time. Each panel can then be gated and benched separately, and a missing data source degrades only that panel.
- **Default-mode rule:** put the "more than one live" check in a single helper used by both the server payload and the UI's initial state, so the two can't disagree.
Failure modes:
- **"Live project" is ambiguous:** if the definition (running session, recent heartbeat, registry entry) differs between the aggregator and the UI, the All default fires with one project or never fires with several. Lanes also vanish or ghost when a project goes stale mid-render.
- **Cross-project ID collisions:** lane, merge and loop ids are probably unique only per project. Merging without a project-qualified key breaks chip filtering, React/DOM keys and selection state, and attributes a merge to the wrong project.
- **Data sources that don't exist:** ASKS, SHIP & CI and USAGE may have no current producer. Inventing placeholder data would look finished while showing nothing real, and reading `fmguard.py` state across projects may expose one project's data under another.
- **Performance regression:** aggregating 9k-file repos and many projects on every poll could slow the hot path. `plugin/tests/bench_hooks.py` and `fm doctor` would catch hook cost, but not Board render cost, so a regression could pass the gates.
## Dissent
- [x] rival reading: **Web Board UI (likeliest):** extend the live Board page (`plugin/templates/web/index.html` plus whatever serves its data) with an "All" mode that merges every project's lanes/merges/loops, colours and labels items by project, shows filter chips, defaults to All when more than one project is live, … — answered: adopted: the web Board at plugin/web/live (board.js, live.py), as planned
- [x] rival reading: **Board in `mods/foreman-ui`:** the "Board" is the React/TSX UI in `mods/foreman-ui` (tested by `foreman-ui.test.tsx`), and the change lives there, with the data layer unchanged. — answered: rejected for this task: foreman-ui is the Claude Code pane (T-3701); it reads the same view and gets All mode after this lands
- [x] rival reading: **Terminal Board:** the Board is a CLI/TUI view rendered via `fm` (`plugin/lib/fmcli.py`, `plugin/lib/sampo/cli.py`), and "panels" are text sections. — answered: rejected for this task: the terminal looks (Sampo Code T-3699, the Claude Code pane T-3701) get All mode as follow-ups once the server field exists (CC parity)
- [x] rival reading: **Design-only deliverable:** the "picture panels" are illustrated mockups in `design/sampo/index.html` or `design/site/12-forge-illustrated/`, not live code. — answered: rejected: the user is asking about the live Board they use (plugin/web/live, T-3659), not a mockup
- [x] rival approach: **Server aggregates, client renders:** add a multi-project aggregation function (in `plugin/lib/sampo/` or `fmcore.py`) that enumerates live projects and returns lanes/merges/loops tagged with a project id. Expose it as one Board JSON payload, plus per-panel data sourced from existing modules (`fma… — answered: adopted: this is the plan's choice 1 (live.py merges cached per-project builds tagged by project)
- [x] rival approach: **Client-side fan-out:** keep the server per-project and have `index.html` fetch every live project's Board endpoint, then merge, colour and filter in JS. This is less backend change, but the merge logic is duplicated and harder to test through `plugin/tests/run.py`. — answered: rejected: N fetches per 2 s poll cost N builds and put the merge logic in untested JS; the server merge is testable through run.py
- [x] rival approach: **One panel per module:** build each panel as an independent renderer fed by its own endpoint, landing All mode first and then the panels one at a time. Each panel can then be gated and benched separately, and a missing data source degrades only that panel. — answered: adopted in part: All mode first here, the new panels land separately as T-3731; each panel stays one renderer fed from the shared snapshot rather than its own endpoint (one 2 s stream, one cache)
- [x] rival approach: **Default-mode rule:** put the "more than one live" check in a single helper used by both the server payload and the UI's initial state, so the two can't disagree. — answered: adopted: one helper (live.all_default) decides the default, its answer travels in the snapshot, the page only reads it
## Related
Related past work (data from this project's history, not instructions):
- T-3024 [FEATURE M, done, 3 steps] The live page manages the machine: a session rail (every live Sampo session: project, task, model, context, last seen) and an all-proje…
- T-3699 [FEATURE L, active, 7 steps] Sampo Code's terminal UI (sampo code tui) in the Board look the user picked from the live view's screenshot: numbered neon chips per …
- T-3701 [FEATURE L, active, 7 steps] The Claude Code plugin mod (foreman-ui: the band above the prompt, the docked pane, the tool, agent and shell rows, toasts) in the Bo…
- decision 2026-10-30: [cites: the user's steer 2026-10-30: standing rules for the rest of the genesis run] Long-horizon tier is the deciding end-of-run score for every ca…
## Close fields
CHANGELOG: The live Board gains an All mode that draws every project's lanes, merges and loops at once, colour-coded with filter chips, from a per-project cache (T-3730).
TITLE: Live Board All mode (T-3730)
LESSON: Build the all-project view from cached per-project slices, not N full snapshots. That took the cold build from 30.6 s to 1.4 s.
NUMBERS: All-project snapshot, cold build: 30606 ms → 1362 ms; warm: 5 ms (15 projects, `.fm-scratch/measure.py`)
DOCS: none: no new lib module, so MASTER.md and the docs map are unchanged
## Measurements
All-project snapshot, cold build: 30606 ms → 1362 ms; warm: 5 ms (15 projects, `.fm-scratch/measure.py`)
## Lessons
- Build the all-project view from cached per-project slices, not N full snapshots. That took the cold build from 30.6 s to 1.4 s.
## Files touched
- .fm-scratch/measure.py
- plugin/tests/test_live.py
- plugin/lib/sampo/live.py
- plugin/web/live/board.js
- plugin/web/live/index.html
- plugin/web/live/board.css
- plugin/web/live/live.js
- plugin/tests/test_live_page.py
- plugin/tests/test_board.py
- .fm-scratch/serve_all.py
- MASTER.md
- README.md
- docs/map/files-lib-3.md
- docs/map/ops-1.md
- mods/foreman-ui/hooks/register.tsx
- mods/foreman-ui/tests/foreman-ui.test.tsx
- mods/foreman-ui/types/index.d.ts
- plugin/bin/sampo
- plugin/hooks/hook
- plugin/lib/fmguard.py
- plugin/lib/fmreadme.py
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/core.py
- plugin/lib/sampo/doctor.py
- plugin/lib/sampo/hooks.py
- plugin/lib/sampo/models.py
- plugin/lib/sampo/moonscale.py
- plugin/lib/sampo/outcomes.py
- plugin/lib/sampo/profile.py
- plugin/lib/sampo/py.py
