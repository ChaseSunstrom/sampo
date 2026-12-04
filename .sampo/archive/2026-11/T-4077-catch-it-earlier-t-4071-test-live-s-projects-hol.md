---
id: T-4077
type: FEATURE
tier: S
status: dropped
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-09T14:57:20Z
updated: 2026-11-09T14:58:40Z
---
# Catch it earlier (T-4071): test_live's projects hold no cards or moons, so the slow…
## Raw request
> T-4071 (FIX: the live page's first snapshot blocks on the slow moon and card stats (12.8 s profiled; moonscale.status reads 569k rows), and concurrent clients each recompute it (live._cached has no single flight), so under load /api/state passed 120 s and the Board sat on 'waiting for the first snapshot' (T-3659 QA, 2026-11-09)) wasn't caught before it shipped: test_live's projects hold no cards or moons, so the slow stats were instant there; nothing timed a snapshot on a real project until T-3659's screenshots came out empty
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
- 2026-11-09T14:57:20Z created
- 2026-11-09T14:58:40Z dropped: duplicate: T-4071's close names the gap and its new test times a snapshot against a slow stats fill; T-4055 stops these captures
## Follow-ups captured
