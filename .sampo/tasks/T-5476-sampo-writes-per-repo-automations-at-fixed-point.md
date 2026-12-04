---
id: T-5476
type: FEATURE
tier: M
status: blocked
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-22T00:19:01Z
updated: 2026-11-27T04:14:03Z
batched_in: T-6714
---
# Sampo writes per-repo automations at fixed points of the loop (a builder returned, a…
## Raw request
> FEATURE: Sampo writes per-repo automations at fixed points of the loop (a builder returned, a land finished, a test went red, a close was refused, a session started): a step the agent did by hand the same way twice in a repo becomes a hook or script that runs there on its own, proposed from the ledger, tested, and kept only while it saves turns; the agent then only decides
> CONTEXT: the user, 2026-11-21: "how come kith still has a boat load more tasks to complete? same with you? is it spawning a different subagent every time? why is it so slow? etc.?"
> CONTEXT: the user, 2026-11-21: "like can we allow sampo to create automated hooks at certain points in the process of each repo or something? so the agent doesn't need to do as much? and make more things automated? faster, less hallucinations, etc. etc. etc."
> CONTEXT: measured 2026-11-21: foreman made about 105 task ids a day (T-4950 to T-5475 in 5 days) and landed about 82 a day; kith made about 104 a day and landed about 111; queues 323 (foreman) and 94 plus 63 blocked (kith). Each task costs a cold fm-builder (60-80k tokens, 10-20 min), a reviewer, often a second "review fixes" builder, and a serial close that reruns its verify commands.
## Interpretation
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
- 2026-11-22T00:19:01Z created
- 2026-11-26T01:50:39Z batched into T-6714
- 2026-11-27T04:14:03Z blocked: Not built in this run: per-repo automations at loop points need the trigger points and the automation file format designed first. Not started.
## Follow-ups captured
