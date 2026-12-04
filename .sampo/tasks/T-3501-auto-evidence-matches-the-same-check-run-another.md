---
id: T-3501
type: FEATURE
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-06T19:05:58Z
updated: 2026-11-18T10:07:39Z
base: b3a6f450dbaf518f159e30396e09f61330310d82
base_tree: 0200ff70c8ef605015f89f1ee5e4dece548ea0ba
predict_minutes: 2
predict_attempts: 1
plan0_at: 2026-11-06T19:08:18Z
plan0_scope: []
lane_stop: merged 2026-11-18T10:02:07Z
verified: strong
lane_verified: 3159236e37692aa5db444b1f77cc5eb65fa78207
---
# Auto-evidence matches the same check run another way: a cd, nice, timeout or env prefix, or a superset of the criterion's test modules
## Raw request
> Auto-evidence matches the same check run another way: a cd, nice, timeout or env prefix, or a superset of the criterion's test modules
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] a Bash run of a criterion's verify command with a cd, nice, timeout or env prefix, or a run.py run naming a superset of its test modules, records that criterion's evidence as an exact run does, and a run of fewer modules does not — verify with `python3 plugin/tests/run.py test_auto_evidence`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] normalize the run and match by module superset, test-first
## Resume here
## Docs impact
none beyond the docstrings
## Verification evidence
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_auto_evidence` → ✗ exit 1 · Ran 5 tests in 3.1s (1 jobs, 16 at a time; slowest: SameCheckRunAnotherWay 2s) / FAILED (1 classes: test_auto_evidence.SameCheckRunAnotherWay) [ran] [tree 2e0008f85077] [world 2f1906870a] (2026-11-06T19:12:14Z)
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_auto_evidence test_bookkeeping` → exit 0 · Ran 28 tests in 44.8s (28 jobs, 16 at a time; slowest: SessionTrailer 4s, CommitAfterFocus.test_a_file_another_task_edited_before_this_one_started_is_still_committed 4s, CommitOwnFiles.test_a_commit_w [ran] [tree 69e52a9e1ce6] [world 2f1906870a] (2026-11-06T19:20:10Z)
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_auto_evidence test_hooks.AutoEvidence` → exit 0 · Ran 10 tests in 8.7s (2 jobs, 16 at a time; slowest: SameCheckRunAnotherWay 8s, AutoEvidence 3s) / OK [ran] [tree 1db2a72148e9] [world 2f1906870a] (2026-11-06T19:26:55Z)
- `python3 plugin/tests/run.py test_auto_evidence` → exit 0 · Ran 8 tests in 10.2s (1 jobs, 8 at a time; slowest: SameCheckRunAnotherWay 5s; cpu 8.3 s) / OK [ran] [tree 5688adb58318] [world c30dcdb9a4] (2026-11-18T03:58:19Z)
- (audit intent) `reviewer read _auto_evidence and its tests` → cd, nice, timeout, env, NAME= prefixes and a module superset match; narrower runs do not [tree 5688adb58318] (2026-11-18T04:05:00Z)
- (audit adversary) `reviewer traced multi-line commands; fixed test-first in 4f7037ac0` → a second line made a superset whose exit was the last line's (false passing evidence); now a multi-line run matches only exactly; test added [tree 5688adb58318] (2026-11-18T04:05:00Z)
- (audit maintainer) `reviewer read the whole _auto_evidence against trunk` → T-0820, T-1256, T-3535, T-0149 behaviour kept [tree 5688adb58318] (2026-11-18T04:05:00Z)
- (ac 1) `python3 plugin/tests/run.py test_auto_evidence` → exit 0 · Ran 0 tests in 2.0s (0 jobs, 8 at a time; slowest: ; cpu 1.7 s); 8 more green in the cache / OK [ran] [tree 1c547a1bc13d] [world c30dcdb9a4] (2026-11-18T10:06:39Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 4f7037ac0)` → as recorded before the merge, after lane tip 4f7037ac0 [tree 1c547a1bc13d] (2026-11-18T10:06:39Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 4f7037ac0)` → as recorded before the merge, after lane tip 4f7037ac0 [tree 1c547a1bc13d] (2026-11-18T10:06:39Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 4f7037ac0)` → as recorded before the merge, after lane tip 4f7037ac0 [tree 1c547a1bc13d] (2026-11-18T10:06:39Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 4f7037ac0)` → as recorded before the merge, after lane tip 4f7037ac0 [tree 1c547a1bc13d] (2026-11-18T10:06:39Z)
## Log
- 2026-11-06T19:05:58Z created
- 2026-11-06T19:06:16Z lane: ~/.claude/foreman.lanes/T-3501 on foreman/T-3501
- 2026-11-06T19:08:17Z focused
- 2026-11-06T19:08:18Z predicted from its closes: 2 min, 1 attempt(s)
- 2026-11-08T05:33:45Z left out of a merge train: its merge turns the gates red: fm doctor; blamed: bisection, 3 probe(s) of the whole red gate
    WARN  footprint            descriptions chars 4237 -> 4345 (+2%) over the last ship (past 2% for chars, 15% for a hook's ms): cut as much elsewhere in the same unit; only a cut pays for growth
    WARN  unloaded skills      named in sessions, never loaded in 30 days: intake ×9; reword the description or retire it
    WARN  state size           foreman-4a056f 5737 MB (most in exam: 5015 MB; fm tidy --apply prunes graded exam runs' old work copies (14+ days, a newer run graded since)) > 200 MB: fm tidy --apply prunes and rolls the rest
    WARN  briefs               config-c6930b: STATE.md differs from the briefs (fm tidy --apply regenerates it); foreman-desktop-d33873: STATE.md differs from the briefs (fm tidy --apply regenerates it); foreman-improve-20260927-4cffe6: STATE.md differs from the briefs (fm tidy --apply regenerates it); gitter-588bc6: STATE.md differs from the briefs (fm tidy --apply regenerates it); jarvis-code-b7eb35: STATE.md differs from the briefs (fm tidy --apply regenerates it); jarvis-fa4d9b: STATE.md differs from the briefs (fm tidy --apply regenerates it); music-fndr-1bacd7: STATE.md differs from the briefs (fm tidy --apply regenerates it); nixie-40ed57: STATE.md differs from the briefs (fm tidy --apply regenerates it); six-to-four-7c1cc3: STATE.md differs from the briefs (fm tidy --apply regenerates it); six-to-four-print-9f6635: STATE.md differs from the briefs (fm tidy --apply regenerates it); trader-feebec: STATE.md differs from the briefs (fm tidy --apply regenerates it); volt-89d78b: STATE.md differs from the briefs (fm tidy --apply regenerates it)
    WARN  proof worlds         541 done task(s) proved in a world that moved since: T-1344 (python changed); T-1476 (python changed); T-2068 (python changed); T-2261 (python changed); T-2334 (python changed) …; rerun their checks
    WARN  flaky tests          test_check_paths.CheckSkip.test_another_tasks_red_first_test_is_skipped_and_named 86% (6 of 7; python3 plugin/tests/run.py); test_close_gates.CloseGates.test_a_close_that_breaks_a_linked_test_is_refused 86% (6 of 7; python3 plugin/tests/run.py); test_check_paths.CheckSkip.test_a_red_test_in_this_tasks_scope_still_runs 80% (8 of 10; python3 plugin/tests/run.py)
    WARN  usage burn           context per reply averages 368k over 8506 replies → sessions compact late: your settings set a 1.0M compact window (Sampo leaves your choice alone); /compact long sessions at task boundaries; 20 sessions replied in the same hour → each one multiplies usage: fm drive off in the ones nobody watches, or fm run one queue headless; Opus subagents used 38% of the tokens → subagents on Sonnet or Haiku (model: in the agent's frontmatter, or Agent model=); weekly usage is on pace to run out 125 h before its reset → optional work already waits; fewer sessions, or the causes above; /usage names Claude Code's own causes, f applies them
    WARN  release age          415 unreleased CHANGELOG entries, 5 days since 1.2.51: fm release
    WARN  version skew         config-c6930b ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …); gitter-588bc6 ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …); trader-feebec ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …); volt-89d78b ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …) — restart their sessions on the new Sampo
    WARN  statusline           checking a worktree of the installed checkout: statusLine is '~/.claude/foreman/plugin/hooks/statusline'
    WARN  rules symlink        checking a worktree of the installed checkout: ~/.claude/rules/foreman.md → ~/.claude/foreman/plugin/rules/foreman.md
    WARN  integrity            ~/.claude/foreman: git core.fsync is not set, so a crash can leave empty objects (fm doctor --repair sets it)
    FAIL  hook latency         SessionStart p95 232.4ms > 150ms
    
    fm doctor: FAILED (59 pass, 16 warn, 1 fail)
- 2026-11-08T06:09:33Z land: parked: its merge turns the gates red: fm doctor; blamed: bisection, 3 probe(s) of the whole red gate
    WARN  footprint            descriptions chars 4237 -> 4345 (+2%) over the last ship (past 2% for chars, 15% for a hook's ms): cut as much elsewhere in the same unit; only a cut pays for growth
    WARN…
- 2026-11-18T03:23:26Z focused
- 2026-11-18T03:57:41Z focused
- 2026-11-18T04:05:01Z check started on 4f7037ac0 (pid 1200861, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-3501.log)
- 2026-11-18T04:19:47Z check queued: 2 lane check(s) run at once in this project (T-4491); it starts when one ends
- 2026-11-18T10:02:07Z merged foreman/T-3501 in merge train
- 2026-11-18T10:06:54Z done
- 2026-11-18T10:07:00Z committed 908c7a144 (1 file)
- 2026-11-18T10:07:03Z lane removed: ~/.claude/foreman.lanes/T-3501
- 2026-11-18T10:07:39Z verified: the full suite is green on 598919ed6, which contains 3159236e3
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-2606 [FIX S, done, 2 steps] A criterion whose every recorded run matched no test can have its verify command edited: a command that measured nothing weakens no check —…
- T-1937 [SECURITY M, blocked, 2 steps] Guard reads wrapper flags by each wrapper's own table: command -p, time -p, setsid -c, exec -a, stdbuf -o L and time -o hid rm -rf ~
- research T-0270-review-1: Verdict: changes needed.** The new code has one regression and several ways around it. I read the code only. I could not run commands, so every…
- decision 2026-09-27: Recursion bound for T-0063: after R5, one more round (R6: auto-evidence from Bash results matching a criterion's verify command) from the existing R…
## Close fields
CHANGELOG: Auto-evidence matches the same check run another way (a cd, nice, timeout or env prefix, or a superset of the criterion's test modules), and a run that cds into a lane goes to that lane's task (T-3501).
TITLE: Auto-evidence matches the same check run another way (T-3501)
DOCS: none beyond the docstrings
## Files touched
- plugin/tests/test_auto_evidence.py
