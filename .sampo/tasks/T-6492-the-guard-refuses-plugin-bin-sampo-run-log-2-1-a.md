---
id: T-6492
type: FIX
tier: M
status: captured
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-25T18:33:41Z
updated: 2026-11-26T01:50:19Z
asked: derived
group: agent guard refusals and bypasses
batched_in: T-6675
---
# The guard refuses 'plugin/bin/sampo run ... >>LOG 2>&1' (also with setsid/nice/&) as…
## Raw request
> FIX: the guard refuses 'plugin/bin/sampo run ... >>LOG 2>&1' (also with setsid/nice/&) as 'sets a name built at run time and moves the state folder'; the same command as 'sampo run ...' passes. Over-refusal on a plain relative path to Sampo's own bin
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
- 2026-11-25T18:33:41Z created
- 2026-11-25T19:26:14Z evidence: T-5088 lane pilot fix round made no commit; the edit guard refused all four fix attempts; lane kept
- 2026-11-25T19:28:18Z evidence 2: T-5239 same — pilot fix session's edits refused because the lane has no active task (fix session never focuses the lane's task). Systematic: every pilot fix round is a no-op
- 2026-11-25T19:28:19Z set priority=urgent
- 2026-11-25T19:49:45Z correction: the two pilot-fix logs above belong to T-6519, not this guard over-refusal
- 2026-11-26T01:50:19Z batched into T-6675
## Follow-ups captured
