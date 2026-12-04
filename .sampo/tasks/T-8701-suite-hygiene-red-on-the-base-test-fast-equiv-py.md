---
id: T-8701
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-30T07:15:39Z
updated: 2026-12-03T17:38:15Z
asked: derived
---
# Suite hygiene red on the base: test_fast_equiv.py:740 Own(Passthrough),…
## Raw request
> suite hygiene red on the base: test_fast_equiv.py:740 Own(Passthrough), test_recover.py:118 Recover(RecoverFixture), test_recover.py:864 StuckRevert(RecoverFixture) inherit test_ methods without a 'reruns:' docstring (T-3815 check)
> (a follow-up captured on T-7999)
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
- 2026-11-30T07:15:39Z created
- 2026-12-03T17:38:15Z dropped: stale: test_suite_hygiene (incl. test_inherited_test_methods_run_only_where_the_docstring_says_reruns) runs green on trunk
## Follow-ups captured
