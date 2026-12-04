---
id: T-5551
type: FEATURE
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: steer
created: 2026-11-22T04:00:46Z
updated: 2026-11-30T02:45:28Z
steer_method_rate: 0.218
done_in: T-6656
---
# Subagents are pre-authorized for this work: spawn as many as helpful, with no per-spawn…
## Raw request
> you can use as many subagents as you want
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
- Subagents are pre-authorized for this work: spawn as many as helpful, with no per-spawn confirmation and no self-imposed cap on their number.
- Use them wherever they pay off: split independent work (separate files, modules, test suites, research questions, review passes) across parallel subagents rather than doing it serially.
- Give each subagent a self-contained brief: goal, scope boundaries, files it owns, how to verify its result, and what to report back, so parallel agents do not overlap or edit the same files.
- Run independent subagents concurrently, and sequence only the ones that depend on another's output.
- Review and integrate every subagent's result yourself: re-run the relevant tests, builds and checks across the combined changes before calling the work done, and report failures or skipped steps faithfully.
- Keep the user's other limits in force: the grant covers spawning subagents only, so subagents still must not take outward-facing, destructive or irreversible actions (pushing, publishing, deleting, sending data to external services, spending beyond the budget) without the user's separate approval.
- Keep private details (user name, email, project identifiers) out of any subagent request that reaches an outside service.
- Apply this as a standing way of working for the rest of the session, not just the current task.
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
- 2026-11-22T04:00:46Z created
- 2026-11-26T01:50:08Z batched into T-6656
- 2026-11-30T02:45:28Z done in T-6656 (batch)
## Follow-ups captured
