---
id: T-5195
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/measure.py, plugin/lib/sampo/cli.py, plugin/tests/test_express_measure.py]
depends_on: [T-5005, T-5104, T-5323]
source: user
created: 2026-11-19T06:11:41Z
updated: 2026-12-02T16:56:01Z
parent: T-4310
big_key: measure
big_sig: c1741fcc
harness_plan: big
batched_in: T-6784
---
# Express measures read from the land ledger
## Raw request
> Child measure of T-4310 (The express lane): Express measures read from the land ledger
## Interpretation
T-4310's Design, the interfaces this child touches:
- decision: big.py adopt and fold refuse an express item unless --anyway: inside a big task it lands on big/PARENT (T-5007) and waits for the whole big; the one --anyway flag passes both this refusal and the planned-or-started one of fold, and its help in cli.py says it now serves adopt too
- decision: the ledger field and the measures are two children (ledger: train.py; measure: measure.py with its cli.py help) that meet only at the field names below, so neither waits on the other and no child owns more than three files
- interface: measure.py MEASURES gains express-to-live (median minutes from accept to the merge, express lanes only) and express-behind (seconds an express lane waited behind ordinary trains, ones holding no express lane, that started after its accept and merged before its own train started), and a measure may name its statistic: express-behind is held at its maximum, the rest at the median; sampo measure --help names both and the statistic each is held at
## Assumptions (confidence)
## Acceptance criteria
- [ ] from land_train events that name their express lanes, sampo measure express-to-live prints their median, express-behind is held at its maximum and exits 1 when an express lane waited behind an ordinary train started after its accept, and an event without express counts no lane — verify with `python3 plugin/tests/run.py test_express_measure`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] measure.py registers express-to-live and express-behind and lets a measure name its statistic (max for express-behind, median by default), the printed line naming it  <- CURRENT
2. [ ] the sampo measure help in cli.py names the two measures and says a bound holds the statistic of the measure
3. [ ] tests in plugin/tests/test_express_measure.py on synthetic land_train events
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:11:41Z created
- 2026-11-19T06:19:07Z set depends_on=['T-5005', 'T-5104', 'T-5323']
- 2026-11-26T01:51:15Z batched into T-6784
## Follow-ups captured
- [ ] FEATURE: cli.py:9825 `_self_docs_affected` reads `p.root` with no tree; check whether a lane's affected path reads main's docs (f-d7818e6b discovered)
