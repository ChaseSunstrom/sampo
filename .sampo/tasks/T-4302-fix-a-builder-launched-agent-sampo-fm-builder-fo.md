---
id: T-4302
type: FIX
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-11T16:46:54Z
updated: 2026-11-26T01:50:54Z
batched_in: T-6742
---
# FIX: a builder launched (Agent, sampo:fm-builder) for an existing lane is confined to…
## Raw request
> FIX: a builder launched (Agent, sampo:fm-builder) for an existing lane is confined to whatever worktree the main session's working directory is in at launch, not to the lane its brief names: three fix-builders were refused every write ('Ward: blocked confine: outside this builder's worktree') because the session had cd'ed into another lane. Either sampo lane resume/recover is the one door and says so when an Agent is launched by hand for a lane, or the confine reads the lane from the builder's brief; and the launch line names the directory to be in.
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
- 2026-11-11T16:46:54Z created
- 2026-11-26T01:50:54Z batched into T-6742
## Follow-ups captured
