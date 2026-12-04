---
id: T-7606
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-28T06:55:49Z
updated: 2026-11-29T14:16:30Z
asked: derived
done_in: T-7608
---
# Runner never plans L tasks: their Risks and rollback gap is not a fill field, so _fill_entry skips every L head and the planning pass scopes 0 of 8 while 4-9 slots sit free (63 L tasks blocked)
## Raw request
> Runner never plans L tasks: their Risks and rollback gap is not a fill field, so _fill_entry skips every L head and the planning pass scopes 0 of 8 while 4-9 slots sit free (63 L tasks blocked)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] an L planned task whose gaps are Interpretation, Approach and Risks and rollback is filled by one planning-pass reply, ends with no plan gaps and has its Risks and rollback section written — verify with `python3 plugin/tests/run.py test_serve -k PlanHeadsFill`
- [ ] sampo task plan --file takes a risks field and refuses a TODO mark in it — verify with `python3 plugin/tests/run.py test_plan_gate`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] test first: a FillPlans test for an L head with the Risks gap and a plan_gate test for a risks field, both red  <- CURRENT
2. [ ] risks as a fill field through gap_field, plan_skeleton, FILL_FIELDS, PLAN_FILL_SYSTEM, _fill_values, the fill write, _plan_into and plan_file
3. [ ] after the land: the runner loaded it and its planning passes scope more than 0 of 8; record the before and after counts
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-28T06:55:49Z created
- 2026-11-28T06:58:53Z criterion 1 verify: `python3 plugin/tests/run.py test_serve -k FillPlans` → `python3 plugin/tests/run.py test_serve -k PlanHeadsFill`
- 2026-11-28T06:58:55Z batched into T-7608
- 2026-11-29T14:16:30Z done in T-7608 (batch)
## Follow-ups captured
