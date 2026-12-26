---
id: T-4048
type: FEATURE
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-09T06:52:30Z
updated: 2026-11-28T18:34:46Z
---
# Catch it earlier (T-3929): no test ran the night loop at a 0 dollar limit or with a busy…
## Raw request
> T-3929 (The night's local model bench hasn't run since at least 2026-11-06: two stop rules end the night before it. With a $N limit the spend stop (night_usd >= limit) fires on the first job even though every job is free, and the 'moons grow'/'moons funnel' busy refusals (another funnel holds the moons store) count as failures, so the 2-failures breaker fires) wasn't caught before it shipped: no test ran the night loop at a 0 dollar limit or with a busy moons store; test_night now does both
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
- 2026-11-09T06:52:30Z created
## Follow-ups captured
