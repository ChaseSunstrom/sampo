---
id: T-5112
type: FEATURE
tier: S
status: planned
priority: normal
scope: [plugin/tests/run.py, plugin/tests/test_run_spawn_gate.py]
depends_on: [T-5107]
source: user
created: 2026-11-19T06:10:37Z
updated: 2026-11-26T01:51:11Z
parent: T-4312
big_key: fanoutgate
big_sig: 984f9b4b
harness_plan: big
batched_in: T-6776
---
# The merge gate holds each class's process count to its baseline
## Raw request
> Child fanoutgate of T-4312 (Ten percent CPU at a hundred agents): The merge gate holds each class's process count to its baseline
## Interpretation
T-4312's Design, the interfaces this child touches:
- decision: relied on, done: T-3272 plugin/tests/speed_promises.py PROMISES and test_speed_promises.Live, the per-verb CPU ratio gate in the suite the train runs; T-3592 plugin/lib/sampo/cpu.py, sampo cpu and the self-check against the goal; T-3757 run.py's per-class CPU baseline that leaves out a lane raising a class over 2x; T-3572 plugin/tests/forkcli.py, tests' fm and hook calls as forks of one warm server; T-3580 core.GIT_KEPT and watch._git_kept, the kept ref-only git answers fm ui alone uses today
- note: duplicates checked in review: no open task records hook, verb or status line CPU, counts a test run's processes (T-3667 measured them once with a scratch script; plugin/tests/run.py holds no counter), forecasts the share at N agents or lets PostToolUse skip the hook library; T-5028 and T-5030 are this milestone's own slices; T-3590 and T-3257 (captured) ask for a load bench and a hard cap, neither of which this plan builds
- interface: run.py's run record gains cpu_s and spawns {kind: n} (git, python, fm, hook, bwrap, other), counted by an audit hook (subprocess.Popen; os.posix_spawn, os.fork, os.exec and os.system outside a Popen) in each class process and in forkcli's workers; a Popen that spawns through posix_spawn raises both events and counts once; each run appends {t, cpu_s, spawns, classes, kind, verb} to state/costs.jsonl beside its records, kept 14 days
- decision: no two children share a file in one wave: cli.py is verbcpu, then forecastcli, then gitkept; hooks.py is proccpu, then gitkepthooks; run.py is spawns, then fanoutgate
## Assumptions (confidence)
## Acceptance criteria
- [ ] the train's baseline keeps each class's spawns beside its CPU, a lane that raises a class over 2x and +20 processes is left out with the numbers, and a class under the margin passes — verify with `python3 plugin/tests/run.py test_run_spawn_gate`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] write test_run_spawn_gate, then spawns in the T-3757 baseline record and its comparison  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:10:37Z created
- 2026-11-26T01:51:11Z batched into T-6776
## Follow-ups captured
