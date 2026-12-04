---
id: T-8150
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-29T18:27:25Z
updated: 2026-12-03T17:34:51Z
asked: derived
dropped_as: mistake
---
# recover._prune never prunes journal records from older boots (pid ticks from a previous…
## Raw request
> FIX: recover._prune never prunes journal records from older boots (pid ticks from a previous boot never match), so the journal grows across reboots (T-8137 builder)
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
- 2026-11-29T18:27:25Z created
- 2026-12-03T17:34:51Z dropped: old-boot journal records are the reboot-recovery candidates by design (recover.py:216 _prune is documented this-boot-only); the recover sweep removes every old-boot entry after restarting (recover.py:864-867), so the journal does not grow across reboots
## Follow-ups captured
