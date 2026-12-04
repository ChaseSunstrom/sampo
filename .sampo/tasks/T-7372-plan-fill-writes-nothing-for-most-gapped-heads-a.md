---
id: T-7372
type: FIX
tier: S
status: done
priority: urgent
scope: [plugin/lib/sampo/serve.py, plugin/tests/test_serve.py]
depends_on: []
source: discovered
created: 2026-11-27T14:12:16Z
updated: 2026-11-29T14:16:30Z
asked: derived
done_in: T-7608
---
# Plan fill writes nothing for most gapped heads and never says why: _fill_plans swallows every refusal (serve.py:1052,1083)
## Raw request
> Plan fill writes nothing for most gapped heads and never says why: _fill_plans swallows every refusal (serve.py:1052,1083)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] a fill entry the gate refuses logs its reason on the task and in the run's output — verify with `python3 plugin/tests/run.py test_serve -k PlanHeadsFill`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] test first: a reply whose criteria name an unrunnable verify, and one that leaves a gap, each log the refusal reason on the brief and print it once  <- CURRENT
2. [ ] record the reason per task (task log line + one run line); keep the run going
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-27T14:12:16Z created
- 2026-11-28T06:58:54Z criterion 1 verify: `python3 plugin/tests/run.py test_serve -k FillPlans` → `python3 plugin/tests/run.py test_serve -k PlanHeadsFill`
- 2026-11-28T06:58:55Z batched into T-7608
- 2026-11-29T11:45:41Z set priority=urgent
- 2026-11-29T14:16:30Z done in T-7608 (batch)
## Follow-ups captured
