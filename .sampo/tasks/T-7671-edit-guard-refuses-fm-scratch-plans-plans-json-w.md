---
id: T-7671
type: FIX
tier: S
status: planned
priority: normal
scope: [plugin/lib/sampo/edit.py, plugin/lib/sampo/editverdict.py, plugin/tests/test_editverdict.py, plugin/tests/test_plan_gate.py]
depends_on: []
source: discovered
created: 2026-11-28T10:41:33Z
updated: 2026-11-29T23:25:05Z
asked: derived
plan_verify: [python3 -m pytest plugin/tests/test_editverdict.py -q, python3 -m pytest plugin/tests/test_plan_gate.py -q]
batched_in: T-8277
---
# Edit guard refuses .fm-scratch/plans/*.PLANS.json with no active task, although the lane brief plan-gate refusal writes it and says to fill it
## Raw request
> Edit guard refuses .fm-scratch/plans/*.PLANS.json with no active task, although the lane brief plan-gate refusal writes it and says to fill it
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] with no active task, a Write to .fm-scratch/plans/T-ID.PLANS.json is allowed while a code path is still refused — verify with `python3 plugin/tests/run.py test_guard -k plans`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] failing guard test for the plans file with no active task  <- CURRENT
2. [ ] allow .fm-scratch/plans/*.PLANS.json in the no-active-task edit gate
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-28T10:41:33Z created
- 2026-11-28T12:41:16Z planning pass: scope plugin/lib/sampo/edit.py, plugin/lib/sampo/editverdict.py, plugin/tests/test_editverdict.py, plugin/tests/test_plan_gate.py
- 2026-11-29T23:25:05Z batched into T-8277
## Follow-ups captured
