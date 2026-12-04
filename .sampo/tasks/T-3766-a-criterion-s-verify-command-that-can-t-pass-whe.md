---
id: T-3766
type: FIX
tier: L
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-07T23:26:53Z
updated: 2026-11-26T01:50:17Z
batched_in: T-6671
---
# A criterion's verify command that can't pass where the train runs it lands as 'criterion…
## Raw request
> FIX: a criterion's verify command that can't pass where the train runs it lands as 'criterion red' and leaves a good lane out: T-3693's 'python3 -m unittest plugin/tests/test_guard.py -k pathed' fails from the repo root with ModuleNotFoundError: helpers (the tests folder isn't on sys.path), though the same tests pass under run.py (2026-11-07 train). sampo task ac add/edit and the builder's evidence step should run the verify from the repo root the train uses, or normalize_verify should rewrite 'python3 -m unittest plugin/tests/X.py' to run.py; a criterion red with ImportError/ModuleNotFoundError before any test ran is a broken check, reported as such, not a red lane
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
- 2026-11-07T23:26:53Z created
- 2026-11-26T01:50:17Z batched into T-6671
## Follow-ups captured
