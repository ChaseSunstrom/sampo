---
id: T-8198
type: FIX
tier: S
status: planned
priority: normal
scope: [plugin/lib/sampo/cost.py, plugin/lib/sampo/localruns.py, plugin/tests/test_cost.py]
depends_on: []
source: discovered
created: 2026-11-29T19:52:41Z
updated: 2026-11-29T23:28:32Z
asked: derived
batched_in: T-8453
---
# Builder-parity table says Claude first-pass 1-7% and landed 11/917 (M/FEATURE), 40/979 (S/FIX): cost.builder_parity_rows miscounts landed and first-pass lanes
## Raw request
> Builder-parity table says Claude first-pass 1-7% and landed 11/917 (M/FEATURE), 40/979 (S/FIX): cost.builder_parity_rows miscounts landed and first-pass lanes
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] on a fixture ledger the Claude first-pass and landed counts equal the finished-without-changes and merged lanes of each class — verify with `python3 plugin/tests/run.py test_cost -k BuilderParity`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] reproduce on a fixture: a merged lane counts as landed, a no-changes-asked finish as first-pass  <- CURRENT
2. [ ] fix the join in builder_parity_rows/localruns.builder_parity
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-29T19:52:41Z created
- 2026-11-29T23:28:32Z batched into T-8453
## Follow-ups captured
