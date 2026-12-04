---
id: T-6464
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-25T17:29:27Z
updated: 2026-11-29T23:25:18Z
asked: derived
batched_in: T-8289
---
# Before T-5021 wires place_capture (T-5011 review): cap models._send retries on the…
## Raw request
> Before T-5021 wires place_capture (T-5011 review): cap models._send retries on the capture path (3x timeout plus 2x20 s per backend against the 8 s budget), add a capture-place exam kind so models.live can ever be true, and guard got is None at place.py:112 when timeout<=0
> (a follow-up captured on T-5246)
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
- 2026-11-25T17:29:27Z created
- 2026-11-29T23:25:18Z batched into T-8289
## Follow-ups captured
