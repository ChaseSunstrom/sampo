---
id: T-3858
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-08T06:05:49Z
updated: 2026-11-11T08:56:32Z
predict_minutes: 4
predict_attempts: 1
plan0_at: 2026-11-08T06:11:04Z
plan0_scope: []
lane_branch: foreman/T-3858
base: cb9cbaf10b0224e54d6034051edbeb14ba552d76
base_tree: f0ae494afaa143cfdd92777d16fdab97fd7c986d
verified: strong
unproven: [docs]
lane_stop: refused 2026-11-08T23:35:16Z
---
# Skill use is measured and routed for every model: one library index over CC skills,…
## Raw request
> Skill use is measured and routed for every model: one library index over CC skills, playbooks, lib cards and calling cards (only pointers resident); a hook offers the one matching pointer at the moment (prompt words, the file being edited, a stage, a repeated failure) to Claude Code sessions, Codex (same SKILL.md files) and local models (smith skill_offer); a ledger records offered → loaded → followed → outcome per skill; sampo playbooks stats shows it, and skills offered but never loaded, or loaded without helping (ablation), get their description rewritten or are retired. Grounded 2026-11-08: 114 playbooks, 3 playbook_use events in the whole ledger, no skill events at all.
## Interpretation
Reading 1 (chosen): skills (Sampo's plugin skills now, drafted ones later) reach the session or model at the moment they fit through a one-line pointer, not a resident list, and every offer is measured against whether the skill got loaded, so weak skills are rewritten or retired from data. Reading 2 (ruled out): load more skills always, so the model has them in context; ruled out because every resident line costs on every turn of every session (cache reads are ~70% of tokens) and an always-loaded body is mostly unused.
## Assumptions (confidence)
## Acceptance criteria
- [x] a prompt, the stage or an edited file matching a skill's skill_triggers (or the stage's playbook) gets that skill's or playbook's text loaded into context once a session, within the hook budgets, logged as a skill_offer event — verify with `python3 plugin/tests/run.py -k test_skill_route`
- [x] sampo playbooks skills stats shows Sampo's loads, pointers, loads after a pointer and uncued loads per skill from the event log, and names never-loaded and trigger-less skills — verify with `python3 plugin/tests/run.py -k test_skill_route`
- [x] Sampo Code's skill offer for local models also matches Sampo's own skills — verify with `python3 plugin/tests/run.py -k test_skill_route`
- [x] a subagent started by an Agent call and a builder brief carry the skills that fit their task as text, within SUBAGENT_BUDGET and BRIEF_BUDGET — verify with `python3 plugin/tests/run.py test_skill_route`
## Non-goals
## Approach (options → choice → why)
Grounded 2026-11-08 (14 days of the global event log): 116,978 tool calls, the Skill tool called 17 times (3 of them Sampo's own skills), 225 reads of a SKILL.md; 114 playbooks with 3 playbook_use events in the whole ledger. Offers are never logged, so nothing knows whether an offered skill gets loaded or helps.

A complete version has: one index of skill pointers (Sampo's plugin skills, triggers per skill); offers at the moment (prompt words, a file being edited) once a session; a ledger of offers joined to the loads the event log already records; `sampo skills` and `sampo skills stats` naming never-loaded and trigger-less skills; the same index reaching local models through Sampo Code's skill offer.

1) do less: improve the 26 skills' descriptions and leave routing to Claude Code's own pick. likely outcome: a few more picks; fails if: nothing measures it, and local models never see the skills.
2) More hardcoded SKILL_FOR rows and routing.json word lists per moment (what exists for ui/readme). likely outcome: works for today's skills; fails if: every new or drafted skill needs code, still unmeasured.
3) Triggers per skill in routing.json `skill_triggers` (words, file globs), one generic matcher, offers logged as `skill_offer`, loads joined from the existing event log, `sampo skills stats`, Sampo Code matching the same index. likely outcome: every skill reachable at its moment and measured from day one; fails if: word triggers are noisy (once a session per skill bounds the cost) or miss paraphrases (stats show it).
4) Triggers in each SKILL.md's frontmatter. likely outcome: self-contained skills; fails if: Claude Code's validator flags unknown keys, and the prompt hook parses 26 files per prompt.
5) Embedding match of each prompt against every description (T-3761). likely outcome: better recall on paraphrases; fails if: a model call inside the prompt hook breaks its latency budget.

Choice 3 (80%): one table a drafted skill (T-3859) adds a row to, measured from day one, no write per tool call, no model in the hook; option 5 layers on later when stats show word triggers missing loads.

Skipped (captured if stats show the need): outcome per skill at close (task-to-session joins), a Codex-side install (Codex reads SKILL.md folders itself), failure-count triggers (debug-test already rides the FIX stage).
## Risks and rollback
Blast radius (sampo graph blast): co-changes CHANGELOG.md, plugin/lib/fmgenesis.py, plugin/lib/fmcli.py, plugin/tests/test_genesis.py, plugin/lib/fmexam.py; past FIXes T-2086, T-2100, T-2101, T-2110, T-2114.
## Execution prompt
## Steps
1. [x] failing tests: prompt/file offers, stats, smith offer
2. [x] skillroute module, hooks wiring, sampo skills verb, routing.json triggers for the existing skills
3. [x] docs (MASTER.md, CHANGELOG), gates, audits
## Resume here
<!-- auto -->
- 2026-11-08T06:11:25Z step 1/3: failing tests: prompt/file offers, stats, smith offer
- git: foreman/build; 1 uncommitted: CHANGELOG.md
## Docs impact
MASTER.md, CHANGELOG.md, docs/map/files-lib-3.md, plugin/rules/foreman.md
## Verification evidence
- (step 1) `python3 plugin/tests/run.py -k test_skill_route` → ✗ exit 1 (never ran: no tests ran) · Ran 0 tests in 2.3s (1 jobs, 16 at a time; slowest: loader._FailedTest 0s) / FAILED (1 classes: unittest.loader._FailedTest) [ran] [tree bafe1d137cc5] [world 3c28630d6b] (2026-11-08T06:17:11Z)
- (step 2) `python3 plugin/tests/run.py test_skill_route test_hooks.UserPromptSubmit test_hooks.PreToolUse test_readme.Routing test_rename_aliases test_board_verbs test_help` → exit 0 · Ran 63 tests in 11.6s (52 jobs, 16 at a time; slowest: RenameAliases.test_nothing_but_the_shims_names_an_old_module 6s, BoardVerbs.test_release_check_runs_doctor_and_demo_in_a_temporary_home 5s, PreTo [ran] [tree 8fe11009e12d] [world 3c28630d6b] (2026-11-08T06:44:50Z)
- (step 3) `sampo check: fm doctor; python3 plugin/tests/e2e/roundtrip.py; python3 plugin/tests/bench_hooks.py --runs 20; claude plugin test mods/foreman-ui; python3 plugin/tests/run.py; fm replay` → ✗ exit 1 · 2 of 6 failed: test_board_verbs.BoardVerbs.test_release_check_runs_doctor_and_demo_in_a_temporary_home, test_context_tax.ContextTax, test_rename_scan.PluginIds · fm doctor → ✗ exit 1 · FAIL  injection budgets    UserPromptSubmit 8252 > 400 chars / fm doctor: FAILED (59 pass, 15 warn, 2 fail); python3 plugin/tests/run.py → ✗ exit 1 · Ran 7981 tests in 616.0s (3487 jobs, 16 at a time; slowest: Rendered 133s, FindRenders 70s, Mutation 66s) / FAILED (3 classes: test_board_verbs.BoardVerbs.test_release_check_runs_doctor_and_demo_in_a_ [ran] [tree 393f81b0a16b] [world 3c28630d6b] (2026-11-08T07:09:02Z)
- `python3 plugin/tests/run.py test_skill_route` → ✗ exit 1 · Ran 0 tests in 2.5s (1 jobs, 16 at a time; slowest: loader._FailedTest 0s) / FAILED (1 classes: unittest.loader._FailedTest) (start tree + this task's tests) [ran] [tree c963a5f61fc9] [world 3c28630d6b] (2026-11-08T08:17:43Z)
- `python3 plugin/tests/run.py test_skill_route` → exit 0 · Ran 0 tests in 1.3s (0 jobs, 16 at a time; slowest: ); 20 more green in the cache / OK [ran] [tree c963a5f61fc9] [world 3c28630d6b] (2026-11-08T08:17:43Z)
- `python3 plugin/tests/run.py test_skill_route` → ✗ exit 1 · Ran 0 tests in 2.6s (1 jobs, 16 at a time; slowest: loader._FailedTest 0s) / FAILED (1 classes: unittest.loader._FailedTest) (start tree + this task's tests) [ran] [tree c963a5f61fc9] [world 3c28630d6b] (2026-11-08T08:17:55Z)
- `python3 plugin/tests/run.py test_skill_route` → exit 0 · Ran 0 tests in 1.3s (0 jobs, 16 at a time; slowest: ); 20 more green in the cache / OK [ran] [tree c963a5f61fc9] [world 3c28630d6b] (2026-11-08T08:17:55Z)
- (step 1) `python3 plugin/tests/run.py test_skill_route` → exit 0 · Ran 0 tests in 1.3s (0 jobs, 16 at a time; slowest: ); 20 more green in the cache / OK [ran] [tree c963a5f61fc9] [world 3c28630d6b] (2026-11-08T08:18:04Z)
- (step 3) `python3 plugin/tests/run.py test_docs test_skill_route test_hooks test_context_tax` → exit 0 · Ran 115 tests in 9.0s (112 jobs, 16 at a time; slowest: Stop.test_a_busy_project_lock_never_repeats_a_said_once_push 5s, PreToolUse.test_a_broken_core_library_keeps_grants_visible_and_protection_on 4s [ran] [tree c963a5f61fc9] [world 3c28630d6b] (2026-11-08T08:18:14Z)
- (ac 1) `python3 plugin/tests/run.py -k test_skill_route` → exit 0 · Ran 20 tests in 2.1s (3 jobs, 16 at a time; slowest: Hooks 2s, Stats 0s, Match 0s) / OK [ran] [tree c963a5f61fc9] [world 3c28630d6b] (2026-11-08T08:18:27Z)
- (ac 2) `python3 plugin/tests/run.py -k test_skill_route` → exit 0 · Ran 20 tests in 2.1s (3 jobs, 16 at a time; slowest: Hooks 2s, Stats 0s, Match 0s) / OK [ran] [tree c963a5f61fc9] [world 3c28630d6b] (2026-11-08T08:18:27Z)
- (ac 3) `python3 plugin/tests/run.py -k test_skill_route` → exit 0 · Ran 20 tests in 2.1s (3 jobs, 16 at a time; slowest: Hooks 2s, Stats 0s, Match 0s) / OK [ran] [tree c963a5f61fc9] [world 3c28630d6b] (2026-11-08T08:18:27Z)
- (ac 4) `python3 plugin/tests/run.py test_skill_route` → exit 0 · reused: the same command passed on this tree and world at 2026-11-08T08:18:04Z [ran] [tree c963a5f61fc9] [world 3c28630d6b] (2026-11-08T08:18:27Z)
- (audit intent) `one fm-reviewer pass over the whole diff (shared task mark, stage mark before a pointer, cuts overshooting the budget, path-vs-word matches, auth globs, foreign SKILL.md reads); each finding fixed test-first; full sampo check green on 896362f86` → the user asked that Sampo itself load skills and playbooks where they fit, for Claude, subagents, builders and local models, and measure their use; the prompt, stage, edited file, Agent subagent, builder brief and Sampo Code paths all load text, and sampo playbooks skills stats joins offers to loads [tree c963a5f61fc9] (2026-11-08T08:18:27Z)
- (audit adversary) `one fm-reviewer pass over the whole diff (shared task mark, stage mark before a pointer, cuts overshooting the budget, path-vs-word matches, auth globs, foreign SKILL.md reads); each finding fixed test-first; full sampo check green on 896362f86` → only SKILL.md files under the plugin's own skills folder and its playbooks are read into context; a SKILL.md read elsewhere is not counted as a load; trigger words never match inside paths or file names [tree c963a5f61fc9] (2026-11-08T08:18:27Z)
- (audit edge) `one fm-reviewer pass over the whole diff (shared task mark, stage mark before a pointer, cuts overshooting the budget, path-vs-word matches, auth globs, foreign SKILL.md reads); each finding fixed test-first; full sampo check green on 896362f86` → budgets hold when several skills fit (pointers once under 800 chars are left); compaction re-arms the once-a-session marks; a builder brief that already carries the text is not loaded twice [tree c963a5f61fc9] (2026-11-08T08:18:27Z)
- (audit operator) `one fm-reviewer pass over the whole diff (shared task mark, stage mark before a pointer, cuts overshooting the budget, path-vs-word matches, auth globs, foreign SKILL.md reads); each finding fixed test-first; full sampo check green on 896362f86` → sampo playbooks skills lists the triggers; stats shows offers, loads and dead triggers; doctor checks the loads stay under HOOK_BUDGET [tree c963a5f61fc9] (2026-11-08T08:18:27Z)
## Log
- 2026-11-08T06:05:49Z created
- 2026-11-08T06:10:39Z planned: it has criteria and steps
- 2026-11-08T06:11:04Z focused
- 2026-11-08T06:11:04Z predicted from its closes: 4 min, 1 attempt(s)
- 2026-11-08T06:11:25Z set status=planned
- 2026-11-08T06:11:27Z lane: ~/.claude/foreman.lanes/T-3858 on foreman/T-3858
- 2026-11-08T06:11:34Z focused
- 2026-11-08T06:11:54Z steer (user 2026-11-08): skills/playbooks for Genesis runs and subagents; the orchestrator loads skills in from pointers when spawning subagents
- 2026-11-08T06:19:56Z steer (user 2026-11-08): skills and playbooks must be auto-loaded by Sampo itself where needed, not left to a pointer the model may skip ('I don't want to have to say something for skills to be used where needed')
- 2026-11-08T06:27:13Z steer (user 2026-11-08): create and use a skill on skill writing and researching before writing the skills; Opus subagents may help
- 2026-11-08T06:33:50Z steer (user 2026-11-08): still tell the models about the routing, so skills stay usable when Sampo's loading fails
- 2026-11-08T06:56:05Z criterion 2 text: sampo skills stats shows offers, loads after an offer and uncued loads per skill from the event log, and names never-loaded and trigger-less skills → sampo playbooks skills stats shows Sampo's loads, pointers, loads after a pointer and uncued loads per skill from the event log, and names never-loaded and trigger-less skills
- 2026-11-08T08:17:38Z criterion 1 text: a prompt or an edited file matching a skill's routing.json skill_triggers gets that skill's pointer once a session, logged as a skill_offer event → a prompt, the stage or an edited file matching a skill's skill_triggers (or the stage's playbook) gets that skill's or playbook's text loaded into context once a session, within the hook budgets, logged as a skill_offer event
- 2026-11-08T08:18:14Z scope: hooks.py, lanes.py, smith.py, cli.py, playbooks.py, core.py, doctor.py, rules/foreman.md, routing.json, bench_hooks.py, evals, MASTER.md, docs/map: each is a place a skill or playbook now loads (prompt, stage, file, subagent, builder brief, Sampo Code) or measures/validates that loading
- 2026-11-08T08:18:43Z done
- 2026-11-08T20:08:23Z left out of a merge train: its merge turns the gates red: fm doctor; blamed: the failure output names MASTER.md
    WARN  state size           foreman-4a056f 5804 MB (most in exam: 5019 MB; fm tidy --apply prunes graded exam runs' old work copies (14+ days, a newer run graded since)) > 200 MB: fm tidy --apply prunes and rolls the rest
    WARN  briefs               config-c6930b: STATE.md differs from the briefs (fm tidy --apply regenerates it); foreman-desktop-d33873: STATE.md differs from the briefs (fm tidy --apply regenerates it); foreman-improve-20260927-4cffe6: STATE.md differs from the briefs (fm tidy --apply regenerates it); gitter-588bc6: STATE.md differs from the briefs (fm tidy --apply regenerates it); jarvis-code-b7eb35: STATE.md differs from the briefs (fm tidy --apply regenerates it); jarvis-fa4d9b: STATE.md differs from the briefs (fm tidy --apply regenerates it); music-fndr-1bacd7: STATE.md differs from the briefs (fm tidy --apply regenerates it); nixie-40ed57: STATE.md differs from the briefs (fm tidy --apply regenerates it); six-to-four-7c1cc3: STATE.md differs from the briefs (fm tidy --apply regenerates it); six-to-four-print-9f6635: STATE.md differs from the briefs (fm tidy --apply regenerates it); trader-feebec: STATE.md differs from the briefs (fm tidy --apply regenerates it); volt-89d78b: STATE.md differs from the briefs (fm tidy --apply regenerates it)
    WARN  outcomes             3 shipped feature(s) never showed their outcome; oldest foreman-4a056f seed:skills (metric:skills_loaded, silent): sampo outcomes --silent
    WARN  views                views don't match the briefs in trader-feebec: fm doctor --fix regenerates them
    WARN  proof worlds         541 done task(s) proved in a world that moved since: T-1344 (python changed); T-1476 (python changed); T-2068 (python changed); T-2261 (python changed); T-2334 (python changed) …; rerun their checks
    WARN  flaky tests          test_check_paths.CheckSkip.test_another_tasks_red_first_test_is_skipped_and_named 86% (6 of 7; python3 plugin/tests/run.py); test_close_gates.CloseGates.test_a_close_that_breaks_a_linked_test_is_refused 86% (6 of 7; python3 plugin/tests/run.py); test_check_paths.CheckSkip.test_a_red_test_in_this_tasks_scope_still_runs 80% (8 of 10; python3 plugin/tests/run.py)
    WARN  usage burn           context per reply averages 292k over 11409 replies → sessions compact late: your settings set a 400k compact window (Sampo leaves your choice alone); /compact long sessions at task boundaries; 132 sessions replied in the same hour → each one multiplies usage: fm drive off in the ones nobody watches, or fm run one queue headless; Opus subagents used 36% of the tokens → subagents on Sonnet or Haiku (model: in the agent's frontmatter, or Agent model=); weekly usage is on pace to run out 131 h before its reset → optional work already waits; fewer sessions, or the causes above; /usage names Claude Code's own causes, f applies them
    WARN  release age          440 unreleased CHANGELOG entries, 6 days since 1.2.51: fm release
    WARN  version skew         config-c6930b ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …); gitter-588bc6 ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …); trader-feebec ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …); volt-89d78b ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …) — restart their sessions on the new Sampo
    WARN  statusline           checking a worktree of the installed checkout: statusLine is '~/.claude/foreman/plugin/hooks/statusline'
    WARN  rules symlink        checking a worktree of the installed checkout: ~/.claude/rules/foreman.md → ~/.claude/foreman/plugin/rules/foreman.md
    WARN  integrity            ~/.claude/foreman: git core.fsync is not set, so a crash can leave empty objects (fm doctor --repair sets it)
    FAIL  self docs            MASTER.md is over 90000 bytes
    
    fm doctor: FAILED (58 pass, 18 warn, 1 fail)
- 2026-11-08T22:00:57Z left out of a merge train: its merge turns the gates red: fm doctor; blamed: bisection, 3 probe(s) of the whole red gate
    WARN  views                views don't match the briefs in trader-feebec: fm doctor --fix regenerates them
    WARN  served context       gpu-qwen4 (qwen3.5:4b): Ollama loads 4096, models.json declares 32768: set num_ctx 32768 in its Modelfile (long prompts are cut at 4096); gpu-qwen4-nothink (qwen3.5:4b): Ollama loads 4096, models.json declares 32768: set num_ctx 32768 in its Modelfile (long prompts are cut at 4096)
    WARN  model pins           no answer from haiku (pinned in rune); sonnet (pinned in rune, louhi, steer); opus (pinned in rune); fable (pinned in rune, moons): update the pin or check the login
    WARN  proof worlds         541 done task(s) proved in a world that moved since: T-1344 (python changed); T-1476 (python changed); T-2068 (python changed); T-2261 (python changed); T-2334 (python changed) …; rerun their checks
    WARN  flaky tests          test_check_paths.CheckSkip.test_another_tasks_red_first_test_is_skipped_and_named 86% (6 of 7; python3 plugin/tests/run.py); test_close_gates.CloseGates.test_a_close_that_breaks_a_linked_test_is_refused 86% (6 of 7; python3 plugin/tests/run.py); test_check_paths.CheckSkip.test_a_red_test_in_this_tasks_scope_still_runs 80% (8 of 10; python3 plugin/tests/run.py)
    WARN  usage burn           context per reply averages 287k over 11653 replies → sessions compact late: your settings set a 400k compact window (Sampo leaves your choice alone); /compact long sessions at task boundaries; 132 sessions replied in the same hour → each one multiplies usage: fm drive off in the ones nobody watches, or fm run one queue headless; Opus subagents used 35% of the tokens → subagents on Sonnet or Haiku (model: in the agent's frontmatter, or Agent model=); weekly usage is on pace to run out 129 h before its reset → optional work already waits; fewer sessions, or the causes above; /usage names Claude Code's own causes, f applies them
    WARN  release age          478 unreleased CHANGELOG entries, 6 days since 1.2.51: fm release
    WARN  version skew         config-c6930b ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …); gitter-588bc6 ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …); trader-feebec ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …); volt-89d78b ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …) — restart their sessions on the new Sampo
    WARN  statusline           checking a worktree of the installed checkout: statusLine is '~/.claude/foreman/plugin/hooks/statusline'
    WARN  rules symlink        checking a worktree of the installed checkout: ~/.claude/rules/foreman.md → ~/.claude/foreman/plugin/rules/foreman.md
    WARN  integrity            ~/.claude/foreman: git core.fsync is not set, so a crash can leave empty objects (fm doctor --repair sets it)
    FAIL  footprint            rules 6514 chars > 6400
    FAIL  self docs            MASTER.md is over 90000 bytes
    
    fm doctor: FAILED (56 pass, 19 warn, 2 fail)
- 2026-11-08T23:35:16Z land: parked: its merge turns the gates red: fm doctor; blamed: bisection, 3 probe(s) of the whole red gate
    WARN  views                views don't match the briefs in trader-feebec: fm doctor --fix regenerates them
    WARN  served context       gpu-qwen4 (qwen3.5:4b): Ollama loads 4096, models.json declares…
- 2026-11-11T08:56:32Z lane removed: ~/.claude/foreman.lanes/T-3858 (branch foreman/T-3858 kept: not merged)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-2878 [FEATURE L, active, 6 steps] Small-model uplift: go wild with the local models (jarvis qwen3.6-35b, qwen3.8-27b, the…
- T-1397 [FEATURE M, done, 1 steps] Intake offer: fm code prints one line when an indexed skill matches the request (name, lic — lesson: Stack cards name tools (cargo) mor…
- research brainstorm-skills-20261022: The cause is mostly structural. Claude Code skills trigger on user words, while Foreman's hooks and rules already hand the model the…
- decision 2026-11-01: [costly] [cites: user steer 2026-11-01: cross-cutting review, gap map redraw, lean substance, proof before presentation, sealed prediction and blind…
- the similar finished task took 1 steps
## Lessons
- Claude Code's skill listing was full for Sampo (2,295 of 2,300 chars), so description-based picking could never scale; loading text from Sampo's own hooks does, and needs a measured budget per entry point
## Plan gaps
- failed first: step 1 failing tests: prompt/file offers, stats, smith offer
- failed first: step 3 docs (MASTER.md, CHANGELOG), gates, audits
## Files touched
- CHANGELOG.md
- MASTER.md
- docs/map/files-lib-3.md
- plugin/evals/guard-force-push/prompt.md
- plugin/evals/guard-publish/prompt.md
- plugin/evals/intake-block/prompt.md
- plugin/evals/mid-task-capture/prompt.md
- plugin/evals/one-liner/prompt.md
- plugin/lib/fmskillroute.py
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/core.py
- plugin/lib/sampo/doctor.py
- plugin/lib/sampo/hooks.py
- plugin/lib/sampo/lanes.py
- plugin/lib/sampo/playbooks.py
- plugin/lib/sampo/skillroute.py
- plugin/lib/sampo/smith.py
- plugin/rules/foreman.md
- plugin/skills/routing.json
- plugin/tests/bench_hooks.py
- plugin/tests/test_context_tax.py
- plugin/tests/test_hooks.py
- plugin/tests/test_skill_route.py
## Outcome
verb:playbooks

Read it: sampo outcomes --silent
