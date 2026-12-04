---
id: T-4106
type: FEATURE
tier: L
status: captured
priority: urgent
scope: []
depends_on: [T-4105]
source: user
created: 2026-11-10T14:07:55Z
updated: 2026-11-26T01:50:06Z
batched_in: T-6652
---
# Small asks join the task they belong to: when the classifier places a capture on an open…
## Raw request
> FEATURE!: Small asks join the task they belong to: when the classifier places a capture on an open task, it becomes a step or criterion there (one lane, one gate run, one close) instead of its own brief; open tasks it calls the same work merge into one; a task's tier is re-estimated at focus and after each step from its plan and diff, so an S that is part of a bigger task folds in and an L that shrank drops its L gates
> CONTEXT: Today every capture is its own brief with the whole close (lane, red test, evidence, audits, finish, merge train); capture only refuses a near-duplicate of the same type; sampo batch --suggest proposes groups by shared words but nothing applies them, and its groups are unreliable (it grouped 8 unrelated standing-direction notes under one title); the tier is set once at capture and never revisited
> MUST: every fold, merge and retier is a log line on both briefs and reversible (sampo task split ID undoes a fold); the user's own requests are never folded away silently: the reply names where each went
> DONE-WHEN: a small capture related to an open task lands on that task, two same-work tasks merge, a retier changes the gates a task needs, each with a test #T-0000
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
- 2026-11-10T14:07:55Z created
- 2026-11-10T14:08:00Z set tier=L, depends_on=['T-4105']
- 2026-11-26T01:50:06Z batched into T-6652
## Follow-ups captured
