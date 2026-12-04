---
id: T-6986
type: FIX
tier: S
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-26T23:03:02Z
updated: 2026-12-03T17:30:36Z
asked: derived
inferred_deps: [T-5881]
inferred_why: T-5881: named in its request
---
# FIX: guard active index: a closed brief rewritten in place to active in a settled folder…
## Raw request
> FIX: guard active index: a closed brief rewritten in place to active in a settled folder stays unseen until the folder changes (fail-closed: the guard refuses its edits; status changes through sampo resync the index). A bounded periodic walk (e.g. every N calls or 60 s) closes it without per-call stats. Found by T-5881's round-2 builder.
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
- 2026-11-26T23:03:02Z created
- 2026-12-03T17:30:36Z dropped: done on trunk: core.py _ACTIVE_WALK_S=10 (T-5881) forces a full active-brief walk every 10 s via _active_fresh, closing the in-place closed->active gap
## Follow-ups captured
