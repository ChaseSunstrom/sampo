---
id: T-9355
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T09:17:23Z
updated: 2026-12-03T17:39:46Z
asked: derived
---
# FIX: shadow.py _kill_group and drill.py:468 call os.killpg directly; test_killguard…
## Raw request
> FIX: shadow.py _kill_group and drill.py:468 call os.killpg directly; test_killguard TheShape fails on base too: route both through sampo.killsafe.killpg (T-5900)
> (a follow-up captured on T-7362)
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
- 2026-12-01T09:17:23Z created
- 2026-12-03T17:39:46Z dropped: done on trunk: no os.killpg left in shadow.py or drill.py; test_killguard (19 tests incl. TheShape) green
## Follow-ups captured
