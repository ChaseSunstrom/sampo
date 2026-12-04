---
id: T-4791
type: PERFORMANCE
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-16T07:42:30Z
updated: 2026-11-26T01:50:32Z
batched_in: T-6699
---
# The native PreToolUse fast path (plugin/native/sampo-fast) is not built or installed on…
## Raw request
> The native PreToolUse fast path (plugin/native/sampo-fast) is not built or installed on this machine, so every tool call takes the ~32 ms Python hook path (found by T-4780's builder, 2026-11-16): find why the installer did not build it here, build it, and have sampo doctor say when it is missing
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
- 2026-11-16T07:42:30Z created
- 2026-11-16T09:31:01Z same work as T-3608 (the installer was never written, which is why the binary is missing here): built there; T-4791 keeps only the doctor line and is closed with it
- 2026-11-26T01:50:32Z batched into T-6699
## Follow-ups captured
