---
id: T-5071
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/smith.py, plugin/tests/test_smith_armdefault.py]
depends_on: [T-5069]
source: user
created: 2026-11-19T05:02:09Z
updated: 2026-11-30T02:41:38Z
parent: T-4313
big_key: c2
big_sig: 3d4af954
harness_plan: big
batched_in: T-6666
---
# A local model's default arm falls back to the A/B pick
## Raw request
> Child c2 of T-4313 (The reasoning layer is the default and it works): A local model's default arm falls back to the A/B pick
## Interpretation
T-4313's Design, the interfaces this child touches:
- decision: no two children touch smith.py in one wave: c2 then c3 are ordered with after
## Assumptions (confidence)
## Acceptance criteria
- [ ] think_arm and think_ran use the picked arm when the exam kept none, and the exam's kept arm still wins — verify with `python3 plugin/tests/run.py test_smith_armdefault`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] test first with stub rows, then make think_arm fall back to armpick.pick_arm over the state dir rows  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T05:02:09Z created
- 2026-11-26T01:50:14Z batched into T-6666
## Follow-ups captured
- [ ] PERFORMANCE: cut production git spawns per fm code run (~250, smith.py fm()/hook(), core._git) so test_smith_small.PlanForm runs under 30 s without dropping tests (f-91155331 discovered)
- [ ] FEATURE: A post-merge auto-revert can drop lines other trunk code still uses: 109c7febb (revert of T-4301's merge) removed smith.py's 'import errno' while T-5849's errno.EFBIG uses stay, leaving a NameError on trunk and UndefinedNames red. The reve… (f-093a3edd discovered) — whole text: audits/T-5071.finding-093a3edd.md
- [ ] FEATURE: the `_tidy` destructive sinks (sandbox.py:288, :290) were cleared; no further action. Noticed: the "fallback" name is used for two different meanings in sandbox.py and smith.py (f-4b0de6eb discovered)
