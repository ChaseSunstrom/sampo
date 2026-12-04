---
id: T-6207
type: FIX
tier: M
status: done
priority: low
scope: []
depends_on: []
source: foresight
created: 2026-11-23T06:00:21Z
updated: 2026-11-28T00:44:40Z
asked: derived
trigger: foresight-cochange
trigger_key: dca858a2f83309ce
done_in: T-6641
---
# Breakage ahead: ecc2312 changed plugin/tests/test_lanepilot.py without…
## Raw request
> Breakage ahead: ecc2312 changed plugin/tests/test_lanepilot.py without plugin/lib/sampo/lanepilot.py, which changed with it in most past commits
> foresight-cochange plugin/lib/sampo/lanepilot.py
> Probe: plugin/lib/sampo/lanepilot.py refers to check, changed in plugin/tests/test_lanepilot.py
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
- 2026-11-23T06:00:21Z created
- 2026-11-26T01:49:57Z batched into T-6641
- 2026-11-28T00:44:40Z done in T-6641 (batch)
## Follow-ups captured
