---
id: T-5256
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/foldpropose.py, plugin/tests/test_fold_propose.py, docs/map/files-lib-5.md]
depends_on: [T-5253, T-5020, T-5019]
source: user
created: 2026-11-19T06:13:07Z
updated: 2026-11-26T01:51:17Z
parent: T-4325
big_key: f3
big_sig: b34622d7
harness_plan: big
batched_in: T-6787
---
# Fold rule drafts: built, merged, joined or stays for every item no reader ruled on
## Raw request
> Child f3 of T-4325 (The fold): Fold rule drafts: built, merged, joined or stays for every item no reader ruled on
## Interpretation
T-4325's Design, the interfaces this child touches:
- none names its files: read T-4325's Design
## Assumptions (confidence)
## Acceptance criteria
- [ ] sampo fold propose drafts every open unplaced item with no verdict and no reader draft, by rule and no model: built when recall.nearest_done names a done task a tracked line cites (that path:line is the evidence), merged into the older task of a steward_dup duplicate row, joined to the open big task sharing the most distinctive words, else stays, each with its reason and rule; a reader draft is never replaced and a partial steward_dup answer is said — verify with `python3 plugin/tests/run.py test_fold_propose`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] red tests on a temp project with seeded briefs: a done task named in a tracked file, two near duplicate open tasks, a milestone with a matching item, an item with no match, a reader draft left as it was  <- CURRENT
2. [ ] the rule in foldpropose.py over recall.nearest_done, steward_dup.find with the limit and budget every open task needs, and the milestone word overlap; update the row in docs/map/files-lib-5.md
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:13:07Z created
- 2026-11-19T06:19:42Z set depends_on=['T-5253', 'T-5020', 'T-5019']
- 2026-11-26T01:51:17Z batched into T-6787
## Follow-ups captured
