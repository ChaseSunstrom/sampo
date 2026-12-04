---
id: T-9792
type: FIX
tier: S
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-02T00:36:00Z
updated: 2026-12-03T17:40:55Z
asked: derived
inferred_deps: [T-3935]
inferred_why: T-3935: named in its request
---
# FIX: test_night::NightTick::test_issues_are_polled_only_for_a_repo_the_user_said_yes_to…
## Raw request
> FIX: test_night::NightTick::test_issues_are_polled_only_for_a_repo_the_user_said_yes_to fails on the pre-T-3935 base too (f2316e74e7): the second tick after ISSUES_EVERY=0 captures T-0002 again where the test expects no capture. DONE-WHEN: the test passes at HEAD. VERIFY: ~/.local/bin/pytest plugin/tests/test_night.py -q -k test_issues_are_polled_only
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
- 2026-12-02T00:36:00Z created
- 2026-12-03T17:40:55Z dropped: stale: test_night NightTick test_issues_are_polled_only_for_a_repo_the_user_said_yes_to is green alone on trunk now (run.py test_night -k issues_are_polled_only: OK); T-9643 and T-10362 carry the same capture
## Follow-ups captured
