---
id: T-5253
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/foldpropose.py, plugin/lib/fmfoldpropose.py, plugin/tests/test_fold_propose.py, docs/map/files-lib-5.md]
depends_on: [T-5252, T-5020]
source: user
created: 2026-11-19T06:13:06Z
updated: 2026-11-26T01:51:17Z
parent: T-4325
big_key: f2
big_sig: 9726a420
harness_plan: big
batched_in: T-6787
---
# Fold proposals: a reader file imported, drafts accepted in bulk
## Raw request
> Child f2 of T-4325 (The fold): Fold proposals: a reader file imported, drafts accepted in bulk
## Interpretation
T-4325's Design, the interfaces this child touches:
- none names its files: read T-4325's Design
## Assumptions (confidence)
## Acceptance criteria
- [ ] sampo fold propose --from FILE imports reader rows into fold-proposals.json with their source, a P4.m3 to resolving to its milestone and a built row taking the tracked path:line that names its done task, refuses a malformed row by its line number, never proposes over a set verdict and writes a fold_propose event; accept with ids or --only VERDICT promotes drafts through set_verdicts, reports each refusal and keeps a refused draft — verify with `python3 plugin/tests/run.py test_fold_propose`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] red tests on a temp project with seeded briefs: a reader jsonl with a P4.m3 to, bare ids, a built_by with and without a tracked line naming it, a malformed line, an item already set; accept --only built, a refused draft kept  <- CURRENT
2. [ ] foldpropose.py with the import, the evidence finder, fold-proposals.json under the lock, cmd_propose and cmd_accept; its shim and its row in docs/map/files-lib-5.md
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:13:06Z created
- 2026-11-19T06:19:41Z set depends_on=['T-5252', 'T-5020']
- 2026-11-26T01:51:17Z batched into T-6787
## Follow-ups captured
