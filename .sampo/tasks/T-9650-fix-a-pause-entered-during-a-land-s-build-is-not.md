---
id: T-9650
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-12-01T19:38:06Z
updated: 2026-12-01T19:38:12Z
asked: derived
---
# FIX: a pause entered during a land's build is not re-checked before the base gate run…
## Raw request
> FIX: a pause entered during a land's build is not re-checked before the base gate run (train.py _run checks paused_stop once, at start; a pause mid-build gets refused gates that read as red). Found by T-6705 audit (intent)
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
- 2026-12-01T19:38:12Z dropped: duplicate of T-9648/T-9649, filed by the same follow-up capture (T-6705 settle)
## Follow-ups captured
