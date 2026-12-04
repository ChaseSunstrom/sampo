---
id: T-4072
type: FEATURE
tier: S
status: dropped
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-09T10:33:42Z
updated: 2026-11-09T10:34:00Z
---
# Catch it earlier (T-4067): T-3372's verb guard was written for ac alone and its test…
## Raw request
> T-4067 (FIX: sampo task step ID list added a step named 'list' (2026-11-09, T-4058): a lone word…) wasn't caught before it shipped: T-3372's verb guard was written for ac alone and its test only tried ac; the step half of the same shorthand was never given a verb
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
- 2026-11-09T10:33:42Z created
- 2026-11-09T10:34:00Z dropped: duplicate: T-4067's close already names the gap (its test now tries step as well as ac); T-4055 stops these captures
## Follow-ups captured
