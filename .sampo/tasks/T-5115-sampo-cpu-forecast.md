---
id: T-5115
type: FEATURE
tier: S
status: planned
priority: normal
scope: [plugin/lib/sampo/cpu.py, plugin/lib/sampo/cli.py, plugin/tests/test_cpu_forecast_cli.py]
depends_on: [T-5108, T-5113, T-4988]
source: user
created: 2026-11-19T06:10:37Z
updated: 2026-11-30T12:13:36Z
parent: T-4312
big_key: forecastcli
big_sig: 1c5e1fc7
harness_plan: big
batched_in: T-6775
---
# sampo cpu forecast
## Raw request
> Child forecastcli of T-4312 (Ten percent CPU at a hundred agents): sampo cpu forecast
## Interpretation
T-4312's Design, the interfaces this child touches:
- decision: relied on, done: T-3272 plugin/tests/speed_promises.py PROMISES and test_speed_promises.Live, the per-verb CPU ratio gate in the suite the train runs; T-3592 plugin/lib/sampo/cpu.py, sampo cpu and the self-check against the goal; T-3757 run.py's per-class CPU baseline that leaves out a lane raising a class over 2x; T-3572 plugin/tests/forkcli.py, tests' fm and hook calls as forks of one warm server; T-3580 core.GIT_KEPT and watch._git_kept, the kept ref-only git answers fm ui alone uses today
- decision: no two children share a file in one wave: cli.py is verbcpu, then forecastcli, then gitkept; hooks.py is proccpu, then gitkepthooks; run.py is spawns, then fanoutgate
## Assumptions (confidence)
## Acceptance criteria
- [ ] sampo cpu forecast with --agents, --max, --hours and --json prints the ranked lines and the total from fixture rows, exits 1 over --max and 0 under it, and sampo cpu show keeps --window as its sample seconds — verify with `python3 plugin/tests/run.py test_cpu_forecast_cli`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] write test_cpu_forecast_cli on a temp state dir, then the forecast action in cmd_cpu and its flags in the cpu parser  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:10:37Z created
- 2026-11-19T06:18:11Z set depends_on=['T-5108', 'T-5113', 'T-4988']
- 2026-11-26T01:51:11Z batched into T-6775
## Follow-ups captured
- [ ] FEATURE: state-write inventory: custompanels.py and cpu.py expanduser entries unreviewed on HEAD (f-8123075e discovered)
