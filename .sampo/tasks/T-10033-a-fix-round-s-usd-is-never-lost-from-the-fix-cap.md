---
id: T-10033
type: FIX
tier: L
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-02T12:41:12Z
updated: 2026-12-02T12:41:12Z
asked: derived
---
# A fix round's usd is never lost from the fix cap (T-8412 review): _round_lines_out…
## Raw request
> FIX: a fix round's usd is never lost from the fix cap (T-8412 review): _round_lines_out swallows a failed spool write so the next pilot's _prior_rounds undercounts usd (lanepilot.py 2196-2201, siblings 2867-2869, 2993-2995), and _spool_put/_flush_spool read then rewrite the spool with no lock, so two concurrent pilots drop each other's kept lines; refuse the next round until its usd is recorded, and take the spool under a lock or append-only per-pilot files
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
- 2026-12-02T12:41:12Z created
## Follow-ups captured
