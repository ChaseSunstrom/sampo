---
id: T-9719
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T22:35:22Z
updated: 2026-12-01T22:35:22Z
asked: derived
inferred_deps: [T-5851, T-5859, T-5960, T-6149, T-6309]
inferred_why: T-5851: named in its request; T-5859: named in its request; T-5960: named in its request; T-6149: named in its request; T-6309: named in its request
---
# The third-stop block names each runner recovery's cause as '(?)': 10 dormant lanes…
## Raw request
> FIX: the third-stop block names each runner recovery's cause as '(?)': 10 dormant lanes (T-8233 T-6309 T-5859 T-6357 T-6343 T-5960 T-5851 T-6149 T-7665 T-8229) blocked 2026-12-01 after 3 run_unfinished recoveries each, and none says why its builder stalled; record the stall cause (silent hours, last commit age, worker exit code) on each run_unfinished recovery so the block line names it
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
- 2026-12-01T22:35:22Z created
## Follow-ups captured
