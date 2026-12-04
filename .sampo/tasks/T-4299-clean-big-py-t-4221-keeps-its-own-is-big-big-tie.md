---
id: T-4299
type: CLEAN
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-11T16:17:59Z
updated: 2026-11-30T02:04:59Z
done_in: T-6741
---
# CLEAN: big.py (T-4221) keeps its own is_big/big_tiers and its own topological levelling…
## Raw request
> CLEAN: big.py (T-4221) keeps its own is_big/big_tiers and its own topological levelling and cycle finding beside core's (core.is_big, BIG_TIERS, _topo, _cycles), and the cli.py:4350 change does nothing for big tiers (core already registers them); its _weak lint keeps only the can't-fail findings, so a child verify that reaches a live service or reads Sampo state passes the plan gate and is caught only at evidence time; and a plan passes with every covers: line in Integration and none on a child. From the T-4221 review, findings 4, 8, 10.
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
- 2026-11-11T16:17:59Z created
- 2026-11-26T01:50:53Z batched into T-6741
- 2026-11-30T02:04:59Z done in T-6741 (batch)
## Follow-ups captured
