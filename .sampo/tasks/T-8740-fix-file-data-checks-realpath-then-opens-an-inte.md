---
id: T-8740
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-30T08:58:58Z
updated: 2026-11-30T08:58:58Z
asked: derived
inferred_deps: [T-5001]
inferred_why: T-5001: named in its request
---
# FIX: _file_data checks realpath then opens; an intermediate directory swapped for a…
## Raw request
> FIX: _file_data checks realpath then opens; an intermediate directory swapped for a symlink after the check can read outside the root. Open each path component with O_NOFOLLOW (dir_fd walk) (T-5001 review, LOW)
> (a follow-up captured on T-5001)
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
- 2026-11-30T08:58:58Z created
## Follow-ups captured
