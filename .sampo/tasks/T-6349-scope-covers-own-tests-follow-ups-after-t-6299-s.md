---
id: T-6349
type: FIX
tier: S
status: planned
priority: normal
scope: []
depends_on: [T-6299]
source: discovered
created: 2026-11-25T09:12:48Z
updated: 2026-11-26T01:50:19Z
asked: derived
batched_in: T-6675
---
# Scope-covers-own-tests follow-ups after T-6299's rounds: (1) in_scope's criterion path widens scope to any test file a criterion names by a test_*_* glob or a second .py token in the same verify command (core.py ~10373), and own_test_modules and _test_dirs tokenize the same command two ways; parse each verify once into (folder, modules) and match both; (2) the test_*_* regression test passes with the fix reverted (test_core.py ~2450): make it fail without it; (3) cd-first and ./-prefixed verify commands never match plugin/tests
## Raw request
> Scope-covers-own-tests follow-ups after T-6299's rounds: (1) in_scope's criterion path widens scope to any test file a criterion names by a test_*_* glob or a second .py token in the same verify command (core.py ~10373), and own_test_modules and _test_dirs tokenize the same command two ways; parse each verify once into (folder, modules) and match both; (2) the test_*_* regression test passes with the fix reverted (test_core.py ~2450): make it fail without it; (3) cd-first and ./-prefixed verify commands never match plugin/tests
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] one parse of each verify command decides both folder and module, a second .py token or a glob widens nothing, and each regression test fails without its fix — verify with `python3 plugin/tests/run.py test_core -k ScopeCoversOwnTestsFollowups`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] test-first: ScopeCoversOwnTestsFollowups red on trunk  <- CURRENT
2. [ ] one verify parser for own_test_modules and _test_dirs; tests that fail without each fix
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-25T09:12:48Z created
- 2026-11-25T09:12:49Z set depends_on=['T-6299']
- 2026-11-26T01:50:19Z batched into T-6675
## Follow-ups captured
