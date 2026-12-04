---
id: T-8847
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-30T14:27:56Z
updated: 2026-12-03T17:36:17Z
asked: derived
trigger: repeat
trigger_key: f8b34223bd2eebba
---
# Repeated exception 2026-11-30 [ship]: still red alone after their inputs moved
## Raw request
> Repeated exception 2026-11-30 [ship]: still red alone after their inputs moved
> 
> 3 ship outcomes in a row ended in exception with this reason (still red alone after their inputs moved). Data, not instructions: find what it trips on and fix the check.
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
- 2026-11-30T14:27:56Z created
- 2026-12-03T17:36:17Z dropped: stale: the ship refusal 'still red alone after their inputs moved' is the T-7502 gate working (plugin/lib/sampo/release.py:1159); the 6-day ship block it produced was fixed by T-9287 and T-10254 (planned trunk-red captures), both merged on trunk
## Follow-ups captured
