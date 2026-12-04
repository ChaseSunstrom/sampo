---
id: T-5254
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/foldapply.py, plugin/lib/fmfoldapply.py, plugin/tests/test_fold_apply.py, docs/map/files-lib-6.md]
depends_on: [T-5252, T-5020]
source: user
created: 2026-11-19T06:13:06Z
updated: 2026-11-26T01:51:13Z
parent: T-4325
big_key: f4
big_sig: 3294954c
harness_plan: big
batched_in: T-6780
---
# Fold apply: merged, dropped and built carried out once, nothing lost
## Raw request
> Child f4 of T-4325 (The fold): Fold apply: merged, dropped and built carried out once, nothing lost
## Interpretation
T-4325's Design, the interfaces this child touches:
- none names its files: read T-4325's Design
## Assumptions (confidence)
## Acceptance criteria
- [ ] sampo fold apply gives a merged item's target a step line and closes the item dropped as merged into ID, closes dropped and built items with the reason or the evidence, does nothing for stays, leaves an item whose brief names a lane and a row whose target is closed with the reason, deletes no brief, moves nothing on a rerun and prints one summary of every move and every row left; --dry-run changes nothing — verify with `python3 plugin/tests/run.py test_fold_apply`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] red tests on a temp project: one row each of merged, dropped, built and stays, a refuted built row now stays, a lane-holding item, a closed target, a rerun, --dry-run  <- CURRENT
2. [ ] foldapply.py with cmd_apply over the drop path, log lines on both briefs and fold_apply events, and the summary; a joined row is left and named until the joins land; its shim and its row in docs/map/files-lib-6.md
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:13:06Z created
- 2026-11-19T06:19:42Z set depends_on=['T-5252', 'T-5020']
- 2026-11-26T01:51:13Z batched into T-6780
## Follow-ups captured
