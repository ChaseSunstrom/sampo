---
id: T-9200
type: SECURITY
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T02:56:30Z
updated: 2026-12-01T02:56:30Z
asked: derived
inferred_deps: [T-6668]
inferred_why: T-6668: named in its request
---
# The T-6668 draft ward judges only temp folders and .fm-scratch, so a python draft that…
## Raw request
> SECURITY: the T-6668 draft ward judges only temp folders and .fm-scratch, so a python draft that imports Sampo from any other home folder (~/.cache, ~/x.py) runs unjudged; judge by 'not a tracked file of a Sampo tree' instead of by folder, with no subprocess on the hook path (fmguard._draft_folders/_draft_run; found in T-9185 review)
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
- 2026-12-01T02:56:30Z created
## Follow-ups captured
