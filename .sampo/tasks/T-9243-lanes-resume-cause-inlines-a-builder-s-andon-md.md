---
id: T-9243
type: SECURITY
tier: M
status: captured
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-12-01T04:41:21Z
updated: 2026-12-01T04:41:21Z
asked: derived
---
# lanes.resume_cause inlines a builder's ANDON.md text into the resume prompt of the next…
## Raw request
> SECURITY: lanes.resume_cause inlines a builder's ANDON.md text into the resume prompt of the next session; that note was written by a session that read repo and reviewer content, so it must go in as a file reference marked as data (as lanepilot._hand_back does), never inlined — test: a resume prompt for a lane with an andon carries the path and the data marker, not the note's text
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
- 2026-12-01T04:41:21Z created
## Follow-ups captured
