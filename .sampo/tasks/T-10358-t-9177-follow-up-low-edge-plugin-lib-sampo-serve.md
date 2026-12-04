---
id: T-10358
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-12-03T12:57:10Z
updated: 2026-12-03T12:57:10Z
asked: derived
---
# T-9177 follow-up, LOW edge: plugin/lib/sampo/serve.py:1692-1695 when the first reply…
## Raw request
> T-9177 follow-up, LOW edge: plugin/lib/sampo/serve.py:1692-1695 when the first reply parses to no entries (garbage or empty), gone equals all of todo, so the re-ask repeats the whole batch prompt and a persistently unparsable reply doubles the planning calls per pass (PlanGate asserts 2 fills). Guard: skip the retry when entries is empty.
> (a follow-up captured on T-9177)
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
- 2026-12-03T12:57:10Z created
## Follow-ups captured
