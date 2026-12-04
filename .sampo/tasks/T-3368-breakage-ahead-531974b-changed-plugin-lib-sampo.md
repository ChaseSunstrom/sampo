---
id: T-3368
type: FIX
tier: M
status: done
priority: low
scope: []
depends_on: []
source: foresight
created: 2026-11-06T06:00:05Z
updated: 2026-11-28T00:44:40Z
trigger: foresight-cochange
trigger_key: 1e680896dd31cbda
done_in: T-6641
---
# Breakage ahead: 531974b changed plugin/lib/sampo/night.py without…
## Raw request
> Breakage ahead: 531974b changed plugin/lib/sampo/night.py without plugin/lib/sampo/cli.py, which changed with it in most past commits
> foresight-cochange plugin/lib/sampo/cli.py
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
- 2026-11-06T06:00:05Z created
- 2026-11-26T01:49:57Z batched into T-6641
- 2026-11-28T00:44:40Z done in T-6641 (batch)
## Follow-ups captured
