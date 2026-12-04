---
id: T-5108
type: FEATURE
tier: S
status: planned
priority: normal
scope: [plugin/lib/sampo/verbcpu.py, plugin/lib/sampo/cli.py, plugin/tests/test_verb_cpu_rows.py]
depends_on: [T-5106, T-5200]
source: user
created: 2026-11-19T06:10:37Z
updated: 2026-11-26T01:51:11Z
parent: T-4312
big_key: verbcpu
big_sig: 68e62252
harness_plan: big
batched_in: T-6775
---
# CLI verbs record their own CPU
## Raw request
> Child verbcpu of T-4312 (Ten percent CPU at a hundred agents): CLI verbs record their own CPU
## Interpretation
T-4312's Design, the interfaces this child touches:
- decision: relied on, done: T-3272 plugin/tests/speed_promises.py PROMISES and test_speed_promises.Live, the per-verb CPU ratio gate in the suite the train runs; T-3592 plugin/lib/sampo/cpu.py, sampo cpu and the self-check against the goal; T-3757 run.py's per-class CPU baseline that leaves out a lane raising a class over 2x; T-3572 plugin/tests/forkcli.py, tests' fm and hook calls as forks of one warm server; T-3580 core.GIT_KEPT and watch._git_kept, the kept ref-only git answers fm ui alone uses today
- decision: no two children share a file in one wave: cli.py is verbcpu, then forecastcli, then gitkept; hooks.py is proccpu, then gitkepthooks; run.py is spawns, then fanoutgate
## Assumptions (confidence)
## Acceptance criteria
- [ ] a command-line verb call appends one verb_cpu row to cpu.jsonl with its verb words, id, cpu, kids and ms at exit, a refused verb too; an in-process main call (the hooks, bare sampo's inner calls) and complete write none; its children see SAMPO_VERB_ID, and a verb started under another names that id as under — verify with `python3 plugin/tests/run.py test_verb_cpu_rows`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] write test_verb_cpu_rows, then verbcpu.start and record around the command-line call in cli.main, its finally writing the row  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:10:37Z created
- 2026-11-19T06:18:09Z set depends_on=['T-5106', 'T-5200']
- 2026-11-26T01:51:11Z batched into T-6775
## Follow-ups captured
