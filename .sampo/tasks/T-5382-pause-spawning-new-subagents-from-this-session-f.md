---
id: T-5382
type: FEATURE
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: steer
created: 2026-11-19T18:05:27Z
updated: 2026-11-29T22:18:18Z
steer_method_rate: 0.218
done_in: T-6680
---
# Pause spawning new subagents from this session for now, so kith has the capacity to…
## Raw request
> chill on the subagents for a little bit so kith can finish everything, and make sure it does by it spawninga  bunch of subagents, etc.
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
- Pause spawning new subagents from this session for now, so kith has the capacity to finish the remaining work. Resume only when kith's work is done or the user says to.
- Don't launch any new subagent, parallel worker or background task from here in the meantime, and don't start new tasks that would compete with kith's.
- Leave anything already running alone: don't kill, restart or duplicate it unless the user says so.
- Let kith take on the entire outstanding task list, not just a share of it. Name every item still open (code changes, tests, docs, checks) so none is left out.
- Kith should fan the work out across as many subagents as it needs and run independent pieces in parallel.
- Kith should keep going until every item is done. Verify each one (tests run, results checked) rather than assuming it.
- Check kith's progress periodically. If it stalls or finishes with items still open, say so and re-engage it on the remainder instead of picking the work up here.
- Report the outcome plainly: what finished and was verified, what failed (with the output), and what was skipped.
- Keep outward-facing, destructive or irreversible actions (pushes, publishing, deletions, sending anything externally) behind the user's explicit approval, including when kith's subagents would be the ones doing them.
- Once kith reports everything done and verified, end the pause and return to the normal way of working.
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
- 2026-11-19T18:05:27Z created
- 2026-11-26T01:50:22Z batched into T-6680
- 2026-11-29T22:18:18Z done in T-6680 (batch)
## Follow-ups captured
