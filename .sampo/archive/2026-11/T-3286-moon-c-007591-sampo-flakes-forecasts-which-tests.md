---
id: T-3286
type: FEATURE
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/flake_forecast.py, plugin/tests/test_flake_forecast.py, plugin/lib/sampo/cli.py, CHANGELOG.md, plugin/lib/fmflake_forecast.py, docs/map/files-lib-2.md, MASTER.md, plugin/lib/sampo/doctor.py]
depends_on: []
source: user
created: 2026-11-06T02:34:16Z
updated: 2026-11-09T09:48:39Z
builder_model: haiku
base: 1c74379ca66e8f0ce23ec99efc855d26cbffbf6a
base_tree: 51740874556099898cd8f6a1d774fd753acc9cba
predict_minutes: 4
predict_attempts: 1
plan0_at: 2026-11-06T02:43:23Z
plan0_scope: [plugin/lib/sampo/flake_forecast.py, plugin/tests/test_flake_forecast.py, plugin/lib/sampo/cli.py, CHANGELOG.md]
builder_returned: 2026-11-06T04:00:55Z
lane_stop: merged 2026-11-08T05:25:55Z
lane_verified: e408177209c212bee47c57d50b3d90a037a9147b
verified: strong
unproven: [docs]
---
# Moon C-007591: sampo flakes forecasts which tests will likely flake before a run and tells a known-flake red from a real break
## Raw request
> Moon C-007591: sampo flakes forecasts which tests will likely flake before a run and tells a known-flake red from a real break
## Interpretation
Reading 1 (chosen): flake ledger flakes.json already records fails/passes per test (core.note_flakes, doctor.check_flaky_rates warns after the fact); the missing part is a pre-run forecast naming likely flakes and their trigger (load vs chance), plus telling a red run's known flakes from new failures. Reading 2 (ruled out): an ML model predicting flakes from code, because the ledger has 51 entries and no features worth training on.
## Assumptions (confidence)
## Acceptance criteria
- [x] forecast() ranks flakes.json entries by fail rate and tags each trigger (load for timing/deadline/timeout text, else chance), weighted up when loadavg per cpu is high — verify with `python3 plugin/tests/run.py test_flake_forecast`
- [x] sampo flakes prints the ranked forecast and, given failing test names (--red NAME ...), says which are known flakes (with trigger and a rerun hint) and which are new, so a possibly real break — verify with `python3 plugin/tests/run.py test_flake_forecast`
- [x] a missing, empty or damaged flakes.json prints a plain 'no flake history' line and exits 0 — verify with `python3 plugin/tests/run.py test_flake_forecast`
## Non-goals
## Approach (options → choice → why)
1. New module flake_forecast.py reading flakes.json: rank by fail rate, trigger tag from the stored why text (timeout, deadline, timing words mean load), scale by loadavg per cpu; verb sampo flakes with --red NAMES to split known from new. Likely outcome: works with existing data, small diff, one registration in cli.py.
2. Extend doctor.check_flaky_rates to print the forecast. Likely outcome: no new verb but doctor is slow and not run before test runs.
3. Parse past run.py outputs and git history for flips to learn triggers. fails if: outputs are not kept per run, so the data is missing.
4. Do less: print the existing top-3 doctor line from a new verb. Likely outcome: no trigger tag and no red classification, so little new.

Choice 1 (85%): uses the existing ledger, adds trigger and red-vs-flake split. Captured: none.
## Risks and rollback
Blast radius (sampo graph blast): co-changes MASTER.md, plugin/lib/fmcli.py, plugin/lib/fmgenesis.py, plugin/tests/test_genesis.py, plugin/lib/fmcore.py; past FIXes T-1303, T-1468, T-1473, T-1485, T-1521.
## Execution prompt
## Steps
1. [x] write failing tests in plugin/tests/test_flake_forecast.py with a fake flakes.json
2. [x] add plugin/lib/sampo/flake_forecast.py (forecast, classify_red; reuse the ledger shape from core.note_flakes and the rate logic of doctor.check_flaky_rates)
3. [x] register the flakes verb in cli.py with a small dispatch, add a CHANGELOG line
## Resume here
<!-- auto -->
- 2026-11-06T04:00:00Z step 1/3: write failing tests in plugin/tests/test_flake_forecast.py with a fake flakes.json
- git: worktree-agent-ad7f14ad9f7a9a506; 0 uncommitted
- touched since last checkpoint: plugin/tests/test_flake_forecast.py, plugin/lib/sampo/flake_forecast.py, plugin/lib/sampo/doctor.py, plugin/lib/sampo/cli.py
## Docs impact
MASTER.md, docs/map/files-lib-2.md
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_flake_forecast` → ✗ exit 1 (never ran: no tests ran) · Ran 0 tests in 8.5s (1 jobs, 16 at a time; slowest: loader._FailedTest 0s) / FAILED (1 classes: unittest.loader._FailedTest) [ran] [tree 3f5db5fcf394] [world 2f1906870a] (2026-11-06T02:47:09Z)
- (ac 1) `python3 plugin/tests/run.py test_flake_forecast 2>&1 | tail -6` → exit 0 · Ran 4 tests in 11.8s (4 jobs, 16 at a time; slowest: FlakeForecast.test_a_missing_empty_or_damaged_ledger_says_no_flake_history_and_exits_zero 8s, FlakeForecast.test_sampo_flakes_prints_the_forecast_a [ran] [tree 05d43dc9c580] [world 2f1906870a] (2026-11-06T02:49:12Z)
- (ac 2) `python3 plugin/tests/run.py test_flake_forecast 2>&1 | tail -6` → exit 0 · Ran 4 tests in 11.8s (4 jobs, 16 at a time; slowest: FlakeForecast.test_a_missing_empty_or_damaged_ledger_says_no_flake_history_and_exits_zero 8s, FlakeForecast.test_sampo_flakes_prints_the_forecast_a [ran] [tree 05d43dc9c580] [world 2f1906870a] (2026-11-06T02:49:12Z)
- (ac 3) `python3 plugin/tests/run.py test_flake_forecast 2>&1 | tail -6` → exit 0 · Ran 4 tests in 11.8s (4 jobs, 16 at a time; slowest: FlakeForecast.test_a_missing_empty_or_damaged_ledger_says_no_flake_history_and_exits_zero 8s, FlakeForecast.test_sampo_flakes_prints_the_forecast_a [ran] [tree 05d43dc9c580] [world 2f1906870a] (2026-11-06T02:49:12Z)
- (step 3) `python3 plugin/tests/run.py test_flake_forecast 2>&1 | tail -6` → exit 0 · Ran 4 tests in 11.8s (4 jobs, 16 at a time; slowest: FlakeForecast.test_a_missing_empty_or_damaged_ledger_says_no_flake_history_and_exits_zero 8s, FlakeForecast.test_sampo_flakes_prints_the_forecast_a [ran] [tree 05d43dc9c580] [world 2f1906870a] (2026-11-06T02:49:12Z)
- (step 2) `python3 plugin/tests/run.py test_flake_forecast` → exit 0 · Ran 4 tests in 7.4s (4 jobs, 16 at a time; slowest: FlakeForecast.test_a_missing_empty_or_damaged_ledger_says_no_flake_history_and_exits_zero 5s, FlakeForecast.test_sampo_flakes_prints_the_forecast_an [ran] [tree 05d43dc9c580] [world 2f1906870a] (2026-11-06T02:49:30Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_cli test_doctor test_flake_forecast test_kalevala test_left_out test_louhi_models test_mint test_models test_rename_scan test_verify_alias && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → ✗ exit 1 · Ran 488 tests in 215.6s (125 jobs, 16 at a time; slowest: TaskLifecycle 212s, LouhiModels 148s, CaptureAndIntake 119s) / FAILED (1 classes: test_doctor.Checks) [ran] [tree a8460fb2828d] [world 2f1906870a] (2026-11-06T02:53:10Z)
- (step 3) `python3 plugin/tests/run.py test_rename_aliases test_docs test_flake_forecast` → exit 0 · Ran 128 tests in 49.2s (84 jobs, 16 at a time; slowest: RenameAliases.test_nothing_but_the_shims_names_an_old_module 44s, TaskLifecycle 19s, RenameAliases.test_completion_and_help_teach_the_sampo_name [ran] [tree 75d3d0aed6da] [world 2f1906870a] (2026-11-06T02:59:17Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_ambient test_board_export test_bookkeeping test_bus test_cli test_code test_design_tokens test_docs test_docsdrift test_doctor test_exam test_find test_flake_forecast test_genesis test_goal test_hooks test_inbox_spec test_kalevala test_left_out test_library test_louhi_models test_mcp test_mint test_models test_moons_scale test_parallel test_proof test_rename_scan test_scaffold test_session_fixes test_showpieces test_site_build test_small_cards test_snapshots test_ui_signals test_verify_alias && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → ✗ exit 1 · Ran 2346 tests in 1268.9s (940 jobs, 16 at a time; slowest: Proof 327s, LeanKindGateHookDelay 309s, LeanKindGateGuardAllow 298s) / FAILED (2 classes: test_hooks.NoTaskGateQueue, test_hooks.NoTaskGateM [ran] [tree 75d3d0aed6da] [world 2f1906870a] (2026-11-06T03:19:22Z)
- (step 3) `python3 plugin/tests/run.py test_hooks test_doctor` → exit 0 · Ran 372 tests in 191.9s (308 jobs, 16 at a time; slowest: SessionStart.test_budget_holds_with_large_queue 136s, SessionStart.test_the_whole_note_fits_one_budget_with_a_long_mandate 52s, Stop.test_a_te [ran] [tree 75d3d0aed6da] [world 2f1906870a] (2026-11-06T03:27:46Z)
- (step 2) `python3 plugin/tests/run.py test_flake_forecast` → exit 0 · Ran 7 tests in 7.0s (7 jobs, 16 at a time; slowest: FlakeForecast.test_a_missing_empty_or_damaged_ledger_says_no_flake_history_and_exits_zero 5s, FlakeForecast.test_sampo_flakes_prints_the_forecast_an [ran] [tree d65954ed3cc3] [world 2f1906870a] (2026-11-06T03:42:17Z)
- (step 3) `python3 plugin/tests/run.py test_doctor test_flake_forecast` → exit 0 · Ran 121 tests in 13.7s (97 jobs, 16 at a time; slowest: ViewsRepair 12s, LockProbe 8s, NightTimers 8s) / OK [ran] [tree d65954ed3cc3] [world 2f1906870a] (2026-11-06T03:48:03Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_ambient test_board_export test_bookkeeping test_bus test_cli test_code test_design_tokens test_docs test_docsdrift test_doctor test_exam test_find test_flake_forecast test_genesis test_goal test_hooks test_inbox_spec test_kalevala test_left_out test_library test_louhi_models test_mcp test_mint test_models test_moons_scale test_parallel test_proof test_rename_scan test_scaffold test_session_fixes test_showpieces test_site_build test_small_cards test_snapshots test_ui_signals test_verify_alias && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → exit 0 · 0 fail / Ran 174 tests across 6 files. [89.92s] [ran] [tree d65954ed3cc3] [world 2f1906870a] (2026-11-06T03:59:39Z)
- (step 1) `python3 plugin/tests/run.py test_flake_forecast` → exit 0 · Ran 0 tests in 1.2s (0 jobs, 16 at a time; slowest: ; cpu 1.1 s); 7 more green in the cache / OK [ran] [tree 5c36e2e359fd] [world 3c28630d6b] (2026-11-08T17:58:57Z)
- (audit self) `Read merge e4081772: flake_forecast.py (counts, trigger, ranked, classify, cmd_flakes), doctor.check_flaky_rates now sharing counts(), cli verb, test_flake_forecast, map rows. Checked: damaged or empty flakes.json prints no-flake-history and exits 0, non-int counts rejected, doctor rule unchanged` → no issues [tree 5c36e2e359fd] (2026-11-08T17:58:57Z)
- (audit edge) `Missing/damaged ledger, entries without whole counts, unknown load (per_cpu None), a red name absent from the ledger (new, possibly real break), a known flake with an old last stamp (new)` → no issues [tree 5c36e2e359fd] (2026-11-08T17:58:58Z)
- (audit intent) `read the request (forecast likely flakes before a run; tell a known-flake red from a real break) against the merged code and ran sampo flakes --red test_speed_promises.Live on today's tree: the forecast ranks flakes.json entries by fails and recoveries with a trigger, weighted by load per cpu; test_flake_forecast passes (missing, empty or damaged history prints 'no flake history' and exits 0)` → met: a named red is sorted into known flake (trigger, rerun hint) or new [tree 07c5735bbe23] (2026-11-09T09:38:24Z)
- (ac 1) `python3 plugin/tests/run.py test_flake_forecast` → exit 0 · Ran 0 tests in 1.3s (0 jobs, 16 at a time; slowest: ; cpu 1.1 s); 7 more green in the cache / OK [ran] [tree 8dd5cd66e348] [world 3c28630d6b] (2026-11-09T09:46:52Z)
- (ac 2) `python3 plugin/tests/run.py test_flake_forecast` → exit 0 · Ran 0 tests in 1.3s (0 jobs, 16 at a time; slowest: ; cpu 1.1 s); 7 more green in the cache / OK [ran] [tree 8dd5cd66e348] [world 3c28630d6b] (2026-11-09T09:46:52Z)
- (ac 3) `python3 plugin/tests/run.py test_flake_forecast` → exit 0 · Ran 0 tests in 1.3s (0 jobs, 16 at a time; slowest: ; cpu 1.1 s); 7 more green in the cache / OK [ran] [tree 8dd5cd66e348] [world 3c28630d6b] (2026-11-09T09:46:52Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 76e3857d7)` → as recorded before the merge, after lane tip 76e3857d7 [tree 8dd5cd66e348] (2026-11-09T09:46:52Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 76e3857d7)` → as recorded before the merge, after lane tip 76e3857d7 [tree 8dd5cd66e348] (2026-11-09T09:46:52Z)
## Log
- 2026-11-06T02:34:16Z created
- 2026-11-06T02:34:24Z set scope=['plugin/lib/sampo/flake_forecast.py', 'plugin/tests/test_flake_forecast.py', 'plugin/lib/sampo/cli.py', 'CHANGELOG.md']
- 2026-11-06T02:34:29Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-3286.builder.md
- 2026-11-06T02:43:19Z focused
- 2026-11-06T02:43:23Z predicted from its closes: 4 min, 1 attempt(s)
- 2026-11-06T02:48:08Z scope: plugin/lib/fmflake_forecast.py is the fm shim the standing rule requires for every new plugin/lib/sampo module (test_rename_aliases checks it); also a docs/map line and a MASTER.md bullet for the new verb
- 2026-11-06T02:53:01Z scope widened: docs/map/files-lib-2.md and MASTER.md take one index line and one shard line each for the new fmflake_forecast module, as the standing docs rule requires (every plugin/lib module is listed)
- 2026-11-06T03:40:44Z scope widened for review fixes: doctor.py check_flaky_rates takes the shared flake_forecast.counts rule (the review asked for it); its percent display and rank are unchanged here
- 2026-11-08T05:25:55Z merged worktree-agent-ad7f14ad9f7a9a506 in merge train
- 2026-11-08T05:27:29Z verified: the full suite is green on e40817720, which contains e40817720
- 2026-11-08T17:58:39Z close-prep: Close fields and Docs impact recorded
- 2026-11-08T17:59:01Z close-prep: step 1 evidence, self+edge audits recorded
- 2026-11-08T20:19:55Z land: close refused: T-3286 not finished, nothing ran:; audit missing: --lens 'intent: <result>'; audit missing: adversary or edge or maintainer or operator (files changed since the audit; re-audit) (security-sensitive: .github/workflows/test.yml, install.sh, plugin/cards/py-none-guard/card.json, plugin/evals/guard-force-push/prompt.md, plugin/evals/guard-publish/prompt.md, innerHTML, sha1(); record it in this close:… @ 359a74753598 76e3857d7
- 2026-11-09T02:56:36Z land: close refused: T-3286 not finished, nothing ran:; audit missing: --lens 'intent: <result>'; audit missing: adversary or edge or maintainer or operator (files changed since the audit; re-audit) (security-sensitive: .github/workflows/test.yml, install.sh, plugin/cards/py-none-guard/card.json, plugin/evals/guard-force-push/prompt.md, plugin/evals/guard-publish/prompt.md, innerHTML, sha1(); record it in this close:… @ 359a74753598 76e3857d7
- 2026-11-09T09:09:48Z land: close refused: T-3286 not finished, nothing ran:; audit missing: --lens 'intent: <result>'; edited outside scope [plugin/lib/sampo/flake_forecast.py, plugin/tests/test_flake_forecast.py, plugin/lib/sampo/cli.py, CHANGELOG.md]: plugin/lib/fmflake_forecast.py, docs/map/files-lib-2.md, MASTER.md, plugin/lib/sampo/doctor.py; widen it (sampo task set T-3286 scope=…) or say why after your last edit of plugin/lib/samp… @ 359a74753598 76e3857d7
- 2026-11-09T09:36:59Z set scope=['plugin/lib/sampo/flake_forecast.py', 'plugin/tests/test_flake_forecast.py', 'plugin/lib/sampo/cli.py', 'CHANGELOG.md', 'plugin/lib/fmflake_forecast.py', 'docs/map/files-lib-2.md', 'MASTER.md', 'plugin/lib/sampo/doctor.py']
- 2026-11-09T09:36:59Z scope: a new module's companions (alias shim, MASTER.md index line, docs/map entry) and its doctor check
- 2026-11-09T09:47:23Z done
- 2026-11-09T09:47:31Z committed c57f72871 (1 file)
- 2026-11-09T09:48:39Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-ad7f14ad9f7a9a506
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-2763 [CLEAN S, done, 2 steps] fm friction's slow-gates line names machine load instead of reporting it as a regression: check_run records the load per core, a gate slo…
- T-2756 [FIX S, done, 1 steps] fm doctor's steer-check hint says 'fm decide … --check CMD --revisited WORDS', but a row… — lesson: Key a dedupe on the stable identifier (…
- T-2766 [FEATURE M, done, 3 steps] sampo's verbs, SAMPO_* env and the Sampo-Task trailer (T-2742 step 2): smith, rune, moons, louhi, underworld and ward run silently as t…
- decision 2026-11-05: [costly] Parked T-3006 at a one-way, ambiguous step: failing tests with a fake model: the state message, the deliberate trigger, the check-before-ed…
- likely tests for the scope: mods/foreman-ui/tests/foreman-ui.test.tsx, plugin/tests/test_cli.py, plugin/tests/test_mint.py, plugin/tests/test_rename_scan.py, plugin/tests/test_verify_alias.py
## Close fields
CHANGELOG: sampo flakes forecasts which tests will likely flake, and with --red tells a known flake from a new, possibly real break (T-3286)
TITLE: sampo flakes forecasts likely test flakes and sorts a red into known flake or real break (T-3286)
DOCS: MASTER.md, docs/map/files-lib-2.md
LESSON: a rank of past failure rates plus a load check is enough to name the likely flake.
## Lessons
- a rank of past failure rates plus a load check is enough to name the likely flake.
## Files touched
- plugin/tests/test_flake_forecast.py
- plugin/lib/sampo/flake_forecast.py
- plugin/lib/fmflake_forecast.py
- plugin/lib/sampo/cli.py
- docs/map/files-lib-2.md
- MASTER.md
- plugin/lib/sampo/doctor.py
