---
id: T-5432
type: PERFORMANCE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-21T15:27:54Z
updated: 2026-11-26T01:51:24Z
batched_in: T-6800
---
# The Ward's writer index (T-4906) is built cold inside the first guarded hook call after…
## Raw request
> The Ward's writer index (T-4906) is built cold inside the first guarded hook call after each change to the plugin tree (about 1 s loaded, 4.5 s measured once): build it when the tree changes (land, install, sampo update) so no hook call pays it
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
- 2026-11-21T15:27:54Z created
- 2026-11-26T01:51:24Z batched into T-6800
## Follow-ups captured
