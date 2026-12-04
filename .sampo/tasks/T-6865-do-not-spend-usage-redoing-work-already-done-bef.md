---
id: T-6865
type: FEATURE
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: steer
created: 2026-11-26T02:14:11Z
updated: 2026-11-30T10:56:37Z
asked: derived
steer_method_rate: 0.218
done_in: T-8323
---
# Do not spend usage redoing work already done: before re-running any analysis, search,…
## Raw request
> I dont want to spend a bunch of usage on repeat stuff like that though
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
- Do not spend usage redoing work already done: before re-running any analysis, search, review, test run, proof or agent dispatch, check for an existing result for the same question and inputs, and reuse it.
- Re-run only when something that could change the result has changed (code, inputs, dependencies, environment or the question), when the earlier run failed or was incomplete, or when the user asks. State which reason applies.
- When only part of the inputs changed, redo only the affected part, such as the targeted tests or the changed files. Where a required completion check demands a full run, run it once, on the final state.
- Record each costly result with what it covered and the state it was run against, where later steps, agents and sessions can find it. Pass known results to subagents so they don't rediscover them.
- Do not start duplicate or overlapping agents or tasks. Check what is already running or finished before dispatching.
- When the same failure or chore keeps recurring, stop blindly retrying: find the cause and fix it once, or reduce it to a cheap script or cached check, within the access already granted.
- A reused result must be reported as reused, with the state it came from, and never presented as freshly verified. Saving usage does not justify skipping a required proof that has no valid result.
- Check: no costly step is repeated against unchanged inputs without a stated reason.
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
- 2026-11-26T02:14:11Z created
- 2026-11-29T23:25:57Z batched into T-8323
- 2026-11-30T10:56:37Z done in T-8323 (batch)
## Follow-ups captured
