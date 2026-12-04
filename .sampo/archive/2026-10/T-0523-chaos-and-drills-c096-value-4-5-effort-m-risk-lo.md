---
id: T-0523
type: FEATURE
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: user
created: 2026-10-09T14:30:18Z
updated: 2026-10-09T14:30:36Z
dropped_as: mistake
---
# Chaos and drills (C096, value 4/5, effort M, risk low)
## Raw request
> FEATURE: Chaos and drills (C096, value 4/5, effort M, risk low)
>   first version: First version: a stdlib test that fuzzes random task-lifecycle sequences with a kill at random fs write points in a temp state dir and asserts fm doctor/briefs stay consistent and resume restores; later a compaction-resume check in fm bench.
>   what it is: Chaos-test resume, lifecycle and state with fire drills, hostile environments and fault injection.
>   from the Foreman brainstorm 2026-10-09 (research brainstorm-foreman-20261009, 7 ideas; checklist https://claude.ai/artifact/8BJe58veAsKApSjgC3muSW)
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
- 2026-10-09T14:30:18Z created
- 2026-10-09T14:30:36Z dropped: duplicate: the intake block ran twice by mistake; the first batch (T-0433..T-0502) carries these
## Follow-ups captured
