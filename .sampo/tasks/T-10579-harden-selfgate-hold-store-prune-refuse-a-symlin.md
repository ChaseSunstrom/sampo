---
id: T-10579
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-03T19:16:23Z
updated: 2026-12-03T19:16:23Z
asked: derived
---
# Harden selfgate._hold_store prune: refuse a symlinked selfgate-holds dir…
## Raw request
> Harden selfgate._hold_store prune: refuse a symlinked selfgate-holds dir (lstat/O_NOFOLLOW) and unlink only names matching <sha>-<sha>.json or its .tmp; test a symlinked folder deletes nothing outside (T-10487 secfindings, defence in depth: the state folder is guarded core)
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
- 2026-12-03T19:16:23Z created
## Follow-ups captured
