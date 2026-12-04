---
id: T-4161
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-11T05:15:02Z
updated: 2026-11-26T01:50:41Z
inferred_deps: [T-4124]
inferred_why: T-4124: named in its request
batched_in: T-6717
---
# Steer mining and the steer hooks miss messages typed mid-turn (they arrive as…
## Raw request
> FIX: steer mining and the steer hooks miss messages typed mid-turn (they arrive as queued_command attachments): 56% of the long session's 390 human messages and 64% of JARVIS's 183 were never counted (T-4157); every reader of the user's words (steer audit, T-4124's pass, prompt detectors) must read them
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
- 2026-11-11T05:15:02Z created
- 2026-11-26T01:50:41Z batched into T-6717
## Follow-ups captured
