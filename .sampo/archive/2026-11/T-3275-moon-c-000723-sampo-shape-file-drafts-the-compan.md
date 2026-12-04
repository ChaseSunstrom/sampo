---
id: T-3275
type: FEATURE
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/shape.py, plugin/tests/test_shape.py, plugin/lib/sampo/cli.py, CHANGELOG.md, plugin/lib/fmshape.py, MASTER.md, docs/map/files-lib-3.md]
depends_on: []
source: user
created: 2026-11-06T02:27:51Z
updated: 2026-11-09T17:16:08Z
builder_model: haiku
base: 8cd5af0a94651daef7f7637b85310fb352867f9c
base_tree: cb2ac1283a5c3f6e91c35b1b14b91224be0db6e2
predict_minutes: 4
predict_attempts: 1
plan0_at: 2026-11-06T02:28:33Z
plan0_scope: [plugin/lib/sampo/shape.py, plugin/tests/test_shape.py, plugin/lib/sampo/cli.py, CHANGELOG.md]
recoveries: [red_after_merge@2026-11-08T15:06:11Z]
builder_returned: 2026-11-08T15:16:30Z
lane_stop: merged 2026-11-08T17:48:11Z
lane_verified: ba0d43dec7c686cf1743798c39f288a174b24a56
verified: ok
unproven: [docs]
---
# Moon C-000723: sampo shape FILE drafts the companions a new file is owed (test, alias, MASTER line) learned from how past files were added
## Raw request
> Moon C-000723: sampo shape FILE drafts the companions a new file is owed (test, alias, MASTER line) learned from how past files were added
## Interpretation
Reading 1 (chosen): given a new or partly written file, learn from git history which companions earlier same-shaped files were added with (test module, plugin/lib fm alias, MASTER.md line) and print drafted stubs. Reading 2 (ruled out): extend loop.lag/map.drift to draft stubs; they answer 'which existing files are owed an update' in aggregate (map.py:158, loop.py:59) and have no notion of a new file's stem, so templated companions need their own module. Partial: drift/_co_change exist; this adds the per-new-file stem templating and drafts.
## Assumptions (confidence)
## Acceptance criteria
- [x] shape.owed(root, new_file) returns companions learned from past add-commits of same-shaped files, with stem templates (tests/test_<stem>.py) and a count/share per companion, on a fixture repo — verify with `python3 plugin/tests/run.py test_shape`
- [x] shape.draft() returns a stub for each templated companion that is missing (copied from the newest existing sibling with the stem swapped) and the last-added-line format for shared append files (MASTER.md, CHANGELOG.md); nothing is written without --write — verify with `python3 plugin/tests/run.py test_shape`
- [x] sampo shape plugin/lib/sampo/x.py runs via the CLI and prints one line per owed file, and says nothing owed when history gives no pattern — verify with `python3 plugin/tests/run.py test_shape`
## Non-goals
## Approach (options → choice → why)
1. New module shape.py: scan git log --diff-filter=A for files in the same directory and extension, find co-added files, generalise their names by replacing the stem with a placeholder, keep templates seen in at least 3 commits and 50 percent of them. Likely outcome: finds test and alias files with no hardcoded list; no big-file collision.
2. Extend map.drift to take a file argument. Likely outcome: reuses code but map.py is shared and drift is aggregate, so the stem logic bloats it.
3. Hardcode a table of owed files per folder. fails if: a new convention appears, and the user rejected hardcoded lists.
4. Do less: only report owed templates, no stubs. Likely outcome: cheap but leaves the writing to the user, which is the moon's point.

Choice 1 (85%): own module learned from add-commits, stubs drafted read-only unless --write. Captured: none.
## Risks and rollback
Blast radius (sampo graph blast): co-changes MASTER.md, plugin/lib/fmcli.py, plugin/lib/fmgenesis.py, plugin/tests/test_genesis.py, plugin/lib/fmcore.py; past FIXes T-1303, T-1468, T-1473, T-1485, T-1521.
## Execution prompt
## Steps
1. [x] Failing test: fixture git repo where 4 past commits each add src/NAME.py with tests/test_NAME.py and a MASTER.md line; assert owed + draft for a new src/foo.py
2. [x] Implement plugin/lib/sampo/shape.py: owed(), draft(), cmd_shape (reuse map._git / map._co_change style git log)
3. [x] Register verb 'shape' in cli.py via lazy(), run test_shape and test_map
## Resume here
<!-- auto -->
- 2026-11-06T04:40:42Z step 1/3: Failing test: fixture git repo where 4 past commits each add src/NAME.py with tests/test_NAME.py and a MASTER.md line; assert owed + draft for a new src/foo.py
- git: worktree-agent-a2289859d06ade9df; 6 uncommitted: MASTER.md, docs/map/files-lib-3.md, plugin/lib/sampo/cli.py, plugin/lib/fmshape.py, plugin/lib/sampo/shape.py, plugin/tests/test_shape.py
- touched since last checkpoint: plugin/tests/test_shape.py, plugin/lib/sampo/shape.py, docs/map/files-lib-3.md
## Docs impact
MASTER.md and docs/map/files-lib-3.md name sampo shape
## Verification evidence
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_shape` → ✗ exit 1 (never ran: no tests ran) · Ran 1 tests in 2.3s (2 jobs, 16 at a time; slowest: Format 0s, loader._FailedTest 0s) / FAILED (1 classes: unittest.loader._FailedTest) (ran] (tree 4b92a706460f] (world 2f1906870a] (2026-11-06T02:31:08Z)
- (step 2) `nice -n 10 python3 plugin/tests/run.py -k test_owed_learns -k test_no_same_shaped -k test_draft_copies -k test_a_stem_that test_shape` → exit 0 · Ran 4 tests in 20.7s (4 jobs, 16 at a time; slowest: Shape.test_no_same_shaped_history_owes_nothing 6s, Shape.test_a_stem_that_is_not_a_plain_name_owes_nothing_and_writes_nothing 4s, Shape.test_draft_ (ran] (tree 9c132af4ae59] (world 2f1906870a] (2026-11-06T02:36:49Z)
- (step 3) `nice -n 10 python3 plugin/tests/run.py test_shape test_map test_docs test_rename_scan` → exit 0 · Ran 143 tests in 93.1s (119 jobs, 16 at a time; slowest: RenameScan.test_no_fm_only_command_regex 51s, Fences.test_fm_new_lists_copies_and_never_overwrites 50s, Fences.test_the_documented_runnable_fen (ran] (tree dccdc26dc845] (world 2f1906870a] (2026-11-06T02:45:25Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_ambient test_board_export test_bookkeeping test_bus test_cli test_code test_design_tokens test_design_works test_docs test_docsdrift test_doctor test_exam test_find test_genesis test_goal test_hooks test_inbox_spec test_kalevala test_left_out test_library test_louhi_models test_mcp test_mint test_models test_moons_scale test_parallel test_proof test_rename_scan test_scaffold test_self_aware test_session_fixes test_shape test_showpieces test_site_build test_small_cards test_snapshots test_ui_signals test_verify_alias && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → ✗ exit 1 · Ran 2383 tests in 1101.9s (808 jobs, 16 at a time; slowest: LeanKindGateHookDelay 484s, LeanKindGateSessionLine 464s, LeanKindGateGuardAllow 453s) / FAILED (2 classes: test_hooks.NoTaskGateRefusals, t (ran] (tree dccdc26dc845] (world 2f1906870a] (2026-11-06T03:03:58Z)
- (step 2) `PYTHON_CPU_COUNT=2 nice -n 10 python3 plugin/tests/run.py test_shape` → exit 0 · Ran 13 tests in 29.0s (13 jobs, 2 at a time; slowest: Shape.test_an_absolute_path_names_the_same_file_as_a_repo_relative_one 9s, Shape.test_the_cli_prints_one_line_per_owed_file_and_says_nothing_owed_ (ran] (tree 4f613b8485c3] (world 2f1906870a] (2026-11-06T04:35:43Z)
- (step 3) `PYTHON_CPU_COUNT=2 nice -n 10 python3 plugin/tests/run.py test_shape test_map test_docs test_rename_scan` → exit 0 · Ran 148 tests in 291.5s (112 jobs, 2 at a time; slowest: RenameScan.test_no_fm_only_command_regex 24s, Fences.test_fm_new_lists_copies_and_never_overwrites 23s, Fences.test_the_documented_runnable_fen (ran] (tree 83b10aebe071] (world 2f1906870a] (2026-11-06T04:40:39Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_ambient test_board_export test_bookkeeping test_bus test_cli test_code test_design_tokens test_design_works test_docs test_docsdrift test_doctor test_exam test_find test_genesis test_goal test_hooks test_inbox_spec test_kalevala test_left_out test_library test_louhi_models test_mcp test_mint test_models test_moons_scale test_parallel test_proof test_rename_scan test_scaffold test_self_aware test_session_fixes test_shape test_showpieces test_site_build test_small_cards test_snapshots test_ui_signals test_verify_alias && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → ✗ exit 1 · Ran 2389 tests in 2255.0s (1426 jobs, 2 at a time; slowest: LeanKindGateHookDelay 465s, LeanKindGateGuardAllow 442s, LeanKindGateSessionLine 95s) / FAILED (1 classes: test_doctor.Checks) (ran] (tree 83b10aebe071] (world 2f1906870a] (2026-11-06T06:41:06Z)
- (step 3) `PYTHON_CPU_COUNT=2 nice -n 10 python3 plugin/tests/run.py test_shape` → exit 0 · Ran 13 tests in 3.9s (3 jobs, 2 at a time; slowest: Shape 3s, SharedLines 1s, Format 0s) / OK (ran] (tree 83b10aebe071] (world 2f1906870a] (2026-11-06T06:43:20Z)
- (step 1) `python3 plugin/tests/run.py test_shape` → exit 0 · Ran 1 tests in 1.5s (1 jobs, 16 at a time; slowest: Format 0s; cpu 1.3 s); 12 more green in the cache / OK [ran] [tree 592361283a02] [world 3c28630d6b] (2026-11-08T15:07:07Z)
- (step 2) `python3 plugin/tests/run.py test_shape` → exit 0 · Ran 1 tests in 1.4s (1 jobs, 16 at a time; slowest: Format 0s; cpu 1.2 s); 12 more green in the cache / OK [ran] [tree 592361283a02] [world 3c28630d6b] (2026-11-08T15:07:09Z)
- (step 3) `python3 plugin/tests/run.py test_map` → exit 0 · Ran 1 tests in 75.7s (1 jobs, 16 at a time; slowest: RoundG 0s; cpu 2.4 s); 10 more green in the cache / OK [ran] [tree 592361283a02] [world 3c28630d6b] (2026-11-08T15:08:26Z)
- (audit intent) `read git diff ba0d43dec^1 ba0d43dec (shape.py 232 lines, cli.py verb, fmshape.py shim, test_shape.py 134, MASTER and files-lib-3 rows): owed/draft/cmd_shape match the three criteria; sampo shape --help works` → verified: criteria met [tree 5c36e2e359fd] (2026-11-08T17:57:41Z)
- (audit edge) `read shape.py _commits/_rel/_learn/draft: git failure returns None (unknown, not 'nothing owed'); stub never overwrites (open mode x, FileExistsError -> exists); sibling files are subjects not companions; path outside the repo or through a symlink gives 'outside'; control chars in history text printed as ?` → clean: no wrong-result path found [tree 5c36e2e359fd] (2026-11-08T17:57:41Z)
- (audit adversary) `tried a FILE outside the repo, a symlinked companion path and a history path/message with escape codes against shape.draft/_rel/_inside/plain: realpath containment check precedes any read or write, writes only with --write and only a new file, git called via the argv-list helper with no shell` → clean: held [tree 5c36e2e359fd] (2026-11-08T17:57:42Z)
- (ac 1) `python3 plugin/tests/run.py test_shape` → exit 0 · Ran 0 tests in 2.4s (0 jobs, 16 at a time; slowest: ; cpu 1.8 s); 27 more green in the cache / OK [ran] [tree 158353ff858e] [world 3c28630d6b] (2026-11-09T15:29:14Z)
- (ac 2) `python3 plugin/tests/run.py test_shape` → exit 0 · Ran 0 tests in 2.4s (0 jobs, 16 at a time; slowest: ; cpu 1.8 s); 27 more green in the cache / OK [ran] [tree 158353ff858e] [world 3c28630d6b] (2026-11-09T15:29:14Z)
- (ac 3) `python3 plugin/tests/run.py test_shape` → exit 0 · Ran 0 tests in 2.4s (0 jobs, 16 at a time; slowest: ; cpu 1.8 s); 27 more green in the cache / OK [ran] [tree 158353ff858e] [world 3c28630d6b] (2026-11-09T15:29:14Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 35526687d)` → as recorded before the merge, after lane tip 35526687d [tree 158353ff858e] (2026-11-09T15:29:14Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 35526687d)` → as recorded before the merge, after lane tip 35526687d [tree 158353ff858e] (2026-11-09T15:29:14Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 35526687d)` → as recorded before the merge, after lane tip 35526687d [tree 158353ff858e] (2026-11-09T15:29:14Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 35526687d)` → as recorded before the merge, after lane tip 35526687d [tree 4bf88a3e6740] (2026-11-09T17:11:16Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 35526687d)` → as recorded before the merge, after lane tip 35526687d [tree 4bf88a3e6740] (2026-11-09T17:11:16Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 35526687d)` → as recorded before the merge, after lane tip 35526687d [tree 4bf88a3e6740] (2026-11-09T17:11:16Z)
## Log
- 2026-11-06T02:27:51Z created
- 2026-11-06T02:27:59Z set scope=['plugin/lib/sampo/shape.py', 'plugin/tests/test_shape.py', 'plugin/lib/sampo/cli.py', 'CHANGELOG.md']
- 2026-11-06T02:28:00Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-3275.builder.md
- 2026-11-06T02:28:32Z focused
- 2026-11-06T02:28:33Z predicted from its closes: 4 min, 1 attempt(s)
- 2026-11-06T02:35:06Z scope: plugin/lib/fmshape.py added: the fm shim every new plugin/lib module needs (standing rule, brief)
- 2026-11-06T02:37:53Z scope: MASTER.md bullet and docs/map/files-lib-3.md entry added: the new plugin/lib module's docs line (standing rule, brief)
- 2026-11-06T04:39:18Z scope widened to docs/map/files-lib-3.md: the fmshape entry describes the review's pure-append and adapt rules (review fixes 1-3)
- 2026-11-08T04:54:31Z left out of a merge train: its merge turns the gates red: fm doctor; blamed: bisection, 3 probe(s) of the whole red gate
    WARN  unloaded skills      named in sessions, never loaded in 30 days: intake ×9; reword the description or retire it
    WARN  state size           foreman-4a056f 5737 MB (most in exam: 5015 MB; fm tidy --apply prunes graded exam runs' old work copies (14+ days, a newer run graded since)) > 200 MB: fm tidy --apply prunes and rolls the rest
    WARN  briefs               config-c6930b: STATE.md differs from the briefs (fm tidy --apply regenerates it); foreman-4a056f: STATE.md differs from the briefs (fm tidy --apply regenerates it); foreman-desktop-d33873: STATE.md differs from the briefs (fm tidy --apply regenerates it); foreman-improve-20260927-4cffe6: STATE.md differs from the briefs (fm tidy --apply regenerates it); gitter-588bc6: STATE.md differs from the briefs (fm tidy --apply regenerates it); jarvis-code-b7eb35: STATE.md differs from the briefs (fm tidy --apply regenerates it); jarvis-fa4d9b: STATE.md differs from the briefs (fm tidy --apply regenerates it); music-fndr-1bacd7: STATE.md differs from the briefs (fm tidy --apply regenerates it); nixie-40ed57: STATE.md differs from the briefs (fm tidy --apply regenerates it); six-to-four-7c1cc3: STATE.md differs from the briefs (fm tidy --apply regenerates it); six-to-four-print-9f6635: STATE.md differs from the briefs (fm tidy --apply regenerates it); trader-feebec: STATE.md differs from the briefs (fm tidy --apply regenerates it); volt-89d78b: STATE.md differs from the briefs (fm tidy --apply regenerates it)
    WARN  views                views don't match the briefs in foreman-4a056f: fm doctor --fix regenerates them
    WARN  proof worlds         541 done task(s) proved in a world that moved since: T-1344 (python changed); T-1476 (python changed); T-2068 (python changed); T-2261 (python changed); T-2334 (python changed) …; rerun their checks
    WARN  flaky tests          test_check_paths.CheckSkip.test_another_tasks_red_first_test_is_skipped_and_named 86% (6 of 7; python3 plugin/tests/run.py); test_close_gates.CloseGates.test_a_close_that_breaks_a_linked_test_is_refused 86% (6 of 7; python3 plugin/tests/run.py); test_check_paths.CheckSkip.test_a_red_test_in_this_tasks_scope_still_runs 80% (8 of 10; python3 plugin/tests/run.py)
    WARN  usage burn           context per reply averages 377k over 8041 replies → sessions compact late: your settings set a 1.0M compact window (Sampo leaves your choice alone); /compact long sessions at task boundaries; 20 sessions replied in the same hour → each one multiplies usage: fm drive off in the ones nobody watches, or fm run one queue headless; Opus subagents used 39% of the tokens → subagents on Sonnet or Haiku (model: in the agent's frontmatter, or Agent model=); weekly usage is on pace to run out 120 h before its reset → optional work already waits; fewer sessions, or the causes above; /usage names Claude Code's own causes, f applies them
    WARN  release age          415 unreleased CHANGELOG entries, 5 days since 1.2.51: fm release
    WARN  version skew         config-c6930b ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …); gitter-588bc6 ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …); trader-feebec ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …); volt-89d78b ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …) — restart their sessions on the new Sampo
    WARN  statusline           checking a worktree of the installed checkout: statusLine is '~/.claude/foreman/plugin/hooks/statusline'
    WARN  rules symlink        checking a worktree of the installed checkout: ~/.claude/rules/foreman.md → ~/.claude/foreman/plugin/rules/foreman.md
    WARN  integrity            ~/.claude/foreman: git core.fsync is not set, so a crash can leave empty objects (fm doctor --repair sets it)
    FAIL  hook latency         SessionStart p95 199.2ms > 150ms
    
    fm doctor: FAILED (58 pass, 17 warn, 1 fail)
- 2026-11-08T06:09:33Z land: parked: its merge turns the gates red: fm doctor; blamed: bisection, 3 probe(s) of the whole red gate
    WARN  unloaded skills      named in sessions, never loaded in 30 days: intake ×9; reword the description or retire it
    WARN  state size           foreman-4a056f 5737 MB (most in exam: 5015 MB; fm ti…
- 2026-11-08T15:06:11Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-a2289859d06ade9df removed, work kept on worktree-agent-a2289859d06ade9df — recovery 1 of 2: red after merge
- 2026-11-08T15:06:12Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-3275.builder.md
- 2026-11-08T15:06:35Z focused
- 2026-11-08T17:48:11Z merged worktree-agent-a20a0a4c76f748a05 in merge train
- 2026-11-08T17:54:24Z verified: the full suite is green on ba0d43dec, which contains ba0d43dec
- 2026-11-08T17:57:42Z close-prep: fresh intent, edge, adversary audits; evidence for steps 1-3 and close fields already present; sampo shape exists
- 2026-11-08T20:19:38Z land: close refused: T-3275 not finished, nothing ran:; edited outside scope [plugin/lib/sampo/shape.py, plugin/tests/test_shape.py, plugin/lib/sampo/cli.py, CHANGELOG.md]: plugin/lib/fmshape.py, MASTER.md, docs/map/files-lib-3.md, plugin/hooks/statusline, plugin/lib/sampo/ambient.py, plugin/lib/sampo/budget.py, plugin/native/crates/sampo-fast/src/main.rs, plugin/tests/test_ambient.py, 14 left out; widen it (sampo ta… @ 69484408c202 35526687d
- 2026-11-09T02:56:24Z land: close refused: T-3275 not finished, nothing ran:; edited outside scope [plugin/lib/sampo/shape.py, plugin/tests/test_shape.py, plugin/lib/sampo/cli.py, CHANGELOG.md]: plugin/lib/fmshape.py, MASTER.md, docs/map/files-lib-3.md, plugin/hooks/statusline, plugin/lib/sampo/ambient.py, plugin/lib/sampo/budget.py, plugin/native/crates/sampo-fast/src/main.rs, plugin/tests/test_ambient.py, 13 left out; widen it (sampo ta… @ 69484408c202 35526687d
- 2026-11-09T09:08:59Z land: close refused: T-3275 not finished, nothing ran:; edited outside scope [plugin/lib/sampo/shape.py, plugin/tests/test_shape.py, plugin/lib/sampo/cli.py, CHANGELOG.md]: plugin/lib/fmshape.py, MASTER.md, docs/map/files-lib-3.md; widen it (sampo task set T-3275 scope=…) or say why after your last edit of docs/map/files-lib-3.md (sampo task log T-3275 "scope: <why>"; a reason logged before an edit doesn't cover it);… @ 69484408c202 35526687d
- 2026-11-09T09:36:57Z set scope=['plugin/lib/sampo/shape.py', 'plugin/tests/test_shape.py', 'plugin/lib/sampo/cli.py', 'CHANGELOG.md', 'plugin/lib/fmshape.py', 'MASTER.md', 'docs/map/files-lib-3.md']
- 2026-11-09T09:36:57Z scope: a new module's companions: its fm-name alias shim, its MASTER.md index line and docs/map entry
- 2026-11-09T15:14:32Z set scope=['plugin/lib/sampo/shape.py', 'plugin/tests/test_shape.py', 'plugin/lib/sampo/cli.py', 'CHANGELOG.md', 'plugin/lib/fmshape.py', 'MASTER.md', 'docs/map/files-lib-3.md']
- 2026-11-09T15:14:32Z scope: companions the new module is owed (its fm alias, its MASTER.md line, its docs/map page; sampo shape lists them), added with it
- 2026-11-09T15:41:28Z land: close refused: T-3275 not finished: the tests linked to its changes timed out (python3 plugin/tests/run.py test_affected_hubs test_affected_rules test_affected_symbols test_agents test_ambient test_anergy test_approve_reads test_audit test_audit_run test_autonomy_user test_backlog test_backtest test_bash_touch test_batch test_batch_edit test_bench test_bench_family test_bench_hooks test_bench_tbench test_bench_… @ ed2a2bb30956 35526687d
- 2026-11-09T17:16:02Z done
- 2026-11-09T17:16:05Z committed db2f6bf83 (1 file)
- 2026-11-09T17:16:08Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a20a0a4c76f748a05
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-2766 [FEATURE M, done, 3 steps] sampo's verbs, SAMPO_* env and the Sampo-Task trailer (T-2742 step 2): smith, rune, moons, louhi, underworld and ward run silently as t…
- T-2742 [FEATURE L, done, 9 steps] Rename Foreman to Sampo (SAMPO.md): sampo CLI, Smith, Rune, Moons, Louhi, Underworld and Ward, with every old name kept as an alias; a …
- T-2915 [FEATURE M, done, 4 steps] MASTER.md opens whole in one Read: each over-long section moves to docs/map shards, MASTER.md keeps a one-line-per-entry index with lin…
- decision 2026-11-05: Recommendation: keep the notes as the cold read for these files; the fm*.py aliases point at plugin/lib/sampo, so a session reading them should open…
- likely tests for the scope: mods/foreman-ui/tests/foreman-ui.test.tsx, plugin/tests/test_cli.py, plugin/tests/test_mint.py, plugin/tests/test_rename_scan.py, plugin/tests/test_verify_alias.py
## Preflight
Changed in scope since this was planned (2026-11-06): CHANGELOG.md, plugin/lib/sampo/cli.py; re-ground the plan against them before editing
## Close fields
CHANGELOG: sampo shape FILE drafts the companions a new file is owed (its test file, its fm alias, its MASTER.md line), learned from how past files were added in git history; it reads only pure appends, says when a companion is adapted or outside the repo, and prints control characters plainly. (T-3275)
TITLE: sampo shape drafts a new file's companions from history (T-3275)
LESSON: Learn conventions from the repo's own history of additions, not a hardcoded list, and only from clean examples (pure appends).
NUMBERS: none: a new verb
DOCS: MASTER.md and docs/map/files-lib-3.md name sampo shape
## Measurements
none: a new verb
## Lessons
- Learn conventions from the repo's own history of additions, not a hardcoded list, and only from clean examples (pure appends).
## Files touched
- plugin/tests/test_shape.py
- plugin/lib/sampo/shape.py
- plugin/lib/fmshape.py
- plugin/lib/sampo/cli.py
- MASTER.md
- docs/map/files-lib-3.md
