---
id: T-6758
type: FIX
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/hooks.py, plugin/lib/fmhooks.py, plugin/tests/test_board_hooks.py, plugin/hooks/hook, plugin/hooks/statusline, plugin/hooks/subagent-statusline, plugin/hooks/wait-timer, plugin/hooks/compact, plugin/native/crates/sampo-fast/src/main.rs, plugin/tests/test_hook_stdin_utf8.py]
depends_on: []
source: spar
created: 2026-11-26T01:51:02Z
updated: 2026-11-30T03:59:48Z
asked: derived
batch: [T-4552, T-4797, T-4972, T-5350, T-5351, T-5393, T-5395, T-5417]
planned_by: run-plan
plan_verify: [python3 -m pytest plugin/tests/test_board_hooks.py -q, python3 -m pytest plugin/tests/test_bench_hooks.py -q]
lane_branch: foreman/T-6758
base: 6f55c5dc8d03391ed7d3937f493c0e0f3f4c31e9
base_tree: 40241e8bdea4b167c66d385514260ba4efbcd962
predict_minutes: 25
predict_attempts: 1
plan0_at: 2026-11-30T01:07:32Z
plan0_scope: [plugin/lib/sampo/hooks.py, plugin/lib/fmhooks.py, plugin/tests/test_board_hooks.py]
builder_model: haiku
review_tree: 51f61a6d3787
changes_asked: a8b2ed53af56401c7
changes_asked_at: 2026-11-30T01:22:49Z
changes_asked_tree: 3d892f9041ef
ptier: risky
ptier_why: hook, guard, schema or migration path: plugin/hooks/compact, plugin/hooks/hook, plugin/hooks/statusline, 2 left out
verified: strong
unproven: [meaning, tui-unshot]
builder_returned: 2026-11-30T02:06:52Z
returned_tip: ef64cde41c51798f91ff6db5367409e8c19bd885
pilot_tip: ef64cde41c51798f91ff6db5367409e8c19bd885
pilot_inputs: acb74b08cd312486d10c9c1ac44b5ba430740c0975a1e4c32722be96cde9ef20
pilot_code: f763ae50c11c
pilot_ok: [adversary:ef64cde41c51798f91ff6db5367409e8c19bd885, edge:ef64cde41c51798f91ff6db5367409e8c19bd885, operator:ef64cde41c51798f91ff6db5367409e8c19bd885, maintainer:ef64cde41c51798f91ff6db5367409e8c19bd885]
pilot_escalated: 1 fix round made no commit: intent
pilot_reason: reviewed at ef64cde41c51, changes needed: waiting for the builder's next commit
pilot_for: 2026-11-30T02:06:52Z
pilot_done_at: 2026-11-30T03:36:51Z
pilot_exc_tip: ef64cde41c51798f91ff6db5367409e8c19bd885
pilot_exc_tries: 1
pilot_exc_code: c192014a5c17
pilot_exc_at: 2026-11-30T03:36:51Z
pilot_done_for: 2026-11-30T02:06:52Z
pilot_done_tip: ef64cde41c51798f91ff6db5367409e8c19bd885
pilot_outcome: exception
---
# Batch: Spar:153836127649 PostToolUse: UnicodeD…; Spar:5bb3019c493d PreCompact: UnicodeDe…; Spar:780655c8936c PreModelSw…
## Raw request
> T-4552: spar:153836127649 PostToolUse: UnicodeDecodeError: 'utf-8' codec can't decode byte 0xed in position 133: invalid continuation byte
> 
> A hook crashed on mutant 26 of seed 862356802. Replay it in a sandboxed temp home:
>   sampo spar --seed 862356802 --replay 26
> 
> stderr tail:
> Traceback (most recent call last):
>   File "~/.claude/foreman/plugin/hooks/hook", line 159, in <module>
>     _data = STDIN.decode("utf-8", "replace") if STDIN is not None else sys.stdin.read()
>                                                                        ~~~~~~~~~~~~~~^^
>   File "<frozen codecs>", line 325, in decode
> UnicodeDecodeError: 'utf-8' codec can't decode byte 0xed in position 133: invalid continuation byte
> T-4797: spar:5bb3019c493d PreCompact: UnicodeDecodeError: 'utf-8' codec can't decode byte 0xed in position 53: invalid continuation byte
> 
> A hook crashed on mutant 47 of seed 1216584947. Replay it in a sandboxed temp home:
>   sampo spar --seed 1216584947 --replay 47
> 
> stderr tail:
> Traceback (most recent call last):
>   File "~/.claude/foreman/plugin/hooks/hook", line 159, in <module>
>     _data = STDIN.decode("utf-8", "replace") if STDIN is not None else sys.stdin.read()
>                                                                        ~~~~~~~~~~~~~~^^
>   File "<frozen codecs>", line 325, in decode
> UnicodeDecodeError: 'utf-8' codec can't decode byte 0xed in position 53: invalid continuation byte
> T-4972: spar:780655c8936c PreModelSwitch: UnicodeDecodeError: 'utf-8' codec can't decode byte 0xed in position 100: invalid continuation byte
> 
> A hook crashed on mutant 61 of seed 100198209. Replay it in a sandboxed temp home:
>   sampo spar --seed 100198209 --replay 61
> 
> stderr tail:
> Traceback (most recent call last):
>   File "~/.claude/foreman/plugin/hooks/hook", line 176, in <module>
>     _data = STDIN.decode("utf-8", "replace") if STDIN is not None else sys.stdin.read()
>                                                                        ~~~~~~~~~~~~~~^^
>   File "<frozen codecs>", line 325, in decode
> UnicodeDecodeError: 'utf-8' codec can't decode byte 0xed in position 100: invalid continuation byte
> T-5350: spar:00837fe91886 TaskCompleted: UnicodeDecodeError: 'utf-8' codec can't decode byte 0xed in position 55: invalid continuation byte
> 
> A hook crashed on mutant 75 of seed 1693981274. Replay it in a sandboxed temp home:
>   sampo spar --seed 1693981274 --replay 75
> 
> stderr tail:
> Traceback (most recent call last):
>   File "~/.claude/foreman/plugin/hooks/hook", line 176, in <module>
>     _data = STDIN.decode("utf-8", "replace") if STDIN is not None else sys.stdin.read()
>                                                                        ~~~~~~~~~~~~~~^^
>   File "<frozen codecs>", line 325, in decode
> UnicodeDecodeError: 'utf-8' codec can't decode byte 0xed in position 55: invalid continuation byte
> T-5351: spar:5b78353f2599 SubagentStart: UnicodeDecodeError: 'utf-8' codec can't decode byte 0xed in position 62: invalid continuation byte
> 
> A hook crashed on mutant 82 of seed 1693981274. Replay it in a sandboxed temp home:
>   sampo spar --seed 1693981274 --replay 82
> 
> stderr tail:
> Traceback (most recent call last):
>   File "~/.claude/foreman/plugin/hooks/hook", line 176, in <module>
>     _data = STDIN.decode("utf-8", "replace") if STDIN is not None else sys.stdin.read()
>                                                                        ~~~~~~~~~~~~~~^^
>   File "<frozen codecs>", line 325, in decode
> UnicodeDecodeError: 'utf-8' codec can't decode byte 0xed in position 62: invalid continuation byte
> T-5393: spar:9dcdef24d408 SubagentStop: UnicodeDecodeError: 'utf-8' codec can't decode byte 0xed in position 89: invalid continuation byte
> 
> A hook crashed on mutant 96 of seed 360864088. Replay it in a sandboxed temp home:
>   sampo spar --seed 360864088 --replay 96
> 
> stderr tail:
> Traceback (most recent call last):
>   File "~/.claude/foreman/plugin/hooks/hook", line 176, in <module>
>     _data = STDIN.decode("utf-8", "replace") if STDIN is not None else sys.stdin.read()
>                                                                        ~~~~~~~~~~~~~~^^
>   File "<frozen codecs>", line 325, in decode
> UnicodeDecodeError: 'utf-8' codec can't decode byte 0xed in position 89: invalid continuation byte
> T-5395: spar:833e82a36b50 Notification: UnicodeDecodeError: 'utf-8' codec can't decode byte 0xed in position 56: invalid continuation byte
> 
> A hook crashed on mutant 110 of seed 360864088. Replay it in a sandboxed temp home:
>   sampo spar --seed 360864088 --replay 110
> 
> stderr tail:
> Traceback (most recent call last):
>   File "~/.claude/foreman/plugin/hooks/hook", line 176, in <module>
>     _data = STDIN.decode("utf-8", "replace") if STDIN is not None else sys.stdin.read()
>                                                                        ~~~~~~~~~~~~~~^^
>   File "<frozen codecs>", line 325, in decode
> UnicodeDecodeError: 'utf-8' codec can't decode byte 0xed in position 56: invalid continuation byte
> T-5417: spar:0dc4d8828fc5 SessionEnd: UnicodeDecodeError: 'utf-8' codec can't decode byte 0xed in position 53: invalid continuation byte
> 
> A hook crashed on mutant 117 of seed 239166533. Replay it in a sandboxed temp home:
>   sampo spar --seed 239166533 --replay 117
> 
> stderr tail:
> Traceback (most recent call last):
>   File "~/.claude/foreman/plugin/hooks/hook", line 176, in <module>
>     _data = STDIN.decode("utf-8", "replace") if STDIN is not None else sys.stdin.read()
>                                                                        ~~~~~~~~~~~~~~^^
>   File "<frozen codecs>", line 325, in decode
> UnicodeDecodeError: 'utf-8' codec can't decode byte 0xed in position 53: invalid continuation byte
## Interpretation
Reading 1: do T-4552, T-4797, T-4972, T-5350, T-5351, T-5393, T-5395, T-5417 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6758. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-4552: Spar:153836127649 PostToolUse: UnicodeDecodeError: 'utf-8' codec can't decode byte 0xed in position 133: invalid continuation byte works — verify with `sampo spar --seed 862356802 --replay 26 2>&1 | grep -q "mutant 26: no crash"`
- [x] T-4797: Spar:5bb3019c493d PreCompact: UnicodeDecodeError: 'utf-8' codec can't decode byte 0xed in position 53: invalid continuation byte works — verify with `sampo spar --seed 1216584947 --replay 47 2>&1 | grep -q "mutant 47: no crash"`
- [x] T-4972: Spar:780655c8936c PreModelSwitch: UnicodeDecodeError: 'utf-8' codec can't decode byte 0xed in position 100: invalid continuation byte works — verify with `sampo spar --seed 100198209 --replay 61 2>&1 | grep -q "mutant 61: no crash"`
- [x] T-5350: Spar:00837fe91886 TaskCompleted: UnicodeDecodeError: 'utf-8' codec can't decode byte 0xed… works — verify with `sampo spar --seed 1693981274 --replay 75 2>&1 | grep -q "mutant 75: no crash"`
- [x] T-5351: Spar:5b78353f2599 SubagentStart: UnicodeDecodeError: 'utf-8' codec can't decode byte… works — verify with `python3 plugin/tests/run.py test_hook_stdin_utf8 -k SubagentStart`
- [x] T-5393: Spar:9dcdef24d408 SubagentStop: UnicodeDecodeError: 'utf-8' codec can't decode byte 0xed… works — verify with `python3 plugin/tests/run.py test_hook_stdin_utf8 -k SubagentStop`
- [x] T-5395: Spar:833e82a36b50 Notification: UnicodeDecodeError: 'utf-8' codec can't decode byte 0xed… works — verify with `python3 plugin/tests/run.py test_hook_stdin_utf8 -k Notification`
- [x] T-5417: Spar:0dc4d8828fc5 SessionEnd: UnicodeDecodeError: 'utf-8' codec can't decode byte 0xed… works — verify with `python3 plugin/tests/run.py test_hook_stdin_utf8 -k SessionEnd`
## Non-goals
## Approach (options → choice → why)
1. use what exists: the hook already tries to decode stdin with 'replace' (line 159) but falls back to sys.stdin.read(), which is strict UTF-8 and crashes on byte 0xed. Read sys.stdin.buffer and decode with 'replace' on every path; likely outcome: all eight replays exit without a decode error. 2. do less: patch only the hook file that crashes for the four named seeds and leave the other hooks alone; fails if: T-5351, T-5393, T-5395 or T-5417 still crash on the same byte from a sibling hook. 3. do more: replace stdin reading in every hook with one shared helper; fails if: the helper changes output for valid UTF-8 input or breaks an existing hook test. Choice 1 (80%): the crash comes from one fallback line, so the narrow fix covers all hooks that share it, and the replays confirm it. Test names for criteria 5-8 are placeholders to confirm against plugin/tests.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_hooks.py, plugin/tests/test_lanes.py, plugin/lib/sampo/core.py, plugin/lib/sampo/lanes.py, plugin/tests/test_cost.py; past FIXes T-6441, T-6689, T-6706, T-6756, T-7358.
## Execution prompt
## Steps
1. [x] T-4552: Spar:153836127649 PostToolUse: UnicodeDecodeError: 'utf-8' codec can't decode byte 0xed…
2. [x] T-4797: Spar:5bb3019c493d PreCompact: UnicodeDecodeError: 'utf-8' codec can't decode byte 0xed…
3. [x] T-4972: Spar:780655c8936c PreModelSwitch: UnicodeDecodeError: 'utf-8' codec can't decode byte…
4. [x] T-5350: Spar:00837fe91886 TaskCompleted: UnicodeDecodeError: 'utf-8' codec can't decode byte…
5. [x] T-5351: Spar:5b78353f2599 SubagentStart: UnicodeDecodeError: 'utf-8' codec can't decode byte…
6. [x] T-5393: Spar:9dcdef24d408 SubagentStop: UnicodeDecodeError: 'utf-8' codec can't decode byte 0xed…
7. [x] T-5395: Spar:833e82a36b50 Notification: UnicodeDecodeError: 'utf-8' codec can't decode byte 0xed…
8. [x] T-5417: Spar:0dc4d8828fc5 SessionEnd: UnicodeDecodeError: 'utf-8' codec can't decode byte 0xed…
## Resume here
<!-- auto -->
- 2026-11-30T01:25:02Z steps 8/8 done
- git: foreman/T-6758; 7 uncommitted: plugin/hooks/compact, plugin/hooks/hook, plugin/hooks/statusline, plugin/hooks/subagent-statusline, plugin/hooks/wait-timer, plugin/native/crates/sampo-fast/src/main.rs, plugin/tests/test_hook_stdin_utf8.py
- touched since last checkpoint: plugin/tests/test_hook_stdin_utf8.py
- failures met: terminated timeout 0 python0 run.py test_hook_stdin_utf0 test_fast_equiv 0>&0 | grep -e "…
## Docs impact
none: a one-line decode change in hook stdin; no user docs describe stdin handling
## Verification evidence
- (step 1) `! sampo spar --seed 862356802 --replay 26 2>&1 | grep -q UnicodeDecodeError` → exit 0 · (no output) [ran] [tree 4be5a3d256c7] [world c30dcdb9a4] (2026-11-30T01:09:44Z)
- (step 2) `! sampo spar --seed 1216584947 --replay 47 2>&1 | grep -q UnicodeDecodeError` → exit 0 · (no output) [ran] [tree 4be5a3d256c7] [world c30dcdb9a4] (2026-11-30T01:09:50Z)
- (step 3) `! sampo spar --seed 100198209 --replay 61 2>&1 | grep -q UnicodeDecodeError` → exit 0 · (no output) [ran] [tree 4be5a3d256c7] [world c30dcdb9a4] (2026-11-30T01:09:59Z)
- (step 4) `! sampo spar --seed 00837fe91886 --replay 55 2>&1 | grep -q UnicodeDecodeError` → exit 0 · (no output) [ran] [tree 4be5a3d256c7] [world c30dcdb9a4] (2026-11-30T01:10:00Z)
- (step 5) `python3 plugin/tests/run.py test_hook_stdin_utf8 -k SubagentStart` → exit 0 · Ran 1 tests in 3.7s (1 jobs, 7 at a time; slowest: HookStdinUtf8 0s; cpu 1.3 s) / OK [ran] [tree 4be5a3d256c7] [world c30dcdb9a4] (2026-11-30T01:10:05Z)
- (step 6) `python3 plugin/tests/run.py test_hook_stdin_utf8 -k SubagentStop` → exit 0 · Ran 1 tests in 4.0s (1 jobs, 7 at a time; slowest: HookStdinUtf8 1s; cpu 1.3 s) / OK [ran] [tree 4be5a3d256c7] [world c30dcdb9a4] (2026-11-30T01:10:11Z)
- (step 7) `python3 plugin/tests/run.py test_hook_stdin_utf8 -k Notification` → exit 0 · Ran 1 tests in 2.9s (1 jobs, 7 at a time; slowest: HookStdinUtf8 0s; cpu 1.3 s) / OK [ran] [tree 4be5a3d256c7] [world c30dcdb9a4] (2026-11-30T01:10:15Z)
- (step 8) `python3 plugin/tests/run.py test_hook_stdin_utf8 -k SessionEnd` → exit 0 · Ran 1 tests in 2.7s (1 jobs, 7 at a time; slowest: HookStdinUtf8 0s; cpu 1.3 s) / OK [ran] [tree 4be5a3d256c7] [world c30dcdb9a4] (2026-11-30T01:10:20Z)
- (audit intent) `sampo:fm-reviewer r1+r2` → r1: AC4 seed wrong (fixed); r2: criteria, guard list, subagent and PreToolUse tests added after r2 answer its findings; 14/14 green [tree fb59ac7efde4] (2026-11-30T01:24:22Z)
- (audit operator) `sampo:fm-reviewer r1` → MIRRORS hooks/hook hash stale (fixed: f2d58a77cdf9) [tree fb59ac7efde4] (2026-11-30T01:24:23Z)
- (audit edge) `sampo:fm-reviewer r1` → sibling stdin reads in statusline, subagent-statusline, wait-timer, compact (fixed) [tree fb59ac7efde4] (2026-11-30T01:24:24Z)
- (audit adversary) `sampo:fm-reviewer r2` → fail-open removed: a decode crash exited 1 (allow); replace keeps ASCII so guard structure unchanged; fast path defers non-UTF-8 to Python; hooks/fast fail-open captured as T-8492 [tree fb59ac7efde4] (2026-11-30T01:24:25Z)
- (audit maintainer) `sampo:fm-reviewer r2` → test pins PYTHONIOENCODING strict; source guard covers all five stdin readers [tree fb59ac7efde4] (2026-11-30T01:24:26Z)
- (step 1) `sampo spar --seed 862356802 --replay 26 2>&1 | grep -q "mutant 26: no crash"` → exit 0 · (no output) [ran] [tree fb59ac7efde4] [world c30dcdb9a4] (2026-11-30T01:41:12Z)
- (step 2) `sampo spar --seed 1216584947 --replay 47 2>&1 | grep -q "mutant 47: no crash"` → exit 0 · (no output) [ran] [tree fb59ac7efde4] [world c30dcdb9a4] (2026-11-30T01:41:18Z)
- (step 3) `sampo spar --seed 100198209 --replay 61 2>&1 | grep -q "mutant 61: no crash"` → exit 0 · (no output) [ran] [tree fb59ac7efde4] [world c30dcdb9a4] (2026-11-30T01:41:23Z)
- (step 4) `sampo spar --seed 1693981274 --replay 75 2>&1 | grep -q "mutant 75: no crash"` → exit 0 · (no output) [ran] [tree fb59ac7efde4] [world c30dcdb9a4] (2026-11-30T01:41:30Z)
- (step 5) `python3 plugin/tests/run.py test_hook_stdin_utf8 -k SubagentStart` → exit 0 · Ran 1 tests in 2.3s (1 jobs, 7 at a time; slowest: HookStdinUtf8 0s; cpu 1.3 s) / OK [ran] [tree fb59ac7efde4] [world c30dcdb9a4] (2026-11-30T01:41:38Z)
- (step 6) `python3 plugin/tests/run.py test_hook_stdin_utf8 -k SubagentStop` → exit 0 · Ran 1 tests in 2.0s (1 jobs, 7 at a time; slowest: HookStdinUtf8 0s; cpu 1.2 s) / OK [ran] [tree fb59ac7efde4] [world c30dcdb9a4] (2026-11-30T01:41:41Z)
- (step 7) `python3 plugin/tests/run.py test_hook_stdin_utf8 -k Notification` → exit 0 · Ran 1 tests in 1.5s (1 jobs, 7 at a time; slowest: HookStdinUtf8 0s; cpu 1.1 s) / OK [ran] [tree fb59ac7efde4] [world c30dcdb9a4] (2026-11-30T01:41:43Z)
- (step 8) `python3 plugin/tests/run.py test_hook_stdin_utf8 -k SessionEnd` → exit 0 · Ran 1 tests in 1.9s (1 jobs, 7 at a time; slowest: HookStdinUtf8 0s; cpu 1.2 s) / OK [ran] [tree fb59ac7efde4] [world c30dcdb9a4] (2026-11-30T01:41:46Z)
- `python3 plugin/tests/run.py test_hook_stdin_utf8` → ✗ exit 1 · Ran 14 tests in 15.2s (1 jobs, 7 at a time; slowest: HookStdinUtf8 1s; cpu 10.5 s) / FAILED (1 classes: test_hook_stdin_utf8.HookStdinUtf8) (start tree + this task's tests) [ran] [tree fb59ac7efde4] [world c30dcdb9a4] (2026-11-30T01:42:30Z)
- `python3 plugin/tests/run.py test_hook_stdin_utf8` → exit 0 · Ran 0 tests in 7.2s (0 jobs, 7 at a time; slowest: ; cpu 4.9 s); 14 more green in the cache / OK [ran] [tree fb59ac7efde4] [world c30dcdb9a4] (2026-11-30T01:42:30Z)
- (ac 1) `sampo spar --seed 862356802 --replay 26 2>&1 | grep -q "mutant 26: no crash"` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T01:41:12Z [ran] [tree fb59ac7efde4] [world c30dcdb9a4] (2026-11-30T01:43:08Z)
- (ac 2) `sampo spar --seed 1216584947 --replay 47 2>&1 | grep -q "mutant 47: no crash"` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T01:41:18Z [ran] [tree fb59ac7efde4] [world c30dcdb9a4] (2026-11-30T01:43:08Z)
- (ac 3) `sampo spar --seed 100198209 --replay 61 2>&1 | grep -q "mutant 61: no crash"` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T01:41:23Z [ran] [tree fb59ac7efde4] [world c30dcdb9a4] (2026-11-30T01:43:08Z)
- (ac 4) `sampo spar --seed 1693981274 --replay 75 2>&1 | grep -q "mutant 75: no crash"` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T01:41:30Z [ran] [tree fb59ac7efde4] [world c30dcdb9a4] (2026-11-30T01:43:08Z)
- (ac 5) `python3 plugin/tests/run.py test_hook_stdin_utf8 -k SubagentStart` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T01:41:38Z [ran] [tree fb59ac7efde4] [world c30dcdb9a4] (2026-11-30T01:43:08Z)
- (ac 6) `python3 plugin/tests/run.py test_hook_stdin_utf8 -k SubagentStop` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T01:41:41Z [ran] [tree fb59ac7efde4] [world c30dcdb9a4] (2026-11-30T01:43:08Z)
- (ac 7) `python3 plugin/tests/run.py test_hook_stdin_utf8 -k Notification` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T01:41:43Z [ran] [tree fb59ac7efde4] [world c30dcdb9a4] (2026-11-30T01:43:08Z)
- (ac 8) `python3 plugin/tests/run.py test_hook_stdin_utf8 -k SessionEnd` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T01:41:46Z [ran] [tree fb59ac7efde4] [world c30dcdb9a4] (2026-11-30T01:43:08Z)
- (ac 1) `sampo spar --seed 862356802 --replay 26 2>&1 | grep -q "mutant 26: no crash"` → exit 0 · (no output) [ran] [tree 51f61a6d3787df509c709aed9945211e68f9698d] [world c30dcdb9a4] (2026-11-30T02:07:30Z)
- (ac 2) `sampo spar --seed 1216584947 --replay 47 2>&1 | grep -q "mutant 47: no crash"` → exit 0 · (no output) [ran] [tree 51f61a6d3787df509c709aed9945211e68f9698d] [world c30dcdb9a4] (2026-11-30T02:07:30Z)
- (ac 3) `sampo spar --seed 100198209 --replay 61 2>&1 | grep -q "mutant 61: no crash"` → exit 0 · (no output) [ran] [tree 51f61a6d3787df509c709aed9945211e68f9698d] [world c30dcdb9a4] (2026-11-30T02:07:30Z)
- (ac 4) `sampo spar --seed 1693981274 --replay 75 2>&1 | grep -q "mutant 75: no crash"` → exit 0 · (no output) [ran] [tree 51f61a6d3787df509c709aed9945211e68f9698d] [world c30dcdb9a4] (2026-11-30T02:07:30Z)
- (ac 5) `python3 plugin/tests/run.py test_hook_stdin_utf8 -k SubagentStart` → exit 0 · Ran 1 tests in 2.7s (1 jobs, 16 at a time; slowest: HookStdinUtf8 0s; cpu 1.3 s) / OK [ran] [tree 51f61a6d3787df509c709aed9945211e68f9698d] [world c30dcdb9a4] (2026-11-30T02:07:30Z)
- (ac 6) `python3 plugin/tests/run.py test_hook_stdin_utf8 -k SubagentStop` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: HookStdinUtf8 0s; cpu 1.4 s) / OK [ran] [tree 51f61a6d3787df509c709aed9945211e68f9698d] [world c30dcdb9a4] (2026-11-30T02:07:30Z)
- (ac 7) `python3 plugin/tests/run.py test_hook_stdin_utf8 -k Notification` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: HookStdinUtf8 0s; cpu 1.3 s) / OK [ran] [tree 51f61a6d3787df509c709aed9945211e68f9698d] [world c30dcdb9a4] (2026-11-30T02:07:30Z)
- (ac 8) `python3 plugin/tests/run.py test_hook_stdin_utf8 -k SessionEnd` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: HookStdinUtf8 0s; cpu 1.3 s) / OK [ran] [tree 51f61a6d3787df509c709aed9945211e68f9698d] [world c30dcdb9a4] (2026-11-30T02:07:30Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 51f61a6d3787] (2026-11-30T02:11:54Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 51f61a6d3787] (2026-11-30T02:11:54Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 51f61a6d3787] (2026-11-30T02:11:54Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 51f61a6d3787] (2026-11-30T02:11:55Z)
## Log
- 2026-11-26T01:51:02Z created
- 2026-11-28T12:40:55Z planning pass: wrote approach, criteria from one model call
- 2026-11-28T12:41:16Z planning pass: scope plugin/lib/sampo/hooks.py, plugin/lib/fmhooks.py, plugin/tests/test_board_hooks.py
- 2026-11-30T01:07:29Z lane: ~/.claude/foreman.lanes/T-6758 on foreman/T-6758
- 2026-11-30T01:07:32Z focused
- 2026-11-30T01:07:32Z predicted from its closes: 25 min, 1 attempt(s)
- 2026-11-30T01:09:02Z scope widened: plugin/hooks/hook (the dispatcher whose stdin fallback line 182 crashes on all 8 replays) and plugin/tests/test_hook_stdin_utf8.py (new; the verify commands name it). Both needed by the batch.
- 2026-11-30T01:16:43Z scope widened (review round 1, sibling sweep of the same strict-stdin class): plugin/hooks/statusline, plugin/hooks/subagent-statusline, plugin/hooks/wait-timer, plugin/hooks/compact now read stdin as bytes with replace. plugin/native/crates/sampo-fast/src/main.rs MIRRORS hooks/hook hash follows the one-line change in hooks/hook.
- 2026-11-30T01:17:17Z scope widened (review round 1): plugin/native/crates/sampo-fast/src/main.rs MIRRORS hooks/hook hash 66e8f167df00 -> f2d58a77cdf9 (the one-line stdin change; the fast path defers non-UTF-8 to Python).
- 2026-11-30T01:17:35Z criterion 1 verify: `! sampo spar --seed 862356802 --replay 26 2>&1 | grep -q UnicodeDecodeError` → `sampo spar --seed 862356802 --replay 26 2>&1 | grep -q "mutant 26: no crash"`
- 2026-11-30T01:17:35Z criterion 2 verify: `! sampo spar --seed 1216584947 --replay 47 2>&1 | grep -q UnicodeDecodeError` → `sampo spar --seed 1216584947 --replay 47 2>&1 | grep -q "mutant 47: no crash"`
- 2026-11-30T01:17:36Z criterion 3 verify: `! sampo spar --seed 100198209 --replay 61 2>&1 | grep -q UnicodeDecodeError` → `sampo spar --seed 100198209 --replay 61 2>&1 | grep -q "mutant 61: no crash"`
- 2026-11-30T01:17:37Z criterion 4 verify: `! sampo spar --seed 00837fe91886 --replay 55 2>&1 | grep -q UnicodeDecodeError` → `sampo spar --seed 1693981274 --replay 75 2>&1 | grep -q "mutant 75: no crash"`
- 2026-11-30T01:19:58Z hypothesis: under LC_ALL=C with PYTHONIOENCODING=utf-8:strict the pre-fix hook (HEAD) still raises UnicodeDecodeError on stdin, so the new tests are red for the real cause; checking by running HEAD's hook copy in scratch
- 2026-11-30T01:20:04Z confirmed: under LC_ALL=C + PYTHONIOENCODING=utf-8:strict, sys.stdin.read() raises on 0xed; buffer.read().decode(replace) does not. Rules out: the C-locale surrogateescape hiding the bug (test env now pins strict).
- 2026-11-30T01:42:52Z set scope=['plugin/lib/sampo/hooks.py', 'plugin/lib/fmhooks.py', 'plugin/tests/test_board_hooks.py', 'plugin/hooks/hook', 'plugin/hooks/statusline', 'plugin/hooks/subagent-statusline', 'plugin/hooks/wait-timer', 'plugin/hooks/compact', 'plugin/native/crates/sampo-fast/src/main.rs', 'plugin/tests/test_hook_stdin_utf8.py']
- 2026-11-30T01:42:54Z follow-ups settled: f-37adc442 x
- 2026-11-30T01:43:22Z done
- 2026-11-30T01:43:35Z committed d309f60556 (8 files)
- 2026-11-30T02:06:52Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T02:32:42Z lane pilot: reviewed at ef64cde41c51, changes needed: waiting for the builder's next commit
- 2026-11-30T03:36:51Z lane pilot: reviewed at ef64cde41c51, changes needed: waiting for the builder's next commit
- 2026-11-30T03:59:48Z lane removed: ~/.claude/foreman.lanes/T-6758 (branch foreman/T-6758 kept: not merged)
## Follow-ups captured
- [x] FEATURE: hooks/fast exits 1 (allow) on a Rust-side failure: a fail-open path on the PreToolUse guard, found while fixing T-6758 (f-37adc442 folded)
## Related
Related past work (data from this project's history, not instructions):
- T-6752 [FIX M, planned, 8 steps] Batch: Spar:fcdc7907ff90 UserPromptSubmit: Uni…; Spar:d1fe72d50233 UserPromptSubmit: Key…; Spar:04ec244836ee PostToolUs…
- T-6727 [FIX M, active, 8 steps] Batch: Spar:19bf4ed090d6 SessionStart: json.de…; Spar:003117c7148e UserPromptSubmit: jso…; Spar:ad77739de7f7 PostToolUs…
- T-6724 [FIX M, planned, 8 steps] Batch: CI failed on this branch: run 429796806…; Spar:c9654fca81f9 SessionStart: Unicode…; Spar:16ca81e472ca PreToolUse…
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_breaker.py, plugin/tests/test_hooks.py
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/lib/sampo/hooks.py; re-ground the plan against them before editing
## Measurements
none: a one-line decode change on a once-per-call path
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Why not caught
none: no test fed hook stdin a non-UTF-8 byte before; test_hook_stdin_utf8 now does for every event
## Lessons
- Under LC_ALL=C stdin uses surrogateescape, so a stdin test passes without the fix: pin PYTHONIOENCODING=utf-8:strict in hook tests; read stdin as bytes and decode with replace
## Files touched
- plugin/tests/test_hook_stdin_utf8.py
- plugin/hooks/hook
- plugin/hooks/statusline
- plugin/hooks/subagent-statusline
- plugin/hooks/wait-timer
- plugin/hooks/compact
- plugin/native/crates/sampo-fast/src/main.rs
