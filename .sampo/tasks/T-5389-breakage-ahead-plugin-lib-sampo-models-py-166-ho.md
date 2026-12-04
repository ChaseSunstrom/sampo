---
id: T-5389
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: foresight
created: 2026-11-20T06:00:14Z
updated: 2026-11-29T23:50:01Z
trigger: foresight-date
trigger_key: 9fc4a26c7d6be1c5
done_in: T-6711
---
# Breakage ahead: plugin/lib/sampo/models.py:166 holds the date 2026-11-30, which passes…
## Raw request
> Breakage ahead: plugin/lib/sampo/models.py:166 holds the date 2026-11-30, which passes in 10 days
> foresight-date plugin/lib/sampo/models.py:166
> Probe: the file compares the clock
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
- 2026-11-20T06:00:14Z created
- 2026-11-26T01:50:38Z batched into T-6711
- 2026-11-29T23:50:01Z done in T-6711 (batch)
## Follow-ups captured
