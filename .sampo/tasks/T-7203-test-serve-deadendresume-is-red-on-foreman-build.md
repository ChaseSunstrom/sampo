---
id: T-7203
type: FIX
tier: M
status: dropped
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-27T06:45:27Z
updated: 2026-11-27T09:42:05Z
asked: derived
---
# test_serve.DeadEndResume is red on foreman/build: _prompt strips apostrophes from the…
## Raw request
> FIX: test_serve.DeadEndResume is red on foreman/build: _prompt strips apostrophes from the pilot's findings ("builder s next commit"), so the test's "builder's next commit" never matches; decide whether the prompt should keep the apostrophe or the test should match the sanitized text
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
- 2026-11-27T06:45:27Z created
- 2026-11-27T06:45:34Z set priority=urgent
- 2026-11-27T09:42:05Z dropped: fixed inside T-7188's lane (commit b7d1748bd, proved there: PlanGate and DeadEndResume green) and closes with it
## Follow-ups captured
