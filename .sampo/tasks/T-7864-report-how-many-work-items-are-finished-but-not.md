---
id: T-7864
type: FEATURE
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: steer
created: 2026-11-29T05:15:52Z
updated: 2026-11-30T10:56:37Z
asked: derived
steer_method_rate: 0.218
done_in: T-8323
---
# Report how many work items are finished but not yet merged, listing each with its…
## Raw request
> so how many things are done waiting to be merged? and once we get all of the fixes in place, how fast can we churn through the queue/inbox? I am going to go to bed, so I won't be able to fix or help with anything, and I don't want you to break something at 2:00 AM and then not do anything for 8 hours while i'm asleep
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
- Report how many work items are finished but not yet merged, listing each with its ID/branch, what it changes, and what blocks its merge (review, failing check, conflict, pending dependency).
- Estimate the queue/inbox throughput once the pending fixes land. Give items per hour and the expected time to drain the current queue. Base the estimate on observed per-item durations, and state the assumptions and the main bottlenecks.
- Treat any period when the user is away (e.g. overnight) as unattended operation. No human will be available to fix, approve or unblock anything.
- Never let a failure stall the session. If an item breaks, fails tests or hits an error, record it, contain it, and move on to the next independent queued item instead of waiting for the user.
- Before merging or landing any change, run the full relevant test suite and checks and confirm they pass. Never merge on red, partial or skipped verification.
- Keep every change revertible. Land work in small, isolated units on branches. If a landed change breaks main or a dependent item, revert it promptly and requeue it with the failure noted, rather than leaving main broken.
- Retry a failing item a bounded number of times, with a changed approach each attempt. After that, park it as blocked with its logs and diagnosis, and continue with other work.
- Order unattended work to minimize blast radius: independent, low-risk items first; risky or cross-cutting changes only when they can be fully verified and rolled back.
- Hold any destructive, irreversible or outward-facing action that lacks an explicit prior grant until the user returns. Queue it for approval instead. This covers deploys, releases, publishing, data deletion, force-pushes and external messages.
- Keep a running log of what was attempted, merged, reverted, parked and why. Present it as a concise morning summary when the user returns, including the remaining queue and anything needing their decision.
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
- 2026-11-29T05:15:52Z created
- 2026-11-29T23:25:57Z batched into T-8323
- 2026-11-30T10:56:37Z done in T-8323 (batch)
## Follow-ups captured
