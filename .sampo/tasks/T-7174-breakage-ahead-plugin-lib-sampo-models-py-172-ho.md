---
id: T-7174
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: foresight
created: 2026-11-27T06:00:24Z
updated: 2026-11-30T06:02:51Z
asked: derived
trigger: foresight-date
trigger_key: 9c8aa7f89024f47c
done_in: T-8394
---
# Breakage ahead: plugin/lib/sampo/models.py:172 holds the date 2026-12-11, which passes…
## Raw request
> Breakage ahead: plugin/lib/sampo/models.py:172 holds the date 2026-12-11, which passes in 14 days
> foresight-date plugin/lib/sampo/models.py:172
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
- 2026-11-27T06:00:24Z created
- 2026-11-29T23:27:24Z batched into T-8394
- 2026-11-30T06:02:51Z done in T-8394 (batch)
## Follow-ups captured
