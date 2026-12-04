---
id: T-9833
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-12-02T01:27:11Z
updated: 2026-12-02T01:27:11Z
asked: derived
inferred_deps: [T-9121]
inferred_why: T-9121: named in its request
---
# bench.py run: pr.communicate() can block on a setsid grandchild that holds the stdout…
## Raw request
> bench.py run: pr.communicate() can block on a setsid grandchild that holds the stdout pipe after claude exits; reap_launch only runs in finally, after communicate (T-9121 review, bench.py ~615-640)
> (a follow-up captured on T-9121)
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
- 2026-12-02T01:27:11Z created
## Follow-ups captured
