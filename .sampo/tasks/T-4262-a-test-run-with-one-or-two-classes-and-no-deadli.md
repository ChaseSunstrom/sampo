---
id: T-4262
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: self
created: 2026-11-11T11:59:46Z
updated: 2026-11-28T12:13:29Z
done_in: T-6677
---
# A test run with one or two classes and no --deadline outlives the Bash tool's 120 s…
## Raw request
> FIX: a test run with one or two classes and no --deadline outlives the Bash tool's 120 s limit (run.py:1299 default max(8*cap, 600)), so the harness kills it and its output is lost (4 timeouts and 2 exit 143 in the digest): with no deadline given and at most two classes, stop near 100 s and print what finished, the slowest class and the rerun line with --deadline N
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
- 2026-11-11T11:59:46Z created
- 2026-11-26T01:50:20Z batched into T-6677
- 2026-11-28T12:13:29Z done in T-6677 (batch)
## Follow-ups captured
