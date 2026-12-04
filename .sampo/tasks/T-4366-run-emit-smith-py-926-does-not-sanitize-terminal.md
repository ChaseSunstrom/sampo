---
id: T-4366
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-11T18:58:53Z
updated: 2026-12-02T21:46:57Z
done_in: T-6602
---
# - `Run.emit` (smith.py:926) does not sanitize terminal escapes in any event text, so…
## Raw request
> - `Run.emit` (smith.py:926) does not sanitize terminal escapes in any event text, so each note with model text is a potential injection point
> (noticed by an agent; research T-4284-review)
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
- 2026-11-11T18:58:53Z created
- 2026-11-26T01:49:27Z batched into T-6602
- 2026-12-02T21:46:57Z done in T-6602 (batch)
## Follow-ups captured
