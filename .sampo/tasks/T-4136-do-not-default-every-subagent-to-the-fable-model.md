---
id: T-4136
type: FEATURE
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: steer
created: 2026-11-11T04:48:33Z
updated: 2026-11-26T01:49:24Z
steer_method_rate: 0.218
batched_in: T-6598
---
# Do not default every subagent to the Fable model; treat Fable (`claude-fable-5-2`) as an…
## Raw request
> also not all subagents have to be fable, maybe just UI stuff and a few other things, but prefer cheaper subagent models, etc.
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
- Do not default every subagent to the Fable model; treat Fable (`claude-fable-5-2`) as an exception, chosen per subagent, not a blanket setting.
- Reserve Fable for subagents whose work clearly benefits from it: UI/frontend work (components, layout, styling, visual review) and a small set of other tasks that demonstrably need top-tier capability (e.g., hard architectural judgment or subtle, high-stakes reasoning).
- For every other subagent, prefer the cheaper models (Haiku 5.5, `claude-haiku-5-5`, for mechanical or narrow work such as search, listing, summarizing, formatting, simple edits and test runs; Sonnet 5.5, `claude-sonnet-5-5`, for ordinary coding, debugging and review).
- Choose the model explicitly at each subagent spawn based on task type and difficulty, rather than inheriting the parent's model by default.
- Start with the cheapest model likely to succeed; escalate one tier (Haiku → Sonnet → Fable) only when the cheaper one fails, produces low-quality output, or the task proves harder than expected, and don't escalate just to be safe.
- Apply this everywhere subagents are created: Sampo's planner, prover/verifier and finisher stages, parallel fan-out workers, and any configured agent definitions, settings or defaults, so no config silently pins everything to Fable.
- Keep verification quality intact: cheaper subagents must not weaken proofs, tests or checks; if a cheap model's result can't be verified, redo or escalate rather than accept it.
- Keep the model-routing choice visible: note which model each subagent used and why in the run summary, so the user can review cost versus quality and adjust which task categories get Fable.
- Treat the cost guidance as a standing preference within the budget, not a hard cap; never skip required work solely to save cost.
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
- 2026-11-11T04:48:33Z created
- 2026-11-26T01:49:24Z batched into T-6598
## Follow-ups captured
