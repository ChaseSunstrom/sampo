---
id: T-3771
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-07T23:37:32Z
updated: 2026-11-07T23:37:32Z
---
# A tool-call and structured-output exam in Louhi's model bench, from T-3744's uncommitted…
## Raw request
> FEATURE: a tool-call and structured-output exam in Louhi's model bench, from T-3744's uncommitted .fm-scratch/lfm_bench.py (20 tool calls, 8 two-step tool loops, 10 JSON extractions, 20 type classifications; think off; card sampling per profile), so routing by purpose (tools, structured, agent) is scored like the decision and embedding arms. First numbers (2026-11-07): lfm3:1.7b right tool 20/20, args 19/20, loops 6/8, JSON exact 10/10, classify 4/20 at ~325 tok/s; qwen3.5:9b 20/20, 20/20, 8/8, 10/10, 14/20 at 109; qwen3.5-4b-32k 20/20, 19/20, 8/8, 10/10, 15/20 at 149. Larger samples (100+ per kind) before routing hook-side calls to LFM3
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
- 2026-11-07T23:37:32Z created
## Follow-ups captured
