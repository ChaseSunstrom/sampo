---
id: T-5957
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-22T19:45:08Z
updated: 2026-11-26T01:51:05Z
asked: derived
inferred_deps: [T-5937]
inferred_why: T-5937: named in its request
batched_in: T-6763
---
# A resumed builder (SendMessage to the same subagent) runs under a new session id and is…
## Raw request
> FIX: a resumed builder (SendMessage to the same subagent) runs under a new session id and is denied leases its own earlier round took under the lead's session id (T-5937 and T-5936 on test_train.py, 2026-11-22 13:45); key a lane's leases by task, or let the same task's session take them over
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
- 2026-11-22T19:45:08Z created
- 2026-11-26T01:51:05Z batched into T-6763
## Follow-ups captured
