---
id: T-4014
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-08T23:56:53Z
updated: 2026-11-18T10:08:55Z
base: b3a6f450dbaf518f159e30396e09f61330310d82
base_tree: 0200ff70c8ef605015f89f1ee5e4dece548ea0ba
predict_minutes: 24
predict_attempts: 1
plan0_at: 2026-11-09T00:00:43Z
plan0_scope: []
lane_stop: merged 2026-11-18T10:02:07Z
lane_stop_tip: 85bab2cbd7844426189946f96564f19150fc26b4
lane_verified: cb4c2b7f6f33a1a94c0c4cd15411481cea70ab1b
verified: strong
---
# A task's close in a Python repo with no .gitignore reports 'Landed: not committed (1…
## Raw request
> A task's close in a Python repo with no .gitignore reports 'Landed: not committed (1 file uncommitted)' for __pycache__/*.pyc the tests wrote, and the agent tells the user it didn't look into it (seen in T-4008's demo recording): bytecode and other interpreter caches are never the task's work; leave them out of the uncommitted count and the commit
## Interpretation
Readings: (a) the Landed line counts an untracked build artefact the commit already leaves out (T-1320's ARTEFACT); (b) the commit itself should take the .pyc. (a) holds: the commit prints 'left out 1 build artefact(s)' and is right to; only _landed disagrees.
## Assumptions (confidence)
## Acceptance criteria
- [x] a close whose only leftover is an untracked __pycache__ .pyc ends 'Landed: committed SHA', a tracked file still counts — verify with `python3 plugin/tests/run.py test_execution.BoardClose`
## Non-goals
## Approach (options → choice → why)
Use what exists: _landed drops porcelain lines that are untracked (??) and match core.ARTEFACT, the same rule the commit uses, so a tracked .pyc still counts. Do less: no .gitignore seeding by Sampo (the user's repo; the demo seeds its own). Alternative rejected: filter ARTEFACT out of smap.changed for all callers (would hide a tracked artefact's change).
## Risks and rollback
## Execution prompt
## Steps
1. [x] failing test, then _landed skips untracked artefacts
## Resume here
## Docs impact
none: the Landed line's wording is unchanged; it only stops counting what the commit already leaves out
## Verification evidence
- `python3 plugin/tests/run.py test_execution.BoardClose.test_landed_leaves_out_an_untracked_pyc_as_the_commit_does` → ✗ exit 1 · Ran 1 tests in 307.0s (1 jobs, 4 at a time; slowest: BoardClose 1s; cpu 4.3 s) / FAILED (1 classes: test_execution.BoardClose) (start tree + this task's tests) [ran] [tree e494233961da] [world 3c28630d6b] (2026-11-09T00:11:35Z)
- `python3 plugin/tests/run.py test_execution.BoardClose.test_landed_leaves_out_an_untracked_pyc_as_the_commit_does` → exit 0 · Ran 1 tests in 314.4s (1 jobs, 4 at a time; slowest: BoardClose 1s; cpu 3.8 s) / OK [ran] [tree e494233961da] [world 3c28630d6b] (2026-11-09T00:11:35Z)
- (ac 1) `python3 plugin/tests/run.py test_execution.BoardClose` → exit 0 · Ran 15 tests in 360.8s (1 jobs, 4 at a time; slowest: BoardClose 7s; cpu 7.7 s) / OK [ran] [tree e494233961da] [world 3c28630d6b] (2026-11-09T00:18:04Z)
- (step 1) `python3 plugin/tests/run.py test_execution.BoardClose` → exit 0 · Ran 15 tests in 360.8s (1 jobs, 4 at a time; slowest: BoardClose 7s; cpu 7.7 s) / OK [ran] [tree e494233961da] [world 3c28630d6b] (2026-11-09T00:18:04Z)
- (audit self) `read _landed against the commit path's T-1320 rule: only untracked (??) porcelain lines matching core.ARTEFACT drop, so a tracked .pyc that changed still counts and an untracked source file still counts; a quoted porcelain path is unquoted before the match` → no findings [tree e494233961da] (2026-11-09T00:18:04Z)
- (step 1) `python3 plugin/tests/run.py test_execution.BoardClose` → exit 0 · Ran 0 tests in 1.0s (0 jobs, 4 at a time; slowest: ; cpu 0.9 s); 15 more green in the cache / OK [ran] [tree e494233961da] [world 3c28630d6b] (2026-11-09T00:29:24Z)
- (audit self) `read _landed against the commit's T-1320 rule and ran BoardClose` → only untracked (??) porcelain lines matching core.ARTEFACT drop: a tracked .pyc that changed and an untracked source file both still count; a quoted porcelain path is unquoted before the match; the commit at the close is unchanged [tree e494233961da] (2026-11-09T00:29:31Z)
- (audit intent) `reviewer compared _landed and ARTEFACT with the criteria` → only untracked artefacts are dropped; a tracked .pyc still counts [tree 6de497eeb88f] (2026-11-18T04:05:08Z)
- (audit adversary) `reviewer traced the filtered-dirty path` → an all-artefact change reads 'unknown', odd but not wrong [tree 6de497eeb88f] (2026-11-18T04:05:08Z)
- (audit maintainer) `clean merge` → ok [tree 6de497eeb88f] (2026-11-18T04:05:08Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 2a9c699c6)` → as recorded before the merge, after lane tip 2a9c699c6 [tree 4f8878c37e97] (2026-11-18T10:08:28Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 2a9c699c6)` → as recorded before the merge, after lane tip 2a9c699c6 [tree 4f8878c37e97] (2026-11-18T10:08:28Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 2a9c699c6)` → as recorded before the merge, after lane tip 2a9c699c6 [tree 4f8878c37e97] (2026-11-18T10:08:28Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 2a9c699c6)` → as recorded before the merge, after lane tip 2a9c699c6 [tree 4f8878c37e97] (2026-11-18T10:08:28Z)
## Log
- 2026-11-08T23:56:53Z created
- 2026-11-09T00:00:31Z planned: it has criteria and steps
- 2026-11-09T00:00:32Z lane: ~/.claude/foreman.lanes/T-4014 on foreman/T-4014
- 2026-11-09T00:00:43Z focused
- 2026-11-09T00:00:43Z predicted from its closes: 24 min, 1 attempt(s)
- 2026-11-09T00:01:10Z criterion 1 verify: `python3 -m unittest plugin.tests.test_execution -k landed` → `python3 plugin/tests/run.py test_execution.BoardClose`
- 2026-11-09T00:11:58Z scope: plugin/lib/sampo/cli.py (_landed) and plugin/tests/test_execution.py, the close's Landed line and its test
- 2026-11-09T02:54:43Z left out of a merge train: its merge turns the gates red: fm doctor; blamed: bisection, 3 probe(s) of the whole red gate
    WARN  outcomes             67 shipped feature(s) never showed their outcome; oldest foreman-4a056f T-1410 (verb:vetoes, silent): sampo outcomes --silent
    WARN  views                views don't match the briefs in jarvis-code-b7eb35, nixie-40ed57, six-to-four-7c1cc3, trader-feebec, volt-89d78b, 1 left out: fm doctor --fix regenerates them
    WARN  night timers         foreman-tick-foreman-4a056f last run failed (exit-code, exit 2) → journalctl --user -u foreman-tick-foreman-4a056f.service; tick can't watch CI: no watch yes for CI, the cached result only (fm night --stage --watch-ci, then your yes); tick can't watch issues: no watch yes for ChaseSunstrom/sampo's issues (fm night --stage --watch-issues ChaseSunstrom/sampo, then your yes)
    WARN  model pins           no answer from haiku (pinned in rune); sonnet (pinned in rune, louhi, steer); opus (pinned in rune); fable (pinned in rune, moons): update the pin or check the login
    WARN  proof worlds         541 done task(s) proved in a world that moved since: T-1344 (python changed); T-1476 (python changed); T-2068 (python changed); T-2261 (python changed); T-2334 (python changed) …; rerun their checks
    WARN  flaky tests          test_check_paths.CheckSkip.test_another_tasks_red_first_test_is_skipped_and_named 86% (6 of 7; python3 plugin/tests/run.py); test_close_gates.CloseGates.test_a_close_that_breaks_a_linked_test_is_refused 86% (6 of 7; python3 plugin/tests/run.py); test_check_paths.CheckSkip.test_a_red_test_in_this_tasks_scope_still_runs 80% (8 of 10; python3 plugin/tests/run.py)
    WARN  usage burn           context per reply averages 279k over 11917 replies → sessions compact late: your settings set a 400k compact window (Sampo leaves your choice alone); /compact long sessions at task boundaries; 132 sessions replied in the same hour → each one multiplies usage: fm drive off in the ones nobody watches, or fm run one queue headless; Opus subagents used 31% of the tokens → subagents on Sonnet or Haiku (model: in the agent's frontmatter, or Agent model=); weekly usage is on pace to run out 126 h before its reset → optional work already waits; fewer sessions, or the causes above; /usage names Claude Code's own causes, f applies them
    WARN  release age          483 unreleased CHANGELOG entries, 6 days since 1.2.51: fm release
    WARN  version skew         config-c6930b ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …); gitter-588bc6 ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …); trader-feebec ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …); volt-89d78b ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …) — restart their sessions on the new Sampo
    WARN  statusline           checking a worktree of the installed checkout: statusLine is '~/.claude/foreman/plugin/hooks/statusline'
    WARN  rules symlink        checking a worktree of the installed checkout: ~/.claude/rules/foreman.md → ~/.claude/foreman/plugin/rules/foreman.md
    WARN  integrity            ~/.claude/foreman: git core.fsync is not set, so a crash can leave empty objects (fm doctor --repair sets it)
    FAIL  hook latency         SessionStart p95 173.2ms > 150ms
    
    fm doctor: FAILED (58 pass, 19 warn, 1 fail)
- 2026-11-09T03:40:29Z left out of a merge train: its merge turns the gates red: claude plugin test mods/foreman-ui; blamed: bisection, 3 probe(s) of the whole red gate
    (pass) an empty panel says what it lacks once: in its picture, not again in its foot [306.59ms]
    (pass) off the terminal each panel is its words; a session starts on the page the store kept [435.57ms]
    
    tests/render-cost.test.tsx:
    (pass) render cost: the pane and the band on the busy view, median ms per mount (T-3701) [2638.81ms]
    (pass) render cost: the pane and the band on the golden view, median ms per mount (T-3701) [1699.35ms]
    
    tests/replay.test.tsx:
    (pass) replay: the pane draws from a recorded view with no live session (T-1534) [496.31ms]
    (pass) replay: a second run in a fresh world draws the same bytes (T-1534) [329.21ms]
    (pass) replay: the pane draws its golden frame, else tools/pane_replay.py golden --update (T-1670) [387.61ms]
    
     215 pass
     2 fail
    Ran 217 tests across 9 files. [73.09s]
- 2026-11-09T04:16:57Z land: parked: its merge turns the gates red: claude plugin test mods/foreman-ui; blamed: bisection, 3 probe(s) of the whole red gate
    (pass) an empty panel says what it lacks once: in its picture, not again in its foot [306.59ms]
    (pass) off the terminal each panel is its words; a session starts on the pag…
- 2026-11-18T03:25:24Z focused
- 2026-11-18T04:05:09Z check started on 2a9c699c6 (pid 1205185, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-4014.log)
- 2026-11-18T04:19:56Z check queued: 2 lane check(s) run at once in this project (T-4491); it starts when one ends
- 2026-11-18T10:02:07Z merged foreman/T-4014 in merge train
- 2026-11-18T10:07:40Z verified: the full suite is green on 598919ed6, which contains cb4c2b7f6
- 2026-11-18T10:08:43Z done
- 2026-11-18T10:08:51Z committed 299030953 (1 file)
- 2026-11-18T10:08:55Z lane removed: ~/.claude/foreman.lanes/T-4014
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4007 [FIX M, done, 3 steps] FIX!: a merge train's work is thrown away when the main checkout is dirty at its… — lesson: A step that writes a file must hand it to the s…
- research T-1441-review: Verdict: changes needed.** The main hole is that the "gitignored and identical to the checkout" rule reads attacker-writable ignore rules. I read…
- T-1169 [FEATURE M, done, 2 steps] At close, name files that were already dirty when the task was focused and that the task a — lesson: store lists as JSON, never in the …
- decision 2026-11-01: [cites: user steer 2026-11-01: decision on the cold-read rule: keep it, make it reliable (Haiku first, Sonnet decides on FAIL; a FAIL quotes the lin…
## Close fields
CHANGELOG: a close's Landed line no longer reports 'not committed' for an untracked build artefact (a test's __pycache__ .pyc) the commit already leaves out (T-4014).
## Files touched
- plugin/tests/test_execution.py
