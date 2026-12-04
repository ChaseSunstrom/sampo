---
id: T-6998
type: PERFORMANCE
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-26T23:19:16Z
updated: 2026-12-03T06:25:59Z
asked: derived
inferred_deps: [T-5881]
inferred_why: T-5881: named in its request
---
# Core's active-index sync rewrites briefs-active.json without the folder stamp key t, so…
## Raw request
> core's active-index sync rewrites briefs-active.json without the folder stamp key t, so every sync costs the guard one full brief walk; keep the stamp on write (found by T-5881's builder)
> (a follow-up captured on T-5881)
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
- 2026-11-26T23:19:16Z created
- 2026-12-03T06:25:59Z dropped: done on trunk: core.py:6779-6785 keeps the folder stamp t on every active-index write (T-5881: 'the stamp stays on write, or the guard walks every brief'), and _active_hits (core.py:10936) reads it back
## Follow-ups captured
