---
id: T-9294
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T07:18:16Z
updated: 2026-12-01T07:18:16Z
asked: derived
---
# A wide queue head idles the pool: serve._batch's head hold (T-7702, _head_hold…
## Raw request
> FIX: a wide queue head idles the pool: serve._batch's head hold (T-7702, _head_hold serve.py:~990) puts the head's whole scope in held as soon as it shares one file with a running lane, so every later task on any of its files waits ('waits behind the queue's head'); 2026-12-01 01:17 T-8407 (8-member batch, 15 files) held 41 tasks with 23 slots free. Bound it: reserve only the files the head shares with running lanes until it has waited HEAD_HOLD_AFTER (about 30 min), or cap the hold by scope breadth; and refuse/split batches whose members share no file. Test in test_serve beside the T-7702 tests. Touches _batch only; land after T-9285 (pool loop).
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
- 2026-12-01T07:18:16Z created
## Follow-ups captured
