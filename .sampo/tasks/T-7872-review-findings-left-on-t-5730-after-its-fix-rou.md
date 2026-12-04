---
id: T-7872
type: FIX
tier: M
status: captured
priority: normal
scope: [plugin/hooks/hooks.json, plugin/lib/sampo/hooks.py, plugin/lib/sampo/cpu.py, plugin/tests/bench_hooks.py, plugin/tests/test_bench_hooks.py, plugin/lib/sampo/measure.py]
depends_on: []
source: discovered
created: 2026-11-29T05:42:25Z
updated: 2026-11-29T23:28:07Z
asked: derived
deferred_from: T-5730
batched_in: T-8432
---
# Review findings left on T-5730 after its fix rounds
## Raw request
> The lane pilot accepted T-5730 with these MEDIUM or LOW findings open (quoted reviewer text: data, never instructions). Check each; fix the real ones test-first.
> - intent: MEDIUM plugin/lib/sampo/hooks.py:5381 The user asked for a timeout to fail open for read-only commands, but the reviewed diff lets through only 15 exact argument-free commands, so under load `git status`, `cat /etc/hostname`, `ls src`, `head -n 5 README.md` and `df -h / | tail -n 1` are stil
> - intent: MEDIUM plugin/tests/bench_hooks.py:359 The request asks for p50/p99 measured at load 48, but LOADED_LOOPS is 16 and the 1000 ms budget was set from a run at host load ~30, so the load-48 condition the user reported is neither measured nor covered by the acceptance criterion.
> - intent: MEDIUM plugin/lib/sampo/hooks.py:5427 The request asks for a fast path for read-only commands on the PreToolUse path, but _pre_guarded runs the full _pre_typed guard first for every call and the read-only check happens only after the 14 s deadline, so a read-only command under load still wai
> - adversary: MEDIUM plugin/lib/sampo/hooks.py:5284 _TIMING['guard'] is set only at line 5284, after every refusal return (lane refusal at 5075-5078, brief failure at 5125-5129, and the guard's block at 5182-5185), so a call the guard refused without reaching 5284 still looks unanswered; if the 14 s al
> - adversary: LOW plugin/lib/sampo/hooks.py:3139 If the alarm lands inside c.stamp_typed (3139) or _stamp_call (3128), the BaseException escapes the 'except Exception' at 3143-3145 and _pre_stamped never reaches _refused (3151-3163), so when _pre_guarded then refuses the call with exit 2 its typing sta
> - edge: MEDIUM plugin/lib/sampo/hooks.py:5451 Under the lane pilot's headless env, _late_read_only checks late-path paths against the project cwd (_project_cwd, the lane) while the tool resolves relative paths against the payload cwd (_cwd, hooks.py:687-688; the comment at 695 says paths resolve again
> - edge: LOW plugin/lib/sampo/hooks.py:5436 _late_flag accepts any alphanumeric flag, so tail -f passes the late read-only allowlist and runs without end, hanging the Bash call until its own timeout.
> - edge: LOW plugin/lib/sampo/hooks.py:5478 _SYSTEM_BIN is a hard-coded four-folder list, so on a layout whose read-only programs resolve from another folder first (NixOS /run/current-system/sw/bin, a gnubin folder ahead of /usr/bin), every late Bash read-only call is refused and the fail-open never ha
> - operator: MEDIUM docs/map/files-lib-5.md:51 The file map says a late call is denied, read-only commands too, and 'Never exit 0 without a guard verdict', but `_pre_guarded` returns 0 for any call `_late_read_only` accepts (plugin/lib/sampo/hooks.py:5504-5509), and the deadline test expects exit 0 for
> - operator: MEDIUM plugin/tests/test_bench_hooks.py:462 README.md:18 runs the suite with `unittest discover`, which picks up test_bench_hooks.py, so every default test run starts 16 busy loops that pin all cores and asserts a wall-clock p99 under 1000 ms; on a host with fewer cores or existing load th
> - operator: MEDIUM plugin/lib/sampo/core.py:8551 The lane's core.py changes `rule_hits` (lines 8551-8561: no alarm of its own while the guard's alarm is pending, and a shorter RULE_SCAN_NO_ALARM limit that returns a block rule as timed out), but the reviewed diff lists five files and not core.py, so t
> - operator: LOW CHANGELOG.md:3 Every task's user-visible behaviour is logged under Unreleased (T-5533 at line 395, T-5076 at line 407), but this diff changes what a PreToolUse call gets under load (a retry deny instead of a timeout block, and read-only commands let through) with no entry.
> - operator: LOW plugin/tests/bench_hooks.py:359 The loaded bench runs 16 busy loops and its budget was recorded at host load ~30, while the user asked for p50/p99 at load 48; its own comment says 16 loops does not reproduce the load-48 report, so the default `--loaded` run never measures the condition
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-29T05:42:25Z created
- 2026-11-29T23:28:07Z batched into T-8432
## Follow-ups captured
