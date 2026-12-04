---
id: T-7989
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-29T10:26:31Z
updated: 2026-11-29T23:27:11Z
asked: derived
batched_in: T-8383
---
# Guard false positive: a background test run whose stdout redirects into the harness…
## Raw request
> FIX: guard false positive: a background test run whose stdout redirects into the harness scratchpad (/tmp/claude-1000/...) is refused as 'sets TMPDIR and runs Sampo's code' though nothing sets TMPDIR; the guard should read an actual TMPDIR= assignment, not a path under the temp folder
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
- 2026-11-29T10:26:31Z created
- 2026-11-29T23:27:11Z batched into T-8383
## Follow-ups captured
