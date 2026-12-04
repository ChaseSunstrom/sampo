---
id: T-9307
type: FIX
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/hooks.py, plugin/tests/test_hooks.py]
depends_on: []
source: discovered
created: 2026-12-01T07:49:23Z
updated: 2026-12-01T10:40:44Z
asked: derived
planned_by: run-plan
plan_verify: [python3 plugin/tests/run.py test_hooks.Approvals, python3 -m unittest plugin.tests.test_hooks]
base: 6b39f343e5553f614fd3d10f8c215ba7b48fa692
base_tree: 719718b4590c8b4de2c469375699e17a6d8e7494
predict_minutes: 14
predict_attempts: 1
plan0_at: 2026-12-01T07:50:13Z
plan0_scope: [plugin/lib/sampo/hooks.py, plugin/tests/test_hooks.py]
builder_model: haiku
ptier: small
ptier_why: claimed S
verified: ok
review_tree: c002596966f1
deferred_to: T-9364
deferred_tree: c002596966f1
reviewed_tip: eb082236649b51e9810c18c7277522bbdbd5089d
accepted_tip: eb082236649b51e9810c18c7277522bbdbd5089d
accepted_at: 1796119077.5
pilot_outcome: accepted
pilot_reason: 
lane_stop: merged 2026-12-01T10:40:39Z
lane_stop_tip: be71ce29093536290f6fe9a9ff433c7d787cad1c
recoveries: [run_unfinished@2026-12-01T09:30:43Z]
predict_noted: 2026-12-01T09:31:03Z
builder_returned: 2026-12-01T09:51:39Z
returned_tip: 81547f10d61ca6ffad72fe63a449c46f799844bb
---
# FIX: test_hooks Approvals::test_a_broad_typed_request_still_takes_the_pasted_build_hint fails on HEAD (session-start hint shows Broad request beside Build request)
## Raw request
> FIX: test_hooks Approvals::test_a_broad_typed_request_still_takes_the_pasted_build_hint fails on HEAD (session-start hint shows Broad request beside Build request)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] the test passes on trunk — verify with `~/.local/share/uv/tools/pytest/bin/python -m pytest -q plugin/tests/test_hooks.py -k test_a_broad_typed_request_still_takes_the_pasted_build_hint`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] Reproduce the failure by running `python3 plugin/tests/run.py test_hooks.Approvals.test_a_broad_typed_request_still_takes_the_pasted_build_hint` and recording the assertion output.
2. [x] Find the session-start hint code in plugin/hooks that renders the 'Broad request' label beside the 'Build request' label.
3. [x] Change the hint logic so a pasted build hint takes precedence over a broad typed request, and the session-start hint shows only the build request.
4. [x] Re-run `python3 plugin/tests/run.py test_hooks.Approvals.test_a_broad_typed_request_still_takes_the_pasted_build_hint` until it passes.
5. [x] Run `python3 plugin/tests/run.py test_hooks` to confirm no other Approvals test regresses.
## Resume here
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_hooks.Approvals` → ✗ exit 1 · Ran 16 tests in 15.5s (16 jobs, 14 at a time; slowest: Approvals.test_busy_state_says_the_reply_was_not_recorded 4s, Approvals.test_other_replies_clear_without_granting 3s, Approvals.test_a_prompt_claude_sends_itself_never_answers_an_ask 2s; cpu 19.3 s) / FAILED (1 classes: test_hooks.Approvals.test_a_broad_typed_request_still_takes_the_pasted_build_hint) [ran] [tree 65396b14bba0] [world c30dcdb9a4] (2026-12-01T07:51:17Z)
- (step 4) `python3 plugin/tests/run.py test_hooks.Approvals` → exit 0 · Ran 0 tests in 6.0s (0 jobs, 14 at a time; slowest: ; cpu 5.6 s); 16 more green in the cache / OK [ran] [tree 98fafe8537d9] [world c30dcdb9a4] (2026-12-01T07:53:50Z)
- (step 5) `python3 -m unittest plugin.tests.test_hooks` → exit 0 · Ran 668 tests in 302.4s (363 jobs, 14 at a time; slowest: Stop 75s, PreToolUse 33s, FmSwitchPrompt.test_fm_switch_forge_a_terminal_typing_tool_in_any_shape_refuses_the_next_switch 11s; cpu 396.1 s; waited 175 s of 302 s wall for a slot (58%), 2006 s summed over jobs; left free slots to others: a priority run 43 s of 302 s wall); 35 more green in the cache; joined 14 classes from a run beside this one (test_anergy.Anergy, test_hooks.ActiveIndexNoStat, test_hooks.AgentFit, +11 more: 97 of this run's tests) / OK [ran] [tree 98fafe8537d9] [world c30dcdb9a4] (2026-12-01T08:06:29Z)
- `python3 plugin/tests/run.py test_hooks.Approvals` → ✗ exit 1 · Ran 16 tests in 23.2s (16 jobs, 14 at a time; slowest: Approvals.test_busy_state_says_the_reply_was_not_recorded 4s, Approvals.test_other_replies_clear_without_granting 2s, Approvals.test_a_prompt_claude_sends_itself_never_answers_an_ask 2s; cpu 25.0 s; waited 6 s of 23 s wall for a slot (27%), 44 s summed over jobs; left free slots to others: a priority run 1 s of 23 s wall) / FAILED (1 classes: test_hooks.Approvals.test_a_broad_typed_request_still_takes_the_pasted_build_hint) (start tree + this task's tests) [ran] [tree 98fafe8537d9] [world c30dcdb9a4] (2026-12-01T08:07:09Z)
- `python3 plugin/tests/run.py test_hooks.Approvals` → exit 0 · Ran 0 tests in 8.8s (0 jobs, 14 at a time; slowest: ; cpu 7.2 s); 16 more green in the cache / OK [ran] [tree 98fafe8537d9] [world c30dcdb9a4] (2026-12-01T08:07:09Z)
- (ac 1) `~/.local/share/uv/tools/pytest/bin/python -m pytest -q plugin/tests/test_hooks.py -k test_a_broad_typed_request_still_takes_the_pasted_build_hint` → exit 0 · .                                                                        [100%] / 1 passed, 723 deselected in 1.78s [ran] [tree 98fafe8537d9] [world c30dcdb9a4] (2026-12-01T08:07:42Z)
- (step 2) `python3 plugin/tests/run.py test_hooks.Approvals` → exit 0 · reused: the same command passed on this tree and world at 2026-12-01T08:07:09Z [ran] [tree 98fafe8537d9] [world c30dcdb9a4] (2026-12-01T08:07:42Z)
- (step 3) `python3 plugin/tests/run.py test_hooks.Approvals` → exit 0 · reused: the same command passed on this tree and world at 2026-12-01T08:07:09Z [ran] [tree 98fafe8537d9] [world c30dcdb9a4] (2026-12-01T08:07:42Z)
- (audit self) `self: 3-line change in user_prompt_submit (plugin/lib/sampo/hooks.py). A pasted build log's words are computed once; the broad line yields to them; the think fallback is unchanged. With no paste the path is identical to before. Diff reviewed. Targeted Approvals run green; the full test_hooks module passed in the recorded step-5 run; one flaky DurableWrites error seen in a separate run belongs to T-9308` → no findings [tree 98fafe8537d9] (2026-12-01T08:07:42Z)
- (ac 1) `~/.local/share/uv/tools/pytest/bin/python -m pytest -q plugin/tests/test_hooks.py -k test_a_broad_typed_request_still_takes_the_pasted_build_hint` → exit 0 · .                                                                        [100%] / 1 passed, 723 deselected in 0.57s [ran] [tree 32f7a507e20fbaaccb10564d8ba6d1b9ecf0a1ea] [world c30dcdb9a4] (2026-12-01T08:08:43Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 32f7a507e20f] (2026-12-01T08:12:40Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 32f7a507e20f] (2026-12-01T08:12:40Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 32f7a507e20f] (2026-12-01T08:12:41Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 32f7a507e20f] (2026-12-01T08:12:41Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree ea1a1729a577] (2026-12-01T08:16:35Z)
- (audit intent) `fm audit run (findings deferred to T-9325)` → ok [tree ea1a1729a577] (2026-12-01T08:16:36Z)
- (audit edge) `fm audit run (findings deferred to T-9325)` → ok [tree ea1a1729a577] (2026-12-01T08:16:37Z)
- (audit operator) `fm audit run (findings deferred to T-9325)` → ok [tree ea1a1729a577] (2026-12-01T08:16:39Z)
- (audit maintainer) `fm audit run (findings deferred to T-9325)` → ok [tree ea1a1729a577] (2026-12-01T08:16:39Z)
- (step 5) `python3 plugin/tests/run.py test_hooks.Approvals` → exit 0 · Ran 17 tests in 17.9s (17 jobs, 14 at a time; slowest: Approvals.test_busy_state_says_the_reply_was_not_recorded 4s, Approvals.test_other_replies_clear_without_granting 2s, Approvals.test_a_prompt_claude_sends_itself_never_answers_an_ask 1s; cpu 22.3 s) / OK [ran] [tree 0e5a89c8600c] [world c30dcdb9a4] (2026-12-01T09:47:17Z)
- (step 5) `python3 -m unittest plugin.tests.test_hooks` → Ran 725 tests in 327.803s - OK (full run log ~/.cache/t9307-hooks.log, exit 0) [tree 0e5a89c8600c] (2026-12-01T09:47:22Z)
- `python3 plugin/tests/run.py test_hooks.Approvals.test_a_typed_skill_request_with_a_pasted_build_log_keeps_its_own_hint` → ✗ exit 1 · Ran 1 tests in 12.0s (1 jobs, 14 at a time; slowest: Approvals 0s; cpu 10.7 s) / FAILED (1 classes: test_hooks.Approvals) (start tree + this task's tests) [ran] [tree 0e5a89c8600c] [world c30dcdb9a4] (2026-12-01T09:47:58Z)
- `python3 plugin/tests/run.py test_hooks.Approvals.test_a_typed_skill_request_with_a_pasted_build_log_keeps_its_own_hint` → exit 0 · Ran 1 tests in 7.2s (1 jobs, 14 at a time; slowest: Approvals 0s; cpu 6.7 s) / OK [ran] [tree 0e5a89c8600c] [world c30dcdb9a4] (2026-12-01T09:47:58Z)
- `python3 plugin/tests/run.py test_hooks.Approvals` → exit 0 · Ran 17 tests in 27.3s (1 jobs, 14 at a time; slowest: Approvals 13s; cpu 22.0 s) / OK [ran] [tree 6671c773790d] [world c30dcdb9a4] (2026-12-01T09:48:54Z)
- (audit self) `self: re-read the commit diff: the sweep line's gate equals the label's (typed think in '' or coverage), pasted build precedence unchanged; the test edit only resets _HOOK_T0 like tests at 6103/6114; full python3 -m unittest plugin.tests.test_hooks: 725 OK` → no findings [tree 6671c773790d] (2026-12-01T09:48:54Z)
- (ac 1) `~/.local/share/uv/tools/pytest/bin/python -m pytest -q plugin/tests/test_hooks.py -k test_a_broad_typed_request_still_takes_the_pasted_build_hint` → exit 0 · .                                                                        [100%] / 1 passed, 724 deselected in 1.16s [ran] [tree 6671c773790d4f815b2fc5c73f47dc9a2e812dc8] [world c30dcdb9a4] (2026-12-01T09:51:41Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 6671c773790d] (2026-12-01T09:54:27Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 6671c773790d] (2026-12-01T09:54:27Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 6671c773790d] (2026-12-01T09:54:28Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 6671c773790d] (2026-12-01T09:54:28Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree c002596966f1] (2026-12-01T09:57:52Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree c002596966f1] (2026-12-01T09:57:53Z)
- (audit intent) `fm audit run (findings deferred to T-9364)` → ok [tree c002596966f1] (2026-12-01T09:57:53Z)
- (audit edge) `fm audit run (findings deferred to T-9364)` → ok [tree c002596966f1] (2026-12-01T09:57:53Z)
- (audit maintainer) `fm audit run (findings deferred to T-9364)` → ok [tree c002596966f1] (2026-12-01T09:57:54Z)
## Log
- 2026-12-01T07:49:23Z created
- 2026-12-01T07:49:56Z planning pass: wrote steps from one model call
- 2026-12-01T07:50:03Z planning pass: scope plugin/lib/sampo/hooks.py, plugin/tests/test_hooks.py
- 2026-12-01T07:50:11Z lane: ~/.claude/foreman.lanes/T-9307 on foreman/T-9307
- 2026-12-01T07:50:13Z focused
- 2026-12-01T07:50:13Z predicted from its closes: 14 min, 1 attempt(s)
- 2026-12-01T07:50:32Z focused
- 2026-12-01T08:07:59Z done
- 2026-12-01T08:08:16Z committed 139dc17cfd (2 files)
- 2026-12-01T08:08:40Z fm run: its session returned; the lane pilot reviews it
- 2026-12-01T08:34:33Z left out of a merge train: its merge turns the repo-shape classes red (test_hooks.Approvals)
- 2026-12-01T08:34:34Z land: parked: its merge turns the repo-shape classes red (test_hooks.Approvals)
- 2026-12-01T09:48:21Z scope: CHANGELOG.md: one user-facing line for the T-9307 hint fix (the session-start hint, a typed skill request); hooks.py and test_hooks.py: the hint code and its test named in the brief
- 2026-12-01T09:49:21Z done
- 2026-12-01T09:49:31Z committed 81547f10d6 (1 file)
- 2026-12-01T09:51:39Z fm run: its session returned; the lane pilot reviews it
- 2026-12-01T10:40:39Z merged foreman/T-9307 in merge train
- 2026-12-01T10:40:44Z lane removed: ~/.claude/foreman.lanes/T-9307
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6807 [FEATURE L, blocked, 4 steps] Batch: Unknown verbs keep costing calls: 'samp…; core.py:7220` — `finished_lanes` reads …; A builder's lane lands befor… — lesson: A…
- T-9300 [FIX M, planned, 12 steps] Trunk red: test fixtures behind intended behaviour changes (audit_prep, drive_wait, foresight_dates, builder.Contract, cardauthor.Grow,…
- T-6668 [FIX L, active, 8 steps] Batch: The guard refuses scratch .py drafts th…; Builders hit Claude Code's worktree iso…; A heredoc write of a scratch… — lesson: a new …
- decision 2026-12-01: T-8320: Approvals routing failure is pre-existing; not fixed here
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_breaker.py, plugin/tests/test_hooks.py
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Plan gaps
- failed first: step 1 Reproduce the failure by running `python3 plugin/tests/run.py test_hooks.Approvals.test_a_broad_typ…
## Files touched
- plugin/lib/sampo/hooks.py
- CHANGELOG.md
- plugin/tests/test_hooks.py
## Lessons
- a broad line and a category label must share one gate, or the broad line spends the budget the category needs; a module-level clock (_HOOK_T0) ages in long runs, so tests reset it
