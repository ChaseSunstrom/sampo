---
id: T-4166
type: FEATURE
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: steer
created: 2026-11-11T05:15:12Z
updated: 2026-11-26T01:49:28Z
steer_method_rate: 0.218
batched_in: T-6604
---
# Permit Claude models to be used inside Sampo, but make local models the default engine…
## Raw request
> You can use claude models, but I do want you to use local models like you are going to, and measure their performance and keep improving sampo massively so it allows them to reach your capability and intelligence, do that for all sessions as well, etc.
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
- Permit Claude models to be used inside Sampo, but make local models the default engine for planning, proving and finishing software work; fall back to Claude only where a local model demonstrably cannot do the job, and record why.
- Measure local-model performance on every Sampo task: success or failure, tests and proofs passing, correctness of the result, retries needed, latency, and tokens or cost. Where practical, compare against a Claude baseline on the same task. Store results in a persistent, versioned log or benchmark s…
- Use those measurements to drive continuous, substantial improvement of Sampo itself, so local models approach Claude's capability and intelligence. Improvements include better prompts, task decomposition, planning and verification loops, tool use, context and memory handling, retries, routing, and …
- Validate every improvement against the benchmarks before keeping it: keep changes that raise local-model results, revert those that regress, and report the before and after numbers.
- Surface the biggest remaining gaps between local and Claude results, and work on them in priority order.
- Apply this in all sessions, not only the current one: persist it as a standing rule in Sampo's config and memory so each session starts with it.
- Stay within the user's grants. Sending data to external services, spending money beyond the stated budget, deleting or overwriting data, and any other irreversible or outward-facing action still need the user's approval. Say so plainly when a measurement or improvement is blocked on one.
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
- 2026-11-11T05:15:12Z created
- 2026-11-26T01:49:28Z batched into T-6604
## Follow-ups captured
