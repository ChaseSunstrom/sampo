---
id: T-9690
type: FEATURE
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T21:56:58Z
updated: 2026-12-03T17:55:51Z
asked: derived
inferred_deps: [T-8373]
inferred_why: T-8373: named in its request
---
# test_private_sink_inventory: the unplaced-write ratchet is 249 vs cap 240 at HEAD (trunk…
## Raw request
> test_private_sink_inventory: the unplaced-write ratchet is 249 vs cap 240 at HEAD (trunk red before T-8373); place or route ~9 writes or measure a new cap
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
- 2026-12-01T21:56:58Z created
- 2026-12-03T17:55:51Z dropped: stale: test_private_sink_inventory green alone on trunk foreman/build (41 tests OK with test_close_fields_trailer; fixed by T-10249 commits e65e0da4af, fec6c694d2)
## Follow-ups captured
