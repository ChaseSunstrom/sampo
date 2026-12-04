---
id: T-4034
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-09T05:26:27Z
updated: 2026-12-01T04:17:15Z
done_in: T-6649
---
# FIX: MASTER.md sits 23 bytes under its 90,000-byte cap, so every builder that adds a…
## Raw request
> FIX: MASTER.md sits 23 bytes under its 90,000-byte cap, so every builder that adds a module writes a long map line and goes red at land on doctor's size check (T-3274, T-3281 both parked for it); test_docs should hold each module-map line of MASTER to the map's one-line form (about 140 bytes, detail in docs/map), so the builder's own run catches it, and the cap headroom should be reported when under 1 KB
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
- 2026-11-09T05:26:27Z created
- 2026-11-26T01:50:04Z batched into T-6649
- 2026-12-01T04:17:15Z done in T-6649 (batch)
## Follow-ups captured
