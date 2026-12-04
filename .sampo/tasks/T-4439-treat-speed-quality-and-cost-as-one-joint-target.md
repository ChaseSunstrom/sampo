---
id: T-4439
type: FEATURE
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: steer
created: 2026-11-12T04:50:30Z
updated: 2026-11-26T01:49:28Z
steer_method_rate: 0.218
batched_in: T-6604
---
# Treat speed, quality and cost as one joint target. A change counts only if it improves…
## Raw request
> how can we super improve the performance/effeciency/cost so everything use it is not only 10x better, smarter, faster, but also cheaper, including you and big models, etc.
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
- Treat speed, quality and cost as one joint target. A change counts only if it improves at least one measured axis and regresses none beyond a stated tolerance. Correctness and task success rate are hard gates, never traded for savings.
- Measure first. Before changing anything, record a baseline on a fixed, representative task set: wall-clock latency, throughput, tokens in and out, cache hit rate, dollars per completed task, and success rate. Re-measure afterward and report before/after numbers, not impressions.
- Cover every surface:
- Sampo's own loop (prompts, context assembly, planning, proving, finishing).
- Tool calls and the model usage of the main agent, sub-agents and big models.
- The user's code (algorithms, I/O, build, tests, CI).
- Docs and config defaults.
- Route models by need. Give each step the cheapest model that passes its check, and escalate to a larger model only on failure or on steps proven to need it. Back each routing rule with an eval showing quality holds.
- Spend fewer tokens:
- Use prompt caching and stable prompt prefixes.
- Retrieve targeted snippets instead of dumping files or logs.
- Compact or summarize long context and dedupe repeated tool output.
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
- 2026-11-12T04:50:30Z created
- 2026-11-26T01:49:28Z batched into T-6604
## Follow-ups captured
