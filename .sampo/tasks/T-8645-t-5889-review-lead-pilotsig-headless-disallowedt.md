---
id: T-8645
type: SECURITY
tier: S
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-30T06:14:14Z
updated: 2026-12-03T17:28:36Z
asked: derived
---
# T-5889 review lead: pilotsig _headless --disallowedTools (pilotsig.py ~1046) may not…
## Raw request
> T-5889 review lead: pilotsig _headless --disallowedTools (pilotsig.py ~1046) may not cover mcp__* tools; verify the flag's pattern and that the bypass run has no MCP tools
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
- 2026-11-30T06:14:14Z created
- 2026-12-03T17:28:36Z dropped: done on trunk: pilotsig.py:1115 passes --disallowedTools WebFetch,WebSearch,mcp__* in bypass mode and pilotsig.py:1111 passes --strict-mcp-config with no --mcp-config, so the bypass run has no MCP tools
## Follow-ups captured
