---
id: T-6752
type: FIX
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/spar.py, plugin/lib/sampo/hooks.py, plugin/tests/test_spar.py, plugin/hooks/hook, plugin/tests/test_hooks.py]
depends_on: []
source: spar
created: 2026-11-26T01:50:59Z
updated: 2026-11-30T04:06:24Z
asked: derived
batch: [T-4450, T-4549, T-4622, T-4697, T-4886, T-5392, T-5394, T-5418]
planned_by: run-plan
plan_verify: [python3 -m pytest plugin/tests/test_spar.py -q]
lane_branch: foreman/T-6752
base: 02125930595c0c2fbbcc3c3df9fa04e8702f43f7
base_tree: 3637de06aeb9b112ae389784a80ef2c2268dcd34
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-30T02:30:04Z
plan0_scope: [plugin/lib/sampo/spar.py, plugin/lib/sampo/hooks.py, plugin/tests/test_spar.py]
builder_model: haiku
review_tree: c520816bc7b3
ptier: risky
ptier_why: hook, guard, schema or migration path: plugin/hooks/hook
verified: strong
unproven: [meaning]
builder_returned: 2026-11-30T02:46:02Z
returned_tip: 238dd677ba439ae43e190cc295bd31fde0a00afc
reviewed_tip: a2bdbfd86600e80693396f18550b4681da4d55c7
accepted_tip: a2bdbfd86600e80693396f18550b4681da4d55c7
accepted_at: 1796007306.6
pilot_outcome: accepted
pilot_reason: 
lane_stop: refused 2026-11-30T04:06:24Z
lane_stop_tip: a2bdbfd86600e80693396f18550b4681da4d55c7
---
# Batch: Spar:fcdc7907ff90 UserPromptSubmit: Uni…; Spar:d1fe72d50233 UserPromptSubmit: Key…; Spar:04ec244836ee PostToolUs…
## Raw request
> T-4450: spar:fcdc7907ff90 UserPromptSubmit: UnicodeDecodeError: 'utf-8' codec can't decode byte 0xed in position 61: invalid continuation byte
> 
> A hook crashed on mutant 12 of seed 1862863035. Replay it in a sandboxed temp home:
>   sampo spar --seed 1862863035 --replay 12
> 
> stderr tail:
> Traceback (most recent call last):
>   File "~/.claude/foreman/plugin/hooks/hook", line 159, in <module>
>     _data = STDIN.decode("utf-8", "replace") if STDIN is not None else sys.stdin.read()
>                                                                        ~~~~~~~~~~~~~~^^
>   File "<frozen codecs>", line 325, in decode
> UnicodeDecodeError: 'utf-8' codec can't decode byte 0xed in position 61: invalid continuation byte
> T-4549: spar:d1fe72d50233 UserPromptSubmit: KeyError: 'resume_after_reload'
> 
> A hook crashed on mutant 13 of seed 862356802. Replay it in a sandboxed temp home:
>   sampo spar --seed 862356802 --replay 13
> 
> stderr tail:
> 2026-11-13T08:30:15Z UserPromptSubmit Traceback (most recent call last):
>   File "~/.claude/foreman/plugin/lib/sampo/hooks.py", line 185, in _run
>     out = handler(payload) if handler else None
>           ~~~~~~~^^^^^^^^^
>   File "~/.claude/foreman/plugin/lib/sampo/hooks.py", line 1958, in user_prompt_submit
>     meta.pop("resume_after_reload")  # T-0145: the reloaded mod's prompt (or the user's) resumed it
>     ~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^
> KeyError: 'resume_after_reload'
> T-4622: spar:04ec244836ee PostToolUseValidate: UnicodeDecodeError: 'utf-8' codec can't decode byte 0xed in position 97: invalid continuation byte
> 
> A hook crashed on mutant 33 of seed 1418114555. Replay it in a sandboxed temp home:
>   sampo spar --seed 1418114555 --replay 33
> 
> stderr tail:
> Traceback (most recent call last):
>   File "~/.claude/foreman/plugin/hooks/hook", line 159, in <module>
>     _data = STDIN.decode("utf-8", "replace") if STDIN is not None else sys.stdin.read()
>                                                                        ~~~~~~~~~~~~~~^^
>   File "<frozen codecs>", line 325, in decode
> UnicodeDecodeError: 'utf-8' codec can't decode byte 0xed in position 97: invalid continuation byte
> T-4697: spar:74fb7246c14e PostToolUseFailure: UnicodeDecodeError: 'utf-8' codec can't decode byte 0xed in position 110: invalid continuation byte
> 
> A hook crashed on mutant 40 of seed 881083702. Replay it in a sandboxed temp home:
>   sampo spar --seed 881083702 --replay 40
> 
> stderr tail:
> Traceback (most recent call last):
>   File "~/.claude/foreman/plugin/hooks/hook", line 159, in <module>
>     _data = STDIN.decode("utf-8", "replace") if STDIN is not None else sys.stdin.read()
>                                                                        ~~~~~~~~~~~~~~^^
>   File "<frozen codecs>", line 325, in decode
> UnicodeDecodeError: 'utf-8' codec can't decode byte 0xed in position 110: invalid continuation byte
> T-4886: spar:a52a3c2bd47f PostModelSwitch: UnicodeDecodeError: 'utf-8' codec can't decode byte 0xed in position 130: invalid continuation byte
> 
> A hook crashed on mutant 54 of seed 1161101248. Replay it in a sandboxed temp home:
>   sampo spar --seed 1161101248 --replay 54
> 
> stderr tail:
> Traceback (most recent call last):
>   File "~/.claude/foreman/plugin/hooks/hook", line 176, in <module>
>     _data = STDIN.decode("utf-8", "replace") if STDIN is not None else sys.stdin.read()
>                                                                        ~~~~~~~~~~~~~~^^
>   File "<frozen codecs>", line 325, in decode
> UnicodeDecodeError: 'utf-8' codec can't decode byte 0xed in position 130: invalid continuation byte
> T-5392: spar:8d2ad8ec4ff8 SubagentStartContext: UnicodeDecodeError: 'utf-8' codec can't decode byte 0xed in position 59: invalid continuation byte
> 
> A hook crashed on mutant 89 of seed 360864088. Replay it in a sandboxed temp home:
>   sampo spar --seed 360864088 --replay 89
> 
> stderr tail:
> Traceback (most recent call last):
>   File "~/.claude/foreman/plugin/hooks/hook", line 176, in <module>
>     _data = STDIN.decode("utf-8", "replace") if STDIN is not None else sys.stdin.read()
>                                                                        ~~~~~~~~~~~~~~^^
>   File "<frozen codecs>", line 325, in decode
> UnicodeDecodeError: 'utf-8' codec can't decode byte 0xed in position 59: invalid continuation byte
> T-5394: spar:7c9692129e5d MessageDisplay: UnicodeDecodeError: 'utf-8' codec can't decode byte 0xed in position 54: invalid continuation byte
> 
> A hook crashed on mutant 103 of seed 360864088. Replay it in a sandboxed temp home:
>   sampo spar --seed 360864088 --replay 103
> 
> stderr tail:
> Traceback (most recent call last):
>   File "~/.claude/foreman/plugin/hooks/hook", line 176, in <module>
>     _data = STDIN.decode("utf-8", "replace") if STDIN is not None else sys.stdin.read()
>                                                                        ~~~~~~~~~~~~~~^^
>   File "<frozen codecs>", line 325, in decode
> UnicodeDecodeError: 'utf-8' codec can't decode byte 0xed in position 54: invalid continuation byte
> T-5418: spar:68dd279b6cd2 PermissionRequest: UnicodeDecodeError: 'utf-8' codec can't decode byte 0xed in position 88: invalid continuation byte
> 
> A hook crashed on mutant 124 of seed 239166533. Replay it in a sandboxed temp home:
>   sampo spar --seed 239166533 --replay 124
> 
> stderr tail:
> Traceback (most recent call last):
>   File "~/.claude/foreman/plugin/hooks/hook", line 176, in <module>
>     _data = STDIN.decode("utf-8", "replace") if STDIN is not None else sys.stdin.read()
>                                                                        ~~~~~~~~~~~~~~^^
>   File "<frozen codecs>", line 325, in decode
> UnicodeDecodeError: 'utf-8' codec can't decode byte 0xed in position 88: invalid continuation byte
## Interpretation
Reading 1: do T-4450, T-4549, T-4622, T-4697, T-4886, T-5392, T-5394, T-5418 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6752. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-4450: Spar:fcdc7907ff90 UserPromptSubmit: UnicodeDecodeError: 'utf-8' codec can't decode byte… works — verify with `python3 plugin/tests/run.py test_hooks -k test_stdin_bad_utf8_user_prompt_submit`
- [x] T-4549: Spar:d1fe72d50233 UserPromptSubmit: KeyError: 'resume_after_reload' works — verify with `python3 plugin/tests/run.py test_hooks -k test_user_prompt_submit_missing_resume_flag`
- [x] T-4622: Spar:04ec244836ee PostToolUseValidate: UnicodeDecodeError: 'utf-8' codec can't decode… works — verify with `python3 plugin/tests/run.py test_hooks -k test_post_tool_use_validate_bad_utf8`
- [x] T-4697: Spar:74fb7246c14e PostToolUseFailure: UnicodeDecodeError: 'utf-8' codec can't decode… works — verify with `python3 plugin/tests/run.py test_hooks -k test_post_tool_use_failure_bad_utf8`
- [x] T-4886: Spar:a52a3c2bd47f PostModelSwitch: UnicodeDecodeError: 'utf-8' codec can't decode byte… works — verify with `python3 plugin/tests/run.py test_hooks -k test_post_model_switch_bad_utf8`
- [x] T-5392: Spar:8d2ad8ec4ff8 SubagentStartContext: UnicodeDecodeError: 'utf-8' codec can't decode… works — verify with `python3 plugin/tests/run.py test_hooks -k test_subagent_start_context_bad_utf8`
- [x] T-5394: Spar:7c9692129e5d MessageDisplay: UnicodeDecodeError: 'utf-8' codec can't decode byte… works — verify with `python3 plugin/tests/run.py test_hooks -k test_message_display_bad_utf8`
- [x] T-5418: Spar:68dd279b6cd2 PermissionRequest: UnicodeDecodeError: 'utf-8' codec can't decode byte… works — verify with `python3 plugin/tests/run.py test_hooks -k test_permission_request_bad_utf8`
## Non-goals
## Approach (options → choice → why)
1. use what exists: the hook stdin read at plugin/hooks/hook line 159 and the handler catch in hooks.py _run. Fails if: the crash happens before _run catches anything, so one wrapper must handle the top-level read. 2. do less: patch each crashing read with errors replaced. Likely outcome: the same unguarded reads stay in the other hooks. 3. drop hook handlers that fail on bad input. Fails if: valid hooks lose behavior. Choice 1 (70%): decode with replace at the one read point, keep handler exceptions caught in _run, and make the pop in user_prompt_submit take a default instead of raising KeyError.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_hooks.py, plugin/tests/test_lanes.py, plugin/lib/sampo/core.py, plugin/lib/sampo/lanes.py, plugin/tests/test_cost.py; past FIXes T-6441, T-6689, T-6706, T-6756, T-7358.
## Execution prompt
## Steps
1. [x] T-4450: Spar:fcdc7907ff90 UserPromptSubmit: UnicodeDecodeError: 'utf-8' codec can't decode byte…
2. [x] T-4549: Spar:d1fe72d50233 UserPromptSubmit: KeyError: 'resume_after_reload'
3. [x] T-4622: Spar:04ec244836ee PostToolUseValidate: UnicodeDecodeError: 'utf-8' codec can't decode…
4. [x] T-4697: Spar:74fb7246c14e PostToolUseFailure: UnicodeDecodeError: 'utf-8' codec can't decode…
5. [x] T-4886: Spar:a52a3c2bd47f PostModelSwitch: UnicodeDecodeError: 'utf-8' codec can't decode byte…
6. [x] T-5392: Spar:8d2ad8ec4ff8 SubagentStartContext: UnicodeDecodeError: 'utf-8' codec can't decode…
7. [x] T-5394: Spar:7c9692129e5d MessageDisplay: UnicodeDecodeError: 'utf-8' codec can't decode byte…
8. [x] T-5418: Spar:68dd279b6cd2 PermissionRequest: UnicodeDecodeError: 'utf-8' codec can't decode byte…
## Resume here
## Docs impact
none: the hook's stdin fallback changes no documented behaviour; a hook that gets bytes that are not UTF-8 now reads them with replacement instead of a traceback
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_hooks -k test_stdin_bad_utf8_user_prompt_submit` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: SparCrashes 0s; cpu 1.4 s) / OK [ran] [tree 6362a9bf6ea1] [world c30dcdb9a4] (2026-11-30T02:31:47Z)
- (step 2) `python3 plugin/tests/run.py test_hooks -k test_user_prompt_submit_missing_resume_flag` → exit 0 · Ran 1 tests in 2.1s (1 jobs, 16 at a time; slowest: SparCrashes 1s; cpu 1.6 s) / OK [ran] [tree 6362a9bf6ea1] [world c30dcdb9a4] (2026-11-30T02:31:52Z)
- (step 3) `python3 plugin/tests/run.py test_hooks -k test_post_tool_use_validate_bad_utf8` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: SparCrashes 0s; cpu 1.4 s) / OK [ran] [tree 6362a9bf6ea1] [world c30dcdb9a4] (2026-11-30T02:31:55Z)
- (step 4) `python3 plugin/tests/run.py test_hooks -k test_post_tool_use_failure_bad_utf8` → exit 0 · Ran 1 tests in 1.9s (1 jobs, 16 at a time; slowest: SparCrashes 0s; cpu 1.4 s) / OK [ran] [tree 6362a9bf6ea1] [world c30dcdb9a4] (2026-11-30T02:31:58Z)
- (step 5) `python3 plugin/tests/run.py test_hooks -k test_post_model_switch_bad_utf8` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: SparCrashes 0s; cpu 1.4 s) / OK [ran] [tree 6362a9bf6ea1] [world c30dcdb9a4] (2026-11-30T02:32:01Z)
- (step 6) `python3 plugin/tests/run.py test_hooks -k test_subagent_start_context_bad_utf8` → exit 0 · Ran 1 tests in 2.0s (1 jobs, 16 at a time; slowest: SparCrashes 0s; cpu 1.4 s) / OK [ran] [tree 6362a9bf6ea1] [world c30dcdb9a4] (2026-11-30T02:32:04Z)
- (step 7) `python3 plugin/tests/run.py test_hooks -k test_message_display_bad_utf8` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: SparCrashes 0s; cpu 1.4 s) / OK [ran] [tree 6362a9bf6ea1] [world c30dcdb9a4] (2026-11-30T02:32:07Z)
- (step 8) `python3 plugin/tests/run.py test_hooks -k test_permission_request_bad_utf8` → exit 0 · Ran 1 tests in 11.0s (1 jobs, 16 at a time; slowest: SparCrashes 0s; cpu 1.4 s; waited 9 s of 11 s wall for a slot (82%), 9 s summed over jobs) / OK [ran] [tree 6362a9bf6ea1] [world c30dcdb9a4] (2026-11-30T02:32:19Z)
- `python3 plugin/tests/run.py test_hooks -k bad_utf8` → ✗ exit 1 · Ran 7 tests in 11.6s (1 jobs, 16 at a time; slowest: SparCrashes 1s; cpu 7.4 s) / FAILED (1 classes: test_hooks.SparCrashes) (start tree + this task's tests) [ran] [tree 6362a9bf6ea1] [world c30dcdb9a4] (2026-11-30T02:32:51Z)
- `python3 plugin/tests/run.py test_hooks -k bad_utf8` → exit 0 · Ran 7 tests in 10.5s (1 jobs, 16 at a time; slowest: SparCrashes 1s; cpu 2.0 s; waited 8 s of 11 s wall for a slot (74%), 8 s summed over jobs) / OK [ran] [tree 6362a9bf6ea1] [world c30dcdb9a4] (2026-11-30T02:32:51Z)
- (audit intent) `sampo:fm-reviewer aedad099eb2e7e057` → approve with nits, 2 findings [tree 6362a9bf6ea1] (2026-11-30T02:34:51Z)
- (audit adversary) `sampo:fm-reviewer aedad099eb2e7e057` → approve with nits, 0 findings [tree 6362a9bf6ea1] (2026-11-30T02:34:51Z)
- (audit edge) `sampo:fm-reviewer aedad099eb2e7e057` → approve with nits, 0 findings [tree 6362a9bf6ea1] (2026-11-30T02:34:51Z)
- (audit operator) `sampo:fm-reviewer aedad099eb2e7e057` → approve with nits, 0 findings [tree 6362a9bf6ea1] (2026-11-30T02:34:51Z)
- (audit maintainer) `sampo:fm-reviewer aedad099eb2e7e057` → approve with nits, 1 finding [tree 6362a9bf6ea1] (2026-11-30T02:34:51Z)
- (audit intent) `read the diff against AC1-AC8 and the four named-test lines` → T-4549 already guarded in base and pinned by a new test; spar replay of mutant 12 no longer crashes; no blocking findings [tree 3532333701a1] (2026-11-30T02:36:17Z)
- (audit adversary) `bad-UTF-8 stdin payloads to the fallback` → uncaught it exited 1 (Claude Code reads allow): the fail-open is closed; replacement decode opens no new one [tree 3532333701a1] (2026-11-30T02:36:18Z)
- (audit edge) `bytes 0xed lead, valid UTF-8, empty stdin, STDIN None path` → U+FFFD for bad bytes, valid and empty input unchanged; fallback runs only when the Python target is unavailable [tree 3532333701a1] (2026-11-30T02:36:19Z)
- (audit operator) `per-call cost and install surface` → no per-call work added; no default, registration or install change [tree 3532333701a1] (2026-11-30T02:36:19Z)
- (audit maintainer) `dead parameter, comments, sibling hooks` → unused expect_rc removed; siblings captured on T-5109's follow-ups [tree 3532333701a1] (2026-11-30T02:36:20Z)
- (step 1) `python3 plugin/tests/run.py test_hooks -k test_stdin_bad_utf8_user_prompt_submit` → exit 0 · Ran 1 tests in 22.8s (1 jobs, 16 at a time; slowest: SparCrashes 1s; cpu 1.6 s; waited 20 s of 23 s wall for a slot (88%), 20 s summed over jobs) / OK [ran] [tree 3532333701a1] [world c30dcdb9a4] (2026-11-30T02:36:48Z)
- (step 2) `python3 plugin/tests/run.py test_hooks -k test_user_prompt_submit_missing_resume_flag` → exit 0 · Ran 1 tests in 7.9s (1 jobs, 16 at a time; slowest: SparCrashes 1s; cpu 1.7 s) / OK [ran] [tree 3532333701a1] [world c30dcdb9a4] (2026-11-30T02:36:57Z)
- (step 3) `python3 plugin/tests/run.py test_hooks -k test_post_tool_use_validate_bad_utf8` → exit 0 · Ran 1 tests in 6.3s (1 jobs, 16 at a time; slowest: SparCrashes 0s; cpu 1.4 s) / OK [ran] [tree 3532333701a1] [world c30dcdb9a4] (2026-11-30T02:37:05Z)
- (step 4) `python3 plugin/tests/run.py test_hooks -k test_post_tool_use_failure_bad_utf8` → exit 0 · Ran 1 tests in 8.4s (1 jobs, 16 at a time; slowest: SparCrashes 0s; cpu 1.5 s; waited 6 s of 8 s wall for a slot (70%), 6 s summed over jobs) / OK [ran] [tree 3532333701a1] [world c30dcdb9a4] (2026-11-30T02:37:15Z)
- (step 5) `python3 plugin/tests/run.py test_hooks -k test_post_model_switch_bad_utf8` → exit 0 · Ran 1 tests in 8.3s (1 jobs, 16 at a time; slowest: SparCrashes 0s; cpu 1.4 s; waited 6 s of 8 s wall for a slot (74%), 6 s summed over jobs) / OK [ran] [tree 3532333701a1] [world c30dcdb9a4] (2026-11-30T02:37:24Z)
- (step 6) `python3 plugin/tests/run.py test_hooks -k test_subagent_start_context_bad_utf8` → exit 0 · Ran 1 tests in 5.0s (1 jobs, 16 at a time; slowest: SparCrashes 0s; cpu 1.5 s) / OK [ran] [tree 3532333701a1] [world c30dcdb9a4] (2026-11-30T02:37:31Z)
- (step 7) `python3 plugin/tests/run.py test_hooks -k test_message_display_bad_utf8` → exit 0 · Ran 1 tests in 2.0s (1 jobs, 16 at a time; slowest: SparCrashes 0s; cpu 1.4 s) / OK [ran] [tree 3532333701a1] [world c30dcdb9a4] (2026-11-30T02:37:34Z)
- (step 8) `python3 plugin/tests/run.py test_hooks -k test_permission_request_bad_utf8` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: SparCrashes 0s; cpu 1.3 s) / OK [ran] [tree 3532333701a1] [world c30dcdb9a4] (2026-11-30T02:37:36Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k test_stdin_bad_utf8_user_prompt_submit` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T02:36:48Z [ran] [tree 3532333701a1] [world c30dcdb9a4] (2026-11-30T02:38:32Z)
- (ac 2) `python3 plugin/tests/run.py test_hooks -k test_user_prompt_submit_missing_resume_flag` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T02:36:57Z [ran] [tree 3532333701a1] [world c30dcdb9a4] (2026-11-30T02:38:32Z)
- (ac 3) `python3 plugin/tests/run.py test_hooks -k test_post_tool_use_validate_bad_utf8` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T02:37:05Z [ran] [tree 3532333701a1] [world c30dcdb9a4] (2026-11-30T02:38:32Z)
- (ac 4) `python3 plugin/tests/run.py test_hooks -k test_post_tool_use_failure_bad_utf8` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T02:37:15Z [ran] [tree 3532333701a1] [world c30dcdb9a4] (2026-11-30T02:38:32Z)
- (ac 5) `python3 plugin/tests/run.py test_hooks -k test_post_model_switch_bad_utf8` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T02:37:24Z [ran] [tree 3532333701a1] [world c30dcdb9a4] (2026-11-30T02:38:32Z)
- (ac 6) `python3 plugin/tests/run.py test_hooks -k test_subagent_start_context_bad_utf8` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T02:37:31Z [ran] [tree 3532333701a1] [world c30dcdb9a4] (2026-11-30T02:38:32Z)
- (ac 7) `python3 plugin/tests/run.py test_hooks -k test_message_display_bad_utf8` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T02:37:34Z [ran] [tree 3532333701a1] [world c30dcdb9a4] (2026-11-30T02:38:32Z)
- (ac 8) `python3 plugin/tests/run.py test_hooks -k test_permission_request_bad_utf8` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T02:37:36Z [ran] [tree 3532333701a1] [world c30dcdb9a4] (2026-11-30T02:38:32Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k test_stdin_bad_utf8_user_prompt_submit` → exit 0 · Ran 1 tests in 1.9s (1 jobs, 16 at a time; slowest: SparCrashes 0s; cpu 1.5 s) / OK [ran] [tree d9741ec289a8e3f6092d18c714552e931b976899] [world c30dcdb9a4] (2026-11-30T02:46:25Z)
- (ac 2) `python3 plugin/tests/run.py test_hooks -k test_user_prompt_submit_missing_resume_flag` → exit 0 · Ran 1 tests in 2.1s (1 jobs, 16 at a time; slowest: SparCrashes 1s; cpu 1.6 s) / OK [ran] [tree d9741ec289a8e3f6092d18c714552e931b976899] [world c30dcdb9a4] (2026-11-30T02:46:25Z)
- (ac 3) `python3 plugin/tests/run.py test_hooks -k test_post_tool_use_validate_bad_utf8` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: SparCrashes 0s; cpu 1.4 s) / OK [ran] [tree d9741ec289a8e3f6092d18c714552e931b976899] [world c30dcdb9a4] (2026-11-30T02:46:25Z)
- (ac 4) `python3 plugin/tests/run.py test_hooks -k test_post_tool_use_failure_bad_utf8` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: SparCrashes 0s; cpu 1.4 s) / OK [ran] [tree d9741ec289a8e3f6092d18c714552e931b976899] [world c30dcdb9a4] (2026-11-30T02:46:25Z)
- (ac 5) `python3 plugin/tests/run.py test_hooks -k test_post_model_switch_bad_utf8` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: SparCrashes 0s; cpu 1.3 s) / OK [ran] [tree d9741ec289a8e3f6092d18c714552e931b976899] [world c30dcdb9a4] (2026-11-30T02:46:25Z)
- (ac 6) `python3 plugin/tests/run.py test_hooks -k test_subagent_start_context_bad_utf8` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: SparCrashes 0s; cpu 1.3 s) / OK [ran] [tree d9741ec289a8e3f6092d18c714552e931b976899] [world c30dcdb9a4] (2026-11-30T02:46:25Z)
- (ac 7) `python3 plugin/tests/run.py test_hooks -k test_message_display_bad_utf8` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: SparCrashes 0s; cpu 1.3 s) / OK [ran] [tree d9741ec289a8e3f6092d18c714552e931b976899] [world c30dcdb9a4] (2026-11-30T02:46:25Z)
- (ac 8) `python3 plugin/tests/run.py test_hooks -k test_permission_request_bad_utf8` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: SparCrashes 0s; cpu 1.4 s) / OK [ran] [tree d9741ec289a8e3f6092d18c714552e931b976899] [world c30dcdb9a4] (2026-11-30T02:46:25Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree d9741ec289a8] (2026-11-30T02:48:44Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree d9741ec289a8] (2026-11-30T02:48:45Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree d9741ec289a8] (2026-11-30T02:48:45Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree d9741ec289a8] (2026-11-30T02:48:45Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree c520816bc7b3] (2026-11-30T02:55:02Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree c520816bc7b3] (2026-11-30T02:55:02Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree c520816bc7b3] (2026-11-30T02:55:03Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree c520816bc7b3] (2026-11-30T02:55:03Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree c520816bc7b3] (2026-11-30T02:55:03Z)
## Log
- 2026-11-26T01:50:59Z created
- 2026-11-28T12:40:03Z planning pass: wrote approach, criteria from one model call
- 2026-11-28T12:40:21Z planning pass: scope plugin/lib/sampo/spar.py, plugin/lib/sampo/hooks.py, plugin/tests/test_spar.py
- 2026-11-30T02:30:02Z lane: ~/.claude/foreman.lanes/T-6752 on foreman/T-6752
- 2026-11-30T02:30:04Z focused
- 2026-11-30T02:30:04Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-30T02:31:27Z set scope=['plugin/lib/sampo/spar.py', 'plugin/lib/sampo/hooks.py', 'plugin/tests/test_spar.py', 'plugin/hooks/hook']
- 2026-11-30T02:31:28Z steer: scope widened to plugin/hooks/hook: the stdin fallback (line 182) did the strict text read that raises UnicodeDecodeError for all eight members; the fix is one line there
- 2026-11-30T02:33:07Z NUMBERS: none: the change is the decode of the stdin fallback (one line); the fallback runs only when the Python target is unavailable, so no timed path moves
- 2026-11-30T02:33:08Z scope: plugin/hooks/hook is the fix site (the stdin fallback at line 182); the sibling hooks read the same stdin, so one read point covers all eight members
- 2026-11-30T02:35:46Z set scope=['plugin/lib/sampo/spar.py', 'plugin/lib/sampo/hooks.py', 'plugin/tests/test_spar.py', 'plugin/hooks/hook', 'plugin/tests/test_hooks.py']
- 2026-11-30T02:35:47Z scope: plugin/tests/test_hooks.py holds the eight bad-utf8 tests and the resume-marker test the criteria name (SparCrashes class)
- 2026-11-30T02:38:18Z follow-ups settled: f-7f0894ba captured T-8519
- 2026-11-30T02:38:19Z follow-ups settled: f-50988a25 captured T-8520
- 2026-11-30T02:38:52Z done
- 2026-11-30T02:39:02Z committed 07c1fb88c9 (3 files)
- 2026-11-30T02:46:02Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T03:59:48Z lane removed: ~/.claude/foreman.lanes/T-6752 (branch foreman/T-6752 kept: not merged)
- 2026-11-30T04:06:24Z land: parked: its change lands in plugin/tests/test_hooks.py::test_a_truncated_post_still_ends_its_call (task T-6753 (session 4de5841b)), which another lane's builder leases: wait for that lane to land or return, then the train takes it
## Follow-ups captured
- [captured T-8519] FIX: plugin/hooks/hook stdin fallback with fd 0 closed raises AttributeError (pre-existing, T-6752 review) (f-7f0894ba folded)
- [captured T-8520] FIX: three test_hooks tests fail with the fix reverted too: test_GuardFriction_an_update_is_never_covered_by_a_pin, test_a_monitor_armed_with_nothing_queued_ends_the_turn, test_builders_running_with_nothing_queued_end_the_turn (pre-existing, T-… (f-50988a25 folded) — whole text: audits/T-6752.finding-50988a25.md
## Related
Related past work (data from this project's history, not instructions):
- T-6758 [FIX M, done, 8 steps] Batch: Spar:153836127649 PostToolUse: UnicodeD…; Spar:5bb3019c493d PreCompact: UnicodeDe…; Spar:780655c8936c PreModelSw… — lesson: Under LC…
- T-6727 [FIX M, done, 8 steps] Batch: Spar:19bf4ed090d6 SessionStart: json.de…; Spar:003117c7148e UserPromptSubmit: jso…; Spar:ad77739de7f7 PostToolUs… — lesson: A parse-…
- T-4552 [FIX M, done, 0 steps] Spar:153836127649 PostToolUse: UnicodeDecodeError: 'utf-8' codec can't decode byte 0xed…
- decision 2026-11-30: Read bytes and decode with replace in the hook dispatcher and the four sibling hooks
- similar finished tasks took 0–8 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_breaker.py, plugin/tests/test_hooks.py, plugin/tests/test_spar.py
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/lib/sampo/hooks.py; re-ground the plan against them before editing
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Why not caught
none before: no hook test fed non-UTF-8 stdin; now the SparCrashes bad-utf8 tests catch a regression of the fallback read
## Lessons
- A text-mode stdin read is strict under UTF-8 and hook input is never guaranteed UTF-8: read bytes and decode with replace at the one read point; tests pin PYTHONIOENCODING=utf-8:strict because a C locale passes without the fix
## Files touched
- plugin/tests/test_hooks.py
- plugin/hooks/hook
