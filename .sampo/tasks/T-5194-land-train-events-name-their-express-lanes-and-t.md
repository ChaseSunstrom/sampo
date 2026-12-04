---
id: T-5194
type: FEATURE
tier: S
status: planned
priority: normal
scope: [plugin/lib/sampo/train.py, plugin/tests/test_express_ledger.py]
depends_on: [T-5023, T-5004, T-5005, T-5007, T-5097]
source: user
created: 2026-11-19T06:11:41Z
updated: 2026-11-26T01:51:10Z
parent: T-4310
big_key: ledger
big_sig: 51bd75ec
harness_plan: big
batched_in: T-6773
---
# Land train events name their express lanes and the train start
## Raw request
> Child ledger of T-4310 (The express lane): Land train events name their express lanes and the train start
## Interpretation
T-4310's Design, the interfaces this child touches:
- decision: the express rule is one predicate, train.is_express(b) in train.py: type PERFORMANCE or SECURITY, or priority urgent (T-5023); triggers.py exempt holds fields, not a brief, so it keeps the same terms and a test pins it to train.is_express for the discovered and followup sources
- decision: the ledger field and the measures are two children (ledger: train.py; measure: measure.py with its cli.py help) that meet only at the field names below, so neither waits on the other and no child owns more than three files
- interface: train.py _train_times writes express (the ids of the merged lanes train.is_express names) and start (the epoch the train began) on each land_train event; an older event without express names none
- note: in-flight lanes also rewrite these files: T-5007 (train.py and big.py, big children land on the integration branch), T-5010 (big.py, big close), T-5008 (big.py, big review); a child that shares a file names the lane among its dependencies so it is briefed on the merged tree
## Assumptions (confidence)
## Acceptance criteria
- [ ] a train that merges an express lane and an ordinary one writes a land_train event whose express lists only the express id and whose start is the train start; a train of ordinary lanes writes an empty express — verify with `python3 plugin/tests/run.py test_express_ledger`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] train.py _train_times adds express (the merged ids train.is_express names) and start (now minus wall) to the land_train event  <- CURRENT
2. [ ] tests in plugin/tests/test_express_ledger.py
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:11:41Z created
- 2026-11-19T06:19:07Z set depends_on=['T-5023', 'T-5004', 'T-5005', 'T-5007', 'T-5097']
- 2026-11-26T01:51:10Z batched into T-6773
## Follow-ups captured
