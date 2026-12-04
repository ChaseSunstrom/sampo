---
id: T-8750
type: FIX
tier: S
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-30T09:19:22Z
updated: 2026-12-03T17:46:55Z
asked: derived
inferred_deps: [T-6607]
inferred_why: T-6607: named in its request
---
# The user's rule no longer holds: Standing rules from batch T-6607: build on what exists and the genesis of genes…
## Raw request
> [steer-check b4ace46c@8241f8d35dc6] fm genesis steer (T-2350): the user's rule `Standing rules from batch T-6607: build on what exists and the genesis of genes…` has the check `python3 plugin/tests/run.py test_standing_steers`, and at commit 8241f8d35dc6 it fails: exit 1: FAILED (1 classes: test_standing_steers.BatchSteers). Fix what broke the rule; the rule stands until the user's own steer reverses it.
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
- 2026-11-30T09:19:22Z created
- 2026-12-03T17:46:55Z dropped: stale: python3 plugin/tests/run.py test_standing_steers is OK on trunk now (19 tests, BatchSteers green)
## Follow-ups captured
