---
id: T-6279
type: FIX
tier: M
status: done
priority: low
scope: []
depends_on: []
source: foresight
created: 2026-11-24T06:00:14Z
updated: 2026-11-28T00:44:40Z
asked: derived
trigger: foresight-cochange
trigger_key: d1bc3e7a52059e24
done_in: T-6641
---
# Breakage ahead: 6e5af5f changed plugin/tests/test_lanepilot_fix.py without…
## Raw request
> Breakage ahead: 6e5af5f changed plugin/tests/test_lanepilot_fix.py without docs/map/ops-1.md, which changed with it in most past commits
> foresight-cochange docs/map/ops-1.md
> Probe: docs/map/ops-1.md refers to argv, changed in plugin/tests/test_lanepilot_fix.py
> (Filed at low priority: trigger foresight-cochange has precision 0.20 over its last 5 closed captures; fm triggers shows the record.)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-24T06:00:14Z created
- 2026-11-26T01:49:57Z batched into T-6641
- 2026-11-28T00:44:40Z done in T-6641 (batch)
## Follow-ups captured
