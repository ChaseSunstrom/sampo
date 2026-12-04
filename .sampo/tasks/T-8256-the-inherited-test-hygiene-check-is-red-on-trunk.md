---
id: T-8256
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-29T22:52:35Z
updated: 2026-11-29T23:25:06Z
asked: derived
batched_in: T-8278
---
# The inherited-test hygiene check is red on trunk: test_recover.py RecoverFixture holds…
## Raw request
> the inherited-test hygiene check is red on trunk: test_recover.py RecoverFixture holds test_ methods (commit 211d529d7c, T-7793) so Recover and StuckRevert rerun them, and test_fast_equiv.py Own(Passthrough) lacks a 'reruns:' docstring (T-3815 test_inherited_test_methods_run_only_where_the_docstring_says_reruns)
> (a follow-up captured on T-7909)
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
- 2026-11-29T22:52:35Z created
- 2026-11-29T23:25:06Z batched into T-8278
## Follow-ups captured
