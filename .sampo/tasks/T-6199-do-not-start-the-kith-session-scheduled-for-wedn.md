---
id: T-6199
type: FEATURE
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: steer
created: 2026-11-23T05:56:37Z
updated: 2026-11-26T01:49:55Z
asked: derived
steer_method_rate: 0.218
batched_in: T-6639
---
# Do not start the kith session scheduled for Wednesday until every identified fix to…
## Raw request
> also don't start the kith session on wednesday until all fixes are in place, because you said that session ate way too much, so after these fixes, maybe we need to go through that entire session and improve sampo accordingly, etc. and again, don't just use the most expensive subagents just because, but mainly haiku, etc. and we want to keep improving the quality of their output to match the best models, etc. same with local models, etc.
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
- Do not start the kith session scheduled for Wednesday until every identified fix to Sampo is implemented, tested and verified in place. Treat the Wednesday start as gated on that. If the fixes are not all done by then, hold the session and report which are outstanding. Do not start it early or by d…
- After the fixes land, review the whole previous kith session end to end (transcript, tool calls, token and cost use, retries, wasted work) to find where it consumed far too much. Record each cause with its measured cost, then change Sampo to remove it (planning, routing, context handling, stopping …
- Apply this to every future session as well: compare actual spend against expectation, and flag and fix overruns in Sampo itself rather than just noting them.
- Route work to the cheapest model able to do it well. Default to Haiku-class subagents, and escalate to a costlier model only when a task demonstrably needs it, recording why. Never pick the most expensive subagent by default. Make the routing rule explicit and enforced in Sampo's config, not left t…
- Keep raising the output quality of the cheaper models toward that of the best models. Do this through better prompts, tighter task decomposition, examples, verification and review steps, and by measuring cheap-model output against best-model output on the same tasks (an eval set). Track the gap ove…
- Apply the same quality-raising and cost-first approach to local models: use them where they are good enough, measure them against the same eval set, and improve their prompts, scaffolding and verification until the gap closes.
- Report results with real numbers (cost before and after, quality gap per model tier) and state plainly what is done, what is skipped and what is still failing. Starting the Wednesday kith session, spending money, or anything outward-facing stays behind the user's explicit go-ahead unless they have …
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
- 2026-11-23T05:56:37Z created
- 2026-11-26T01:49:55Z batched into T-6639
## Follow-ups captured
