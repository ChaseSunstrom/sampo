---
id: T-3725
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-07T20:42:14Z
updated: 2026-11-09T09:59:33Z
base: 4d3cb0cb23de9353d1ba6111d8514206ad4119d9
base_tree: 0d24a5cea87ace41937f90bf6075bc027f031243
lane_stop: merged 2026-11-08T01:59:53Z
lane_verified: 0b9cc7c0c6e913eafd57a00afb3e51ae244c0f85
verified: strong
---
# Wait-loop refusal: a heredoc that only saves a script holding a loop is no longer read as a foreground wait loop, and neither is loop text inside a quoted argument (this task's own title was refused); a loop the command runs still is
## Raw request
> Wait-loop refusal: a heredoc that only saves a script holding a loop is no longer read as a foreground wait loop, and neither is loop text inside a quoted argument (this task's own title was refused); a loop the command runs still is
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] a cat > s.sh heredoc whose body loops with a pause passes _wait_loop, also after cd X &&, and so does a quoted argument naming one; a loop on the command line itself, and one in a heredoc fed to sh or bash, are still refused — verify with `python3 plugin/tests/run.py test_hooks`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] failing test in test_hooks (the yeerr gluetun script write, cut down, and a sampo task new title)
2. [x] _wait_loop reads the command with cat/tee heredoc bodies and quoted data dropped
## Resume here
## Docs impact
## Verification evidence
- (audit self) `wrote it in the main thread, test-first; test_hooks green through run.py (292 tests); the yeerr command passes, a real loop still refused` → no issues [tree 673f04ab6c3f] (2026-11-07T21:47:05Z)
- (audit intent) `wrote it in the main thread, test-first; test_hooks green through run.py (292 tests); the yeerr command passes, a real loop still refused` → no issues [tree 673f04ab6c3f] (2026-11-07T21:47:06Z)
- `python3 plugin/tests/run.py test_hooks` → ✗ exit 1 · Ran 293 tests in 572.9s (170 jobs, 16 at a time; slowest: NoTaskGateMulti 27s, Approvals 24s, UserPromptSubmit 20s) / FAILED (13 classes: test_hooks.UserPromptSubmit, test_hooks.LockRetry, test_hooks. (start tree + this task's tests) [ran] [tree cb2ac1283a5c] [world 3c28630d6b] (2026-11-08T16:58:11Z)
- `python3 plugin/tests/run.py test_hooks` → ✗ exit 124 · FAILED (67 classes: test_hooks.NoTaskGateKinds.test_a_security_request_gets_an_m_task_that_passes_the_plan_gate, test_hooks.Stop.test_long_jobs_and_an_empty_queue_never_idle, test_hooks.PluginPins.tes [ran] [tree cb2ac1283a5c] [world 3c28630d6b] (2026-11-08T16:58:11Z)
- `python3 plugin/tests/run.py test_hooks` → ✗ exit 1 · Ran 298 tests in 214.5s (170 jobs, 16 at a time; slowest: Approvals 14s, NoTaskGateMulti 12s, UserPromptSubmit 10s) / FAILED (9 classes: test_hooks.UserPromptSubmit, test_hooks.LockRetry, test_hooks.D (start tree + this task's tests) [ran] [tree cb2ac1283a5c] [world 3c28630d6b] (2026-11-08T17:04:04Z)
- `python3 plugin/tests/run.py test_hooks` → exit 0 · Ran 145 tests in 128.9s (137 jobs, 16 at a time; slowest: NoTaskGateClose.test_at_stop_the_requests_with_evidence_close_together 6s, SessionStart.test_budget_holds_with_large_queue 6s, Stop.test_a_bus [ran] [tree cb2ac1283a5c] [world 3c28630d6b] (2026-11-08T17:04:04Z)
- `python3 plugin/tests/run.py test_hooks` → ✗ exit 1 · Ran 298 tests in 27.7s (170 jobs, 16 at a time; slowest: Approvals 15s, NoTaskGateMulti 14s, UserPromptSubmit 9s) / FAILED (9 classes: test_hooks.UserPromptSubmit, test_hooks.LockRetry, test_hooks.Des (start tree + this task's tests) [ran] [tree 5c36e2e359fd] [world 3c28630d6b] (2026-11-08T17:55:49Z)
- `python3 plugin/tests/run.py test_hooks` → exit 0 · Ran 22 tests in 11.2s (19 jobs, 16 at a time; slowest: Approvals.test_busy_state_says_the_reply_was_not_recorded 3s, Approvals.test_a_prompt_claude_sends_itself_never_answers_an_ask 1s, Approvals.test [ran] [tree 5c36e2e359fd] [world 3c28630d6b] (2026-11-08T17:55:49Z)
- (audit adversary) `read the merged diff (0b9cc7c0c): hooks._loop_text blanks a heredoc body only when cat or tee saves it to a file the rest of the command never runs by name (alone, or after sh/bash/source/./nohup/exec/time); tried: the saved script run later as bash x.sh, as ./x.sh and via source (body kept, refused), the loop in a quoted commit message (skipped as data), an unterminated heredoc (body read to the end, nothing hidden)` → held: the wait-loop check is an idle guard, not a security boundary, and a miss errs toward refusing; the regexes have no nested overlapping quantifiers; the quoted-match skip advances one character per retry, so the worst case is quadratic in one command's length, nothing exponential; nothing in the command is executed or opened [tree 07c5735bbe23] (2026-11-09T09:33:11Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks` → exit 0 · Ran 277 tests in 100.1s (139 jobs, 16 at a time; slowest: Stop 38s, Approvals 10s, NoTaskGateMulti.test_at_stop_the_requests_with_evidence_close_when_every_python_start_takes_0_4_s 7s; cpu 133.7 s); 5 [ran] [tree e3c397ae71ae] [world 3c28630d6b] (2026-11-09T09:59:05Z)
- (step 1) `python3 plugin/tests/run.py test_hooks` → exit 0 · Ran 277 tests in 100.1s (139 jobs, 16 at a time; slowest: Stop 38s, Approvals 10s, NoTaskGateMulti.test_at_stop_the_requests_with_evidence_close_when_every_python_start_takes_0_4_s 7s; cpu 133.7 s); 5 [ran] [tree e3c397ae71ae] [world 3c28630d6b] (2026-11-09T09:59:05Z)
- (step 2) `python3 plugin/tests/run.py test_hooks` → exit 0 · Ran 277 tests in 100.1s (139 jobs, 16 at a time; slowest: Stop 38s, Approvals 10s, NoTaskGateMulti.test_at_stop_the_requests_with_evidence_close_when_every_python_start_takes_0_4_s 7s; cpu 133.7 s); 5 [ran] [tree e3c397ae71ae] [world 3c28630d6b] (2026-11-09T09:59:05Z)
- `fm prove --infra` → exit 0 · pass     setup-plugins.sh [shellcheck] / infra: 5 passed, 0 failed, 0 unproven [ran] [tree e3c397ae71ae] [world 3c28630d6b] (2026-11-09T09:59:05Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 554e0b1bb)` → as recorded before the merge, after lane tip 554e0b1bb [tree e3c397ae71ae] (2026-11-09T09:59:05Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 554e0b1bb)` → as recorded before the merge, after lane tip 554e0b1bb [tree e3c397ae71ae] (2026-11-09T09:59:05Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 554e0b1bb)` → as recorded before the merge, after lane tip 554e0b1bb [tree e3c397ae71ae] (2026-11-09T09:59:05Z)
## Log
- 2026-11-07T20:42:14Z created
- 2026-11-07T20:42:18Z lane: ~/.claude/foreman.lanes/T-3725 on foreman/T-3725
- 2026-11-08T01:59:53Z merged foreman/T-3725 in merge train
- 2026-11-08T02:11:35Z verified: the full suite is green on e956de971, which contains 0b9cc7c0c
- 2026-11-08T17:59:01Z close-prep: red-green proof recorded via test_hooks
- 2026-11-08T20:40:43Z land: close refused: T-3725 not finished, nothing ran:; audit missing: adversary (security-sensitive: exec(, fetch(, http.client, sha1(, shell=True); record it in this close: --lens "adversary: <what you tried and what held>"; its lane is kept @ fc2c605285aa 554e0b1bb
- 2026-11-09T02:57:18Z land: close refused: T-3725 not finished, nothing ran:; audit missing: adversary (security-sensitive: exec(, fetch(, http.client, sha1(, shell=True); record it in this close: --lens "adversary: <what you tried and what held>"; its lane is kept @ fc2c605285aa 554e0b1bb
- 2026-11-09T09:30:06Z land: close refused: T-3725 not finished, nothing ran:; audit missing: adversary (security-sensitive: exec(, fetch(, http.client, sha1(, shell=True); record it in this close: --lens "adversary: <what you tried and what held>"; its lane is kept @ fc2c605285aa 554e0b1bb
- 2026-11-09T09:59:18Z done
- 2026-11-09T09:59:25Z committed 2697b66e2 (1 file)
- 2026-11-09T09:59:33Z lane removed: ~/.claude/foreman.lanes/T-3725
## Follow-ups captured
## Close fields
CHANGELOG: The wait-loop refusal no longer fires on a script that is only saved (a cat or tee heredoc holding a loop, even when docker runs it detached) or on quoted text that describes a loop (a task title, a commit message); a loop the command itself runs, or a saved script it then runs, is still refused (T-3725)
TITLE: Wait-loop refusal skips saved scripts and quoted text (T-3725)
LESSON: A refusal that matches text must first drop what is only data: heredoc bodies being saved and quoted arguments say nothing about what the command runs.
## Lessons
- A refusal that matches text must first drop what is only data: heredoc bodies being saved and quoted arguments say nothing about what the command runs.
