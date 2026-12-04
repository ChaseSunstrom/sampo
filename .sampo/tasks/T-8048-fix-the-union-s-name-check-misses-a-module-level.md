---
id: T-8048
type: FIX
tier: S
status: captured
priority: normal
scope: [plugin/lib/sampo/train.py]
depends_on: []
source: discovered
created: 2026-11-29T14:53:02Z
updated: 2026-11-29T23:28:28Z
asked: derived
batched_in: T-8449
---
# FIX: the union's name check misses a module-level binding nested in if/try/with (if…
## Raw request
> FIX: the union's name check misses a module-level binding nested in if/try/with (if sys.platform: def _sep beside a trunk def _sep silently shadows): _bound walks the module body's compound statements too (T-5937 review)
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
- 2026-11-29T14:53:02Z created
- 2026-11-29T15:00:58Z also from the T-5937 round-2 review (LOW): a top-level for, with ... as, or walrus that rebinds a name is not counted by _bound either
- 2026-11-29T23:28:28Z batched into T-8449
## Follow-ups captured
