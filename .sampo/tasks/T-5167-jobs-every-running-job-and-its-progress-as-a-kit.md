---
id: T-5167
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/boardspecs/jobs.py, plugin/tests/test_boardspecs_jobs.py]
depends_on: [T-5164, T-5034, T-5031, T-3736]
source: user
created: 2026-11-19T06:11:25Z
updated: 2026-11-26T01:50:48Z
parent: T-4328
big_key: jobs
big_sig: 04a68c68
harness_plan: big
batched_in: T-6732
---
# Jobs: every running job and its progress as a kit picture
## Raw request
> Child jobs of T-4328 (The live page and the Board): Jobs: every running job and its progress as a kit picture
## Interpretation
T-4328's Design, the interfaces this child touches:
- none names its files: read T-4328's Design
## Assumptions (confidence)
## Acceptance criteria
- [ ] every job row (a sampo verb, a trainer, a hand-registered job with its why) rides the conveyor with done of total or elapsed against typical and its last line, an ended job shows its result while it is kept, 60 jobs stay bounded with a count of the rest, and no jobs draws its reason — verify with `python3 plugin/tests/run.py test_boardspecs_jobs`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] a conveyor spec over the snapshot jobs rows (T-5034 fields, T-5031 registered jobs), tagged by project in All mode  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:11:25Z created
- 2026-11-19T06:18:52Z set depends_on=['T-5164', 'T-5034', 'T-5031', 'T-3736']
- 2026-11-26T01:50:48Z batched into T-6732
## Follow-ups captured
