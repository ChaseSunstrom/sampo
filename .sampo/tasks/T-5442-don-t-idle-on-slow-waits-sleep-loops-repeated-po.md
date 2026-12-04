---
id: T-5442
type: FEATURE
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: steer
created: 2026-11-21T20:01:04Z
updated: 2026-12-02T22:30:45Z
steer_method_rate: 0.218
batched_in: T-6639
---
# Don't idle on slow waits (sleep loops, repeated polling, blocking on a long command). If…
## Raw request
> And stop using the slow ass waiting thing youre doing right now, make the fixes and start using them immediately instead of wasting a ton of time
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
- Don't idle on slow waits (sleep loops, repeated polling, blocking on a long command). If a step is slow, find out why and change how it's run.
- Make the speed-up fixes yourself: narrow the test or build scope, reuse caches and incremental builds, fix the flaky or slow step, replace a poll with a completion signal or a background run.
- Apply each fix and use it immediately, in the same session, for the remaining work. Don't defer it, propose it, or ask permission first.
- While a long task runs, do other independent work in parallel (other tool calls, reading code, writing the next change) instead of waiting.
- Set sensible timeouts and check output as it streams. Stop and diagnose a hung process quickly instead of waiting it out.
- Keep the speed-up from lowering rigor. Before finishing, still run the full relevant verification once, and report any step you skipped or narrowed.
- Keep the changes local and reversible: scripts, config and cache settings in the working area.
- Still confirm before anything outward-facing, destructive or irreversible, such as pushing, publishing, deleting, or changing shared or global settings. A speed-up doesn't authorize these.
- Briefly say what you changed to go faster and what it saved, so the user can see the fix was made and is in use.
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
- 2026-11-21T20:01:04Z created
- 2026-11-26T01:49:55Z batched into T-6639
- 2026-12-02T22:30:45Z reported again on 2026-11-22T00:01:14Z (K-9547D5, said 6x: continuous autonomous execution) while open; the work goes on
## Follow-ups captured
