---
id: T-3513
type: CLEAN
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-06T19:11:43Z
updated: 2026-12-03T06:25:37Z
---
# Move the untracked scripts/probe-plugin-rename.sh (T-2879's step-1 probe) into T-2879's…
## Raw request
> CLEAN: move the untracked scripts/probe-plugin-rename.sh (T-2879's step-1 probe) into T-2879's brief or research/, so the main checkout has no stray untracked folder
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
- 2026-11-06T19:11:43Z created
- 2026-12-03T06:25:37Z dropped: done on trunk: scripts/probe-plugin-rename.sh is now tracked (git ls-files lists it) and git status is clean, so no stray untracked folder
## Follow-ups captured
