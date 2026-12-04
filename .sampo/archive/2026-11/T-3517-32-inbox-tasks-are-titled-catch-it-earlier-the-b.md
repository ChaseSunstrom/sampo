---
id: T-3517
type: CLEAN
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-06T19:11:46Z
updated: 2026-11-09T09:55:47Z
base: afbe9beafb221f7fbfaa7fde819392fc2684ac0b
base_tree: 946b8d1a88a331784fd2f677f7129e5ab590ff7b
predict_minutes: 2
predict_attempts: 1
plan0_at: 2026-11-06T19:13:24Z
plan0_scope: []
lane_stop: merged 2026-11-09T03:46:11Z
lane_verified: db63128be8e2234df17abd8a6b8d2721bece3094
verified: ok
---
# 32 inbox tasks are titled 'Catch it earlier: the builder's own failing test before the…
## Raw request
> CLEAN: 32 inbox tasks are titled 'Catch it earlier: the builder's own failing test before the fix, then the lane review;…' (16 open, 5 from today) and 23 'Feature anticipation gap 3…' look alike: the source task id goes in the title and repeats of one rule merge into one task
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] an auto-captured task's title carries its source task id, and a capture repeating an open task of the same rule and source logs onto it instead of a new task — verify with `python3 plugin/tests/run.py test_inbox_more`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] source id in the title and merge repeats, test-first
## Resume here
## Docs impact
none: the diff changed cli.py, eco.py, rune.py and a test.
## Verification evidence
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_inbox_more` → exit 0 · Ran 38 tests in 116.1s (14 jobs, 16 at a time; slowest: Served.test_revive_from_the_page 5s, App 3s, Ticket 3s) / OK [ran] [tree dd731e550c2d] [world 2f1906870a] (2026-11-06T19:22:03Z)
- (audit self) `read the merged diff (db63128be): the close's catch-it-earlier follow-up is titled with its source id, and eco.open_rule finds an open brief of the same auto-captured rule (same source, the title equal once its ' (T-NNNN)' id is removed, first 70 chars) so a repeat logs 'again: …' onto it instead of filing another; capture_once uses the same join; score_steer passes its task id into the title; test_inbox_more covers a repeat joining and a different rule filing` → no issues: a title with no source id never joins (open_rule returns None); the join writes under the caller's lock in _task_finish; the joined log line is defanged and plain [tree 07c5735bbe23] (2026-11-09T09:34:39Z)
- (ac 1) `python3 plugin/tests/run.py test_inbox_more` → exit 0 · Ran 23 tests in 23.9s (6 jobs, 16 at a time; slowest: Served 4s, Swipe 2s, App 1s; cpu 10.1 s); 15 more green in the cache / OK [ran] [tree 8043ebc781c3] [world 3c28630d6b] (2026-11-09T09:55:21Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 0914c7d37)` → as recorded before the merge, after lane tip 0914c7d37 [tree 8043ebc781c3] (2026-11-09T09:55:21Z)
## Log
- 2026-11-06T19:11:46Z created
- 2026-11-06T19:12:37Z set tier=S
- 2026-11-06T19:12:38Z planned: it has criteria and steps
- 2026-11-06T19:12:42Z lane: ~/.claude/foreman.lanes/T-3517 on foreman/T-3517
- 2026-11-06T19:13:23Z focused
- 2026-11-06T19:13:24Z predicted from its closes: 2 min, 1 attempt(s)
- 2026-11-08T23:33:24Z left out of a merge train: its merge turns the gates red: fm doctor; blamed: bisection, 3 probe(s) of the whole red gate
    WARN  briefs               foreman-desktop-d33873: STATE.md differs from the briefs (fm tidy --apply regenerates it); foreman-improve-20260927-4cffe6: STATE.md differs from the briefs (fm tidy --apply regenerates it); gitter-588bc6: STATE.md differs from the briefs (fm tidy --apply regenerates it); jarvis-code-b7eb35: STATE.md differs from the briefs (fm tidy --apply regenerates it); jarvis-fa4d9b: STATE.md differs from the briefs (fm tidy --apply regenerates it); music-fndr-1bacd7: STATE.md differs from the briefs (fm tidy --apply regenerates it); nixie-40ed57: STATE.md differs from the briefs (fm tidy --apply regenerates it); six-to-four-7c1cc3: STATE.md differs from the briefs (fm tidy --apply regenerates it); six-to-four-print-9f6635: STATE.md differs from the briefs (fm tidy --apply regenerates it); trader-feebec: STATE.md differs from the briefs (fm tidy --apply regenerates it); volt-89d78b: STATE.md differs from the briefs (fm tidy --apply regenerates it)
    WARN  outcomes             3 shipped feature(s) never showed their outcome; oldest foreman-4a056f seed:skills (metric:skills_loaded, silent): sampo outcomes --silent
    WARN  views                views don't match the briefs in trader-feebec: fm doctor --fix regenerates them
    WARN  model pins           no answer from haiku (pinned in rune); sonnet (pinned in rune, louhi, steer); opus (pinned in rune); fable (pinned in rune, moons): update the pin or check the login
    WARN  proof worlds         541 done task(s) proved in a world that moved since: T-1344 (python changed); T-1476 (python changed); T-2068 (python changed); T-2261 (python changed); T-2334 (python changed) …; rerun their checks
    WARN  flaky tests          test_check_paths.CheckSkip.test_another_tasks_red_first_test_is_skipped_and_named 86% (6 of 7; python3 plugin/tests/run.py); test_close_gates.CloseGates.test_a_close_that_breaks_a_linked_test_is_refused 86% (6 of 7; python3 plugin/tests/run.py); test_check_paths.CheckSkip.test_a_red_test_in_this_tasks_scope_still_runs 80% (8 of 10; python3 plugin/tests/run.py)
    WARN  usage burn           context per reply averages 283k over 11852 replies → sessions compact late: your settings set a 400k compact window (Sampo leaves your choice alone); /compact long sessions at task boundaries; 132 sessions replied in the same hour → each one multiplies usage: fm drive off in the ones nobody watches, or fm run one queue headless; Opus subagents used 34% of the tokens → subagents on Sonnet or Haiku (model: in the agent's frontmatter, or Agent model=); weekly usage is on pace to run out 128 h before its reset → optional work already waits; fewer sessions, or the causes above; /usage names Claude Code's own causes, f applies them
    WARN  release age          479 unreleased CHANGELOG entries, 6 days since 1.2.51: fm release
    WARN  version skew         config-c6930b ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …); gitter-588bc6 ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …); trader-feebec ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …); volt-89d78b ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …) — restart their sessions on the new Sampo
    WARN  statusline           checking a worktree of the installed checkout: statusLine is '~/.claude/foreman/plugin/hooks/statusline'
    WARN  rules symlink        checking a worktree of the installed checkout: ~/.claude/rules/foreman.md → ~/.claude/foreman/plugin/rules/foreman.md
    WARN  integrity            ~/.claude/foreman: git core.fsync is not set, so a crash can leave empty objects (fm doctor --repair sets it)
    FAIL  hook latency         SessionStart p95 194.5ms > 150ms; PreToolUse:Bash p95 172.0ms > 150ms; PreToolUse:Bash:block p95 176.3ms > 150ms; PreToolUse:Bash:script p95 415.1ms > 350ms
    
    fm doctor: FAILED (58 pass, 18 warn, 1 fail)
- 2026-11-09T03:46:11Z merged foreman/T-3517 in merge train
- 2026-11-09T03:58:01Z verified: the full suite is green on 980336296, which contains db63128be
- 2026-11-09T09:55:37Z done
- 2026-11-09T09:55:43Z committed a47a4f15f (1 file)
- 2026-11-09T09:55:47Z lane removed: ~/.claude/foreman.lanes/T-3517
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-2774 [CLEAN M, done, 3 steps] Rune's anticipation gaps are consumed, not dropped: the next generation's predict action lists the last generation's missed steers, and s…
- T-2773 [FEATURE M, dropped, 0 steps] FEATURE: anticipation gap (#3): the user's steer wasn't among gen-4's sealed…
- T-2827 [FEATURE M, deferred, 0 steps] FEATURE: anticipation gap (#3): the user's steer wasn't among gen-4's sealed…
- decision 2026-10-31: [cites: user steer 2026-10-31: run the remaining independent missions in parallel lanes] Parallel Missions 5-8 (user steer 2026-10-31): fm lane refu…
- similar past tasks were M: consider --tier M
- the similar finished task took 3 steps
## Close fields
CHANGELOG: Auto-captured inbox tasks now carry their source task id in the title, and a capture that repeats an open task of the same rule and source logs onto it instead of adding another copy. (T-3517)
TITLE: Auto-captured tasks carry their source and repeats join (T-3517)
DOCS: none: the diff changed cli.py, eco.py, rune.py and a test.
## Files touched
- plugin/lib/sampo/eco.py
- plugin/tests/test_inbox_more.py
