---
id: T-6123
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-23T03:28:22Z
updated: 2026-11-29T23:24:55Z
asked: verbatim
batched_in: T-8268
---
# Sampo code (the headless harness, used for local-model runs) compresses tool results in…
## Raw request
> FEATURE: sampo code (the headless harness, used for local-model runs) compresses tool results in its own request builder with the same shrinkers, before they enter the context. It keeps each original under the run's state and offers a retrieve tool that returns it by id, since prefill on the 2-slot local endpoint caps local throughput. The run records tokens sent with and without compression, and sampo cost --per-lane shows them.
> CONTEXT: the user (2026-11-22) asked whether Headroom (an Apache-2.0 context compression layer for agents, github.com/headroomlabs-ai/headroom) would be useful in Sampo or is already covered. Headroom compresses tool outputs before they reach the model: JSON arrays (SmartCrusher, 60-95% claimed), logs, code by AST and prose by a small local model, with the originals kept for a retrieve tool. It runs as a library, a proxy or an MCP server, and claims about 20% fewer tokens on coding agents. Sampo already covers part of it: compact-output (T-0783) cuts Bash outputs over 6,000 chars to head, failure lines and tail, and saves the full text; T-6064 stops re-reads of unchanged files; terse rules; the lesson and friction loop (T-6109); cache-bust costing (T-1820). Not adopted as a proxy: it would sit in the API auth path, its prose model would run on this machine (no local models here), and rewriting history can bust the prompt cache. The parts worth taking are its deterministic shrinkers and putting compression in Sampo's own headless client.
> DONE-WHEN: a stub local endpoint receives the compressed tool result, a retrieve call returns the original byte for byte, and the run records the before and after token counts :: python3 plugin/tests/run.py test_code -k ToolResultCompress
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
- 2026-11-23T03:28:22Z created
- 2026-11-29T23:24:55Z batched into T-8268
## Follow-ups captured
