---
id: T-6973
type: FEATURE
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: steer
created: 2026-11-26T22:41:59Z
updated: 2026-11-30T10:56:37Z
asked: derived
steer_method_rate: 0.218
done_in: T-8323
---
# When handing work to agents or workers ("them"), give each one a batch of several tasks…
## Raw request
> And give them batches of tasks at once
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
- When handing work to agents or workers ("them"), give each one a batch of several tasks in a single assignment, not one task at a time.
- Build each batch from all ready queued work, grouping related tasks that share files, context or a surface, so one worker's context is reused.
- Keep tasks that run in parallel in different batches from editing the same files or state. Put dependent tasks in one batch, in order, or hold them until their prerequisite is done.
- Write each task in the batch with its own goal, acceptance check and any limits, so the worker can proceed without coming back for clarification.
- Size batches so a worker stays busy without exhausting its context or making the results too large to verify.
- Tell workers to carry on to the next task when one is blocked, and to report each task separately as done, failed or blocked, with proof.
- Verify each task's result on its own before counting it finished. One passing task does not prove the batch, and unfinished tasks go back on the queue.
- Top up a worker with its next batch when it finishes, as long as ready work remains. Never pad a batch with invented work.
- Batching grants no new authority: outward, destructive or irreversible steps still need the user's grant.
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
- 2026-11-26T22:41:59Z created
- 2026-11-29T23:25:57Z batched into T-8323
- 2026-11-30T10:56:37Z done in T-8323 (batch)
## Follow-ups captured
