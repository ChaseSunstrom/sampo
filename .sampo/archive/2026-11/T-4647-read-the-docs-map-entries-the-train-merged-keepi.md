---
id: T-4647
type: CLEAN
tier: S
status: dropped
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-14T13:07:33Z
updated: 2026-11-14T14:56:33Z
---
# Read the docs/map entries the train merged keeping both sides' lines (T-4627:…
## Raw request
> Read the docs/map entries the train merged keeping both sides' lines (T-4627: docs/map/files-lib-4.md)
> 
> The lane train merged these lanes with `git merge-file --union` because they clashed only in docs/map entries. A line both sides rewrote is kept twice: read each merged entry and drop the stale line.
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
- 2026-11-14T13:07:33Z created
- 2026-11-14T14:56:33Z dropped: read: the T-4627 merge added one line to docs/map/files-lib-4.md and rewrote none, so nothing is kept twice (git diff of the merge against its first parent shows a single added line)
## Follow-ups captured
