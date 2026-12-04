---
id: T-9643
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T19:05:56Z
updated: 2026-12-03T17:44:14Z
asked: derived
inferred_deps: [T-3935]
inferred_why: T-3935: named in its request
---
# test_night.NightTick.test_issues_are_polled_only_for_a_repo_the_user_said_yes_to fails…
## Raw request
> FIX: test_night.NightTick.test_issues_are_polled_only_for_a_repo_the_user_said_yes_to fails on lane HEAD d831fa078a (a second tick captures T-0002 again: the polled issue is not recognised as already a brief); found while running T-3935's gates, not caused by T-3935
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
- 2026-12-01T19:05:56Z created
- 2026-12-03T17:44:14Z dropped: stale: test_night.NightTick.test_issues_are_polled_only_for_a_repo_the_user_said_yes_to passes alone on trunk foreman/build (whole NightTick class, 16 tests, green) on 2026-12-03
## Follow-ups captured
