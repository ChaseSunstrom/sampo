---
id: T-3709
type: FIX
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-07T19:39:51Z
updated: 2026-11-26T01:50:23Z
batched_in: T-6682
---
# Ward refuses 'sampo task evidence ID --ac $a --run …' inside 'for a in 1 3 4; do … done'…
## Raw request
> Ward refuses 'sampo task evidence ID --ac $a --run …' inside 'for a in 1 3 4; do … done' and '--run "$N"' after a literal N="…" on an earlier line ('this text becomes a command sampo runs and holds $a'), though both values are readable from the same command: resolve literal assignments and literal for-loop lists (T-3683's unrolling) before judging a sampo verb's stored command and ids; a yeerr session hit it twice (17:54, 19:39)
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
- 2026-11-07T19:39:51Z created
- 2026-11-26T01:50:23Z batched into T-6682
## Follow-ups captured
