---
id: T-8481
type: SECURITY
tier: S
status: captured
priority: urgent
scope: [plugin/lib/sampo/lib.py, plugin/lib/sampo/selfgate.py, plugin/lib/sampo/smith.py]
depends_on: []
source: discovered
created: 2026-11-30T00:37:46Z
updated: 2026-11-30T00:37:46Z
asked: derived
---
# SECURITY: the FIFO-blocking siblings of T-7335 stay open: lib.py:1285 (staged card read,…
## Raw request
> SECURITY: the FIFO-blocking siblings of T-7335 stay open: lib.py:1285 (staged card read, O_NOFOLLOW only), selfgate.py:216 (key file open, no O_NONBLOCK), smith.py:7233 (O_NOFOLLOW only), smith.py:10881 (plain open of a journal); each takes train.py:1335's pattern: O_NONBLOCK, O_NOCTTY, then fstat S_ISREG before the read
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
- 2026-11-30T00:37:46Z created
## Follow-ups captured
