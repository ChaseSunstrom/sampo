---
id: T-7018
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-26T23:53:09Z
updated: 2026-11-29T23:27:02Z
asked: derived
inferred_deps: [T-7014]
inferred_why: T-7014: named in its request
batched_in: T-8376
---
# Detached review pilots have no global cap: the land's _review_ask (train.py ~4127) calls…
## Raw request
> detached review pilots have no global cap: the land's _review_ask (train.py ~4127) calls pilotsig.spawn for every lane not reviewed at its tip, and spawn (pilotsig.py 177) is single-flight per lane only; at 17:52 on 2026-11-26 14 review pilots ran at once (36 criteria replay processes, load 69 on 16 cores, cpu pressure avg60 62%). Cap live review pilots (env, default 4; a lane past it is 'queued' in the hold note), start the next at a pilot's end through the single-flight tick T-7014 adds; after T-7014 lands (same file)
> (a follow-up captured on T-4840)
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
- 2026-11-26T23:53:09Z created
- 2026-11-29T23:27:02Z batched into T-8376
## Follow-ups captured
