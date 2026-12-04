---
id: T-5106
type: FEATURE
tier: S
status: planned
priority: normal
scope: [plugin/lib/sampo/proccpu.py, plugin/lib/sampo/hooks.py, plugin/tests/test_hook_cpu_rows.py]
depends_on: [T-5193]
source: user
created: 2026-11-19T06:10:37Z
updated: 2026-11-27T20:36:15Z
parent: T-4312
big_key: proccpu
big_sig: 046f72d8
harness_plan: big
batched_in: T-6776
---
# Hook calls record their own CPU
## Raw request
> Child proccpu of T-4312 (Ten percent CPU at a hundred agents): Hook calls record their own CPU
## Interpretation
T-4312's Design, the interfaces this child touches:
- decision: no two children share a file in one wave: cli.py is verbcpu, then forecastcli, then gitkept; hooks.py is proccpu, then gitkepthooks; run.py is spawns, then fanoutgate
## Assumptions (confidence)
## Acceptance criteria
- [ ] a PreToolUse call's hook_ms row carries cpu, a PostToolUse call writes one hook_cpu row with event, tool and cpu to cpu.jsonl and no new row to events.jsonl, cpu.jsonl past its cap rotates to cpu.jsonl.1 and a reader reads both, and the doctor SLO and friction read the same rows as before — verify with `python3 plugin/tests/run.py test_hook_cpu_rows`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] write test_hook_cpu_rows, then proccpu.own_cpu_ms, kids_cpu_ms, append and its rotation, then the cpu field and the hook_cpu rows in hooks.run  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:10:37Z created
- 2026-11-19T06:18:09Z set depends_on=['T-5193']
- 2026-11-26T01:51:11Z batched into T-6776
## Follow-ups captured
- [ ] FEATURE: Stale test_hooks lead-wording assertions: 7 Stop/SessionStart tests assert 'is a lead, fixed or captured' but hooks.py now emits 'fixed or captured:' (red on foreman/build too) (f-24883554 discovered)
- [ ] FEATURE: A Bash redirect to .fm-scratch/report.md is not refused: the PreToolUse report rule covers only Write, Edit and MultiEdit (hooks.py _report_write_deny) (f-de3c0c3c discovered)
- [ ] FEATURE: - hooks.py:7363 strips twice (`turn_waste_verb` strips again). Harmless, since the second pass is idempotent (f-f9435e17 discovered)
- [ ] FEATURE: Hook HEAD read: cap packed-refs by bytes too (fstat size or a readline byte budget), not only PACKED_REFS_MAX lines; one huge newline-free line still reads whole (security review of T-7386 53e2b34ca, plugin/lib/sampo/hooks.py _lane_head) (f-a64e02b5 discovered)
- [ ] FEATURE: T-5383 follow-up: wrapper spellings outside the four named sets: risk.py:259 regex, hooks.py ~6155 and ~6216, hooks _WRAP regex ~7802 each keep their own list; sinks.py dash/digit heuristic misses sudo -u root rm -rf $d (pre-existing) (f-27a88d91 discovered)
