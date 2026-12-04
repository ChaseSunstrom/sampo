---
id: T-5196
type: FEATURE
tier: S
status: planned
priority: normal
scope: [plugin/lib/sampo/big.py, plugin/lib/sampo/cli.py, plugin/tests/test_express_adopt.py]
depends_on: [T-5195, T-4246, T-5023, T-5007, T-5010, T-5008]
source: user
created: 2026-11-19T06:11:41Z
updated: 2026-11-26T01:51:15Z
parent: T-4310
big_key: adopt
big_sig: 7dad1dc4
harness_plan: big
batched_in: T-6784
---
# Big adopt and big fold leave an express item on its own
## Raw request
> Child adopt of T-4310 (The express lane): Big adopt and big fold leave an express item on its own
## Interpretation
T-4310's Design, the interfaces this child touches:
- decision: big.py adopt and fold refuse an express item unless --anyway: inside a big task it lands on big/PARENT (T-5007) and waits for the whole big; the one --anyway flag passes both this refusal and the planned-or-started one of fold, and its help in cli.py says it now serves adopt too
- decision: the ledger field and the measures are two children (ledger: train.py; measure: measure.py with its cli.py help) that meet only at the field names below, so neither waits on the other and no child owns more than three files
- note: in-flight lanes also rewrite these files: T-5007 (train.py and big.py, big children land on the integration branch), T-5010 (big.py, big close), T-5008 (big.py, big review); a child that shares a file names the lane among its dependencies so it is briefed on the merged tree
## Assumptions (confidence)
## Acceptance criteria
- [ ] sampo big adopt and sampo big fold refuse a PERFORMANCE, SECURITY or urgent item with the reason and the way past it, change nothing when they refuse, and take it with --anyway — verify with `python3 plugin/tests/run.py test_express_adopt`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] in big.py _adopt and _fold_refusal refuse an item train.is_express names unless args.anyway, before anything is written, saying it would wait on big/PARENT instead of taking the first train  <- CURRENT
2. [ ] the --anyway help of sampo big in cli.py names adopt as well as fold
3. [ ] tests in plugin/tests/test_express_adopt.py
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:11:41Z created
- 2026-11-19T06:19:08Z set depends_on=['T-5195', 'T-4246', 'T-5023', 'T-5007', 'T-5010', 'T-5008']
- 2026-11-26T01:51:15Z batched into T-6784
## Follow-ups captured
- [ ] FIX: big.py:56 _clash compares two glob scopes only as text (T-4221 intent MEDIUM): plugin/lib/*.py and plugin/lib/sampo/*.py style scopes can overlap with no clash reported; expand both against the tree or test prefix overlap (f-9b8c4c86 followup)
