---
id: T-6938
type: FEATURE
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-26T18:33:00Z
updated: 2026-11-29T23:26:34Z
asked: derived
batched_in: T-8354
---
# Catch it earlier (T-6926): no cap existed: run.py trusted each class's timeout, and 38…
## Raw request
> T-6926 (Test workers run under a memory cap: a runaway test dies alone, never the session (2026-11-25 22:34 OOM: 38.7 GB from one class)) wasn't caught before it shipped: no cap existed: run.py trusted each class's timeout, and 38 GB fits inside one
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
- 2026-11-26T18:33:00Z created
- 2026-11-29T23:26:34Z batched into T-8354
## Follow-ups captured
