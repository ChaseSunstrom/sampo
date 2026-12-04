---
id: T-7331
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-27T12:31:34Z
updated: 2026-11-29T23:25:34Z
asked: derived
batched_in: T-8303
---
# lanes._record_refused swallows LockTimeout/OSError, so a refused start with no record is…
## Raw request
> lanes._record_refused swallows LockTimeout/OSError, so a refused start with no record is classed busy and held, not blocked (serve.py:944, T-7244 review edge lens); and c.redact keeps control characters, so text that is only redacted can still carry terminal escapes: sweep callers that print redacted git stderr
> (a follow-up captured on T-7190)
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
- 2026-11-27T12:31:34Z created
- 2026-11-29T23:25:34Z batched into T-8303
## Follow-ups captured
