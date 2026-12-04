---
id: T-7981
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-29T09:44:29Z
updated: 2026-11-30T02:01:29Z
asked: derived
batched_in: T-8289
---
# Shadow build child has no Sampo project since T-7834: HOME is a temp folder and no…
## Raw request
> Shadow build child has no Sampo project since T-7834: HOME is a temp folder and no FOREMAN_HOME/FOREMAN_STATE is set, so find_project returns None and every shadow grade reads no commit. Seed a temp FOREMAN_STATE holding copies (never links) of only the project meta.json and the task's brief, and pin that the child still cannot write the real state or trust record
> (a follow-up captured on T-7834)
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
- 2026-11-29T09:44:29Z created
- 2026-11-29T23:25:18Z batched into T-8289
- 2026-11-30T02:01:29Z steer: folded into T-8500 (urgent); 65 of 65 shadow builds since 2026-11-27 failed this way
## Follow-ups captured
