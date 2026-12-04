---
id: T-5118
type: PERFORMANCE
tier: S
status: planned
priority: normal
scope: [plugin/lib/sampo/gitkept.py, plugin/lib/sampo/cli.py, plugin/tests/test_git_kept.py]
depends_on: [T-5115]
source: user
created: 2026-11-19T06:10:37Z
updated: 2026-11-26T01:51:10Z
parent: T-4312
big_key: gitkept
big_sig: 71bfc437
harness_plan: big
batched_in: T-6774
---
# Read-only verbs reuse git answers
## Raw request
> Child gitkept of T-4312 (Ten percent CPU at a hundred agents): Read-only verbs reuse git answers
## Interpretation
T-4312's Design, the interfaces this child touches:
- decision: relied on, done: T-3272 plugin/tests/speed_promises.py PROMISES and test_speed_promises.Live, the per-verb CPU ratio gate in the suite the train runs; T-3592 plugin/lib/sampo/cpu.py, sampo cpu and the self-check against the goal; T-3757 run.py's per-class CPU baseline that leaves out a lane raising a class over 2x; T-3572 plugin/tests/forkcli.py, tests' fm and hook calls as forks of one warm server; T-3580 core.GIT_KEPT and watch._git_kept, the kept ref-only git answers fm ui alone uses today
- decision: no two children share a file in one wave: cli.py is verbcpu, then forecastcli, then gitkept; hooks.py is proccpu, then gitkepthooks; run.py is spawns, then fanoutgate
## Assumptions (confidence)
## Acceptance criteria
- [ ] a read-only verb that asks a ref-only git question asked earlier in the call or by the last call, refs standing still, starts no git; a moved ref asks again; a verb that writes refs never reuses an answer — verify with `python3 plugin/tests/run.py test_git_kept`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] write test_git_kept counting git processes, then gitkept.kept (the kept answers keyed on core.git_stamp, as watch._git_kept keeps them) and gitkept.READ_ONLY turned on around those verbs in cli.main  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:10:37Z created
- 2026-11-26T01:51:10Z batched into T-6774
## Follow-ups captured
