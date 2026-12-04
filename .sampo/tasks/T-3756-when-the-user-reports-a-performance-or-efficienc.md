---
id: T-3756
type: FEATURE
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: steer
created: 2026-11-07T23:06:34Z
updated: 2026-11-26T01:49:37Z
steer_method_rate: 0.218
batched_in: T-6615
---
# When the user reports a performance or efficiency problem that was believed fixed, treat…
## Raw request
> I thought performance/effeciency issues were fixed lik 600 tasks ago, why is it still a problem
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
- When the user reports a performance or efficiency problem that was believed fixed, treat it as a regression or an incomplete fix. Investigate and repair it, don't just explain.
- Find out why it came back before changing code. Check history and notes for the earlier fix and determine whether it was never effective, was undone by later changes, or only covered some paths. Report the answer plainly and with evidence.
- Reproduce the problem with a measurement first: time, CPU, memory, I/O, queries or requests, startup and latency, on a realistic workload. Record before and after numbers. Don't claim a fix from reasoning alone.
- Cover every surface the problem touches: all code paths, entry points, configurations, and the harness's own planning, proving and finishing steps, not just the one example the user mentioned.
- Fix the root cause rather than masking the symptom with caching, limits or timeouts, unless the user approves that tradeoff.
- Add a durable guard for each performance fix: a benchmark or regression test with a concrete threshold that fails if the problem returns, wired into the normal test or CI run.
- Record the fix in docs or notes: what was slow, why, what was changed, the measured gain, and where the guard lives. Future work can then see it and not reintroduce the problem.
- Treat a performance fix as done only when the measurement shows the improvement and the tests pass. Say so plainly if anything was not verified or is still slow.
- Look for other instances of the same pattern across the codebase and fix or flag them.
- Keep outward, destructive or irreversible actions (deploys, deletions, config changes on live systems, spending) behind the user's explicit approval.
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
- 2026-11-07T23:06:34Z created
- 2026-11-26T01:49:37Z batched into T-6615
## Follow-ups captured
