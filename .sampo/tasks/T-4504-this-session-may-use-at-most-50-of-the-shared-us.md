---
id: T-4504
type: FEATURE
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: steer
created: 2026-11-12T17:36:33Z
updated: 2026-11-26T01:49:49Z
steer_method_rate: 0.218
batched_in: T-6631
---
# This session may use at most 50% of the shared usage allowance (the plan or quota window…
## Raw request
> please cap this sessions usage at 50% so the kith session has 50% as well
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
- This session may use at most 50% of the shared usage allowance (the plan or quota window that both this session and the kith session draw on). The other 50% is reserved for the kith session and is never to be consumed here.
- Measure this session's share against that cap. Use the harness's usage or quota readout where one exists. If none exists, estimate from tokens and cost and say that it is an estimate.
- Check usage at the start of the session, before each large step (broad searches, big refactors, long test or build runs, spawning subagents or parallel work), and at every natural checkpoint. Do not rely on a single check.
- Plan the work to fit the budget. Prefer cheap, targeted actions: narrow reads and searches, small diffs, scoped tests, and no redundant re-reads or re-derivations. Count subagents and parallel runs toward the same 50%.
- Set a soft limit a little below the cap (about 40-45%). On reaching it, stop starting new work, bring the current task to a safe, consistent stopping point (no half-applied edits, tests or build left in a known state), and write a short handoff note covering what is done, what remains, and what to …
- On reaching 50%, stop and take no further billable actions except the final report. Never exceed the cap to finish a task. Ask the user before going past it.
- Report usage plainly: current share, how close it is to the cap, and whether the number is measured or estimated. Do this at each checkpoint and in the final summary.
- If this session's usage can't be told apart from the kith session's, treat that as unknown, assume the more conservative reading, and tell the user rather than guessing.
- Do not touch, throttle, pause, or interact with the kith session. Do not change account, plan, billing, or limit settings, and do not raise or lower the cap, without the user's explicit grant.
- Anything that would spend significant usage in one go (a large autonomous run, a cloud multi-agent review) needs the user's confirmation first, and only if it fits under the cap.
- This cap stays in force for the rest of the session until the user changes it, and the user's later instructions about the cap override this rule.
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
- 2026-11-12T17:36:33Z created
- 2026-11-26T01:49:49Z batched into T-6631
## Follow-ups captured
