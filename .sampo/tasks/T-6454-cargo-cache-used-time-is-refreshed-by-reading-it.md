---
id: T-6454
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-25T17:03:49Z
updated: 2026-11-25T17:03:49Z
asked: derived
---
# Cargo cache 'used' time is refreshed by reading it: any readdir (du, tidy --report's own…
## Raw request
> Cargo cache 'used' time is refreshed by reading it: any readdir (du, tidy --report's own sizing) bumps directory atimes under relatime, so prune_cargo_cache/_gate_stale see the folders as used in the last hour and skip them (kith lane folders 13.8 GB skipped at 11:02 after a 10:38 du). Use file atimes/mtimes only, never directory atimes. Also: the kith gate folder (34 GB) cannot be sized in TIDY_SCAN_S=60 s, so gate_cargo_folder never marks it stale and it is never removed; size it incrementally or by st_blocks via one cached walk.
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
- 2026-11-25T17:03:49Z created
## Follow-ups captured
