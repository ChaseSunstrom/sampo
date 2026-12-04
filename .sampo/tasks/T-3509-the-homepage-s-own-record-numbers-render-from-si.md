---
id: T-3509
type: FIX
tier: S
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-06T19:06:04Z
updated: 2026-11-18T03:21:51Z
lane_branch: foreman/T-3509
base: 8b61cb1082cf8cdc9efee5ee9ef7869d024fc263
base_tree: cc5fffae3f8171d193ad5413161d55c2c5e43df5
predict_minutes: 4
predict_attempts: 1
plan0_at: 2026-11-06T19:09:12Z
plan0_scope: []
lane_stop: refused 2026-11-08T23:35:17Z
---
# The homepage's own-record numbers render from site/data/stats.json instead of static HTML frozen on 2 November
## Raw request
> The homepage's own-record numbers render from site/data/stats.json instead of static HTML frozen on 2 November
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] site build renders the own-record block (tasks, median check, Ward time, as-of date) from stats.json — verify with `python3 plugin/tests/run.py test_site_landing`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] render the block from stats.json, test-first
## Resume here
## Docs impact
## Verification evidence
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_site_landing test_site` → exit 0 · Ran 100 tests in 50.5s (35 jobs, 16 at a time; slowest: CardsPage 14s, Built 14s, Landing 12s) / OK [ran] [tree bcbf48e01d57] [world 2f1906870a] (2026-11-06T19:14:51Z)
## Log
- 2026-11-06T19:06:04Z created
- 2026-11-06T19:06:20Z lane: ~/.claude/foreman.lanes/T-3509 on foreman/T-3509
- 2026-11-06T19:09:11Z focused
- 2026-11-06T19:09:12Z predicted from its closes: 4 min, 1 attempt(s)
- 2026-11-08T22:50:22Z left out of a merge train: its merge turns the gates red: fm doctor; blamed: bisection, 3 probe(s) of the whole red gate
    WARN  briefs               config-c6930b: STATE.md differs from the briefs (fm tidy --apply regenerates it); foreman-desktop-d33873: STATE.md differs from the briefs (fm tidy --apply regenerates it); foreman-improve-20260927-4cffe6: STATE.md differs from the briefs (fm tidy --apply regenerates it); gitter-588bc6: STATE.md differs from the briefs (fm tidy --apply regenerates it); jarvis-code-b7eb35: STATE.md differs from the briefs (fm tidy --apply regenerates it); jarvis-fa4d9b: STATE.md differs from the briefs (fm tidy --apply regenerates it); music-fndr-1bacd7: STATE.md differs from the briefs (fm tidy --apply regenerates it); nixie-40ed57: STATE.md differs from the briefs (fm tidy --apply regenerates it); six-to-four-7c1cc3: STATE.md differs from the briefs (fm tidy --apply regenerates it); six-to-four-print-9f6635: STATE.md differs from the briefs (fm tidy --apply regenerates it); trader-feebec: STATE.md differs from the briefs (fm tidy --apply regenerates it); volt-89d78b: STATE.md differs from the briefs (fm tidy --apply regenerates it)
    WARN  outcomes             3 shipped feature(s) never showed their outcome; oldest foreman-4a056f seed:skills (metric:skills_loaded, silent): sampo outcomes --silent
    WARN  views                views don't match the briefs in trader-feebec: fm doctor --fix regenerates them
    WARN  model pins           no answer from haiku (pinned in rune); sonnet (pinned in rune, louhi, steer); opus (pinned in rune); fable (pinned in rune, moons): update the pin or check the login
    WARN  proof worlds         541 done task(s) proved in a world that moved since: T-1344 (python changed); T-1476 (python changed); T-2068 (python changed); T-2261 (python changed); T-2334 (python changed) …; rerun their checks
    WARN  flaky tests          test_check_paths.CheckSkip.test_another_tasks_red_first_test_is_skipped_and_named 86% (6 of 7; python3 plugin/tests/run.py); test_close_gates.CloseGates.test_a_close_that_breaks_a_linked_test_is_refused 86% (6 of 7; python3 plugin/tests/run.py); test_check_paths.CheckSkip.test_a_red_test_in_this_tasks_scope_still_runs 80% (8 of 10; python3 plugin/tests/run.py)
    WARN  usage burn           context per reply averages 285k over 11700 replies → sessions compact late: your settings set a 400k compact window (Sampo leaves your choice alone); /compact long sessions at task boundaries; 132 sessions replied in the same hour → each one multiplies usage: fm drive off in the ones nobody watches, or fm run one queue headless; Opus subagents used 34% of the tokens → subagents on Sonnet or Haiku (model: in the agent's frontmatter, or Agent model=); weekly usage is on pace to run out 129 h before its reset → optional work already waits; fewer sessions, or the causes above; /usage names Claude Code's own causes, f applies them
    WARN  release age          479 unreleased CHANGELOG entries, 6 days since 1.2.51: fm release
    WARN  version skew         config-c6930b ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …); gitter-588bc6 ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …); trader-feebec ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …); volt-89d78b ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …) — restart their sessions on the new Sampo
    WARN  statusline           checking a worktree of the installed checkout: statusLine is '~/.claude/foreman/plugin/hooks/statusline'
    WARN  rules symlink        checking a worktree of the installed checkout: ~/.claude/rules/foreman.md → ~/.claude/foreman/plugin/rules/foreman.md
    WARN  integrity            ~/.claude/foreman: git core.fsync is not set, so a crash can leave empty objects (fm doctor --repair sets it)
    FAIL  hook latency         SessionStart p95 180.3ms > 150ms
    
    fm doctor: FAILED (58 pass, 18 warn, 1 fail)
- 2026-11-08T23:35:17Z land: parked: its merge turns the gates red: fm doctor; blamed: bisection, 3 probe(s) of the whole red gate
    WARN  briefs               config-c6930b: STATE.md differs from the briefs (fm tidy --apply regenerates it); foreman-desktop-d33873: STATE.md differs from the briefs (fm tidy --apply regenerates it); f…
- 2026-11-18T03:21:15Z lane removed: ~/.claude/foreman.lanes/T-3509 (branch foreman/T-3509 kept: not merged)
- 2026-11-18T03:21:51Z dropped: superseded by T-4842: trunk's site/build.py fill_record builds the landing readings from stats.json (lane triage 2026-11-17; branch kept)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-2326 [FEATURE M, done, 3 steps] The website stays current: genesis publish refreshes the homepage stats daily, and the long-horizon card shows hidden checks passed — l…
- T-2957 [FEATURE M, done, 3 steps] Re-sync site/ to the converged illustrated forge (critique 7 converged: landing round 7, tower round 4): the redrawn eight stations as …
- T-2904 [CLEAN M, dropped, 1 steps] Keep 12's port scripts (port.py, annotate.py) in the repo under site/tools, writing…
- decision 2026-11-02: loop round 24: site/build.py, plugin.json, fmlib.py stay
- similar past tasks were M: consider --tier M
- similar finished tasks took 3–3 steps
## Close fields
CHANGELOG: The homepage's own-record numbers (tasks, median check, Ward time, as-of date) are now rendered from site/data/stats.json on each build instead of static HTML frozen on 2 November. (T-3509)
TITLE: Landing own-record block renders from stats.json (T-3509)
DOCS: none: the diff changed site/build.py and its test; no docs file.
