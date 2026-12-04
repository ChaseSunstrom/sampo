---
id: T-9059
type: FIX
tier: S
status: planned
priority: normal
scope: [plugin/lib/sampo/pilotsig.py, plugin/lib/sampo/auditrun.py, plugin/lib/sampo/budget.py]
depends_on: []
source: discovered
created: 2026-11-30T20:31:20Z
updated: 2026-11-30T20:32:12Z
asked: derived
plan_verify: [python3 -m unittest discover -s plugin/tests -p test_bench_swe.py, sampo research show brainstorm-20261130-intelligence]
---
# Pilot audits refused on Read/Grep denial (40) or budget (21) sit instead of retrying
## Raw request
> Pilot audits refused on Read/Grep denial (40) or budget (21) sit instead of retrying
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] a pilot audit refused because a read tool was denied reruns once with the tools the lens needs; one refused on budget reruns on the cheaper model; neither leaves the lane waiting — verify with `python3 plugin/tests/run.py test_lanepilot -k audit_refused_retry`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Red test from the two refusal texts in land.log  <- CURRENT
2. [ ] Retry path in lanepilot
3. [ ] Green: test_lanepilot whole
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-30T20:31:20Z created
- 2026-11-30T20:32:12Z planning pass: scope plugin/lib/sampo/pilotsig.py, plugin/lib/sampo/auditrun.py, plugin/lib/sampo/budget.py
## Follow-ups captured
