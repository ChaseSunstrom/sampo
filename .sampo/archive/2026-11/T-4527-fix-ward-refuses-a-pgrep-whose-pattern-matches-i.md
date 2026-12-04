---
id: T-4527
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-12T22:45:18Z
updated: 2026-11-14T01:03:20Z
builder_model: haiku
base: 108dca46816535112ecc193888247ac3954852f4
base_tree: df84b596fe994a8372750371e344a0384c8aae77
predict_minutes: 35
predict_attempts: 1
plan0_at: 2026-11-12T23:31:36Z
plan0_scope: []
builder_returned: 2026-11-12T23:44:13Z
lane_stop: merged 2026-11-13T04:38:44Z
lane_verified: 4932fd85da511f9615e02e43a9a4f236c14788a2
verified: strong
unproven: [docs]
---
# FIX: Ward refuses a pgrep whose pattern matches its own command, but not the same trap…
## Raw request
> FIX: Ward refuses a pgrep whose pattern matches its own command, but not the same trap written as ps piped to grep inside a script the command writes and starts: JARVIS 2026-11-12, a background wait looped on ps -eo args piped to grep for a script name that its own launcher's command text held, and never ended (2.4 h). Flag a wait loop whose process-list pattern occurs in the launching command's own text, and say how to write it (wait on the pid, or on a file the job writes)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] a Bash command that writes or runs a wait loop on a process listing (ps piped to grep, or pgrep -f) whose pattern also occurs in the command's own text gets one advisory line before it runs: the wait can match its own launcher and never end, wait on the job's pid or on a file it writes instead; a bracketed pattern, a pid wait and a loop on another name get nothing — verify with `python3 plugin/tests/run.py test_self_match_wait`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] failing tests in plugin/tests/test_self_match_wait.py with the JARVIS shape (a script body in a heredoc or Write holding: while ps -eo args piped to grep for NAME; do sleep; done, and later a line that runs NAME) and the quiet cases; find where Ward already refuses a pgrep that matches its own command and reuse that detector; this one is advisory context (PreToolUse additionalContext), not a refusal, since the loop may be right when the name is someone else's process
## Resume here
<!-- auto -->
- 2026-11-12T23:39:27Z step 1/1: failing tests in plugin/tests/test_self_match_wait.py with the JARVIS shape (a script body in a heredoc or Write holding: while ps -eo args piped to grep for NAME; do sleep; done, and later a line that runs NAME) and the quiet cases; find where Ward already refuses a pgrep that matches its own command and reuse that detector; this one is advisory context (PreToolUse additionalContext), not a refusal, since the loop may be right when the name is someone else's process
- git: worktree-agent-abb15211be6b6f7e6; 3 uncommitted: docs/map/ops-2.md, plugin/lib/sampo/hooks.py, plugin/tests/test_self_match_wait.py
- touched since last checkpoint: docs/map/ops-2.md, plugin/lib/sampo/hooks.py, plugin/tests/test_self_match_wait.py
## Docs impact
docs/map/ops-2.md
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_self_match_wait 2>&1 | tail -n 15` → ✗ exit 1 · Ran 4 tests in 8.3s (2 jobs, 8 at a time; slowest: SelfMatchWaitHook 1s, SelfMatchWaitNote 0s; cpu 4.0 s) / FAILED (2 classes: test_self_match_wait.SelfMatchWaitNote, test_self_match_wait.SelfMatchWai [ran] [tree 0c831ab4d8e7] [world c30dcdb9a4] (2026-11-12T23:34:10Z)
- (step 1) `python3 plugin/tests/run.py test_self_match_wait` → ✗ exit 1 · Ran 4 tests in 2.9s (2 jobs, 8 at a time; slowest: SelfMatchWaitHook 1s, SelfMatchWaitNote 0s; cpu 1.4 s) / FAILED (2 classes: test_self_match_wait.SelfMatchWaitHook, test_self_match_wait.SelfMatchWai [ran] [tree 0c831ab4d8e7] [world c30dcdb9a4] (2026-11-12T23:34:21Z)
- (ac 1) `python3 plugin/tests/run.py test_self_match_wait 2>&1 | tail -n 25` → exit 0 · Ran 4 tests in 6.4s (2 jobs, 8 at a time; slowest: SelfMatchWaitHook 1s, SelfMatchWaitNote 0s; cpu 3.9 s) / OK [ran] [tree e7ebbebc935a] [world c30dcdb9a4] (2026-11-12T23:34:52Z)
- (ac 1) `python3 plugin/tests/run.py test_self_match_wait 2>&1 | tail -n 3` → exit 0 · Ran 4 tests in 8.7s (2 jobs, 8 at a time; slowest: SelfMatchWaitHook 1s, SelfMatchWaitNote 0s; cpu 4.5 s) / OK [ran] [tree 7b0a5009e0fb] [world c30dcdb9a4] (2026-11-12T23:38:30Z)
- (ac 1) `python3 plugin/tests/run.py test_self_match_wait 2>&1 | grep -B2 -A6 "Error" | head -40` → ✗ exit 1 · nohup bash wait.sh > w.log 2>&1 & / bash gate.sh [ran] [tree 9f0c9aa6e514] [world c30dcdb9a4] (2026-11-12T23:39:20Z)
- (ac 1) `python3 plugin/tests/run.py test_self_match_wait 2>&1 | tail -n 15` → exit 0 · Ran 4 tests in 7.4s (2 jobs, 8 at a time; slowest: SelfMatchWaitHook 1s, SelfMatchWaitNote 0s; cpu 4.3 s) / OK [ran] [tree 0affcc9cc23b] [world c30dcdb9a4] (2026-11-12T23:40:05Z)
- (step 1) `python3 plugin/tests/run.py test_self_match_wait` → exit 0 · Ran 0 tests in 3.5s (0 jobs, 8 at a time; slowest: ; cpu 1.9 s); 4 more green in the cache / OK [ran] [tree 0affcc9cc23b] [world c30dcdb9a4] (2026-11-12T23:40:17Z)
- (ac 1) `python3 plugin/tests/run.py test_self_match_wait 2>&1 | tail -n 3` → exit 0 · Ran 4 tests in 7.3s (2 jobs, 8 at a time; slowest: SelfMatchWaitHook 1s, SelfMatchWaitNote 0s; cpu 4.3 s) / OK [ran] [tree 0880b6065f13] [world c30dcdb9a4] (2026-11-12T23:40:37Z)
- (step 1) `python3 plugin/tests/run.py test_self_match_wait` → exit 0 · Ran 0 tests in 3.0s (0 jobs, 8 at a time; slowest: ; cpu 1.8 s); 4 more green in the cache / OK [ran] [tree 0880b6065f13] [world c30dcdb9a4] (2026-11-12T23:40:42Z)
- (audit intent) `read _self_wait_note against the JARVIS script (a while loop on ps piped to grep for a script name its own launcher text held)` → that shape gets one advisory line saying to wait on the pid or a file the job writes; it is context, never a refusal [tree 0880b6065f13] (2026-11-12T23:41:12Z)
- (audit edge) `read the quiet cases and the pattern handling` → a bracketed pattern, a pid wait, a name that occurs nowhere else and a listing outside a loop get nothing; the pattern is capped at 200 characters; a notes file with such a loop that is never run still gets the line (accepted) [tree 0880b6065f13] (2026-11-12T23:41:12Z)
- (audit adversary) `asked whether the note can block work or be made to run long` → it never refuses; the regex input is bounded by the cap and the command size; a script written with the Write tool is not seen (left out, said) [tree 0880b6065f13] (2026-11-12T23:41:12Z)
- (audit intent) `read _self_wait_note against the JARVIS script, and the map line split at tip af36cd3bc` → that shape gets one advisory line; the map note is its own line under the read limit; test_docs green in the lane [tree df84b596fe99] (2026-11-13T03:36:02Z)
- (audit edge) `read the quiet cases and the pattern handling` → a bracketed pattern, a pid wait, a name that occurs nowhere else and a listing outside a loop get nothing [tree df84b596fe99] (2026-11-13T03:36:02Z)
- (audit adversary) `asked whether the note can block work or be made to run long` → it never refuses; the regex input is bounded by the cap and the command size [tree df84b596fe99] (2026-11-13T03:36:02Z)
- (ac 1) `python3 plugin/tests/run.py test_self_match_wait` → exit 0 · Ran 0 tests in 2.1s (0 jobs, 8 at a time; slowest: ; cpu 1.7 s); 4 more green in the cache / OK [ran] [tree a94ef0deb2f7] [world c30dcdb9a4] (2026-11-14T01:02:56Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip af36cd3bc)` → as recorded before the merge, after lane tip af36cd3bc [tree a94ef0deb2f7] (2026-11-14T01:02:56Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip af36cd3bc)` → as recorded before the merge, after lane tip af36cd3bc [tree a94ef0deb2f7] (2026-11-14T01:02:56Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip af36cd3bc)` → as recorded before the merge, after lane tip af36cd3bc [tree a94ef0deb2f7] (2026-11-14T01:02:56Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip af36cd3bc)` → as recorded before the merge, after lane tip af36cd3bc [tree a94ef0deb2f7] (2026-11-14T01:02:56Z)
## Log
- 2026-11-12T22:45:18Z created
- 2026-11-12T23:31:17Z planned: it has criteria and steps
- 2026-11-12T23:31:17Z set status=planned
- 2026-11-12T23:31:20Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4527.builder.md
- 2026-11-12T23:31:36Z focused
- 2026-11-12T23:31:36Z predicted from its closes: 35 min, 1 attempt(s)
- 2026-11-12T23:41:00Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-12T23:41:13Z check started on 4e942a02d (pid 400432, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-4527.log)
- 2026-11-12T23:41:13Z check waits its turn: another lane's check is running (one at a time in a project, T-4416)
- 2026-11-12T23:44:14Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-13T01:29:29Z left out of a merge train: its merge turns the gates red: fm doctor; blamed: bisection, 3 probe(s) of the whole red gate
    WARN  unloaded skills      named in sessions, never loaded in 30 days: intake ×22, debug-test ×8; reword the description or retire it
    WARN  state size           foreman-4a056f 7047 MB (most in exam: 6094 MB; fm tidy --apply prunes graded exam runs' old work copies (14+ days, a newer run graded since)) > 200 MB: fm tidy --apply prunes and rolls the rest
    WARN  briefs               config-c6930b: STATE.md differs from the briefs (fm tidy --apply regenerates it); crest-demo-015ca9: STATE.md differs from the briefs (fm tidy --apply regenerates it); foreman-desktop-d33873: STATE.md differs from the briefs (fm tidy --apply regenerates it); foreman-improve-20260927-4cffe6: STATE.md differs from the briefs (fm tidy --apply regenerates it); gitter-588bc6: STATE.md differs from the briefs (fm tidy --apply regenerates it); jarvis-code-b7eb35: STATE.md differs from the briefs (fm tidy --apply regenerates it); jarvis-fa4d9b: STATE.md differs from the briefs (fm tidy --apply regenerates it); music-fndr-1bacd7: STATE.md differs from the briefs (fm tidy --apply regenerates it); nixie-40ed57: STATE.md differs from the briefs (fm tidy --apply regenerates it); six-to-four-7c1cc3: STATE.md differs from the briefs (fm tidy --apply regenerates it); six-to-four-print-9f6635: STATE.md differs from the briefs (fm tidy --apply regenerates it); trader-feebec: STATE.md differs from the briefs (fm tidy --apply regenerates it); volt-89d78b: STATE.md differs from the briefs (fm tidy --apply regenerates it)
    WARN  outcomes             74 shipped feature(s) never showed their outcome; oldest foreman-4a056f T-1410 (verb:vetoes, silent): sampo outcomes --silent
    WARN  views                views don't match the briefs in trader-feebec: fm doctor --fix regenerates them
    WARN  proof worlds         741 done task(s) proved in a world that moved since: T-1344 (python changed); T-1476 (python changed); T-2068 (python changed); T-2261 (python changed); T-2334 (python changed) …; rerun their checks
    WARN  flaky tests          test_check_paths.CheckSkip.test_another_tasks_red_first_test_is_skipped_and_named 86% (6 of 7; python3 plugin/tests/run.py); test_close_gates.CloseGates.test_a_close_that_breaks_a_linked_test_is_refused 86% (6 of 7; python3 plugin/tests/run.py); test_check_paths.CheckSkip.test_a_red_test_in_this_tasks_scope_still_runs 80% (8 of 10; python3 plugin/tests/run.py)
    WARN  usage burn           context per reply averages 154k over 9720 replies → sessions compact late: your settings set a 400k compact window (Sampo leaves your choice alone); /compact long sessions at task boundaries; 58 sessions replied in the same hour → each one multiplies usage: fm drive off in the ones nobody watches, or fm run one queue headless; /usage names Claude Code's own causes, f applies them
    WARN  release age          652 unreleased CHANGELOG entries, 10 days since 1.2.51: fm release
    WARN  version skew         config-c6930b ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …); gitter-588bc6 ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …); trader-feebec ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …); volt-89d78b ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …) — restart their sessions on the new Sampo
    WARN  statusline           checking a worktree of the installed checkout: statusLine is '~/.claude/foreman/plugin/hooks/statusline'
    WARN  rules symlink        checking a worktree of the installed checkout: ~/.claude/rules/foreman.md → ~/.claude/foreman/plugin/rules/foreman.md
    FAIL  self docs            docs/map/ops-2.md:47 is over 2000 characters
    
    fm doctor: FAILED (64 pass, 15 warn, 1 fail)
- 2026-11-13T02:25:38Z left out of a merge train: its merge turns the gates red: fm doctor; blamed: bisection, 3 probe(s) of the whole red gate
    WARN  unloaded skills      named in sessions, never loaded in 30 days: intake ×22, debug-test ×8; reword the description or retire it
    WARN  state size           foreman-4a056f 7047 MB (most in exam: 6094 MB; fm tidy --apply prunes graded exam runs' old work copies (14+ days, a newer run graded since)) > 200 MB: fm tidy --apply prunes and rolls the rest
    WARN  briefs               config-c6930b: STATE.md differs from the briefs (fm tidy --apply regenerates it); crest-demo-015ca9: STATE.md differs from the briefs (fm tidy --apply regenerates it); foreman-desktop-d33873: STATE.md differs from the briefs (fm tidy --apply regenerates it); foreman-improve-20260927-4cffe6: STATE.md differs from the briefs (fm tidy --apply regenerates it); gitter-588bc6: STATE.md differs from the briefs (fm tidy --apply regenerates it); jarvis-code-b7eb35: STATE.md differs from the briefs (fm tidy --apply regenerates it); jarvis-fa4d9b: STATE.md differs from the briefs (fm tidy --apply regenerates it); music-fndr-1bacd7: STATE.md differs from the briefs (fm tidy --apply regenerates it); nixie-40ed57: STATE.md differs from the briefs (fm tidy --apply regenerates it); six-to-four-7c1cc3: STATE.md differs from the briefs (fm tidy --apply regenerates it); six-to-four-print-9f6635: STATE.md differs from the briefs (fm tidy --apply regenerates it); trader-feebec: STATE.md differs from the briefs (fm tidy --apply regenerates it); volt-89d78b: STATE.md differs from the briefs (fm tidy --apply regenerates it)
    WARN  outcomes             74 shipped feature(s) never showed their outcome; oldest foreman-4a056f T-1410 (verb:vetoes, silent): sampo outcomes --silent
    WARN  views                views don't match the briefs in trader-feebec: fm doctor --fix regenerates them
    WARN  proof worlds         741 done task(s) proved in a world that moved since: T-1344 (python changed); T-1476 (python changed); T-2068 (python changed); T-2261 (python changed); T-2334 (python changed) …; rerun their checks
    WARN  flaky tests          test_check_paths.CheckSkip.test_another_tasks_red_first_test_is_skipped_and_named 86% (6 of 7; python3 plugin/tests/run.py); test_close_gates.CloseGates.test_a_close_that_breaks_a_linked_test_is_refused 86% (6 of 7; python3 plugin/tests/run.py); test_check_paths.CheckSkip.test_a_red_test_in_this_tasks_scope_still_runs 80% (8 of 10; python3 plugin/tests/run.py)
    WARN  usage burn           context per reply averages 154k over 9851 replies → sessions compact late: your settings set a 400k compact window (Sampo leaves your choice alone); /compact long sessions at task boundaries; 58 sessions replied in the same hour → each one multiplies usage: fm drive off in the ones nobody watches, or fm run one queue headless; /usage names Claude Code's own causes, f applies them
    WARN  release age          652 unreleased CHANGELOG entries, 10 days since 1.2.51: fm release
    WARN  version skew         config-c6930b ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …); gitter-588bc6 ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …); trader-feebec ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …); volt-89d78b ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …) — restart their sessions on the new Sampo
    WARN  statusline           checking a worktree of the installed checkout: statusLine is '~/.claude/foreman/plugin/hooks/statusline'
    WARN  rules symlink        checking a worktree of the installed checkout: ~/.claude/rules/foreman.md → ~/.claude/foreman/plugin/rules/foreman.md
    FAIL  self docs            docs/map/ops-2.md:47 is over 2000 characters
    
    fm doctor: FAILED (64 pass, 15 warn, 1 fail)
- 2026-11-13T04:38:44Z merged worktree-agent-abb15211be6b6f7e6 in merge train
- 2026-11-13T05:00:28Z verified: the full suite is green on 4932fd85d, which contains 4932fd85d
- 2026-11-14T01:03:08Z done
- 2026-11-14T01:03:12Z committed c5ea76025 (1 file)
- 2026-11-14T01:03:20Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-abb15211be6b6f7e6
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4525 [FIX M, active, 3 steps] FIX: the drive lets a session sit idle on a background wait that never ends: JARVIS…
- T-4152 [FIX M, active, 3 steps] FIX: the budget gate denied subagents 'while usage is ahead of pace' 9 times against the…
- T-4154 [FIX M, planned, 9 steps] FIX: guard false positives from the JARVIS logs: data piped to python, words in text read as commands, visible variable…
- decision 2026-11-02: [costly] T-2663's credential-name exemption reverted; the bare-name refusal stays fail-closed
## Close fields
CHANGELOG: Ward adds one advisory line for a process-list wait loop whose pattern also occurs elsewhere in its command, since the launcher matches itself and the loop never ends (T-4527)
TITLE: A wait loop on a process list that can match its own launcher gets an advisory (T-4527)
LESSON: a guard that checks one spelling of a trap (pgrep) misses the same trap in another (ps piped to grep); detect the mechanism in the command text, not the tool name.
NUMBERS: JARVIS, 2026-11-12: one such loop held a session idle 2.4 h.
DOCS: docs/map/ops-2.md
## Measurements
JARVIS, 2026-11-12: one such loop held a session idle 2.4 h.
## Lessons
- a guard that checks one spelling of a trap (pgrep) misses the same trap in another (ps piped to grep); detect the mechanism in the command text, not the tool name.
## Plan gaps
- failed first: step 1 failing tests in plugin/tests/test_self_match_wait.py with the JARVIS shape (a script body in a her…
## Files touched
- plugin/tests/test_self_match_wait.py
- plugin/lib/sampo/hooks.py
- docs/map/ops-2.md
