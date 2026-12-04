---
id: T-8592
type: SECURITY
tier: M
status: captured
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-30T05:32:02Z
updated: 2026-11-30T05:32:02Z
asked: derived
inferred_deps: [T-8319]
inferred_why: T-8319: named in its request
---
# core.headless() and the raw FOREMAN_DRIVE_TASK / FOREMAN_HEADLESS reads still trust the…
## Raw request
> SECURITY: core.headless() and the raw FOREMAN_DRIVE_TASK / FOREMAN_HEADLESS reads still trust the environment: hooks.py (~9656, 9893, 9909, 9944, 6748, 7997, 8604, 2782, 4431, 6019, 7556, 9112, 813, 1149, 1158), core.py:617, keeper.py:345, modelup.py:309, wardhead.py:619; route them through the pilot/run window like _drive_task (found by T-8319 review)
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
- 2026-11-30T05:32:02Z created
## Follow-ups captured
