---
id: T-8498
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-30T01:56:52Z
updated: 2026-12-03T17:33:17Z
asked: derived
---
# A big plan passes with every covers line in Integration and none on a child (T-4221…
## Raw request
> FIX: a big plan passes with every covers line in Integration and none on a child (T-4221 review finding 10): a child's covers must be checked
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
- 2026-11-30T01:56:52Z created
- 2026-12-03T17:33:17Z dropped: done on trunk: plugin/lib/sampo/big.py:284-286 refuses a plan where no child covers any criterion (every covers line in Integration), with a per-criterion check at :290 (T-4299)
## Follow-ups captured
