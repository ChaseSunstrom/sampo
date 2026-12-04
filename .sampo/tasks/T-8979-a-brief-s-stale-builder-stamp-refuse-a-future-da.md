---
id: T-8979
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-30T18:05:16Z
updated: 2026-11-30T18:05:16Z
asked: derived
inferred_deps: [T-8486]
inferred_why: T-8486: named in its request
---
# A brief's stale builder stamp: refuse a future-dated stamp as stale (lanes.py…
## Raw request
> a brief's stale builder stamp: refuse a future-dated stamp as stale (lanes.py _stale_stamp: negative age stays fresh up to 3 days; _builder_returned has the same missing clamp); warn on stderr when FM_BRIEF_STALE_H is unparsable (3h silently falls back to 6h, inf disables the window); confirm a local launch stays in flight under the 30 min grace (T-6977 review, LOW findings)
> (a follow-up captured on T-8486)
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
- 2026-11-30T18:05:16Z created
## Follow-ups captured
