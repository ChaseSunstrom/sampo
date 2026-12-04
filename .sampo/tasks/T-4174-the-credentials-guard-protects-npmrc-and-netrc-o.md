---
id: T-4174
type: SECURITY
tier: L
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-11T05:27:41Z
updated: 2026-11-26T01:50:42Z
batched_in: T-6719
---
# The credentials guard protects .npmrc and .netrc only in the home directory; a…
## Raw request
> SECURITY: the credentials guard protects .npmrc and .netrc only in the home directory; a repo-level .npmrc or .netrc (which can hold an auth token) is not a credential file to it (noticed by the T-4143 builder)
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
- 2026-11-11T05:27:41Z created
- 2026-11-26T01:50:42Z batched into T-6719
## Follow-ups captured
