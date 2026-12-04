---
id: T-8118
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-29T17:35:26Z
updated: 2026-12-01T01:29:19Z
asked: derived
---
# FIX: a single-lane merge keeps a docs/map line both sides rewrote (kept twice, no read:…
## Raw request
> FIX: a single-lane merge keeps a docs/map line both sides rewrote (kept twice, no read: lanes._map_merged drops _union_map's doubled list), and doctor _repeated_keys misses restated entries whose text differs past 40 chars (files-lib-4.md:19-20 fmselfcheck pair, T-5366)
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
- 2026-11-29T17:35:26Z created
- 2026-11-29T23:28:17Z batched into T-8440
- 2026-11-30T18:23:23Z dropped: off trunk: _map_merged and _repeated_keys exist only on foreman/T-6676 (af0bb23db7); refiled as a follow-up of T-6676
- 2026-12-01T01:29:19Z left out of T-8440's close: it was dropped first
## Follow-ups captured
