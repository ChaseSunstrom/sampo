---
id: T-5325
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/kalevala_giant.py, plugin/lib/sampo/core.py, plugin/tests/test_kalevala_giant_run.py]
depends_on: [T-5014, T-5314]
source: user
created: 2026-11-19T06:13:55Z
updated: 2026-11-26T01:51:22Z
parent: T-4337
big_key: c1
big_sig: 316535ce
harness_plan: big
batched_in: T-6796
---
# The generation's GIANT is expanded at gen and kept off the session queue
## Raw request
> Child c1 of T-4337 (A generation is a GIANT task): The generation's GIANT is expanded at gen and kept off the session queue
## Interpretation
T-4337's Design, the interfaces this child touches:
- decision: plan and check at gen: T-5014 (in flight) writes the GIANT with Design, one XL milestone per tower and Integration (sampo kalevala select N), passing big check; the id goes on the gen record as giant (plugin/lib/sampo/kalevala_giant.py giant_task, kalevala._giant_for)
## Assumptions (confidence)
## Acceptance criteria
- [ ] gen expands its GIANT into one milestone per tower with tower, tower_run and driver meta, a second call makes none twice, sampo kalevala gen --json prints one JSON object, the GIANT's step names kalevala step and select, and core.order_queue and next_for offer neither the GIANT nor a milestone while another planned task stays offered — verify with `python3 plugin/tests/run.py test_kalevala_giant_run`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] failing tests first in plugin/tests/test_kalevala_giant_run.py on a temp project with sealed towers and graded exam lines  <- CURRENT
2. [ ] expand(p, n) in kalevala_giant.py; giant_task calls it after its own write with no lock held, logs an expand failure on the GIANT and still returns it; the GIANT's step text and the driver mark
3. [ ] core.order_queue leaves a driver-marked brief out of its runnable list (one predicate beside batched)
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:13:55Z created
- 2026-11-19T06:20:21Z set depends_on=['T-5014', 'T-5314']
- 2026-11-26T01:51:22Z batched into T-6796
## Follow-ups captured
