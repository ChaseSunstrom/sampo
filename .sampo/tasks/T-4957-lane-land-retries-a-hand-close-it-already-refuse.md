---
id: T-4957
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-18T07:57:29Z
updated: 2026-11-26T01:50:36Z
batched_in: T-6707
---
# Lane land retries a hand close it already refused when nothing changed: T-2878's merged…
## Raw request
> lane land retries a hand close it already refused when nothing changed: T-2878's merged lane was tried and refused 30 times since 2026-11-12 (same tip 08a53f335d7d, same 'step 6 has no verify command' reason), each land's report repeating it; skip a refused close until its brief or lane tip changes, and name it once in the report as waiting on the brief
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
- 2026-11-18T07:57:29Z created
- 2026-11-26T01:50:36Z batched into T-6707
## Follow-ups captured
