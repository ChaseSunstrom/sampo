---
id: T-3281
type: FEATURE
tier: M
status: done
priority: normal
scope: [MASTER.md, docs/map/files-lib-1.md, docs/map/ops-2.md, plugin/lib/fmspar.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/night.py, plugin/lib/sampo/spar.py, plugin/tests/test_night.py, plugin/tests/test_spar.py]
depends_on: []
source: user
created: 2026-11-06T02:28:23Z
updated: 2026-11-09T07:05:19Z
builder_model: haiku
base: 43adbd0956a3ab1a772fd703eeb604f768cabc89
base_tree: 4967811cda0aacfbfde1e07cdf4a372c9180c3f9
predict_minutes: 4
predict_attempts: 1
plan0_at: 2026-11-06T02:29:13Z
plan0_scope: []
predict_noted: 2026-11-06T04:41:42Z
builder_returned: 2026-11-06T05:20:25Z
recoveries: [red_after_merge@2026-11-08T15:06:13Z, red_after_merge@2026-11-09T05:19:33Z]
verified: strong
unproven: [docs]
lane_stop: merged 2026-11-09T06:58:59Z
lane_verified: 5faf26c05b179de8fc4703b2b51a643866c18263
---
# Moon C-001120: nightly spar (spar.py) feeds mutated hook payloads and CLI args to a temp home, files any traceback as a FIX with the reproducer
## Raw request
> Moon C-001120: nightly spar (spar.py) feeds mutated hook payloads and CLI args to a temp home, files any traceback as a FIX with the reproducer
## Interpretation
Reading 1 (chosen): the rival is a seeded mutator of the real hook payload shapes (drill.DAY plus one per HANDLERS event) run in drill.Day's temp home; a traceback in output is a crash and becomes a FIX with the reproducer. Reading 2 (ruled out): coverage-guided fuzzing of every CLI verb, because it needs unbounded time and the hooks are the entry points Claude Code feeds; CLI verbs get a small args slice only. Existing: test_guard_diff fuzzes only the Bash guard text, drill.py plants state faults but never mutates inputs; this adds the input side.
## Assumptions (confidence)
## Acceptance criteria
- [x] spar.mutate(seed payload, rng) yields malformed, huge, unicode, missing-field variants, same seed same list — verify with `python3 plugin/tests/run.py test_spar`
- [x] spar.run(seed, budget_s) runs the mutants through drill.Day hooks, stops at the time bound, and returns a crash (event, payload, stderr tail) for a planted traceback — verify with `python3 plugin/tests/run.py test_spar`
- [x] sampo spar --capture files one deduped FIX per crash with the reproducer; night.jobs lists 'spar' at idle priority — verify with `python3 plugin/tests/run.py test_spar`
## Non-goals
## Approach (options → choice → why)
1. New spar.py reusing drill.Day and drill.crash, mutators in stdlib random, capture via eco.capture_once, one night job. Likely outcome: small, no big-file collisions, finds real tracebacks.
2. Extend drill.py with a spar mode. Likely outcome: fewer files but mixes two jobs and collides with other drill edits.
3. Record real payloads from hooks.log and mutate them. fails if: payloads are not logged (they are redacted and not stored), so there is nothing to replay.
4. Do less: hooks only, no CLI args, no night job. Likely outcome: misses the nightly part of the moon.

Choice 1 (85%): reuses the temp-home harness and crash detector already proven by drill; seeds come from the shapes in DAY and HANDLERS. Captured: none.
## Risks and rollback
Blast radius (sampo graph blast): unknown, no co-change history for plugin/lib/sampo/spar.py.
## Execution prompt
## Steps
1. [x] Test first: mutate determinism, planted-crash detection, time bound, capture dedupe
2. [x] Write plugin/lib/sampo/spar.py: seeds from drill.DAY plus one payload per HANDLERS event; mutate; run via drill.Day and drill.crash; capture via eco.capture_once
3. [x] Register verb sampo spar in cli.py and a free job in night.jobs (nice 19, 120 s bound); CHANGELOG line
## Resume here
<!-- auto -->
- 2026-11-06T04:41:05Z step 1/3: Test first: mutate determinism, planted-crash detection, time bound, capture dedupe
- git: worktree-agent-aea2002317a95e045; 5 uncommitted: MASTER.md, docs/map/files-lib-1.md, plugin/lib/sampo/cli.py, plugin/lib/sampo/spar.py, plugin/tests/test_spar.py
- touched since last checkpoint: plugin/tests/test_spar.py, plugin/lib/sampo/spar.py, plugin/lib/sampo/cli.py, MASTER.md, docs/map/files-lib-1.md
## Docs impact
MASTER.md, docs/map/files-lib-1.md, docs/map/ops-2.md
## Verification evidence
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_spar` → ✗ exit 1 (never ran: no tests ran) · Ran 1 tests in 15.5s (2 jobs, 16 at a time; slowest: Page 13s, loader._FailedTest 0s) / FAILED (1 classes: unittest.loader._FailedTest) [ran] [tree 3104040f1eb8] [world 2f1906870a] (2026-11-06T02:34:47Z)
- (step 2) `nice -n 10 python3 plugin/tests/run.py test_spar` → ✗ exit 1 · Ran 14 tests in 76.7s (12 jobs, 16 at a time; slowest: Page 65s, Cli 44s, Capture.test_a_different_traceback_is_a_different_fix 10s) / FAILED (1 classes: test_live_page.Page) [ran] [tree c8f546e08b0b] [world 2f1906870a] (2026-11-06T02:41:42Z)
- (step 2) `nice -n 10 python3 plugin/tests/run.py test_spar.` → exit 0 · Ran 13 tests in 30.9s (13 jobs, 16 at a time; slowest: Cli 20s, Capture.test_the_brief_names_its_signature_and_a_runnable_reproducer 9s, NightJob 7s) / OK [ran] [tree c8f546e08b0b] [world 2f1906870a] (2026-11-06T02:43:53Z)
- (step 3) `PYTHON_CPU_COUNT=2 python3 plugin/tests/run.py test_spar.` → exit 0 · Ran 13 tests in 51.8s (13 jobs, 2 at a time; slowest: Cli 49s, NightJob 3s, Run.test_a_zero_budget_is_a_well_formed_empty_report 3s) / OK [ran] [tree f3341dee6e28] [world 2f1906870a] (2026-11-06T03:08:03Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_ambient test_board_export test_bookkeeping test_bus test_cli test_code test_design_tokens test_docs test_docsdrift test_doctor test_exam test_find test_genesis test_goal test_hooks test_inbox_spec test_kalevala test_left_out test_library test_louhi_models test_mcp test_mint test_models test_moons_scale test_night test_parallel test_proof test_rename_scan test_scaffold test_session_fixes test_showpieces test_site_build test_small_cards test_snapshots test_spar test_ui_signals test_verify_alias && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → ✗ exit 1 · Ran 2121 tests in 3649.7s (718 jobs, 16 at a time; slowest: Repairs 486s, GenesisLive 486s, OutcomeEscalation 485s) / FAILED (43 classes: test_cli.TaskLifecycle, test_proof.Proof, test_cli.CaptureAndI [ran] [tree f3341dee6e28] [world 2f1906870a] (2026-11-06T03:45:29Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_ambient test_board_export test_bookkeeping test_bus test_cli test_code test_design_tokens test_docs test_docsdrift test_doctor test_exam test_find test_genesis test_goal test_hooks test_inbox_spec test_kalevala test_left_out test_library test_louhi_models test_mcp test_mint test_models test_moons_scale test_night test_parallel test_proof test_rename_scan test_scaffold test_session_fixes test_showpieces test_site_build test_small_cards test_snapshots test_spar test_ui_signals test_verify_alias && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → ✗ exit 1 · Ran 2405 tests in 3983.6s (716 jobs, 2 at a time; slowest: TaskLifecycle 282s, Proof 262s, Parallel 145s) / FAILED (2 classes: test_doctor.Checks, test_night.Night) [ran] [tree f3341dee6e28] [world 2f1906870a] (2026-11-06T04:14:48Z)
- (step 3) `PYTHON_CPU_COUNT=2 python3 plugin/tests/run.py test_spar. test_night.` → exit 0 · Ran 58 tests in 40.0s (37 jobs, 2 at a time; slowest: Cli 8s, Night.test_a_night_records_the_tasks_the_queue_closed_and_the_digest_says_so 7s, NightGuards 6s) / OK [ran] [tree a030bfee5af2] [world 2f1906870a] (2026-11-06T04:18:17Z)
- (step 3) `python3 plugin/tests/run.py test_spar.` → exit 0 · Ran 26 tests in 21.3s (8 jobs, 16 at a time; slowest: Cli.test_fm_spar_reports_a_bounded_run_at_idle_priority 20s, Cli.test_the_replay_flag_reruns_one_mutant_in_a_sandbox 16s, Run 3s) / OK [ran] [tree 025f0bab46a8] [world 2f1906870a] (2026-11-06T04:42:35Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_ambient test_board_export test_bookkeeping test_bus test_cli test_code test_design_tokens test_docs test_docsdrift test_doctor test_exam test_find test_genesis test_goal test_hooks test_inbox_spec test_kalevala test_left_out test_library test_louhi_models test_mcp test_mint test_models test_moons_scale test_night test_parallel test_proof test_rename_scan test_scaffold test_session_fixes test_showpieces test_site_build test_small_cards test_snapshots test_spar test_ui_signals test_verify_alias && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → ✗ exit 1 · Ran 2418 tests in 343.7s (1445 jobs, 16 at a time; slowest: LeanKindGateHookDelay 152s, LeanKindGateSessionLine 140s, LeanKindGateGuardAllow 137s) / FAILED (2 classes: test_docs.MapShards, test_docs.P [ran] [tree 025f0bab46a8] [world 2f1906870a] (2026-11-06T04:54:50Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_ambient test_board_export test_bookkeeping test_bus test_cli test_code test_design_tokens test_docs test_docsdrift test_doctor test_exam test_find test_genesis test_goal test_hooks test_inbox_spec test_kalevala test_left_out test_library test_louhi_models test_mcp test_mint test_models test_moons_scale test_night test_parallel test_proof test_rename_scan test_scaffold test_session_fixes test_showpieces test_site_build test_small_cards test_snapshots test_spar test_ui_signals test_verify_alias && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → exit 0 · 0 fail / Ran 174 tests across 6 files. [31.68s] [ran] [tree 6be423c66d43] [world 2f1906870a] (2026-11-06T05:20:07Z)
- (ac 1) `python3 plugin/tests/run.py test_spar` → ✗ exit 1 · Ran 27 tests in 26.3s (7 jobs, 16 at a time; slowest: Page 22s, Cli 3s, Run 3s; cpu 136.0 s) / FAILED (2 classes: test_spar.Mutate, test_spar.Cli) [ran] [tree b8ec274441e1] [world 3c28630d6b] (2026-11-08T15:07:09Z)
- (ac 2) `python3 plugin/tests/run.py test_spar` → ✗ exit 1 · Ran 27 tests in 26.3s (7 jobs, 16 at a time; slowest: Page 22s, Cli 3s, Run 3s; cpu 136.0 s) / FAILED (2 classes: test_spar.Mutate, test_spar.Cli) [ran] [tree b8ec274441e1] [world 3c28630d6b] (2026-11-08T15:07:09Z)
- (ac 3) `python3 plugin/tests/run.py test_spar` → ✗ exit 1 · Ran 27 tests in 26.3s (7 jobs, 16 at a time; slowest: Page 22s, Cli 3s, Run 3s; cpu 136.0 s) / FAILED (2 classes: test_spar.Mutate, test_spar.Cli) [ran] [tree b8ec274441e1] [world 3c28630d6b] (2026-11-08T15:07:09Z)
- (ac 1) `python3 plugin/tests/run.py test_spar` → exit 0 · Ran 28 tests in 87.0s (7 jobs, 16 at a time; slowest: Page 37s, Cli 4s, Run 3s; cpu 92.9 s) / OK [ran] [tree 04a5efebe0f1] [world 3c28630d6b] (2026-11-08T15:09:01Z)
- (ac 2) `python3 plugin/tests/run.py test_spar` → exit 0 · Ran 28 tests in 87.0s (7 jobs, 16 at a time; slowest: Page 37s, Cli 4s, Run 3s; cpu 92.9 s) / OK [ran] [tree 04a5efebe0f1] [world 3c28630d6b] (2026-11-08T15:09:01Z)
- (ac 3) `python3 plugin/tests/run.py test_spar` → exit 0 · Ran 28 tests in 87.0s (7 jobs, 16 at a time; slowest: Page 37s, Cli 4s, Run 3s; cpu 92.9 s) / OK [ran] [tree 04a5efebe0f1] [world 3c28630d6b] (2026-11-08T15:09:01Z)
- (step 1) `python3 plugin/tests/run.py test_spar` → exit 0 · Ran 9 tests in 115.4s (2 jobs, 16 at a time; slowest: Page 38s, Run 3s; cpu 85.7 s); 19 more green in the cache / OK [ran] [tree 04a5efebe0f1] [world 3c28630d6b] (2026-11-08T15:11:02Z)
- (step 2) `python3 plugin/tests/run.py test_spar` → exit 0 · Ran 7 tests in 85.8s (2 jobs, 16 at a time; slowest: Page 33s, Mutate 0s; cpu 79.4 s); 21 more green in the cache / OK [ran] [tree 04a5efebe0f1] [world 3c28630d6b] (2026-11-08T15:14:31Z)
- (ac 1) `python3 plugin/tests/run.py test_spar` → exit 0 · Ran 14 tests in 112.1s (4 jobs, 16 at a time; slowest: Page 28s, Cli 3s, Run 3s; cpu 92.1 s); 14 more green in the cache / OK [ran] [tree 7e10e643403e] [world 3c28630d6b] (2026-11-09T05:32:22Z)
- (ac 2) `python3 plugin/tests/run.py test_spar` → exit 0 · Ran 1 tests in 64.0s (1 jobs, 16 at a time; slowest: Page 29s; cpu 85.4 s); 27 more green in the cache / OK [ran] [tree 7e10e643403e] [world 3c28630d6b] (2026-11-09T05:33:26Z)
- (ac 3) `python3 plugin/tests/run.py test_spar` → exit 0 · Ran 1 tests in 29.0s (1 jobs, 16 at a time; slowest: Page 26s; cpu 91.9 s); 27 more green in the cache / OK [ran] [tree 7e10e643403e] [world 3c28630d6b] (2026-11-09T05:33:56Z)
- (ac 1) `python3 plugin/tests/run.py test_spar` → exit 0 · reused: the same command passed on this tree and world at 2026-11-09T05:33:56Z [ran] [tree 7e10e643403e] [world 3c28630d6b] (2026-11-09T05:35:02Z)
- (ac 2) `python3 plugin/tests/run.py test_spar` → exit 0 · reused: the same command passed on this tree and world at 2026-11-09T05:33:56Z [ran] [tree 7e10e643403e] [world 3c28630d6b] (2026-11-09T05:35:02Z)
- (ac 3) `python3 plugin/tests/run.py test_spar` → exit 0 · reused: the same command passed on this tree and world at 2026-11-09T05:33:56Z [ran] [tree 7e10e643403e] [world 3c28630d6b] (2026-11-09T05:35:02Z)
- `fm prove --infra` → exit 0 · pass     setup-plugins.sh [shellcheck] / infra: 5 passed, 0 failed, 0 unproven [ran] [tree 7e10e643403e] [world 3c28630d6b] (2026-11-09T05:35:02Z)
- (audit edge) `self: read spar.py (245 lines) and its wiring on today's tree: one seed payload per hook event, asserted to cover hooks.HANDLERS; mutants run through a drill day's hooks in a temp home at nice 19 under a load-scaled per-hook ceiling and an overall budget; a crash is only a traceback the hook printed or logged; capture files each signature once through eco.capture_once, at most 5 new per run; --replay regenerates the mutant from the seed, so nothing is quoted into the brief` → a lone surrogate or NUL byte in a mutant is sent with surrogatepass and escaped before --json prints it; a timed-out hook is a crash with its own signature; a day that fails to set up is removed before the error goes up; --replay without --seed is refused [tree 7e10e643403e] (2026-11-09T05:35:02Z)
- (audit adversary) `self: read spar.py (245 lines) and its wiring on today's tree: one seed payload per hook event, asserted to cover hooks.HANDLERS; mutants run through a drill day's hooks in a temp home at nice 19 under a load-scaled per-hook ceiling and an overall budget; a crash is only a traceback the hook printed or logged; capture files each signature once through eco.capture_once, at most 5 new per run; --replay regenerates the mutant from the seed, so nothing is quoted into the brief` → the mutants run Sampo's own hook entry points with stdin bytes only, in a throwaway home under drill, never the user's state or a shell string built from the payload; filed briefs carry the signature and replay line, not the payload, so a mutant can't inject text into the queue [tree 7e10e643403e] (2026-11-09T05:35:02Z)
- (audit intent) `self: read spar.py (245 lines) and its wiring on today's tree: one seed payload per hook event, asserted to cover hooks.HANDLERS; mutants run through a drill day's hooks in a temp home at nice 19 under a load-scaled per-hook ceiling and an overall budget; a crash is only a traceback the hook printed or logged; capture files each signature once through eco.capture_once, at most 5 new per run; --replay regenerates the mutant from the seed, so nothing is quoted into the brief` → the three criteria (deterministic mutate, bounded run finding a planted traceback, deduped capture and the night job) each pass test_spar on today's tree; MASTER kept under its cap [tree 7e10e643403e] (2026-11-09T05:35:02Z)
## Log
- 2026-11-06T02:28:23Z created
- 2026-11-06T02:28:40Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-3281.builder.md
- 2026-11-06T02:29:12Z focused
- 2026-11-06T02:29:13Z predicted from its closes: 4 min, 1 attempt(s)
- 2026-11-08T06:09:33Z land: parked: T-3281: criterion 1 is red in ~/.claude/foreman/.claude/worktrees/agent-aea2002317a95e045: `python3 plugin/tests/run.py test_spar` → exit 1
- 2026-11-08T15:06:13Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-aea2002317a95e045 removed, work kept on worktree-agent-aea2002317a95e045 — recovery 1 of 2: red after merge
- 2026-11-08T15:06:14Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-3281.builder.md
- 2026-11-08T15:06:37Z focused
- 2026-11-08T20:07:50Z left out of a merge train: its merge turns the gates red: fm doctor; blamed: bisection, 2 probe(s) of the whole red gate
    WARN  state size           foreman-4a056f 5804 MB (most in exam: 5019 MB; fm tidy --apply prunes graded exam runs' old work copies (14+ days, a newer run graded since)) > 200 MB: fm tidy --apply prunes and rolls the rest
    WARN  briefs               config-c6930b: STATE.md differs from the briefs (fm tidy --apply regenerates it); foreman-desktop-d33873: STATE.md differs from the briefs (fm tidy --apply regenerates it); foreman-improve-20260927-4cffe6: STATE.md differs from the briefs (fm tidy --apply regenerates it); gitter-588bc6: STATE.md differs from the briefs (fm tidy --apply regenerates it); jarvis-code-b7eb35: STATE.md differs from the briefs (fm tidy --apply regenerates it); jarvis-fa4d9b: STATE.md differs from the briefs (fm tidy --apply regenerates it); music-fndr-1bacd7: STATE.md differs from the briefs (fm tidy --apply regenerates it); nixie-40ed57: STATE.md differs from the briefs (fm tidy --apply regenerates it); six-to-four-7c1cc3: STATE.md differs from the briefs (fm tidy --apply regenerates it); six-to-four-print-9f6635: STATE.md differs from the briefs (fm tidy --apply regenerates it); trader-feebec: STATE.md differs from the briefs (fm tidy --apply regenerates it); volt-89d78b: STATE.md differs from the briefs (fm tidy --apply regenerates it)
    WARN  outcomes             3 shipped feature(s) never showed their outcome; oldest foreman-4a056f seed:skills (metric:skills_loaded, silent): sampo outcomes --silent
    WARN  views                views don't match the briefs in trader-feebec: fm doctor --fix regenerates them
    WARN  proof worlds         541 done task(s) proved in a world that moved since: T-1344 (python changed); T-1476 (python changed); T-2068 (python changed); T-2261 (python changed); T-2334 (python changed) …; rerun their checks
    WARN  flaky tests          test_check_paths.CheckSkip.test_another_tasks_red_first_test_is_skipped_and_named 86% (6 of 7; python3 plugin/tests/run.py); test_close_gates.CloseGates.test_a_close_that_breaks_a_linked_test_is_refused 86% (6 of 7; python3 plugin/tests/run.py); test_check_paths.CheckSkip.test_a_red_test_in_this_tasks_scope_still_runs 80% (8 of 10; python3 plugin/tests/run.py)
    WARN  usage burn           context per reply averages 292k over 11404 replies → sessions compact late: your settings set a 400k compact window (Sampo leaves your choice alone); /compact long sessions at task boundaries; 132 sessions replied in the same hour → each one multiplies usage: fm drive off in the ones nobody watches, or fm run one queue headless; Opus subagents used 36% of the tokens → subagents on Sonnet or Haiku (model: in the agent's frontmatter, or Agent model=); weekly usage is on pace to run out 131 h before its reset → optional work already waits; fewer sessions, or the causes above; /usage names Claude Code's own causes, f applies them
    WARN  release age          440 unreleased CHANGELOG entries, 6 days since 1.2.51: fm release
    WARN  version skew         config-c6930b ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …); gitter-588bc6 ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …); trader-feebec ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …); volt-89d78b ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …) — restart their sessions on the new Sampo
    WARN  statusline           checking a worktree of the installed checkout: statusLine is '~/.claude/foreman/plugin/hooks/statusline'
    WARN  rules symlink        checking a worktree of the installed checkout: ~/.claude/rules/foreman.md → ~/.claude/foreman/plugin/rules/foreman.md
    WARN  integrity            ~/.claude/foreman: git core.fsync is not set, so a crash can leave empty objects (fm doctor --repair sets it)
    FAIL  self docs            MASTER.md is over 90000 bytes
    
    fm doctor: FAILED (57 pass, 19 warn, 1 fail)
- 2026-11-08T21:19:59Z left out of a merge train: its merge turns the gates red: fm doctor; blamed: the failure output names MASTER.md
    WARN  state size           foreman-4a056f 5804 MB (most in exam: 5019 MB; fm tidy --apply prunes graded exam runs' old work copies (14+ days, a newer run graded since)) > 200 MB: fm tidy --apply prunes and rolls the rest
    WARN  briefs               config-c6930b: STATE.md differs from the briefs (fm tidy --apply regenerates it); foreman-desktop-d33873: STATE.md differs from the briefs (fm tidy --apply regenerates it); foreman-improve-20260927-4cffe6: STATE.md differs from the briefs (fm tidy --apply regenerates it); gitter-588bc6: STATE.md differs from the briefs (fm tidy --apply regenerates it); jarvis-code-b7eb35: STATE.md differs from the briefs (fm tidy --apply regenerates it); jarvis-fa4d9b: STATE.md differs from the briefs (fm tidy --apply regenerates it); music-fndr-1bacd7: STATE.md differs from the briefs (fm tidy --apply regenerates it); nixie-40ed57: STATE.md differs from the briefs (fm tidy --apply regenerates it); six-to-four-7c1cc3: STATE.md differs from the briefs (fm tidy --apply regenerates it); six-to-four-print-9f6635: STATE.md differs from the briefs (fm tidy --apply regenerates it); trader-feebec: STATE.md differs from the briefs (fm tidy --apply regenerates it); volt-89d78b: STATE.md differs from the briefs (fm tidy --apply regenerates it)
    WARN  outcomes             3 shipped feature(s) never showed their outcome; oldest foreman-4a056f seed:skills (metric:skills_loaded, silent): sampo outcomes --silent
    WARN  views                views don't match the briefs in trader-feebec: fm doctor --fix regenerates them
    WARN  proof worlds         541 done task(s) proved in a world that moved since: T-1344 (python changed); T-1476 (python changed); T-2068 (python changed); T-2261 (python changed); T-2334 (python changed) …; rerun their checks
    WARN  flaky tests          test_check_paths.CheckSkip.test_another_tasks_red_first_test_is_skipped_and_named 86% (6 of 7; python3 plugin/tests/run.py); test_close_gates.CloseGates.test_a_close_that_breaks_a_linked_test_is_refused 86% (6 of 7; python3 plugin/tests/run.py); test_check_paths.CheckSkip.test_a_red_test_in_this_tasks_scope_still_runs 80% (8 of 10; python3 plugin/tests/run.py)
    WARN  usage burn           context per reply averages 289k over 11627 replies → sessions compact late: your settings set a 400k compact window (Sampo leaves your choice alone); /compact long sessions at task boundaries; 132 sessions replied in the same hour → each one multiplies usage: fm drive off in the ones nobody watches, or fm run one queue headless; Opus subagents used 35% of the tokens → subagents on Sonnet or Haiku (model: in the agent's frontmatter, or Agent model=); weekly usage is on pace to run out 130 h before its reset → optional work already waits; fewer sessions, or the causes above; /usage names Claude Code's own causes, f applies them
    WARN  release age          476 unreleased CHANGELOG entries, 6 days since 1.2.51: fm release
    WARN  version skew         config-c6930b ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …); gitter-588bc6 ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …); trader-feebec ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …); volt-89d78b ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …) — restart their sessions on the new Sampo
    WARN  statusline           checking a worktree of the installed checkout: statusLine is '~/.claude/foreman/plugin/hooks/statusline'
    WARN  rules symlink        checking a worktree of the installed checkout: ~/.claude/rules/foreman.md → ~/.claude/foreman/plugin/rules/foreman.md
    WARN  integrity            ~/.claude/foreman: git core.fsync is not set, so a crash can leave empty objects (fm doctor --repair sets it)
    FAIL  self docs            MASTER.md is over 90000 bytes
    
    fm doctor: FAILED (58 pass, 18 warn, 1 fail)
- 2026-11-08T23:35:16Z land: parked: its merge turns the gates red: fm doctor; blamed: the failure output names MASTER.md
    WARN  state size           foreman-4a056f 5804 MB (most in exam: 5019 MB; fm tidy --apply prunes graded exam runs' old work copies (14+ days, a newer run graded since)) > 200 MB: fm tidy --apply prunes and roll…
- 2026-11-09T05:19:33Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-a46137e6548c379bc removed, work kept on worktree-agent-a46137e6548c379bc — recovery 2 of 2: red after merge
- 2026-11-09T05:19:59Z focused
- 2026-11-09T05:25:37Z set scope=['MASTER.md', 'docs/map/ops-2.md']
- 2026-11-09T05:25:38Z recovery: red was doctor's MASTER.md cap (90,317 of 90,000 bytes); the spar line cut to the map's one-line form and the guard's plugin list moved from MASTER to docs/map/ops-2.md
- 2026-11-09T05:34:42Z set scope=['MASTER.md', 'docs/map/files-lib-1.md', 'docs/map/ops-2.md', 'plugin/lib/fmspar.py', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/night.py', 'plugin/lib/sampo/spar.py', 'plugin/tests/test_night.py', 'plugin/tests/test_spar.py']
- 2026-11-09T05:34:42Z scope: the whole diff (spar module, shim, CLI verb, night job, tests, map lines, ops-2 list); the recovery's MASTER trim had narrowed it to two files
- 2026-11-09T05:52:20Z done
- 2026-11-09T05:52:33Z committed 1aefd1dba (1 file)
- 2026-11-09T06:58:59Z merged foreman/T-3281 in merge train
- 2026-11-09T06:59:01Z lane removed: ~/.claude/foreman.lanes/T-3281
- 2026-11-09T07:05:19Z verified: the full suite is green on 09350a0dc, which contains 5faf26c05
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-2768 [CLEAN M, done, 3 steps] The skills, commands and output style say Sampo (T-2742 step 5b): every prose Foreman in plugin/skills, plugin/commands and plugin/output…
- T-2766 [FEATURE M, done, 3 steps] sampo's verbs, SAMPO_* env and the Sampo-Task trailer (T-2742 step 2): smith, rune, moons, louhi, underworld and ward run silently as t…
- T-2742 [FEATURE L, done, 9 steps] Rename Foreman to Sampo (SAMPO.md): sampo CLI, Smith, Rune, Moons, Louhi, Underworld and Ward, with every old name kept as an alias; a …
- decision 2026-11-01: [costly] [cites: user steer 2026-11-01: cross-cutting review, gap map redraw, lean substance, proof before presentation, sealed prediction and blind…
## Close fields
CHANGELOG: `sampo spar` is a nightly hook fuzz: mutated payloads (malformed, huge, unicode, raw, missing fields) run through every hook event in a temp home at idle priority, and each distinct traceback is filed once as a FIX with its replay line (T-3281).
TITLE: Nightly hook fuzz: sampo spar (T-3281)
LESSON: A builder adding a module line to MASTER.md must keep the map's one-line form: the file sits at its byte cap, so a long line turns doctor red only at land.
NUMBERS: none: a new verb, no measured metric
DOCS: MASTER.md, docs/map/files-lib-1.md, docs/map/ops-2.md
## Measurements
none: a new verb, no measured metric
## Why not caught
the builder's tests passed; only doctor's MASTER.md byte cap, run at land, saw the long map line (T-4034 adds a line-length check the builder runs)
## Lessons
- A builder adding a module line to MASTER.md must keep the map's one-line form: the file sits at its byte cap, so a long line turns doctor red only at land.
## Files touched
- MASTER.md
- docs/map/files-lib-1.md
- docs/map/ops-2.md
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/night.py
- plugin/lib/sampo/spar.py
- plugin/tests/test_spar.py
