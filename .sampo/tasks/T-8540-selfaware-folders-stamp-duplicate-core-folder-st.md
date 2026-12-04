---
id: T-8540
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-30T03:09:19Z
updated: 2026-12-03T17:35:50Z
asked: derived
---
# selfaware._folders/_stamp duplicate core._folder_stamp and the os.walk; share one helper…
## Raw request
> FIX: selfaware._folders/_stamp duplicate core._folder_stamp and the os.walk; share one helper in core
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
- 2026-11-30T03:09:19Z created
- 2026-12-03T17:35:50Z dropped: stale: selfaware has no _folders and no os.walk on trunk; selfaware._stamp is a plain file stat and core._folder_stamp (core.py:10879) stats a folder with inode/ctime, so there is nothing left to share
## Follow-ups captured
