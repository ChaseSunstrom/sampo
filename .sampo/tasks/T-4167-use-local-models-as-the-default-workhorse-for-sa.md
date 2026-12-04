---
id: T-4167
type: FEATURE
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: steer
created: 2026-11-11T05:18:25Z
updated: 2026-11-26T01:49:28Z
steer_method_rate: 0.218
batched_in: T-6604
---
# Use local models as the default workhorse for Sampo work in every session; Claude models…
## Raw request
> You can use claude models, but I do want you to use local models like you are going to, and measure their performance and keep improving sampo massively so it allows them to reach your capability and intelligence, do that for all sessions as well, etc.
> Also, don't just do regex based searches, because the behavior that was occuring was due to it not thinking through the problem, and its not just specific to jarvis, I want it to be cheap, etc. for example, I shouldn't even need to send this message.
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
- Use local models as the default workhorse for Sampo work in every session; Claude models may be used where they are needed (e.g. as a reference, teacher or fallback), but local models carry the routine load.
- Measure local-model performance on every run and persistently: record success rate, correctness against checks, latency, token and dollar cost, and compare against Claude on the same tasks, storing results where later sessions can read them.
- Continuously improve Sampo itself, substantially and not incrementally, so local models approach Claude's capability and intelligence. Improvements are scaffolding, prompts, planning and verification steps, tool use, context handling, retrieval, and routing, driven by the measured gaps and the fail…
- Apply this in all sessions and to all projects as a standing behavior. Do not wait to be asked and do not require the user to restate it. Act on it directly, and save it so it persists across sessions.
- Do not rely on regex or keyword matching to interpret requests, find things, or decide behavior. Have the model reason through the problem and its intent. Use pattern matching only as a cheap pre-filter or for exact-literal lookups, never as the sole basis for understanding or a decision.
- Fix the underlying cause of a failure (the model not thinking the problem through) rather than patching the one symptom. Generalize every fix beyond the specific case that exposed it, including Jarvis, to all assistants, projects, and request types the same flaw could affect.
- Keep it cheap: prefer small local models, cache and reuse results, avoid redundant model calls, and escalate to larger or paid models only when a cheaper attempt fails a check. Track spend against the budget.
- Infer intent from the user's words so they do not have to repeat or spell out standing preferences. When a message states a preference, turn it into a durable rule and apply it everywhere it is relevant without asking again.
- Cover every surface the rule touches: code, prompts, routing, tests, evaluations and benchmarks, docs, memory or config, and any other session or assistant entry point. Add or update tests and benchmarks that would catch regressions to regex-only or non-reasoning behavior.
- Verify each change with measurement (before and after comparison on the same tasks) and report results honestly, including failures and skipped steps.
- Keep outward-facing, destructive, or irreversible actions (publishing, sending data to external services, deleting or overwriting, spending beyond the budget) behind explicit user approval.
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
- 2026-11-11T05:18:25Z created
- 2026-11-26T01:49:28Z batched into T-6604
## Follow-ups captured
