---
id: T-9651
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-12-01T19:38:06Z
updated: 2026-12-01T19:38:15Z
asked: derived
---
# FIX: a pre-T-4352 refused-close record with an empty tip (@ HASH ) no longer matches…
## Raw request
> FIX: a pre-T-4352 refused-close record with an empty tip (@ HASH ) no longer matches _REFUSED, so _refused_before returns None and the close retries once. Found by T-6705 audit (edge)
> (a follow-up captured on T-6705)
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
- 2026-12-01T19:38:06Z created
- 2026-12-01T19:38:15Z dropped: duplicate of T-9648/T-9649, filed by the same follow-up capture (T-6705 settle)
## Follow-ups captured
