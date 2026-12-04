---
id: T-8065
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-29T15:58:15Z
updated: 2026-11-29T19:54:12Z
asked: derived
---
# The installed sampo-fast native build is from 2026-11-19 and sampo's hook log has 0 of…
## Raw request
> FIX: the installed sampo-fast native build is from 2026-11-19 and sampo's hook log has 0 of 82,119 PreToolUse rows with fast:true (T-6051): rebuild and install it, then measure the fall-through share on a live log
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
- 2026-11-29T15:58:15Z created
- 2026-11-29T19:54:12Z measured 2026-11-29: 0 of 27,014 PreToolUse hook calls in 24 h answered by sampo-fast (fast:true). Binary built 2026-11-19; fresh() compares whole-file size+mtime of hook, fmguard.py, core.py, hooks.py, budget.py, py.py, __init__.py, so every land that touches those makes it stale and all calls fall through to Python (53.2 min/day of PreToolUse). Rebuild paths are core-gated. Redesign: rebuild as a land step after the gates with test_fast_equiv as its gate, or key freshness on the MIRRORS function hashes instead of whole files. Adversary review required (guard path).
## Follow-ups captured
