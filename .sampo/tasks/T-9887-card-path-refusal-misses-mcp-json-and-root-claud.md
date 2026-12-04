---
id: T-9887
type: SECURITY
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-02T03:45:35Z
updated: 2026-12-03T17:28:20Z
asked: derived
---
# Card path refusal misses .mcp.json and root CLAUDE.md; lanepilot.py:886 treats them as…
## Raw request
> SECURITY: card path refusal misses .mcp.json and root CLAUDE.md; lanepilot.py:886 treats them as Claude config but callcards._rel_ok only refuses .claude (found in T-8369 review)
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
- 2026-12-02T03:45:35Z created
- 2026-12-03T17:28:20Z dropped: done on trunk: plugin/lib/sampo/callcards.py:452 _rel_ok refuses .claude, claude.md, claude.local.md and .mcp.json at any depth (T-7517 list)
## Follow-ups captured
