---
id: T-10362
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-12-03T13:15:57Z
updated: 2026-12-03T17:53:56Z
asked: derived
---
# test_night::NightTick::test_issues_are_polled_only_for_a_repo_the_user_said_yes_to fails…
## Raw request
> test_night::NightTick::test_issues_are_polled_only_for_a_repo_the_user_said_yes_to fails on the pre-T-3935 base too (f2316e74e7): the second tick after ISSUES_EVERY=0 captures T-0002 again where the test expects no capture. DONE-WHEN: the test passes at HEAD. VERIFY: ~/.local/bin/pytest plugin/tests/test_night.py -q -k test_issues_are_polled_only
> (a follow-up captured on T-3935)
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
- 2026-12-03T13:15:57Z created
- 2026-12-03T17:53:56Z dropped: stale: test_night.py -k test_issues_are_polled_only passes on trunk foreman/build (1 passed)
## Follow-ups captured
