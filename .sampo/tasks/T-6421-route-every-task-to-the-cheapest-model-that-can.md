---
id: T-6421
type: FEATURE
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: steer
created: 2026-11-25T15:11:50Z
updated: 2026-12-02T22:30:49Z
asked: derived
steer_method_rate: 0.218
group: user steers on cost and automation
batched_in: T-6595
---
# Route every task to the cheapest model that can plausibly do it correctly (e.g.…
## Raw request
> And using the cheapest models possible, etc. and instead of running a ton of reviewer rounds, try to make everything get one-shotted as much as possible, etc.
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
- Route every task to the cheapest model that can plausibly do it correctly (e.g. Haiku-class for search, summarization, mechanical edits, boilerplate; step up to a pricier model only when the task demonstrably needs it), and apply this to subagents, background jobs and delegated work too, not just t…
- Escalate model tier only on concrete evidence of need (a failed attempt, a task needing deep multi-file reasoning), and drop back to the cheap tier once that step is done.
- Aim to get each piece of work right in a single pass: before starting, gather the needed context (read the relevant files, tests, conventions, requirements) and settle the approach, so the first attempt is the final one.
- Verify cheaply and in-line during the single pass (run the tests, type-check, lint, build, or exercise the change yourself) rather than by spawning separate reviewer rounds afterwards.
- Do not run multi-round review loops or stacked reviewer agents by default; use at most one review pass, and only for work that is high-risk, large, or where the user asks for it.
- If the one pass or its direct checks fail, fix the specific failure and re-run the check; do not restart with a broad new review cycle.
- Keep other spending low as well: avoid redundant tool calls, repeated full-repo scans, re-reading unchanged files, and needlessly long outputs or parallel agents.
- Keep these economy rules from weakening correctness gates: required tests, builds and checks still run, and anything outward-facing, destructive or irreversible still waits for the user's grant.
- Treat this as a standing preference for the rest of the session and for future work, until the user changes it.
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
- 2026-11-25T15:11:50Z created
- 2026-11-26T01:49:23Z batched into T-6595
- 2026-12-02T22:30:49Z reported again on 2026-11-25T17:25:09Z (K-9463C8, said 5x: reducing token usage and cost via compact scripts or cheaper models) while open; the work goes on
## Follow-ups captured
