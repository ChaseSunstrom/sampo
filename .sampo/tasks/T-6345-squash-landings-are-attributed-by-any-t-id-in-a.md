---
id: T-6345
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: [T-6313]
source: discovered
created: 2026-11-25T09:07:12Z
updated: 2026-12-02T01:03:00Z
asked: derived
done_in: T-6840
---
# Squash landings are attributed by any '(T-ID)' in a subject with no ledger check in map.py:236 and are not counted at all by cost.py TRUNK_MERGE (Merge T- only); use core.merged_in's ledger-checked attribution in both
## Raw request
> Squash landings are attributed by any '(T-ID)' in a subject with no ledger check in map.py:236 and are not counted at all by cost.py TRUNK_MERGE (Merge T- only); use core.merged_in's ledger-checked attribution in both
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] a squash landing counts in trunk-merge cost and is attributed only when the named task's ledger touched the file — verify with `python3 plugin/tests/run.py test_cost -k SquashLanding`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] test-first: SquashLanding red  <- CURRENT
2. [ ] both readers call core.merged_in / landing
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-25T09:07:12Z created
- 2026-11-25T09:07:13Z set depends_on=['T-6313']
- 2026-11-26T01:51:46Z batched into T-6840
- 2026-12-02T01:03:00Z done in T-6840 (batch)
## Follow-ups captured
