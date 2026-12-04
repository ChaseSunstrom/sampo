---
id: T-8543
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-30T03:22:32Z
updated: 2026-11-30T03:22:32Z
asked: derived
---
# The ship's suite phase is killed by its flat 7200 s wall under load: ship of 6f55c5dc8…
## Raw request
> FIX: the ship's suite phase is killed by its flat 7200 s wall under load: ship of 6f55c5dc8 ran its suite 18:57:18-20:57:18 on 2026-11-29 (CPU cap on for part of it), got SIGTERM at exactly 7200 s and reported 'the test failed in the scratch tree: no failing class named (exit -15)', so nothing was pushed. The phase wall should scale with load and slot waits like T-3174's gate deadline, and a kill by the wall should say 'ran out of time' with the files left, never read as a test failure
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
- 2026-11-30T03:22:32Z created
## Follow-ups captured
