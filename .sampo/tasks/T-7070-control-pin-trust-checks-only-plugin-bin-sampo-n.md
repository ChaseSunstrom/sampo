---
id: T-7070
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-27T02:02:14Z
updated: 2026-12-02T03:09:39Z
asked: derived
inferred_deps: [T-7045]
inferred_why: T-7045: named in its request
done_in: T-8288
---
# Control pin trust checks only plugin/bin/sampo, not the lib tree it execs; the ledger…
## Raw request
> FIX: control pin trust checks only plugin/bin/sampo, not the lib tree it execs; the ledger row is written after the pin moves with no lock or fsync (T-7045 review, low)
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
- 2026-11-27T02:02:14Z created
- 2026-11-29T23:25:17Z batched into T-8288
- 2026-12-02T03:09:39Z done in T-8288 (batch)
## Follow-ups captured
