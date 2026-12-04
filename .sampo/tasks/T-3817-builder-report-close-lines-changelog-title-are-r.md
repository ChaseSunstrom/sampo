---
id: T-3817
type: FIX
tier: S
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-08T03:43:17Z
updated: 2026-12-03T07:12:51Z
---
# Builder report close lines (CHANGELOG/TITLE/…) are recorded only when they end the…
## Raw request
> Builder report close lines (CHANGELOG/TITLE/…) are recorded only when they end the report (close_fields tail=True); T-3699's builder put a Noticed: list after them and nothing was recorded, so its land would be a hand close: accept the block anywhere after the last heading, or have the builder prompt put Noticed before the close lines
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
- 2026-11-08T03:43:17Z created
- 2026-12-03T07:12:51Z dropped: done on trunk: T-3920 tail_block lanes.py:5344 accepts Noticed lines after close block
## Follow-ups captured
