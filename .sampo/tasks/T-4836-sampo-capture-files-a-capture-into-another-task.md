---
id: T-4836
type: FIX
tier: S
status: captured
priority: normal
scope: [plugin/lib/sampo/capture.py]
depends_on: []
source: discovered
created: 2026-11-17T00:45:24Z
updated: 2026-11-26T01:51:04Z
batched_in: T-6763
---
# Sampo capture files a capture into another task's follow-ups when its text quotes a file…
## Raw request
> sampo capture files a capture into another task's follow-ups when its text quotes a file that task scopes, even as an example: a fmguard.py relaxation that quoted install.sh in sample commands went to T-3369 (install docs). Match on the capture's --scope or the file it would edit, not every file name in the prose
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
- 2026-11-17T00:45:24Z created
- 2026-11-26T01:51:04Z batched into T-6763
## Follow-ups captured
