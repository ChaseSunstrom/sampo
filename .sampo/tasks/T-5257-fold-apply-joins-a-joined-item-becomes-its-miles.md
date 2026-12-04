---
id: T-5257
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/foldapply.py, plugin/tests/test_fold_apply.py, docs/map/files-lib-6.md]
depends_on: [T-5254, T-5020, T-4246]
source: user
created: 2026-11-19T06:13:07Z
updated: 2026-11-26T01:51:13Z
parent: T-4325
big_key: f5
big_sig: bd75b2ba
harness_plan: big
batched_in: T-6780
---
# Fold apply joins: a joined item becomes its milestone's folded item or child
## Raw request
> Child f5 of T-4325 (The fold): Fold apply joins: a joined item becomes its milestone's folded item or child
## Interpretation
T-4325's Design, the interfaces this child touches:
- none names its files: read T-4325's Design
## Assumptions (confidence)
## Acceptance criteria
- [ ] sampo fold apply folds a joined captured item with no criteria into its milestone through big fold, adopts a planned, criteria-bearing or lane-holding one through big adopt, leaves a joined row whose target is no open big task with the reason, names in the summary each milestone whose big check now asks for a folds line, and moves nothing on a rerun — verify with `python3 plugin/tests/run.py test_fold_apply`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] red tests on a temp project: a captured and a planned joined item, a captured item with criteria, a lane-holding item, a target that is an M task, a closed milestone, a rerun, --dry-run  <- CURRENT
2. [ ] the joined path in foldapply.py over big.task_fold and big.task_adopt; update the row in docs/map/files-lib-6.md
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:13:07Z created
- 2026-11-19T06:19:42Z set depends_on=['T-5254', 'T-5020', 'T-4246']
- 2026-11-26T01:51:13Z batched into T-6780
## Follow-ups captured
