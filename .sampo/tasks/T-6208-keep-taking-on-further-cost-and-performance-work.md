---
id: T-6208
type: FEATURE
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: steer
created: 2026-11-23T06:04:09Z
updated: 2026-12-02T22:30:49Z
asked: derived
steer_method_rate: 0.218
batched_in: T-6607
---
# Keep taking on further cost and performance work across the whole harness, stacked on…
## Raw request
> you can finish more cost/performance tasks on top of everything, again, reducing turns, context, cost, etc. but we do want to make sure no task that gets opened is unfinished before the usage is cut off, otherwise stuff will get stuck mid flight, so just be careful of that
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
- Keep taking on further cost and performance work across the whole harness, stacked on top of everything already done: cut the number of turns, the context carried per turn, token and dollar spend, and wall-clock time, in every stage (planning, proving, finishing), not only the spots already tuned.
- Pick each optimization by measured effect: record a before and after figure for turns, context size, cost and time on a representative task, keep only changes that show a real gain, and revert or flag any that don't.
- Never trade correctness for savings: every optimization must leave behavior, output quality and the existing tests unchanged. Run the full test suite, add tests for each new behavior (including the guard below), and update the docs and changelog for every change.
- Make usage-limit safety a hard invariant: no task may be left opened and unfinished when usage runs out. Every task that is opened must reach a terminal state (finished, or explicitly closed as cancelled or deferred with a recorded reason) before the limit hits.
- Track remaining usage and budget continuously and check it before opening any new task. Open a task only if the estimated cost to finish it (including proving and wrap-up) fits in what is left, keeping a reserve margin; otherwise leave it unopened and queued.
- When the remaining budget gets low, stop opening new work, drive the in-flight tasks to completion first, and cheapest-to-finish first, so nothing stays half done.
- Make in-flight work resumable and recoverable: checkpoint each task's state and progress as it goes, so that if usage is cut off anyway (a hard limit, a crash) the next session can see exactly which tasks were open, resume or cleanly close them, and never leave stuck or orphaned tasks, half-applied…
- Do not let the savings work cut corners on the wrap-up steps of a task (verification, cleanup, recording the result); a task counts as finished only after those have run.
- Handle anything outward-facing, destructive or irreversible (pushing, publishing, deleting, spending beyond the budget) only with the user's explicit grant, and report plainly which optimizations landed, their measured gains, and any task that ended deferred or cancelled.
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
- 2026-11-23T06:04:09Z created
- 2026-11-26T01:49:30Z batched into T-6607
- 2026-12-02T22:30:49Z reported again on 2026-11-25T12:35:33Z (K-E39BC9, said 5x: fewer interruptions and autonomous execution) while open; the work goes on
## Follow-ups captured
