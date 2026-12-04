---
id: T-4159
type: FEATURE
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: steer
created: 2026-11-11T05:13:34Z
updated: 2026-11-26T01:49:25Z
steer_method_rate: 0.218
batched_in: T-6599
---
# Treat Claude usage (tokens, subagents, API spend) as a scarce resource. Never spend it…
## Raw request
> and don't burn any usage anymore either, with claude agents, feel free to do whatever with the local models, but don't waste claude usage
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
- Treat Claude usage (tokens, subagents, API spend) as a scarce resource. Never spend it on anything that isn't needed to finish the user's current request.
- Do not launch Claude-backed agents, subagents, parallel agent fan-outs, or multi-agent reviews unless the user explicitly asks for one in that instance. This includes cloud-billed reviews such as ultrareview, which only the user can trigger.
- Send delegated, bulk, exploratory, summarizing, drafting, classification, and review-style work to local models whenever one can do it. No approval is needed for local-model use, and it can be as heavy as useful.
- Do the remaining work directly in the main session with the cheapest adequate path. Use dedicated file and search tools, targeted reads, and narrow greps instead of broad dumps of files or logs. Don't re-derive or re-read what is already established.
- Don't add Claude calls on any other surface: scripts, tests, evals, benchmarks, CI or cron jobs, hooks, background or polling loops, retry loops, or self-review passes. Where code or tooling needs a model, default it to a local one.
- If a task can't be done acceptably with local models or direct work, stop and tell the user what Claude usage it would take and roughly how much. Proceed only after they approve, and treat that approval as covering only that task.
- Pick the smallest suitable model, shortest context, and lowest effort for any Claude usage the user has approved.
- Make this durable: apply it to all later work in the session and in future sessions. Record it in persistent memory as a feedback entry, with the reason being "don't waste Claude usage," and check for an existing usage-related memory first to update rather than duplicate.
- When finishing work, say plainly if any Claude-agent usage occurred, or that none did, and which local models handled the delegated parts.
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
- 2026-11-11T05:13:34Z created
- 2026-11-26T01:49:25Z batched into T-6599
## Follow-ups captured
