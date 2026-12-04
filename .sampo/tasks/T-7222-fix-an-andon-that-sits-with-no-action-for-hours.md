---
id: T-7222
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-27T07:25:20Z
updated: 2026-11-30T03:17:49Z
asked: derived
done_in: T-8276
---
# FIX: an andon that sits with no action for hours is a stall: nothing reads an open…
## Raw request
> FIX: an andon that sits with no action for hours is a stall: nothing reads an open lane's ANDON.md except andons() in sampo next. A builder that wrote one and stopped (T-6168's, 25.9 h idle, reused lane) should page the lead or block its task after a bound, not wait for a sweep.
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
- 2026-11-27T07:25:20Z created
- 2026-11-29T23:25:04Z batched into T-8276
- 2026-11-30T03:17:49Z done in T-8276 (batch)
## Follow-ups captured
