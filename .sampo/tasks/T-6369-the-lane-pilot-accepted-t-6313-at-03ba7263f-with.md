---
id: T-6369
type: FIX
tier: M
status: captured
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-25T10:03:39Z
updated: 2026-11-26T01:50:36Z
asked: derived
inferred_deps: [T-6313]
inferred_why: T-6313: named in its request
batched_in: T-6707
---
# The lane pilot accepted T-6313 at 03ba7263f with its criterion red (test_audit -k…
## Raw request
> FIX: the lane pilot accepted T-6313 at 03ba7263f with its criterion red (test_audit -k OwnFilesOnly: 1 failing; the builder's evidence at 09:44Z was red ×4). Its fix round said 'edited but not run: I have no shell', then the accept ran no criterion at the new tip, and the land put it in train 2. Every pilot accept must run the task's criteria at the exact tip it accepts (fresh, not cached from an older tree) and refuse on red; a no-shell fix round's edit is unverified until that run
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
- 2026-11-25T10:03:39Z created
- 2026-11-26T01:50:36Z batched into T-6707
## Follow-ups captured
