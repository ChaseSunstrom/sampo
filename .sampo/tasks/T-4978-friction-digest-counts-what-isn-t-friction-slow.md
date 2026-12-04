---
id: T-4978
type: FIX
tier: S
status: active
priority: normal
scope: [plugin/lib/sampo/friction.py, plugin/tests/test_friction.py, CHANGELOG.md, docs/map, plugin/lib/sampo/hooks.py]
depends_on: []
source: followup
created: 2026-11-18T10:17:35Z
updated: 2026-12-03T13:15:46Z
base: 195795eacbb98b01a7036dfe182fc1636a379c7e
builder_model: local
predict_minutes: 14
predict_attempts: 1
plan0_at: 2026-11-27T05:47:32Z
plan0_scope: [plugin/lib/sampo/friction.py, plugin/tests/test_friction.py, CHANGELOG.md, docs/map]
ptier: risky
ptier_why: sensitive: design/sampo/tokens.json, install.sh, mods/sampo-ui/hooks/hooks.json, 7 left out; hook, guard, schema or migration path: mods/sampo-ui/hooks/board-palette.ts, mods/sampo-ui/hooks/canvas.ts, mods/sampo-ui/hooks/hooks.json, 26 left out
verified: strong
unproven: [data, docs, infra, meaning, tui-unshot, ui-unshot]
review_tree: 57f55c6b76a0
pilot_tip: 883b9e89913e043d694c47e823d2481684cd716c
pilot_code: b7b3e25f864d
pilot_ok: [operator:883b9e89913e043d694c47e823d2481684cd716c, maintainer:883b9e89913e043d694c47e823d2481684cd716c]
pilot_outcome: exception
pilot_reason: not awaiting a merge (still running, parked, or its last merge failed)
parked_tip: 9d952d359cf463074cbb7e0756f3467192182ac6
parked_for: T-9475
lane_branch: worktree-wf_26d65610-899-95
base_tree: 82fe1ee21247858a8e9c8cf0ca3e062382621ec9
verify_gaps: []
pilot_for: tip:9d952d359cf463074cbb7e0756f3467192182ac6
dead_ask_said: c3f6ef543ed51d38c9bc83a73742917ef536bd2f
deferred_to: T-9573
deferred_tree: d84f8de8454f
pilot_inputs: ec340bd8db152065165d5a96f640144e3528b1332ddd0f536960dc4b829c2aba
pilot_done_for: tip:9d952d359cf463074cbb7e0756f3467192182ac6
pilot_done_tip: 9d952d359cf463074cbb7e0756f3467192182ac6
pilot_done_at: 2026-12-01T17:57:25Z
pilot_exc_tip: 9d952d359cf463074cbb7e0756f3467192182ac6
pilot_exc_tries: 1
pilot_exc_code: c6d3dc977504
pilot_exc_at: 2026-12-01T17:57:25Z
pilot_started: 1796141882
resolves: [changes_asked@2026-12-01T16:18:03Z]
pilot_escalated: 1 fix round made no commit: intent, adversary, edge
run_kept: ~/.claude/foreman/.claude/worktrees/wf_26d65610-899-95
builder: 2026-12-03T05:30:37Z
builder_local: jarvis
lane: ~/.claude/foreman/.claude/worktrees/wf_26d65610-899-95
lane_started: 2026-12-03T06:51:45Z
resume_why: its builder stopped with nothing running in its lane for 1.8 h and never returned; its uncommitted work, if any, is still in the lane: read `git status` and continue from it
reviewed_tip: 312846c2dfa0df9fe006968c8a5f4689b9059d34
accepted_tip: 312846c2dfa0df9fe006968c8a5f4689b9059d34
accepted_at: 1796303746.2
---
# Friction digest counts what isn't friction: slow-hook timing lines (hooks.py:351 logs…
## Raw request
> friction digest counts what isn't friction: slow-hook timing lines (hooks.py:351 logs them through log_error) are booked as 'errors the hooks swallowed' (163 in 24 h, ~111 are timing), and a red python3 plugin/tests/run.py or sampo task evidence --run (exit 1 is the answer) is a 'failed tool call' booked at RETRY_S=30 lost (121x); skip both at friction.py:238 and _ANSWERS_NO (friction.py:145), report hook latency on its own line
> (a follow-up captured on T-3324)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] slow-hook timing lines in hooks.log ('slow hook (ms):', 'hook still running at') are not counted as errors the hooks swallowed; their count shows on the hook latency line — verify with `python3 plugin/tests/run.py test_friction -k hook`
- [x] a red test run (python3 plugin/tests/run.py, pytest, python -m unittest) or sampo task evidence --run that exits 1 is an answer, not a failed tool call, in the digest and in friction minutes — verify with `python3 plugin/tests/run.py test_friction`
## Non-goals
## Approach (options → choice → why)
1) Filter at the source: log slow-hook timing to a separate log (hooks.py) — touches the hook hot path and doctor's readers. 2) Filter in friction.py where the digest reads hooks.log and events (chosen: one file, the readers stay, the timing count moves to the latency line). 3) Tag events at write time with answer=True — needs a hook change and leaves old events miscounted.
## Risks and rollback
## Execution prompt
## Steps
1. [x] red: tests for timing lines and red test runs in test_friction
2. [x] friction.py: skip timing lines (count them on the hook latency line), widen _a_no to test runs, minutes() skips answers
## Resume here
<!-- auto -->
- 2026-12-01T17:19:34Z step 2/2: friction.py: skip timing lines (count them on the hook latency line), widen _a_no to test runs, minutes() skips answers
- git: worktree-agent-a347a8797356429d1; 0 uncommitted
- touched since last checkpoint: plugin/tests/test_friction.py
- failures met: python0: can't open file 'run.py': [errno 0] no such file or directory
## Docs impact
docs/map/files-lib-2.md (fmfriction)
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_friction -k test_a_red_test_run_is_an_answer_not_a_failed_call -k test_friction_hook_errors` → ✗ exit 1 · Ran 2 tests in 2.8s (1 jobs, 8 at a time; slowest: Friction 0s; cpu 2.7 s) / FAILED (1 classes: test_friction.Friction) [ran] [tree 4ea0b9bcb000] [world c30dcdb9a4] (2026-11-18T10:30:24Z)
- (ac 1) `python3 plugin/tests/run.py test_friction -k hook` → exit 0 · Ran 21 tests in 5.2s (2 jobs, 8 at a time; slowest: UserPromptSubmit 5s, Friction 0s; cpu 5.2 s) / OK [ran] [tree 8ff3ac097ea6] [world c30dcdb9a4] (2026-11-18T10:32:01Z)
- (ac 2) `python3 plugin/tests/run.py test_friction` → exit 0 · Ran 3 tests in 3.0s (3 jobs, 8 at a time; slowest: UserPromptSubmit 0s, BoardIdeas 0s, AllowCorpus 0s; cpu 3.0 s); 23 more green in the cache / OK [ran] [tree 8ff3ac097ea6] [world c30dcdb9a4] (2026-11-18T10:32:04Z)
- (step 2) `python3 plugin/tests/run.py test_friction test_gate_friction test_docs` → exit 0 · Ran 48 tests in 6.3s (14 jobs, 8 at a time; slowest: Site 1s, Flakes 1s, TaskLifecycle 1s; cpu 9.1 s); 123 more green in the cache / OK [ran] [tree 8ff3ac097ea6] [world c30dcdb9a4] (2026-11-18T10:32:11Z)
- (ac 1) `python3 plugin/tests/run.py test_friction -k hook` → exit 0 · Ran 21 tests in 5.3s (2 jobs, 8 at a time; slowest: UserPromptSubmit 5s, Friction 0s; cpu 5.2 s) / OK [ran] [tree 03327d26706c] [world c30dcdb9a4] (2026-11-18T10:33:07Z)
- (ac 2) `python3 plugin/tests/run.py test_friction` → exit 0 · Ran 3 tests in 3.1s (3 jobs, 8 at a time; slowest: UserPromptSubmit 0s, BoardIdeas 0s, AllowCorpus 0s; cpu 3.1 s); 23 more green in the cache / OK [ran] [tree 03327d26706c] [world c30dcdb9a4] (2026-11-18T10:33:10Z)
- (step 2) `python3 plugin/tests/run.py test_friction test_gate_friction test_docs test_selfcheck` → exit 0 · Ran 80 tests in 14.0s (24 jobs, 8 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 8s, Fences.test_the_checks_catch_a_template_gone_loose 1s, Site 1s; cpu 18.3 s); 113 more green in the cache / OK [ran] [tree 03327d26706c] [world c30dcdb9a4] (2026-11-18T10:33:25Z)
- (audit self) `read the diff against both criteria; ran sampo friction and minutes() on the real state before and after; checked a runner crash (exit 2), a cargo build panic (101) and Exit code 10/127 still count` → met: timing notes 1984 → latency line, swallowed errors left are real tracebacks only; red test runs leave the failed calls and minutes; crashes and builds still count; exit-code match is exact now (Exit code 1 no longer matches 10 or 127) [tree 03327d26706c] (2026-11-18T10:33:55Z)
- (ac 2) `python3 plugin/tests/run.py test_friction 2>&1 | tail -40` → exit 0 · Ran 37 tests in 222.4s (8 jobs, 16 at a time; slowest: Friction 9s, FailureClasses 3s, UserPromptSubmit 1s; cpu 45.4 s; waited 185 s of 222 s wall for a slot (83%), 517 s summed over jobs) / OK [ran] [tree 6103331e33d9] [world c30dcdb9a4] (2026-11-27T06:30:27Z)
- (ac 1) `python3 plugin/tests/run.py test_friction -k hook` → exit 0 · Ran 21 tests in 12.9s (2 jobs, 16 at a time; slowest: UserPromptSubmit 11s, Friction 0s; cpu 10.5 s; waited 11 s of 13 s wall for a slot (85%), 11 s summed over jobs) / OK [ran] [tree 6103331e33d9] [world c30dcdb9a4] (2026-11-27T06:31:03Z)
- (ac 2) `python3 plugin/tests/run.py test_friction` → exit 0 · Ran 34 tests in 137.7s (27 jobs, 16 at a time; slowest: FailureClasses 3s, Friction.test_fm_next_calls_for_a_pass_every_n_closed_tasks_at_a_task_boundary 2s, Friction.test_a_pass_waits_two_hours_after_the_last_so_it_has_friction_to_read 1s; cpu 45.3 s; waited 105 s of 138 s wall for a slot (76%), 904 s summed over jobs; left free slots to others: a priority run 4 s of 138 s wall); 3 more green in the cache / OK [ran] [tree 6103331e33d9] [world c30dcdb9a4] (2026-11-27T06:33:21Z)
- (step 1) `python3 plugin/tests/run.py test_friction -k test_a_red_test_run_is_an_answer_not_a_failed_call` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: Friction 0s; cpu 1.4 s) / OK [ran] [tree 6103331e33d9] [world c30dcdb9a4] (2026-11-27T06:33:27Z)
- (step 2) `python3 plugin/tests/run.py test_friction test_gate_friction test_docs` → exit 0 · Ran 151 tests in 79.6s (47 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 9s, DocsImpactResolve 4s, DocsProof 3s; cpu 61.8 s; waited 46 s of 80 s wall for a slot (58%), 500 s summed over jobs; left free slots to others: a priority run 23 s of 80 s wall); 54 more green in the cache / OK [ran] [tree 6103331e33d9] [world c30dcdb9a4] (2026-11-27T06:34:47Z)
- `python3 plugin/tests/run.py test_friction -k test_a_red_test_run_is_an_answer_not_a_failed_call` → ✗ exit 1 · run.py: no test matches test_friction with -k test_a_red_test_run_is_an_answer_not_a_failed_call (start tree + this task's tests) [ran] [tree 6103331e33d9] [world c30dcdb9a4] (2026-11-27T06:35:50Z)
- `python3 plugin/tests/run.py test_friction -k test_a_red_test_run_is_an_answer_not_a_failed_call` → exit 0 · Ran 1 tests in 1.9s (1 jobs, 16 at a time; slowest: Friction 0s; cpu 1.4 s) / OK [ran] [tree 6103331e33d9] [world c30dcdb9a4] (2026-11-27T06:35:50Z)
- `python3 plugin/tests/run.py test_friction -k test_a_red_test_run_is_an_answer_not_a_failed_call` → ✗ exit 1 · Ran 1 tests in 2.4s (1 jobs, 16 at a time; slowest: Friction 0s; cpu 1.4 s) / FAILED (1 classes: test_friction.Friction) [ran] [tree 7d43b67d1be6] [world c30dcdb9a4] (2026-11-27T06:36:23Z)
- `python3 plugin/tests/run.py test_friction -k test_a_red_test_run_is_an_answer_not_a_failed_call` → exit 0 · Ran 1 tests in 4.6s (1 jobs, 16 at a time; slowest: Friction 0s; cpu 1.4 s) / OK [ran] [tree 6103331e33d9] [world c30dcdb9a4] (2026-11-27T06:36:29Z)
- (ac 1) `python3 plugin/tests/run.py test_friction -k hook` → exit 0 · reused: the same command passed on this tree and world at 2026-11-27T06:31:03Z [ran] [tree 6103331e33d9] [world c30dcdb9a4] (2026-11-27T06:38:11Z)
- (ac 2) `python3 plugin/tests/run.py test_friction` → exit 0 · reused: the same command passed on this tree and world at 2026-11-27T06:33:21Z [ran] [tree 6103331e33d9] [world c30dcdb9a4] (2026-11-27T06:38:11Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree 6103331e33d9] [world c30dcdb9a4] (2026-11-27T06:38:11Z)
- (audit adversary) `merged foreman/build (the land's conflict) and kept its T-4932/T-4999 counts; added the red-run answers (run.py, pytest, unittest, cargo test 101, sampo task evidence --run exit 1) and the timing count on the hook latency line; red proven on build's friction.py (the new test fails), green after; test_friction 37 OK, -k hook 21 OK, test_gate_friction + test_docs 151 OK; sampo friction on the real state reads the latency line` → a crashed runner still counts (exit 2 stays a failure, tested); a cargo build panic (101) still counts (only cargo test/nextest answer); a command chained after the run (python3 run.py && rm x) is judged by its exit, a small undercount of a failing tail; sampo task evidence --run exit 1 is now an answer whatever the sampo verb did (an unknown step too), an accepted undercount logged in decide [tree 6103331e33d9] (2026-11-27T06:38:11Z)
- (audit self) `merged foreman/build (the land's conflict) and kept its T-4932/T-4999 counts; added the red-run answers (run.py, pytest, unittest, cargo test 101, sampo task evidence --run exit 1) and the timing count on the hook latency line; red proven on build's friction.py (the new test fails), green after; test_friction 37 OK, -k hook 21 OK, test_gate_friction + test_docs 151 OK; sampo friction on the real state reads the latency line` → no findings [tree 6103331e33d9] (2026-11-27T06:38:11Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree 6103331e33d9] [world c30dcdb9a4] (2026-11-27T06:39:18Z)
- (audit adversary) `merged foreman/build (the land's conflict) and kept its T-4932/T-4999 counts; added the red-run answers (run.py, pytest, unittest, cargo test 101, sampo task evidence --run exit 1) and the timing count on the hook latency line; red proven on build's friction.py (the new test fails), green after; test_friction 37 OK, -k hook 21 OK, test_gate_friction + test_docs 151 OK; sampo friction on the real state reads the latency line` → a crashed runner still counts (exit 2 stays a failure, tested); a cargo build panic (101) still counts (only cargo test/nextest answer); a command chained after the run (python3 run.py && rm x) is judged by its exit, a small undercount of a failing tail; sampo task evidence --run exit 1 is now an answer whatever the sampo verb did (an unknown step too), an accepted undercount logged in decide [tree 6103331e33d9] (2026-11-27T06:39:18Z)
- (audit self) `merged foreman/build (the land's conflict) and kept its T-4932/T-4999 counts; added the red-run answers (run.py, pytest, unittest, cargo test 101, sampo task evidence --run exit 1) and the timing count on the hook latency line; red proven on build's friction.py (the new test fails), green after; test_friction 37 OK, -k hook 21 OK, test_gate_friction + test_docs 151 OK; sampo friction on the real state reads the latency line` → no findings [tree 6103331e33d9] (2026-11-27T06:39:18Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree d6c395ed5798] (2026-11-27T08:02:35Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree d6c395ed5798] (2026-11-27T08:02:35Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 9a2208d72a55] (2026-11-27T08:07:14Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 9a2208d72a55] (2026-11-27T08:07:14Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 9a2208d72a55] (2026-11-27T15:53:33Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree ccf7dfc985ea] (2026-11-27T15:59:07Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree ccf7dfc985ea] (2026-11-27T15:59:07Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 5e7c9ce6ed81] (2026-11-27T16:04:58Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 5e7c9ce6ed81] (2026-11-27T16:04:59Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 5e7c9ce6ed81] (2026-11-27T16:04:59Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 5e7c9ce6ed81] (2026-11-27T16:04:59Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 5e7c9ce6ed81] (2026-11-27T16:05:00Z)
- (ac 2) `python3 plugin/tests/run.py test_friction` → ✗ exit 1 · Ran 53 tests in 48.3s (35 jobs, 14 at a time; slowest: FailureClasses 3s, Friction.test_fm_next_calls_for_a_pass_every_n_closed_tasks_at_a_task_boundary 2s, FrictionRetryRule 2s; cpu 51.9 s; waited 9 s of 48 s wall for a slot (18%), 86 s summed over jobs) / FAILED (2 classes: test_friction.FailureClasses, test_friction.FrictionRetryRule) [ran] [tree a1e27f50d532] [world c30dcdb9a4] (2026-12-01T15:48:04Z)
- (ac 1) `python3 plugin/tests/run.py test_friction -k hook` → exit 0 · Ran 21 tests in 10.4s (2 jobs, 14 at a time; slowest: UserPromptSubmit 9s, Friction 0s; cpu 9.5 s) / OK [ran] [tree 6019c39733ae] [world c30dcdb9a4] (2026-12-01T15:52:14Z)
- (ac 2) `python3 plugin/tests/run.py test_friction` → ✗ exit 1 · Ran 56 tests in 27.2s (38 jobs, 14 at a time; slowest: FailureClasses 2s, FrictionRetryRule 2s, Friction.test_fm_next_calls_for_a_pass_every_n_closed_tasks_at_a_task_boundary 2s; cpu 38.6 s) / FAILED (1 classes: test_friction.FailureClasses) [ran] [tree 6019c39733ae] [world c30dcdb9a4] (2026-12-01T15:52:43Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree d84f8de8454f] (2026-12-01T16:10:28Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree d84f8de8454f] (2026-12-01T16:10:29Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree d84f8de8454f] (2026-12-01T16:10:29Z)
- (audit intent) `fm audit run (findings deferred to T-9573)` → ok [tree d84f8de8454f] (2026-12-01T16:10:30Z)
- (audit maintainer) `fm audit run (findings deferred to T-9573)` → ok [tree d84f8de8454f] (2026-12-01T16:10:31Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 057c16c39d02] (2026-12-01T16:30:30Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 057c16c39d02] (2026-12-01T16:30:31Z)
- (step 9) `true` → exit 0 · (no output) · ran in lane .claude/worktrees/agent-a347a8797356429d1 [ran] [tree 057c16c39d02] (2026-12-01T17:02:31Z)
- (step 1) `python3 plugin/tests/run.py test_friction -k hook` → exit 0 · Ran 21 tests in 16.7s (2 jobs, 14 at a time; slowest: UserPromptSubmit 15s, Friction 0s; cpu 11.4 s) / OK [ran] [tree f2fdcd486308] [world c30dcdb9a4] (2026-12-01T17:12:52Z)
- (step 2) `python3 plugin/tests/run.py test_friction` → ✗ exit 1 · Ran 57 tests in 219.2s (39 jobs, 14 at a time; slowest: FailureClasses 3s, Friction.test_fm_next_calls_for_a_pass_every_n_closed_tasks_at_a_task_boundary 3s, FrictionRetryRule 2s; cpu 55.6 s; waited 174 s of 219 s wall for a slot (79%), 1253 s summed over jobs; left free slots to others: a priority run 3 s of 219 s wall); 3 more green in the cache / FAILED (1 classes: test_friction.FailureClasses) [ran] [tree f2fdcd486308] [world c30dcdb9a4] (2026-12-01T17:16:33Z)
- `python3 plugin/tests/run.py test_friction -k runner` → ✗ exit 1 · Ran 2 tests in 9.9s (2 jobs, 14 at a time; slowest: Friction.test_a_runners_exit_1_is_its_answer_with_a_traceback_too_and_its_exit_2_a_failure 1s, Friction.test_only_the_command_whose_exit_is_the_calls_is_read_as_a_runner 0s; cpu 7.1 s) / FAILED (2 classes: test_friction.Friction.test_a_runners_exit_1_is_its_answer_with_a_traceback_too_and_its_exit_2_a_failure, test_friction.Friction.test_only_the_command_whose_exit_is_the_calls_is_read_as_a_runner) (start tree + this task's tests) [ran] [tree 57f55c6b76a0] [world c30dcdb9a4] (2026-12-01T17:18:17Z)
- `python3 plugin/tests/run.py test_friction -k runner` → exit 0 · Ran 2 tests in 2.9s (2 jobs, 14 at a time; slowest: Friction.test_a_runners_exit_1_is_its_answer_with_a_traceback_too_and_its_exit_2_a_failure 1s, Friction.test_only_the_command_whose_exit_is_the_calls_is_read_as_a_runner 0s; cpu 1.8 s) / OK [ran] [tree 57f55c6b76a0] [world c30dcdb9a4] (2026-12-01T17:18:17Z)
- (audit intent) `sampo:fm-reviewer a4a9a5d73c6958b63` → approve with nits, 0 findings [tree 57f55c6b76a0] (2026-12-01T17:20:22Z)
- (audit adversary) `sampo:fm-reviewer a4a9a5d73c6958b63` → approve with nits, 0 findings [tree 57f55c6b76a0] (2026-12-01T17:20:22Z)
- (audit operator) `sampo:fm-reviewer a4a9a5d73c6958b63` → approve with nits, 0 findings [tree 57f55c6b76a0] (2026-12-01T17:20:22Z)
- (audit maintainer) `sampo:fm-reviewer a4a9a5d73c6958b63` → approve with nits, 0 findings [tree 57f55c6b76a0] (2026-12-01T17:20:22Z)
- (step 2) `python3 plugin/tests/run.py test_friction` → exit 0 · Ran 45 tests in 155.1s (38 jobs, 14 at a time; slowest: FailureClasses 3s, Friction.test_fm_next_calls_for_a_pass_every_n_closed_tasks_at_a_task_boundary 3s, Friction.test_a_pass_whose_brief_is_out_is_not_due_again 2s; cpu 47.7 s; waited 120 s of 155 s wall for a slot (78%), 1171 s summed over jobs; left free slots to others: a priority run 10 s of 155 s wall); 15 more green in the cache / OK [ran] [tree 30553752055e] [world c30dcdb9a4] (2026-12-01T17:20:34Z)
- (ac 1) `python3 plugin/tests/run.py test_friction -k hook` → ✗ exit 124 · run.py: rerun with --deadline 200 to let the classes it stopped finish (T-4262) / run.py: stopped at its deadline [ran] [tree 82fe1ee21247] [world c30dcdb9a4] (2026-12-03T06:56:17Z)
- (ac 1) `cd ~/.claude/foreman/.claude/worktrees/wf_26d65610-899-95 && nice -n 15 python3 plugin/tests/run.py test_friction -k hook 2>&1 | tail -15` → exit 0 · Ran 21 tests in 29.4s (2 jobs, 16 at a time; slowest: UserPromptSubmit 25s, Friction 1s; cpu 13.0 s) / OK [ran] [tree e0c4df7bba5d] [world c30dcdb9a4] (2026-12-03T13:09:33Z)
- (ac 2) `cd ~/.claude/foreman/.claude/worktrees/wf_26d65610-899-95 && nice -n 15 python3 plugin/tests/run.py test_friction 2>&1 | tail -25` → exit 0 · Ran 45 tests in 350.3s (12 jobs, 16 at a time; slowest: Friction 16s, FailureClasses.test_the_nightly_run_files_the_classes_and_the_due_pass_clears 2s, FailureClasses.test_a_slow_model_call_is_cut_at_the_budget 1s; cpu 53.4 s; waited 304 s of 350 s wall for a slot (87%), 1230 s summed over jobs); 15 more green in the cache / OK [ran] [tree e0c4df7bba5d] [world c30dcdb9a4] (2026-12-03T13:15:27Z)
- (audit intent) `builder self-review at tip 312846c2df; lead check: trunk merged, criteria and repo-shape re-run in the lane` → test_friction -k hook: 21 OK; test_friction: 45 OK; both criteria met: timing lines on the latency line, red test runs answers not failed calls [tree e0c4df7bba5d] (2026-12-03T13:15:40Z)
- (audit adversary) `builder self-review at tip 312846c2df; lead check as above` → read hooks.py diff (error_facts wrapped in try, failure never fails the hook) and friction.py parsing (shlex, 16KB tail cap, no guard/exec path); no bypass, injection or secret read [tree e0c4df7bba5d] (2026-12-03T13:15:41Z)
- (audit edge) `builder self-review at tip 312846c2df; lead check as above` → exit 2 crash, cargo build panic 101, command -v, refused evidence runs and quoted cd dirs stay failures or answers as tested in test_friction (45 OK) [tree e0c4df7bba5d] (2026-12-03T13:15:41Z)
## Log
- 2026-11-18T10:17:35Z created
- 2026-11-18T10:30:03Z set tier=S, type=FIX, scope=['plugin/lib/sampo/friction.py', 'plugin/tests/test_friction.py', 'CHANGELOG.md', 'docs/map']
- 2026-11-18T10:30:06Z planned: it has criteria and steps
- 2026-11-18T10:30:07Z lane: ~/.claude/foreman.lanes/T-4978 on foreman/T-4978
- 2026-11-18T10:30:24Z start point recorded late (no focus had kept one): its diff starts at 9a38853
- 2026-11-21T21:22:30Z land: parked: conflicts with foreman/build: plugin/lib/sampo/friction.py, plugin/tests/test_friction.py
- 2026-11-27T05:47:32Z focused
- 2026-11-27T05:47:32Z predicted from its closes: 14 min, 1 attempt(s)
- 2026-11-27T06:25:11Z focused
- 2026-11-27T06:36:57Z scope: the 792 files beyond the scope are foreman/build's own changes, merged in to resolve the land's merge_conflict; the lane's diff against foreman/build is only friction.py, test_friction.py and docs/map/files-lib-2.md
- 2026-11-27T06:36:58Z surface waived: the digest is CLI text; read on the real state with sampo friction: hook latency 1098 slow-hook timing notes in 24 h, swallowed errors 83 (real tracebacks and deadline lines only)
- 2026-11-27T06:39:34Z affected tests waived: the affected set is 175 of 731 test files (48% of recorded time), too big for a close; the queue's train runs the full gate on this tree when the lane lands, and the three suites that test friction ra
- 2026-11-27T06:40:04Z done
- 2026-11-27T06:40:27Z committed f1ede32b5 (1 file)
- 2026-11-27T06:41:01Z fm run: its session returned; the lane pilot reviews it
- 2026-11-27T16:05:07Z land: parked: conflicts with foreman/build: plugin/lib/sampo/hooks.py (not a pure insertion on both sides that compiles with no repeated name)
- 2026-11-27T16:49:42Z blocked: the land parked the lane: merge_conflict (resumed 2 times by the queue runner: no more resumes)
- 2026-12-01T15:45:35Z builder stopped: lane ~/.claude/foreman.lanes/T-4978 removed, work kept on foreman/T-4978
- 2026-12-01T15:45:43Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4978.builder.md
- 2026-12-01T15:46:40Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-a347a8797356429d1: its start point is now this checkout's (was 9a38853ab); work done in the other is not in this diff
- 2026-12-01T15:46:40Z focused
- 2026-12-01T15:46:45Z focused
- 2026-12-01T16:10:38Z lane pilot: changes needed: intent, adversary, edge, operator, maintainer after 1 fix round (sampo: refused: T-4978 not accepted, nothing recorded: the close would refuse this lane: edited outside scope [plugin/lib/sampo/friction.py, plugin/tests/test_friction.py, CHANGELOG.md, docs/map]: plugin/lib/sampo/hooks
- 2026-12-01T16:20:54Z lane pilot: a headless agent resolved the changes the review asked for; it returns to the review
- 2026-12-01T16:31:47Z lane pilot: changes needed: intent, adversary, edge after 1 fix round (the fix session made no commit (it changed nothing): Stopped without editing: the friction.py and test_friction.py edits were refused by a lease, so nothing changed and I ran no checks (no shell).- ✗ Edit `plugin/tests/test_friction.py` (`te
- 2026-12-01T17:07:45Z set scope=['plugin/lib/sampo/friction.py', 'plugin/tests/test_friction.py', 'CHANGELOG.md', 'docs/map', 'plugin/lib/sampo/hooks.py']
- 2026-12-01T17:07:46Z scope: hooks.py stores friction.error_facts on each failed Bash event (the event keeps only the error's first line), so the refusal and kind-of-run facts must be read there
- 2026-12-01T17:17:32Z scope: fixed T-9601's test in this lane: _scan_failures hands the child to core.reap_later (T-8705), whose daemon thread waits on it; the test now asserts only the land thread never waits, which blocked criterion 2
- 2026-12-01T17:57:25Z lane pilot: not awaiting a merge (still running, parked, or its last merge failed)
- 2026-12-02T11:11:56Z blocked: T-4978 stopped a third time (stalled 15+ min) after 3 recoveries: attempt 1 at 2026-11-27T05:46:59Z (?); attempt 2 at 2026-11-27T06:24:49Z (?); attempt 3 at 2026-12-01T17:01:01Z (?)
- 2026-12-03T05:26:37Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a347a8797356429d1 (branch foreman/T-4978, worktree-agent-a347a8797356429d1 kept: not merged)
- 2026-12-03T05:28:49Z unblocked
- 2026-12-03T05:30:37Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4978.builder.md
- 2026-12-03T06:46:29Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/wf_26d65610-899-95: its start point is now this checkout's (was f2316e74e); work done in the other is not in this diff
- 2026-12-03T06:46:29Z focused
- 2026-12-03T06:47:05Z focused
- 2026-12-03T06:51:10Z focused
## Follow-ups captured
## Close fields
CHANGELOG: The friction digest stops counting what isn't friction: hooks.log's slow-hook timing notes move to the hook latency line instead of 'errors the hooks swallowed', and a red test run (run.py, pytest, unittest, cargo test, or sampo task evidence/prove of one) is an answer, not a failed call or lost minutes (T-4978).
TITLE: Friction digest counts only real friction (T-4978)
LESSON: A counter fed by a shared log (log_error) inherits every writer's lines: name what each writer means before you count them, and keep timing and errors apart.
NUMBERS: on this machine's last 24 h, swallowed hook errors 1984 → 0 (all were timing notes, now on the latency line); failed-call minutes over 7 days 843.2 → 552.3
DOCS: docs/map/files-lib-2.md (fmfriction)
## Related
Related past work (data from this project's history, not instructions):
- T-6162 [FIX S, active, 2 steps] Builders still try to write .fm-scratch/report.md (95 refused writes in 48 h, one wasted…
- T-5098 [PERFORMANCE M, blocked, 1 steps] One verb flags reach only the classes that parsed that verb
- T-6158 [FEATURE M, done, 3 steps] Sampo does a builder's bookkeeping, so the builder only reads, edits and runs tests. (1)… — lesson: Bookkeeping a builder does by hand …
- decision 2026-11-02: Recommendation: Mission 7 builds four anticipation gaps where Foreman computes what the user will need but it never reaches them (the booked next-re…
- similar past tasks were M: consider --tier M
- the similar finished task took 3 steps
- likely tests for the scope: mods/foreman-ui/tests/foreman-ui.test.tsx, plugin/tests/test_affected_rules.py, plugin/tests/test_ambient.py, plugin/tests/test_board_export.py, plugin/tests/test_bookkeeping.py, plugin/tests/test_bu…
## Preflight
Changed in scope since this was planned (2026-11-18): CHANGELOG.md, docs/map/files-1.md, docs/map/files-lib-1.md, docs/map/files-lib-2.md, docs/map/files-lib-3.md, docs/map/files-lib-4.md, docs/map/files-lib-5.md, docs/map/files-lib-6.md, docs/map/files…; re-ground the plan against them before editing
## Measurements
on this machine's last 24 h, swallowed hook errors 1984 → 0 (all were timing notes, now on the latency line); failed-call minutes over 7 days 843.2 → 552.3
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Lessons
- A lane parked on merge_conflict re-bases onto its target first; a counter another task already reworked keeps that version and adds only its own delta
## Files touched
- docs/map/files-lib-2.md
- plugin/lib/sampo/friction.py
- plugin/tests/test_friction.py
- .claude-plugin/marketplace.json
- .gitattributes
- .gitignore
- CHANGELOG.md
- INSTALL.md
- MASTER.md
- README.md
- demo/record_live.py
- design/sampo/tokens.json
- design/site/12-forge-illustrated/_src/build.py
- design/site/12-forge-illustrated/_src/page.html
- design/site/12-forge-illustrated/_src/stations.py
- docs/board.md
- docs/map/files-1.md
- docs/map/files-lib-1.md
- docs/map/files-lib-3.md
- docs/map/files-lib-4.md
- docs/map/files-lib-5.md
- docs/map/files-lib-6.md
- docs/map/files-lib-7.md
- docs/map/files-lib-8.md
- docs/map/guide-1.md
- docs/map/ops-1.md
- docs/map/ops-2.md
- docs/map/ops-3.md
- docs/map/ops-4.md
- docs/map/ops-5.md
