---
id: T-6116
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-23T03:09:27Z
updated: 2026-11-23T03:09:27Z
asked: derived
---
# release._range_timing calls selfgate.timing_due outside its try (release.py ~437): an…
## Raw request
> release._range_timing calls selfgate.timing_due outside its try (release.py ~437): an exception there escapes _judge and refuses the whole ship instead of falling back to per-commit timing; catch it into the per-commit fallback (T-6048 follow-up)
> (a follow-up captured on T-6048)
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
- 2026-11-23T03:09:27Z created
## Follow-ups captured
