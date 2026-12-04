---
id: T-9308
type: FIX
tier: S
status: blocked
priority: normal
scope: [plugin/lib/sampo/hooks.py, plugin/tests/test_hooks.py]
depends_on: []
source: discovered
created: 2026-12-01T07:49:25Z
updated: 2026-12-02T00:30:37Z
asked: derived
planned_by: run-plan
plan_verify: [python3 plugin/tests/run.py test_hooks.DurableWrites, python3 -m unittest plugin.tests.test_hooks]
lane: ~/.claude/foreman.lanes/T-9308
lane_branch: foreman/T-9308
base: b52c9de6616fc3ec982cafc1820b7f432c540ee4
base_tree: 65396b14bba0875488d756ccb1b0cbc1d59791ca
predict_minutes: 14
predict_attempts: 1
plan0_at: 2026-12-01T07:50:27Z
plan0_scope: [plugin/lib/sampo/hooks.py, plugin/tests/test_hooks.py]
lane_started: 2026-12-01T07:50:32Z
builder_model: haiku
paused_tree: 25f64ccaac87a5579e68b7ab3a1cdafb2a84701b
run_kept: ~/.claude/foreman.lanes/T-9308
parked_tip: b52c9de6616fc3ec982cafc1820b7f432c540ee4
parked_for: T-9791
---
# FIX: test_hooks DurableWrites::test_hook_caches_are_written_without_fsync fails in the full hooks run on HEAD (passes alone; KeyError held in the leads record)
## Raw request
> FIX: test_hooks DurableWrites::test_hook_caches_are_written_without_fsync fails in the full hooks run on HEAD (passes alone; KeyError held in the leads record)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] the test passes in the full hooks run — verify with `~/.local/share/uv/tools/pytest/bin/python -m pytest -q plugin/tests/test_hooks.py`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Reproduce the failure by running the full hooks suite with `python3 plugin/tests/run.py test_hooks` and capturing the KeyError from the leads record.
2. [x] Find the DurableWrites::test_hook_caches_are_written_without_fsync test and the earlier test in the same run that writes to the leads record.
3. [x] Identify the shared state that the earlier test leaves behind, such as a module-level cache or leads dict that is not reset in setUp or tearDown.
4. [x] Fix the leak by resetting that state in setUp or tearDown of the test class that owns it, or by making the hook cache writer create missing keys, whichever keeps the production path unchanged.
5. [ ] Re-run `python3 plugin/tests/run.py test_hooks.DurableWrites.test_hook_caches_are_written_without_fsync` to confirm it still passes alone, then run `python3 plugin/tests/run.py test_hooks` to confirm the full run passes.  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
- (step 1) `python3 -m unittest plugin.tests.test_hooks` → exit=1 on HEAD before the fix: ERROR DurableWrites.test_hook_caches_are_written_without_fsync KeyError 'held' (line 7934); FAIL Approvals.test_a_broad_typed_request… (T-9307's); Ran 724 tests in 380 s; log /tmp/t9308_full.log [tree 25f64ccaac87] (2026-12-01T08:00:27Z)
- (step 2) `read plugin/tests/test_hooks.py:7904-7935 DurableWrites; hooks._leads_hold (plugin/lib/sampo/hooks.py:2754) returns before writing held when time.monotonic() - _HOOK_T0 > 15 (_HOOK_T0 = import time, hooks.py:2583)` → found: the test calls _leads_hold with no clock reset; the held mark depends on the process age [tree 25f64ccaac87] (2026-12-01T08:00:30Z)
- (step 3) `aged-clock probe: hooks._HOOK_T0 set to monotonic()-60 then DurableWrites test → KeyError 'held' (reproduced at 60 s age; passes at a fresh clock)` → shared state = the module-level hook clock _HOOK_T0, aged by the earlier tests of a 380 s run [tree 25f64ccaac87] (2026-12-01T08:00:31Z)
- (step 4) `python3 plugin/tests/run.py test_hooks.DurableWrites` → exit 0 · Ran 2 tests in 15.4s (1 jobs, 14 at a time; slowest: DurableWrites 0s; cpu 10.4 s) / OK [ran] [tree 25f64ccaac87] [world c30dcdb9a4] (2026-12-01T08:00:50Z)
- (step 1) `python3 -m unittest plugin.tests.test_hooks` → ✗ exit 1 · Ran 779 tests in 285.3s (378 jobs, 14 at a time; slowest: Stop 86s, PreToolUse 31s, FmSwitchPrompt.test_fm_switch_forge_a_terminal_typing_tool_in_any_shape_refuses_the_next_switch 12s; cpu 430.2 s; waited 160 s of 285 s wall for a slot (56%), 1726 s summed over jobs; left free slots to others: a priority run 19 s of 285 s wall); 21 more green in the cache / FAILED (1 classes: test_hooks.Approvals.test_a_broad_typed_request_still_takes_the_pasted_build_hint) [ran] [tree 25f64ccaac87] [world c30dcdb9a4] (2026-12-01T08:02:13Z)
- (step 5) `python3 -m unittest plugin.tests.test_hooks` → ✗ exit 1 · Ran 749 tests in 322.7s (378 jobs, 14 at a time; slowest: Stop 77s, PreToolUse 30s, FmSwitchPrompt.test_fm_switch_forge_a_terminal_typing_tool_in_any_ … next_switch 13s; cpu 428.0 s; waited 209 s of 323 s wall for a slot (65%), 2423 s summed over jobs; left free slots to others: a priority run 45 s of 323 s wall); 21 more green in the cache; joined 8 classes from a run beside this one (test_hooks.CardCallBytes, test_hooks.GatePipe, test_hooks.HookClaudeShape, +5 more: 30 of this run's tests) / FAILED (1 classes: test_hooks.Approvals.test_a_broad_typed_request_still_takes_the_pasted_build_hint) [ran] [tree 25f64ccaac87] [world c30dcdb9a4] (2026-12-01T08:06:16Z)
- (ac 1) `~/.local/share/uv/tools/pytest/bin/python -m pytest -q plugin/tests/test_hooks.py` → ✗ exit 1 · FAILED plugin/tests/test_hooks.py::Approvals::test_a_broad_typed_request_still_takes_the_pasted_build_hint / 1 failed, 723 passed, 8 warnings, 538 subtests passed in 460.92s (0:07:40) [ran] [tree 25f64ccaac87] [world c30dcdb9a4] (2026-12-01T08:15:23Z)
- (step 1) `python3 -m unittest plugin.tests.test_hooks` → ✗ exit 1 · Ran 20 tests in 60.9s (20 jobs, 14 at a time; slowest: Approvals.test_busy_state_says_the_reply_was_not_recorded 4s, Approvals.test_other_replies_clear_without_granting 2s, Approvals.test_a_prompt_claude_sends_itself_never_answers_an_ask 2s; cpu 41.0 s; waited 27 s of 61 s wall for a slot (44%), 210 s summed over jobs; left free slots to others: a priority run 6 s of 61 s wall); 780 more green in the cache / FAILED (1 classes: test_hooks.Approvals.test_a_broad_typed_request_still_takes_the_pasted_build_hint) [ran] [tree 25f64ccaac87] [world c30dcdb9a4] (2026-12-01T08:15:23Z)
- (step 5) `python3 -m unittest plugin.tests.test_hooks` → ✗ exit 1 · Ran 20 tests in 60.9s (20 jobs, 14 at a time; slowest: Approvals.test_busy_state_says_the_reply_was_not_recorded 4s, Approvals.test_other_replies_clear_without_granting 2s, Approvals.test_a_prompt_claude_sends_itself_never_answers_an_ask 2s; cpu 41.0 s; waited 27 s of 61 s wall for a slot (44%), 210 s summed over jobs; left free slots to others: a priority run 6 s of 61 s wall); 780 more green in the cache / FAILED (1 classes: test_hooks.Approvals.test_a_broad_typed_request_still_takes_the_pasted_build_hint) [ran] [tree 25f64ccaac87] [world c30dcdb9a4] (2026-12-01T08:15:23Z)
## Log
- 2026-12-01T07:49:25Z created
- 2026-12-01T07:49:56Z planning pass: wrote steps from one model call
- 2026-12-01T07:50:04Z planning pass: scope plugin/lib/sampo/hooks.py, plugin/tests/test_hooks.py
- 2026-12-01T07:50:25Z lane: ~/.claude/foreman.lanes/T-9308 on foreman/T-9308
- 2026-12-01T07:50:27Z focused
- 2026-12-01T07:50:27Z predicted from its closes: 14 min, 1 attempt(s)
- 2026-12-01T08:15:35Z blocked: DurableWrites fix done and green (its 2 tests pass alone, in the full module run, and in the pytest run: 723 passed). Closing needs the whole test_hooks file green, and the one remaining failure there is Approvals.test_a_broad_typed_request_still_takes_the_pasted_build_hint, which is T-9307's task (running in its own lane). Fix change is uncommitted in this lane: plugin/tests/test_hooks.py (DurableWrites sets hooks._HOOK_T0). Finish with sampo task finish T-9308 once T-9307 lands on main.
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-8316 [FIX M, done, 8 steps] Batch: FIX: test_bench_hooks HotPathImports fa…; A task finished inside its lane commits…; Lane gates measure a task's … — lesson: a fast-f…
- T-6601 [FEATURE M, done, 8 steps] Batch: --export` and `--traces` can be passed …; - `announce` is a side effect inside th…; _cant_fail` runs only on cri… — lesson: A pi…
- T-8348 [FIX M, active, 8 steps] Batch: Regression: python3 plugin/tests/run.py…; Regression: python3 plugin/tests/run.py…; FIX: test_lanes RecoverAfter…
- decision 2026-11-27: The 8 test_hooks failures (Stop lead holds, SessionStart room cut, refused-start plan verbs) are pre-existing and not part of T-6756
- similar past tasks were M: consider --tier M
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_breaker.py, plugin/tests/test_hooks.py
