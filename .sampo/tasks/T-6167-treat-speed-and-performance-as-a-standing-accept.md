---
id: T-6167
type: FEATURE
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: steer
created: 2026-11-23T04:19:59Z
updated: 2026-11-30T14:39:44Z
asked: derived
steer_method_rate: 0.218
done_in: T-6614
---
# Treat speed and performance as a standing acceptance criterion for every change,…
## Raw request
> asnd again, all of the changes need to be fast, performant, etc. add that as part of the things to do, on top of the cost, I want cost to be prioritized so more stuff gets done, but don't just allow blatent slowdowns, etc. and even improving speed, etc.
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
- Treat speed and performance as a standing acceptance criterion for every change, alongside correctness, tests and cost: each change must be fast and performant, not merely working.
- Keep cost prioritized so more work gets done per budget: prefer cheaper models, fewer or smaller calls, cached or reused results, and lean context where quality holds. Cost is a priority, not a license to degrade the result.
- Never accept a blatant slowdown: for any change touching a hot path, startup, build, test run, query, render, or other measurable step, compare before and after (timing, benchmark, profile, complexity check, or the nearest cheap measure) and reject or fix regressions before calling it done.
- Do not trade speed for cost or cost for speed blindly: when the two conflict, pick the option that cuts cost without a visible slowdown, and state the tradeoff and the measured numbers when it is a real one.
- Actively look for speed improvements in the code being touched (needless work, repeated I/O, N+1 patterns, avoidable allocations, unbatched or serial calls that could be parallel, slow tests and builds) and make them when they are low-risk and in scope; note larger ones instead of sprawling.
- Add or update performance checks where they fit (a benchmark, timing assertion, budget or complexity test) so regressions are caught later, and keep them stable rather than flaky.
- Include performance in every review, plan, proof and finish step: report what was measured, the before and after, and anything left unmeasured, without hedging or inflating results.
- Keep all of this inside the user's grants: do not run costly, long-running, outward-facing or irreversible measures (paid load tests, production profiling, publishing results) without approval.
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
- 2026-11-23T04:19:59Z created
- 2026-11-26T01:49:36Z batched into T-6614
- 2026-11-30T14:39:44Z done in T-6614 (batch)
## Follow-ups captured
