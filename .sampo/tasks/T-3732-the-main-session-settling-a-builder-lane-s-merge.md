---
id: T-3732
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-07T22:13:11Z
updated: 2026-12-02T23:02:01Z
done_in: T-6653
---
# The main session settling a builder lane's merge in that lane's own worktree (cd…
## Raw request
> FIX: the main session settling a builder lane's merge in that lane's own worktree (cd …/.claude/worktrees/agent-X && git merge main …, to clear a conflict) is refused for having no active task, though the lane belongs to a task (yeerr T-0019, 2026-11-07 22:12, twice). A write inside a registered lane's worktree should count as briefed by that lane's task, or the refusal should name the verb that settles it (sampo lane recover ID / sampo focus ID)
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
- 2026-11-07T22:13:11Z created
- 2026-11-26T01:50:07Z batched into T-6653
- 2026-12-02T23:02:01Z done in T-6653 (batch)
## Follow-ups captured
