---
id: T-6099
type: FEATURE
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: steer
created: 2026-11-23T02:57:02Z
updated: 2026-12-02T22:30:54Z
asked: derived
steer_method_rate: 0.218
batched_in: T-6595
---
# Default every model choice in Sampo's work to the cheapest capable tier (Haiku,…
## Raw request
> and try to use haiku for everything instead of sonnet, so we can get more done with the little usage we have left, and for every single failure/possible failure, have automations or something in place so stuff like that doesn't happen again, and cost is saved, and performance, and its faster, etc.
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
- Default every model choice in Sampo's work to the cheapest capable tier (Haiku, `claude-haiku-5-5`): subagents, planning, proving, finishing, summaries, routine edits, searches, test runs and reviews. Do this by setting the model in config or settings where the harness allows it, so it holds withou…
- Escalate to a larger model (Sonnet, then Opus) only when Haiku demonstrably cannot do the step: a failed or low-quality attempt, or a task needing deep reasoning. Record the reason for each escalation, and drop back to Haiku for the next step.
- Treat usage as scarce. Before costly work (long runs, big context loads, repeated retries, parallel fan-out), choose the cheaper route: narrower reads, cached or reused results, smaller diffs, fewer retries. Cap retries and loops, and stop on a budget limit rather than burning through it.
- For every failure or near-miss (failed test, crash, bad edit, wasted retry, timeout, over-budget run, flaky step, permission denial), find the root cause and then add a durable guard so it cannot recur: an automated check, test, lint rule, pre-commit or CI hook, validation, timeout, retry cap, conf…
- Cover the possible failures too, not only the ones that have occurred. Scan the workflow for likely failure points (missing inputs, bad config, unbounded loops, slow or flaky steps, unchecked assumptions) and put guards on them.
- Make each guard verify itself: add a test or a deliberate trigger showing it catches the failure it targets, and run it once. Report outcomes faithfully, including guards that did not work.
- Measure cost, speed and performance before and after each change (tokens, model tier used, wall time, retries, cache hits), and keep a short log of what each guard and the Haiku default saved. Add automation for slow or wasteful steps: caching, parallelism, incremental runs, skipping unchanged work.
- Keep these changes in the project's config, scripts and docs, so they persist across sessions. Don't touch anything outward-facing, destructive or irreversible (pushes, deploys, deletions, paid or external services, spending beyond the budget) without the user's explicit grant.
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
- 2026-11-23T02:57:02Z created
- 2026-11-26T01:49:23Z batched into T-6595
- 2026-12-02T22:30:54Z reported again on 2026-11-23T04:02:30Z (K-26B9AA, said 2x: lower cost and higher reliability via haiku and automations) while open; the work goes on
## Follow-ups captured
