---
id: T-4043
type: FIX
tier: M
status: done
priority: low
scope: []
depends_on: []
source: foresight
created: 2026-11-09T06:00:05Z
updated: 2026-11-28T00:44:40Z
trigger: foresight-cochange
trigger_key: eddd1f82880812f0
done_in: T-6641
---
# Breakage ahead: be77832 changed plugin/tests/test_guard.py without…
## Raw request
> Breakage ahead: be77832 changed plugin/tests/test_guard.py without plugin/lib/fmguard.py, which changed with it in most past commits
> foresight-cochange plugin/lib/fmguard.py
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
- 2026-11-09T06:00:05Z created
- 2026-11-26T01:49:57Z batched into T-6641
- 2026-11-28T00:44:40Z done in T-6641 (batch)
## Follow-ups captured
