---
id: T-5110
type: FEATURE
tier: S
status: planned
priority: normal
scope: [plugin/tests/speed_promises.py, plugin/tests/test_verb_budgets.py]
depends_on: [T-5105, T-5028]
source: user
created: 2026-11-19T06:10:37Z
updated: 2026-11-26T01:51:11Z
parent: T-4312
big_key: verbgate
big_sig: 658e6cf2
harness_plan: big
batched_in: T-6776
---
# Every hot verb holds a speed promise
## Raw request
> Child verbgate of T-4312 (Ten percent CPU at a hundred agents): Every hot verb holds a speed promise
## Interpretation
T-4312's Design, the interfaces this child touches:
- decision: relied on, done: T-3272 plugin/tests/speed_promises.py PROMISES and test_speed_promises.Live, the per-verb CPU ratio gate in the suite the train runs; T-3592 plugin/lib/sampo/cpu.py, sampo cpu and the self-check against the goal; T-3757 run.py's per-class CPU baseline that leaves out a lane raising a class over 2x; T-3572 plugin/tests/forkcli.py, tests' fm and hook calls as forks of one warm server; T-3580 core.GIT_KEPT and watch._git_kept, the kept ref-only git answers fm ui alone uses today
- decision: speed_promises.py is verbgate's alone: hookgate's live ceiling is a Live class in test_hook_cpu_budgets, in the suite the train runs, that reuses speed_promises' two windows and T-4137's runner factor by import
## Assumptions (confidence)
## Acceptance criteria
- [ ] PROMISES holds a row for every verb in cpu_budget.json hot_verbs (task set, lane list, task evidence, lease take, outline among them), and a hot verb with no row fails the test naming it — verify with `python3 plugin/tests/run.py test_verb_budgets`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] write test_verb_budgets, then measured rows with headroom for the missing hot verbs in a scratch project, and the CPU seconds the new rows add to a Live run printed  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:10:37Z created
- 2026-11-19T06:18:10Z set depends_on=['T-5105', 'T-5028']
- 2026-11-26T01:51:11Z batched into T-6776
## Follow-ups captured
