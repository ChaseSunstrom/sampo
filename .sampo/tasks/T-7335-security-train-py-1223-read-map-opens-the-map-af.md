---
id: T-7335
type: SECURITY
tier: S
status: captured
priority: urgent
scope: [plugin/lib/sampo/train.py]
depends_on: []
source: discovered
created: 2026-11-27T12:39:22Z
updated: 2026-11-29T23:25:39Z
asked: derived
batched_in: T-8307
---
# SECURITY: train.py:1223 _read_map opens the map after an isfile check only; a FIFO…
## Raw request
> SECURITY: train.py:1223 _read_map opens the map after an isfile check only; a FIFO swapped in during the window blocks the gate forever. Open with O_NOFOLLOW|O_NONBLOCK and refuse non-regular files after fstat, as T-6328 did in claude.py:318 (siblings: lib.py:1285, selfgate.py:216, smith.py:7224, smith.py:10881)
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
- 2026-11-27T12:39:22Z created
- 2026-11-29T23:25:39Z batched into T-8307
## Follow-ups captured
