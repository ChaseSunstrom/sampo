---
id: T-5006
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-18T20:59:00Z
updated: 2026-11-22T05:34:09Z
builder_model: haiku
base: 0f9f55962081cfeb927065cc3f465085548d2368
base_tree: 3167f9cb1025436c0ed19da4d9999017bb8496fe
predict_minutes: 63
predict_attempts: 1
plan0_at: 2026-11-19T04:58:02Z
plan0_scope: []
builder_returned: 2026-11-19T12:42:12Z
accepted_at: 1795131823.2
lane_stop: merged 2026-11-21T02:35:37Z
lane_verified: a1e2120c497795d9e3439e089a6bcaf5cad7a370
verified: strong
unproven: [docs]
---
# Yardstick core: per-kind pass and the local-vs-Claude gap from bench rows (slice of T-4314)
## Raw request
> Yardstick core: per-kind pass and the local-vs-Claude gap from bench rows (slice of T-4314)
## Interpretation
Reading 1 (chosen): a pure aggregation module over the three existing bench result stores (bench results cases, SWE results.jsonl, tbench results.json), no new runs; kind comes from the case/task type, SWE repo, tbench category; arm local vs claude from the model profile. Reading 2 (ruled out): a new runner that executes tasks on both arms, because the three runners already exist and a gap needs only their rows.
## Assumptions (confidence)
## Acceptance criteria
- [x] plugin/lib/sampo/yardstick.py loads rows from bench results (cases), SWE results.jsonl and tbench results.json, tags each with kind and arm (local or claude), and gap() returns per kind the claude pass rate minus the local pass rate — verify with `python3 plugin/tests/run.py test_yardstick`
## Non-goals
## Approach (options → choice → why)
1) use what exists: read the stored results of bench.py, bench_swe.py, benchtb.py into one row shape; likely outcome: correct gap with little code. 2) do less: SWE only; fails if the user needs every suite on one number. 3) a new runner for both arms; fails if cost and docker needs duplicate the existing runners. Choice 1 (88%): reuse stored results.
## Risks and rollback
## Execution prompt
## Steps
1. [x] write failing tests plugin/tests/test_yardstick.py on temp-dir fixtures of the three result shapes
2. [x] write plugin/lib/sampo/yardstick.py: rows(state_dir), gap(rows), table(gap)
3. [x] run the unit tests and sampo check --affected
## Resume here
<!-- auto -->
- 2026-11-19T05:43:54Z step 3/3: run the unit tests and sampo check --affected
- git: worktree-agent-a9c2f19fb67619d7d; 1 uncommitted: plugin/tests/test_yardstick.py
- touched since last checkpoint: plugin/tests/test_yardstick.py
## Docs impact
MASTER.md fmyardstick bullet and docs/map/files-lib-4.md fmyardstick entry
## Verification evidence
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_yardstick 2>&1 | tail -40` → exit 0 · Ran 18 tests in 13.1s (2 jobs, 8 at a time; slowest: Gap 1s, Rows 0s; cpu 5.4 s) / OK [ran] [tree 4f120031af7f] [world c30dcdb9a4] (2026-11-19T05:00:42Z)
- (step 2) `nice -n 10 python3 plugin/tests/run.py test_yardstick 2>&1 | tail -40` → exit 0 · Ran 18 tests in 13.1s (2 jobs, 8 at a time; slowest: Gap 1s, Rows 0s; cpu 5.4 s) / OK [ran] [tree 4f120031af7f] [world c30dcdb9a4] (2026-11-19T05:00:42Z)
- (step 2) `nice -n 10 python3 plugin/tests/run.py test_yardstick` → exit 0 · Ran 10 tests in 7.6s (1 jobs, 8 at a time; slowest: Rows 0s; cpu 4.4 s); 8 more green in the cache / OK [ran] [tree 01f143d31bdd] [world c30dcdb9a4] (2026-11-19T05:01:02Z)
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_yardstick 2>&1 | grep -E "^(FAIL|ERROR|✓|✗|Ran|OK)" | head -50` → ✗ exit 1 · Ran 32 tests in 7.6s (2 jobs, 8 at a time; slowest: Rows 0s, Gap 0s; cpu 2.7 s) / FAILED (2 classes: test_yardstick.Gap, test_yardstick.Rows) [ran] [tree 27b101ad6060] [world c30dcdb9a4] (2026-11-19T05:45:03Z)
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_yardstick 2>&1 | grep -vE "^\s*$" | head -60` → exit 0 · Ran 32 tests in 8.5s (2 jobs, 8 at a time; slowest: Rows 0s, Gap 0s; cpu 5.0 s) / OK [ran] [tree b1c7108a588e] [world c30dcdb9a4] (2026-11-19T05:46:47Z)
- (step 3) `nice -n 10 python3 plugin/tests/run.py test_yardstick 2>&1 | grep -vE "^\s*$" | head -60` → exit 0 · Ran 32 tests in 8.5s (2 jobs, 8 at a time; slowest: Rows 0s, Gap 0s; cpu 5.0 s) / OK [ran] [tree b1c7108a588e] [world c30dcdb9a4] (2026-11-19T05:46:47Z)
- (step 3) `nice -n 10 python3 plugin/tests/run.py test_yardstick` → exit 0 · Ran 0 tests in 2.4s (0 jobs, 8 at a time; slowest: ; cpu 1.8 s); 32 more green in the cache / OK [ran] [tree cb6e44a0c794] [world c30dcdb9a4] (2026-11-19T05:47:03Z)
- (audit intent) `fm-reviewer pass, the builder's fix round, the main thread's read of gap()` → met: per-kind claude minus local over paired tasks (suite, project, id, harness); all pools the pairs [tree cb6e44a0c794] (2026-11-19T05:58:27Z)
- (audit adversary) `fm-reviewer: rows of any shape, rival and version duels` → fixed: duels and ablations carry their own harness and stay out of an unfiltered gap; torn or wrong-typed rows are skipped [tree cb6e44a0c794] (2026-11-19T05:58:28Z)
- (audit edge) `fm-reviewer: unequal coverage, one-arm kinds, infra failures, LAN hosts, low n, recency, row cap` → fixed, each with a test: paired gap, all over pairs, excluded infra rows counted, private hosts local, low-n marker, stored at before mtime, newest files read first [tree cb6e44a0c794] (2026-11-19T05:58:28Z)
- (audit operator) `diff stat` → a new pure module, its shim and docs; reads stores, writes nothing; no CLI until T-5009 [tree cb6e44a0c794] (2026-11-19T05:58:28Z)
- (audit maintainer) `fm-reviewer` → module shape matches the others; the duplicated printable-line sanitising across bench readers is noted for later [tree cb6e44a0c794] (2026-11-19T05:58:28Z)
- (audit intent) `the task's criteria, unchanged by the repair` → met: the repair touches only what train 5's gate named; the lane's own change is as accepted before [tree a1c35457943d] (2026-11-19T12:42:28Z)
- (audit edge) `train 7 left-out repair: trunk merged, the train's failing classes rerun in the lane` → met: the builder merged trunk with no conflict (tip 0c5d1e371), doctor OK 67 pass 0 fail with no self-docs line, test_yardstick test_docexamples test_docs test_map_room 107 tests OK [tree a1c35457943d] (2026-11-19T12:42:28Z)
- (audit adversary) `read the lane's own diff against trunk (git diff foreman/build...lane), not the trunk merge` → met: the lane's diff adds sampo.yardstick and its map lines; the repair only reworded the T-5009 verb mention out of backticks [tree a1c35457943d] (2026-11-19T12:42:28Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_affected_rules test_agents test_ambient test_away test_bench_hooks test_board_export test_board_hooks test_board_posture test_board_verbs test_bookkeeping test_breaker test_bus test_cardauthor test_cloned_config test_close_fields_tail test_close_gates test_code test_code_hardening test_context_tax test_contract test_crash_hygiene test_design_tokens test_docexamples test_docs test_docsdrift test_doctor test_doctrace test_ecosystem test_exam test_fast_equiv test_find test_finish_refusal_round test_firewall test_fits test_followups test_foresight test_gatemap test_genesis test_goal test_hand_close_covered test_hooks test_inbox_spec test_lane_land test_lanes test_left_out test_library test_map_room test_mcp test_models test_moons_scale test_parallel test_pause_both test_pause_owner test_profile test_prompt_lock test_proof test_racemetrics test_readme test_recover test_redefinitions test_relate test_release test_rename_aliases test_rename_scan test_repro test_resilience test_rewind test_risk test_risk_collisions test_robustness test_round_f test_round_g test_run test_run_cache test_sampo_spelling test_scaffold test_scout test_second test_selfcheck test_serve test_session_fixes test_setup test_showpieces test_site test_site_build test_site_hero test_site_shell test_small_cards test_smith_survey test_snapshots test_spar test_stale test_suite_hygiene test_sync test_tidy test_tool_taint test_ui_signals test_unattended test_visibility test_wants_hardening test_yardstick && (cd mods/foreman-ui && ~/.local/bin/claude plugin test .) && python3 plugin/tests/run.py test_docs.PluginFiles test_left_out.LeftOut test_rename_aliases.RenameAliases test_run.EnvClassified` → ✗ exit 124 · not run class: test_suite_hygiene.SuiteHygiene.test_the_screenshot_harness_runs_on_a_socket_of_its_own / run.py: stopped at its deadline [ran] [tree a1c35457943d] [world c30dcdb9a4] (2026-11-19T13:59:18Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_affected_rules test_agents test_ambient test_away test_bench_hooks test_board_export test_board_hooks test_board_posture test_board_verbs test_bookkeeping test_breaker test_bus test_cardauthor test_cloned_config test_close_fields_tail test_close_gates test_code test_code_hardening test_context_tax test_contract test_crash_hygiene test_design_tokens test_docexamples test_docs test_docsdrift test_doctor test_doctrace test_ecosystem test_exam test_find test_finish_refusal_round test_firewall test_fits test_followups test_foresight test_gatemap test_genesis test_goal test_hand_close_covered test_hooks test_inbox_spec test_lane_land test_lanes test_left_out test_library test_map_room test_mcp test_models test_moons_scale test_parallel test_pause_both test_pause_owner test_profile test_prompt_lock test_proof test_racemetrics test_readme test_recover test_redefinitions test_relate test_release test_rename_aliases test_rename_scan test_repro test_resilience test_rewind test_risk test_risk_collisions test_robustness test_round_f test_round_g test_run_cache test_sampo_spelling test_scaffold test_scout test_second test_selfcheck test_serve test_session_fixes test_setup test_showpieces test_site test_site_build test_site_hero test_site_shell test_small_cards test_smith_survey test_snapshots test_spar test_stale test_suite_hygiene test_sync test_tidy test_tool_taint test_ui_signals test_unattended test_visibility test_wants_hardening test_yardstick && (cd mods/foreman-ui && ~/.local/bin/claude plugin test .) && python3 plugin/tests/run.py test_docs.PluginFiles test_left_out.LeftOut test_rename_aliases.RenameAliases test_run.EnvClassified` → exit 0 · Ran 11 tests in 7.3s (2 jobs, 4 at a time; slowest: EnvClassified 0s, PluginFiles 0s; cpu 6.4 s); 14 more green in the cache / OK [ran] [tree a1c35457943d] [world c30dcdb9a4] (2026-11-19T23:43:43Z)
- (ac 1) `python3 plugin/tests/run.py test_yardstick` → exit 0 · covered by the train's gate run: 'python3 plugin/tests/run.py' ran test_yardstick on tree 4176d19979d2 [ran] [tree 4176d19979d2] [world c30dcdb9a4] (2026-11-21T02:35:39Z)
- (step 1) `python3 plugin/tests/run.py test_yardstick` → exit 0 · Ran 32 tests in 17.9s (2 jobs, 16 at a time; slowest: Gap 2s, Rows 1s; cpu 7.0 s) / OK [ran] [tree e0d9dc26db2b] [world c30dcdb9a4] (2026-11-22T04:33:36Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree ebc821143ce4] [world c30dcdb9a4] (2026-11-22T05:28:15Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 0c5d1e371)` → as recorded before the merge, after lane tip 0c5d1e371 [tree ebc821143ce4] (2026-11-22T05:28:15Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 0c5d1e371)` → as recorded before the merge, after lane tip 0c5d1e371 [tree ebc821143ce4] (2026-11-22T05:28:15Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 0c5d1e371)` → as recorded before the merge, after lane tip 0c5d1e371 [tree ebc821143ce4] (2026-11-22T05:28:15Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree 92f81c7e8cbe] [world c30dcdb9a4] (2026-11-22T05:34:09Z)
- (audit intent) `fm-reviewer (Sonnet) read each task's merge diff on trunk foreman/build on 2026-11-22, read-only, findings verified against the code; LOW findings noted in the lens` → approve: the paired-task gap is computed as the criteria ask, with tests [tree 92f81c7e8cbe] (2026-11-22T05:34:09Z)
- (audit adversary) `fm-reviewer (Sonnet) read each task's merge diff on trunk foreman/build on 2026-11-22, read-only, findings verified against the code; LOW findings noted in the lens` → approve with nits: LOW the getsize cap can be passed by a symlink or FIFO; one JSONL line uncapped below 1 GiB [tree 92f81c7e8cbe] (2026-11-22T05:34:09Z)
- (audit edge) `fm-reviewer (Sonnet) read each task's merge diff on trunk foreman/build on 2026-11-22, read-only, findings verified against the code; LOW findings noted in the lens` → approve with nits: missing and empty files handled [tree 92f81c7e8cbe] (2026-11-22T05:34:09Z)
## Log
- 2026-11-18T20:59:00Z created
- 2026-11-18T20:59:32Z criterion 1 verify: `placeholder` → `python3 plugin/tests/run.py test_yardstick`
- 2026-11-19T04:57:32Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5006.builder.md
- 2026-11-19T04:58:02Z focused
- 2026-11-19T04:58:02Z predicted from its closes: 63 min, 1 attempt(s)
- 2026-11-19T05:39:13Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-19T05:39:25Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-19T05:39:35Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-19T05:39:38Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-19T05:58:03Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-19T05:58:29Z check started on 95608bda1 (pid 3313962, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-5006.log)
- 2026-11-19T06:13:04Z check queued: 2 lane check(s) run at once in this project (T-4491); it starts when one ends
- 2026-11-19T09:34:40Z left out of a merge train: its merge turns the gates red: fm doctor; blamed: bisection, 5 probe(s) of the whole red gate
    WARN  briefs               config-c6930b: STATE.md differs from the briefs (fm tidy --apply regenerates it); foreman-desktop-d33873: STATE.md differs from the briefs (fm tidy --apply regenerates it); foreman-improve-20260927-4cffe6: STATE.md differs from the briefs (fm tidy --apply regenerates it); gitter-588bc6: STATE.md differs from the briefs (fm tidy --apply regenerates it); jarvis-code-b7eb35: STATE.md differs from the briefs (fm tidy --apply regenerates it); jarvis-fa4d9b: STATE.md differs from the briefs (fm tidy --apply regenerates it); music-fndr-1bacd7: STATE.md differs from the briefs (fm tidy --apply regenerates it); nixie-40ed57: STATE.md differs from the briefs (fm tidy --apply regenerates it); six-to-four-7c1cc3: STATE.md differs from the briefs (fm tidy --apply regenerates it); six-to-four-print-9f6635: STATE.md differs from the briefs (fm tidy --apply regenerates it); trader-feebec: STATE.md differs from the briefs (fm tidy --apply regenerates it); volt-89d78b: STATE.md differs from the briefs (fm tidy --apply regenerates it); yeerr-35d288: STATE.md differs from the briefs (fm tidy --apply regenerates it)
    WARN  outcomes             485 shipped feature(s) never showed their outcome; oldest foreman-4a056f T-1214 (verb:code, silent): sampo outcomes --silent
    WARN  views                views don't match the briefs in config-c6930b, foreman-desktop-d33873, foreman-improve-20260927-4cffe6, gitter-588bc6, jarvis-fa4d9b, 4 left out: fm doctor --fix regenerates them
    WARN  native fast path     missing: sampo doctor --repair builds it
    WARN  risk budget          risk budget off (by you, 2026-11-15T21:29:50Z; every project); /fm-risk on or sampo risk on restores it
    WARN  proof worlds         537 done task(s) proved in a world that moved since: T-2261 (python changed); T-2417 (python changed); T-2499 (python changed); T-2500 (python changed); T-2517 (python changed) …; rerun their checks
    WARN  flaky tests          test_check_paths.CheckSkip.test_another_tasks_red_first_test_is_skipped_and_named 86% (6 of 7; python3 plugin/tests/run.py); test_close_gates.CloseGates.test_a_close_that_breaks_a_linked_test_is_refused 86% (6 of 7; python3 plugin/tests/run.py); test_check_paths.CheckSkip.test_a_red_test_in_this_tasks_scope_still_runs 80% (8 of 10; python3 plugin/tests/run.py)
    WARN  usage burn           context per reply averages 183k over 12832 replies → sessions compact late: your settings set a 400k compact window (Sampo leaves your choice alone); /compact long sessions at task boundaries; 8 sessions replied in the same hour → each one multiplies usage: fm drive off in the ones nobody watches, or fm run one queue headless; weekly usage is on pace to run out 114 h before its reset → optional work already waits; fewer sessions, or the causes above; /usage names Claude Code's own causes, f applies them
    WARN  release age          889 unreleased CHANGELOG entries, 17 days since 1.2.51: fm release
    WARN  version skew         config-c6930b ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …); gitter-588bc6 ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …); trader-feebec ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …); volt-89d78b ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …) — restart their sessions on the new Sampo
    WARN  statusline           checking a worktree of the installed checkout: statusLine is '~/.claude/foreman/plugin/hooks/statusline'
    WARN  rules symlink        checking a worktree of the installed checkout: ~/.claude/rules/foreman.md → ~/.claude/foreman/plugin/rules/foreman.md
    FAIL  self docs            docs/map/files-lib-4.md: `fm bench yardstick` isn't an fm command
    
    fm doctor: FAILED (65 pass, 20 warn, 1 fail)
- 2026-11-19T12:42:28Z check started on 0c5d1e371 (pid 951873, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-5006.log)
- 2026-11-19T12:57:11Z check queued: 2 lane check(s) run at once in this project (T-4491); it starts when one ends
- 2026-11-19T13:59:19Z check started on 0c5d1e371 (pid 3247041, try 2, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-5006.log)
- 2026-11-19T13:59:19Z check queued: 2 lane check(s) run at once in this project (T-4491); it starts when one ends
- 2026-11-19T23:43:43Z check green on 0c5d1e371
- 2026-11-20T21:42:52Z check on 95608bda1 discarded: the lane tip moved; sampo lane accept T-5006 checks the new one
- 2026-11-21T02:35:37Z merged worktree-agent-a9c2f19fb67619d7d in merge train
- 2026-11-21T02:36:17Z land: close refused: T-5006 not finished, nothing ran: 1 thing missing; give --run "<cmd>" (or record evidence): step 1 (write failing tests plugin/tests/test_yardstick.p…) has no verify command or evidence of its own; its lane is kept @ 175bdbd3dd9e 0c5d1e371 a7e6000aa72a
- 2026-11-21T06:51:04Z verified: the full suite is green on b934c5b20, which contains a1e2120c4
- 2026-11-22T00:37:00Z land --merged: left active: the trunk's gates are red, so no close rides on them: gate lock held by sampo check (pid 19982); waiting; sampo check: the load is sustained (39.2 over 5 minutes, 16 CPUs); going ahead, with a longer timeout
- 2026-11-22T02:02:35Z land: close refused: T-5006 not finished, nothing ran: 1 thing missing; give --run "<cmd>" (or record evidence): step 1 (write failing tests plugin/tests/test_yardstick.p…) has no verify command or evidence of its own; its lane is kept @ 175bdbd3dd9e 0c5d1e371 c17377dad809
- 2026-11-22T02:44:04Z land: close refused: T-5006 not finished, nothing ran: 1 thing missing; give --run "<cmd>" (or record evidence): step 1 (write failing tests plugin/tests/test_yardstick.p…) has no verify command or evidence of its own; its lane is kept @ 175bdbd3dd9e 0c5d1e371 022bffa543a5
- 2026-11-22T05:28:24Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T05:28:43Z done
- 2026-11-22T05:28:53Z committed 5f11434d5 (1 file)
- 2026-11-22T05:29:01Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a9c2f19fb67619d7d
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5009 [FEATURE M, planned, 3 steps] Yardstick verb: sampo bench yardstick shows the gap per task kind and records it (slice of T-4314)
- T-4357 [FIX M, done, 4 steps] Sampo code on local models: loops are still the top failure class after the… — lesson: Before a count drives a plan, open the raw records b…
- T-5017 [FEATURE M, active, 2 steps] sampo localruns: score local-model runs per arm and give every stop reason its fix (slice of T-4313)
- decision 2026-11-04: T-3006's arm comparison runs on local models (gemma 12B, MiMo 9B) instead of the 27B: the Jarvis profiles need LLM_API_KEY, which is never stored, s…
- the similar finished task took 4 steps
## Close fields
CHANGELOG: The yardstick reads the stored bench, SWE-bench and Terminal-Bench rows into one shape and gives, per kind, Claude's pass rate minus a local model's over only the tasks both ran; duel and ablation runs stay apart from plain Sampo, infrastructure failures stay out of the rates, LAN hosts count as local, and kinds with too few paired tasks are marked (T-5006)
TITLE: Yardstick core: paired per-kind gap, harness-aware rows, infra exclusion, LAN-local arm, low-n floor (T-5006)
LESSON: A pass-rate gap is only meaningful over the tasks both sides ran. Pair by task identity, and report unpaired, excluded and other-arm rows as counts rather than folding them into a rate.
NUMBERS: none: a pure aggregation module; 32 tests
DOCS: MASTER.md fmyardstick bullet and docs/map/files-lib-4.md fmyardstick entry
WHY-NOT-CAUGHT: none: the first version's tests mirrored its unpaired design; the reviewer's read caught it (the same flaw T-5069's review caught in the arm picker)
## Measurements
none: a pure aggregation module; 32 tests
## Why not caught
none: the first version's tests mirrored its unpaired design; the reviewer's read caught it (the same flaw T-5069's review caught in the arm picker)
## Lessons
- A pass-rate gap is only meaningful over the tasks both sides ran. Pair by task identity, and report unpaired, excluded and other-arm rows as counts rather than folding them into a rate.
## Files touched
- plugin/tests/test_yardstick.py
- plugin/lib/sampo/yardstick.py
- plugin/lib/fmyardstick.py
- MASTER.md
- docs/map/files-lib-4.md
