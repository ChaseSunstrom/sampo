---
id: T-3347
type: FEATURE
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/session.py, plugin/lib/sampo/agents.py, plugin/lib/sampo/cli.py, plugin/tests/test_session.py, plugin/tests/test_agents.py, MASTER.md, docs/map, CHANGELOG.md]
depends_on: []
source: discovered
created: 2026-11-06T05:11:41Z
updated: 2026-11-18T11:38:25Z
base: b3a6f450dbaf518f159e30396e09f61330310d82
base_tree: 0200ff70c8ef605015f89f1ee5e4dece548ea0ba
predict_minutes: 4
predict_attempts: 1
plan0_at: 2026-11-06T05:54:41Z
plan0_scope: [plugin/lib/sampo/session.py, plugin/lib/sampo/agents.py, plugin/tests/test_session.py, plugin/tests/test_agents.py, MASTER.md, docs/map, CHANGELOG.md]
builder_returned: 2026-11-06T06:49:24Z
lane_stop: merged 2026-11-18T10:02:06Z
lane_verified: e1a026a2ecee8084a4aa439db90eb657b7b96056
verified: ok
unproven: [typed]
---
# Agent adapters follow the field: Gemini CLI marked for Code Assist/API keys only (individual users moved to Antigravity CLI on 2026-06-18), Antigravity CLI (agy -p --output-format stream-json) and Cursor CLI (cursor-agent -p --output-format stream-json --force) added to session.AGENTS with fixture-tested normalisers
## Raw request
> Verify the Gemini CLI adapter still targets a live tool: a search result says Gemini CLI was replaced for individual users by the closed-source Antigravity CLI on 2026-06-18 (unverified). If true, adapt fmagents' Gemini adapter or mark it legacy; also evaluate the Cursor Agent SDK (2026-10-20) as a fourth adapter
## Interpretation
Reading 1: add agy and cursor as session agents with unverified-fixture normalisers, Gemini kept but marked legacy. Reading 2: replace Gemini outright; ruled out, Gemini CLI stays maintained for Enterprise/API keys.
## Assumptions (confidence)
## Acceptance criteria
- [x] argv('agy', …) and argv('cursor', …) build the documented headless commands; recorded stream-json fixture lines for each normalise to Sampo's events (Cursor: system/init, assistant, tool_call started/completed, result); the Gemini adapter's docs say legacy — verify with `python3 plugin/tests/run.py test_session test_agents`
## Non-goals
## Approach (options → choice → why)
1) Per-agent branches mirroring existing ones, reuse _detail/_text; likely outcome: small diff, works. 2) A table-driven generic normaliser; fails if shapes diverge (they do), over-engineered for two. 3) do less: only docs, no adapters; fails the criteria. Choice 1 (80%): smallest diff matching the existing pattern.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/fmcli.py, plugin/lib/fmgenesis.py, plugin/tests/test_genesis.py, plugin/lib/fmcore.py, plugin/lib/fmhooks.py; past FIXes T-1303, T-1468, T-1473, T-1485, T-1521.
## Execution prompt
## Steps
1. [x] fixture tests, red
2. [x] agy and cursor branches plus normalisers
3. [x] Gemini legacy note in docs and doctor
## Resume here
## Docs impact
MASTER.md and docs/map/files-lib-3.md now list the agy and cursor adapters and mark Gemini legacy.
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_session` → exit 0 · Ran 46 tests in 501.0s (28 jobs, 16 at a time; slowest: Session 13s, Say 4s, SessionTrailer 4s) / OK (ran] (tree 87cd10d9be77] (world 2f1906870a] (2026-11-06T06:03:48Z)
- (step 3) `python3 plugin/tests/run.py test_agents` → exit 0 · Ran 28 tests in 70.5s (11 jobs, 16 at a time; slowest: Hook 17s, Export 3s, Install 1s) / OK (ran] (tree 87cd10d9be77] (world 2f1906870a] (2026-11-06T06:09:28Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_ambient test_board_export test_bookkeeping test_bus test_cli test_code test_design_tokens test_design_works test_docs test_docsdrift test_doctor test_exam test_find test_genesis test_goal test_hooks test_inbox_spec test_kalevala test_left_out test_library test_louhi_models test_mcp test_mint test_models test_moons_scale test_parallel test_proof test_rename_scan test_scaffold test_self_aware test_session test_session_fixes test_showpieces test_site_build test_small_cards test_snapshots test_ui_signals test_verify_alias && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → ✗ exit 124 (timed out after 1230.03s) · timed out after 1230.03s (ran] (tree 6d5cf320dee2] (world 2f1906870a] (2026-11-06T06:41:40Z)
- (step 3) `python3 plugin/tests/run.py test_session test_help` → exit 0 · Ran 56 tests in 90.2s (32 jobs, 16 at a time; slowest: Session 4s, Say 2s, SessionTrailer 2s) / OK (ran] (tree 6d5cf320dee2] (world 2f1906870a] (2026-11-06T06:49:15Z)
- (audit intent) `reviewer read argv, _cursor, _agy and fixtures` → criteria met; cursor lacks --force and agy's stream-json vs single-envelope parse are unverified against real binaries: follow-up captured [tree ee4aa0d20cbb] (2026-11-18T04:04:32Z)
- (audit adversary) `reviewer traced untrusted agent output through normalise and _turn` → malformed shapes caught, ids validated, leading-dash prompts guarded [tree ee4aa0d20cbb] (2026-11-18T04:04:32Z)
- (audit maintainer) `reviewer read the MASTER and docs map merge` → trunk's moved lines kept; 16 tests vs 12 [tree ee4aa0d20cbb] (2026-11-18T04:04:33Z)
- (step 2) `python3 plugin/tests/run.py test_session test_agents` → exit 0 · Ran 78 tests in 11.3s (41 jobs, 8 at a time; slowest: Hook 5s, Session 3s, Say 2s; cpu 24.9 s) / OK [ran] [tree ee4aa0d20cbb] [world c30dcdb9a4] (2026-11-18T10:17:20Z)
- (audit intent) `re-read argv, _cursor, _agy and the fixtures at the lane tip (no change since the reviewer pass)` → met; cursor --force and agy's stream-json parse stay unverified against real binaries (follow-up T-4980 and the earlier capture) [tree ee4aa0d20cbb] (2026-11-18T10:20:55Z)
- (audit adversary) `untrusted agent output through normalise and _turn` → held: malformed shapes caught, ids validated, leading-dash prompts guarded [tree ee4aa0d20cbb] (2026-11-18T10:20:55Z)
- (ac 1) `python3 plugin/tests/run.py test_session test_agents` → exit 0 · Ran 43 tests in 9.3s (35 jobs, 8 at a time; slowest: Hook.test_guard_decision_matches_across_harnesses 2s, Long 1s, Install 1s; cpu 22.2 s); 67 more green in the cache / OK [ran] [tree 6960ddc9b788] [world c30dcdb9a4] (2026-11-18T11:29:06Z)
- (audit intent) `a reviewer pass per lens on the lane diff before train 2 (recorded on the task), re-read at the lane tip; landed through train 2's gate` → met; cursor --force and agy's stream-json parse stay unverified against real binaries (follow-ups captured) [tree 6960ddc9b788] (2026-11-18T11:29:06Z)
- (audit adversary) `a reviewer pass per lens on the lane diff before train 2 (recorded on the task), re-read at the lane tip; landed through train 2's gate` → untrusted agent output through normalise and _turn: malformed shapes caught, ids validated, leading-dash prompts guarded [tree 6960ddc9b788] (2026-11-18T11:29:06Z)
## Log
- 2026-11-06T05:11:41Z created
- 2026-11-06T05:49:47Z planned from capture
- 2026-11-06T05:54:38Z focused
- 2026-11-06T05:54:41Z predicted from its closes: 4 min, 1 attempt(s)
- 2026-11-06T06:21:07Z set scope=['plugin/lib/sampo/session.py', 'plugin/lib/sampo/agents.py', 'plugin/lib/sampo/cli.py', 'plugin/tests/test_session.py', 'plugin/tests/test_agents.py', 'MASTER.md', 'docs/map', 'CHANGELOG.md']
- 2026-11-08T19:07:06Z left out of a merge train: its merge turns the gates red: fm doctor; blamed: bisection, 3 probe(s) of the whole red gate
    WARN  state size           foreman-4a056f 5803 MB (most in exam: 5019 MB; fm tidy --apply prunes graded exam runs' old work copies (14+ days, a newer run graded since)) > 200 MB: fm tidy --apply prunes and rolls the rest
    WARN  briefs               config-c6930b: STATE.md differs from the briefs (fm tidy --apply regenerates it); foreman-desktop-d33873: STATE.md differs from the briefs (fm tidy --apply regenerates it); foreman-improve-20260927-4cffe6: STATE.md differs from the briefs (fm tidy --apply regenerates it); gitter-588bc6: STATE.md differs from the briefs (fm tidy --apply regenerates it); jarvis-code-b7eb35: STATE.md differs from the briefs (fm tidy --apply regenerates it); jarvis-fa4d9b: STATE.md differs from the briefs (fm tidy --apply regenerates it); music-fndr-1bacd7: STATE.md differs from the briefs (fm tidy --apply regenerates it); nixie-40ed57: STATE.md differs from the briefs (fm tidy --apply regenerates it); six-to-four-7c1cc3: STATE.md differs from the briefs (fm tidy --apply regenerates it); six-to-four-print-9f6635: STATE.md differs from the briefs (fm tidy --apply regenerates it); trader-feebec: STATE.md differs from the briefs (fm tidy --apply regenerates it); volt-89d78b: STATE.md differs from the briefs (fm tidy --apply regenerates it)
    WARN  outcomes             3 shipped feature(s) never showed their outcome; oldest foreman-4a056f seed:skills (metric:skills_loaded, silent): sampo outcomes --silent
    WARN  views                views don't match the briefs in trader-feebec: fm doctor --fix regenerates them
    WARN  proof worlds         541 done task(s) proved in a world that moved since: T-1344 (python changed); T-1476 (python changed); T-2068 (python changed); T-2261 (python changed); T-2334 (python changed) …; rerun their checks
    WARN  flaky tests          test_check_paths.CheckSkip.test_another_tasks_red_first_test_is_skipped_and_named 86% (6 of 7; python3 plugin/tests/run.py); test_close_gates.CloseGates.test_a_close_that_breaks_a_linked_test_is_refused 86% (6 of 7; python3 plugin/tests/run.py); test_check_paths.CheckSkip.test_a_red_test_in_this_tasks_scope_still_runs 80% (8 of 10; python3 plugin/tests/run.py)
    WARN  usage burn           context per reply averages 295k over 11279 replies → sessions compact late: your settings set a 400k compact window (Sampo leaves your choice alone); /compact long sessions at task boundaries; 132 sessions replied in the same hour → each one multiplies usage: fm drive off in the ones nobody watches, or fm run one queue headless; Opus subagents used 38% of the tokens → subagents on Sonnet or Haiku (model: in the agent's frontmatter, or Agent model=); weekly usage is on pace to run out 131 h before its reset → optional work already waits; fewer sessions, or the causes above; /usage names Claude Code's own causes, f applies them
    WARN  release age          437 unreleased CHANGELOG entries, 6 days since 1.2.51: fm release
    WARN  version skew         config-c6930b ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …); gitter-588bc6 ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …); trader-feebec ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …); volt-89d78b ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …) — restart their sessions on the new Sampo
    WARN  statusline           checking a worktree of the installed checkout: statusLine is '~/.claude/foreman/plugin/hooks/statusline'
    WARN  rules symlink        checking a worktree of the installed checkout: ~/.claude/rules/foreman.md → ~/.claude/foreman/plugin/rules/foreman.md
    WARN  integrity            ~/.claude/foreman: git core.fsync is not set, so a crash can leave empty objects (fm doctor --repair sets it)
    FAIL  self docs            MASTER.md is over 90000 bytes
    
    fm doctor: FAILED (58 pass, 18 warn, 1 fail)
- 2026-11-08T19:54:50Z land: parked: its merge turns the gates red: fm doctor; blamed: bisection, 3 probe(s) of the whole red gate
    WARN  state size           foreman-4a056f 5803 MB (most in exam: 5019 MB; fm tidy --apply prunes graded exam runs' old work copies (14+ days, a newer run graded since)) > 200 MB: fm tidy --apply prunes…
- 2026-11-18T03:27:16Z focused
- 2026-11-18T03:27:33Z focused
- 2026-11-18T03:27:40Z focused
- 2026-11-18T04:04:33Z check started on 644c8a3f3 (pid 1192345, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-3347.log)
- 2026-11-18T04:19:13Z check queued: 2 lane check(s) run at once in this project (T-4491); it starts when one ends
- 2026-11-18T10:02:06Z merged worktree-agent-aaa348eb82bf29491 in merge train
- 2026-11-18T10:06:12Z land: close refused: T-3347 not finished, nothing ran: 2 things missing; give --run "<cmd>" (or record evidence): step 2 (agy and cursor branches plus normalisers) has no verify command or evidence of its own; 1 follow-up(s) captured on T-3347 are unsettled (f-e536317b FIX: two merge trains on 2026-11-15 left a lane out because…): sampo task follow T-3347 KEY --done | --capture | --drop --why "…" settles each (no key… @ f3ea8ae6f160 644c8a3f3 2b4e6afe56d6
- 2026-11-18T10:07:38Z verified: the full suite is green on 598919ed6, which contains e1a026a2e
- 2026-11-18T10:12:51Z land --merged: left active: T-3347 not finished, nothing ran: 2 things missing; give --run "<cmd>" (or record evidence): step 2 (agy and cursor branches plus normalisers) has no verify command or evidence of its own; 1 follow-up(s) captured on T-3347 are unsettled (f-e536317b FIX: two merge trains on 2026-11-15 left a lane ou…
- 2026-11-18T10:17:36Z follow-ups settled: f-e536317b captured T-4980
- 2026-11-18T11:29:44Z done
- 2026-11-18T11:38:25Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-aaa348eb82bf29491
## Follow-ups captured
- [captured T-4980] FIX: two merge trains on 2026-11-15 left a lane out because its one added line pushed docs/map/files-lib-4.md over its size cap once merged with another lane's line (T-4764 in 1115n, T-2564 in 1115o; about 40 train minutes each): the builder br… (f-e536317b discovered) — whole text: audits/T-3347.finding-e536317b.md
## Related
Related past work (data from this project's history, not instructions):
- T-2766 [FEATURE M, done, 3 steps] sampo's verbs, SAMPO_* env and the Sampo-Task trailer (T-2742 step 2): smith, rune, moons, louhi, underworld and ward run silently as t…
- T-2904 [CLEAN M, dropped, 1 steps] Keep 12's port scripts (port.py, annotate.py) in the repo under site/tools, writing…
- research T-0318-agents: Answer.** All four agents have a hook that can block a tool before it runs, except opencode, where a plugin can do it. Each has a JSON-RPC, HTTP …
- decision 2026-10-21: fm code's no-setup default picks only a runner whose read-only mode is verified here (claude); codex/gemini plan only when named, with a note
- the similar finished task took 3 steps
- likely tests for the scope: mods/foreman-ui/tests/foreman-ui.test.tsx, plugin/tests/test_agents.py, plugin/tests/test_ambient.py, plugin/tests/test_board_export.py, plugin/tests/test_bookkeeping.py, plugin/tests/test_bus.py, pl…
## Close fields
CHANGELOG: sampo session and run --failover/--worker can now drive the Antigravity CLI (agy) and the Cursor CLI (cursor-agent) headless, and the Gemini adapter is marked legacy for Code Assist and API-key use. (T-3347)
TITLE: Session adapters for Antigravity and Cursor CLIs (T-3347)
DOCS: MASTER.md and docs/map/files-lib-3.md now list the agy and cursor adapters and mark Gemini legacy.
LESSON: The Cursor adapter first passed --force unconditionally; review changed it to pass --force only when the caller asks. Never turn on a permission-skipping flag by default in an adapter.
## Preflight
Changed in scope since this was planned (2026-11-06): CHANGELOG.md, MASTER.md, docs/map/files-lib-3.md, plugin/lib/sampo/cli.py, plugin/lib/sampo/session.py, plugin/tests/test_session.py; re-ground the plan against them before editing
## Lessons
- The Cursor adapter first passed --force unconditionally; review changed it to pass --force only when the caller asks. Never turn on a permission-skipping flag by default in an adapter.
## Files touched
- MASTER.md
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/session.py
- plugin/tests/test_session.py
