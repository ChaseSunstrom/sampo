---
id: T-10266
type: FIX
tier: S
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-03T00:32:11Z
updated: 2026-12-03T17:33:14Z
asked: derived
group: trunk red repo-shape and guard tests
---
# Pre-existing red: test_guard…
## Raw request
> Pre-existing red: test_guard KnownVars.test_every_sampo_option_that_takes_a_command_is_refused_or_exempt fails on clean HEAD (sampo bench hooks --hook 'rm -rf ~' is not read by the guard, nor exempt)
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
- 2026-12-03T00:32:11Z created
- 2026-12-03T17:33:14Z dropped: stale: test_guard KnownVars (incl. test_every_sampo_option_that_takes_a_command_is_refused_or_exempt) is green alone on trunk (24 tests OK)
## Follow-ups captured
