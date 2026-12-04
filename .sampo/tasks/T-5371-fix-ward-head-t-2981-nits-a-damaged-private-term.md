---
id: T-5371
type: FIX
tier: S
status: dropped
priority: normal
scope: []
depends_on: [T-2981]
source: followup
created: 2026-11-19T14:20:26Z
updated: 2026-11-19T14:21:49Z
---
# FIX: ward head (T-2981) nits: a damaged private-term list logs PrivateTermsUnreadable…
## Raw request
> FIX: ward head (T-2981) nits: a damaged private-term list logs PrivateTermsUnreadable through log_error on every Bash call (log it once per breaker window), the breaker counts slow-but-answered calls as trips (trip only on failure or timeout, update the slow-but-answered test), and a duplicate-refused capture in --ward-attack is counted capture_failed (count it as capture_duplicate).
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
- 2026-11-19T14:20:26Z created
- 2026-11-19T14:20:58Z set depends_on=['T-2981']
- 2026-11-19T14:21:49Z dropped: duplicate of T-4861 (breaker trips and the once-only PrivateTermsUnreadable log); its third part, capture_duplicate, is T-4861 criterion 3
## Follow-ups captured
