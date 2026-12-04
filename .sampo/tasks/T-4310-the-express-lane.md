---
id: T-4310
type: FEATURE
tier: XL
status: planned
priority: normal
scope: []
depends_on: [T-4307, T-5192, T-5193, T-5194, T-5195, T-5196]
source: user
created: 2026-11-11T16:55:57Z
updated: 2026-11-26T01:50:47Z
parent: T-4232
big_branch: big/T-4310
big_cut: ce7825e6ef0e45d0ac7f477992906fa5c9797beb
batched_in: T-6729
---
# The express lane
## Raw request
> Milestone m6 of T-4232 (PROGRAMME 1 Fast path: a change takes effect in minutes, at a tenth of the CPU): The express lane. Outcome: a performance or safety fix takes the first train by rule and is live before the batch it was found in closes
## Interpretation
a performance or safety fix takes the first train by rule and is live before the batch it was found in closes
This milestone is part of T-4232's Design: its own full plan (Design, Breakdown, Integration) is written when it starts: sampo big plan T-4310.
## Assumptions (confidence)
## Acceptance criteria
- [ ] a performance or safety fix takes the first train by rule and is live before the batch it was found in closes
- [ ] an accepted express lane (PERFORMANCE, SECURITY or urgent) trains next and alone from the land queue, and is briefed past the unmerged-lane cap
- [ ] a discovered performance or security fix stays its own task: the capture fold never folds, appends or holds it, and big adopt and big fold refuse it without --anyway
- [ ] the drive offers a planned express task before other side work and names a builder lane for it while the unmerged cap is reached
- [ ] sampo measure express-to-live and express-behind read the express lanes from the land_train ledger events, which name them
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] write the full plan: sampo big plan T-4310, then sampo big check T-4310  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-11T16:55:57Z created
- 2026-11-18T21:00:18Z slice: T-5023 express train order and batch of one
- 2026-11-18T21:00:19Z slice: T-5024 express briefed past the unmerged cap
- 2026-11-19T05:04:37Z big plan: skeleton written (Design, Breakdown, Integration)
- 2026-11-19T06:11:41Z big expand: fold=T-5192, drive=T-5193, ledger=T-5194, measure=T-5195, adopt=T-5196
- 2026-11-19T06:22:55Z expanded by the milestone planner workflow: fold=T-5192 drive=T-5193 ledger=T-5194 measure=T-5195 adopt=T-5196; cross-milestone file clashes ordered T-4336 first (owns the measure registry), then by milestone number. note: deadlock, drive waits on T-5024, whose inferred dep names T-4310; veto it with sampo relate --drop T-5024 T-4310
- 2026-11-26T01:50:47Z batched into T-6729
## Follow-ups captured
## Design
outcome: a performance or safety fix is express: found, it stays its own task; built, it is briefed past the unmerged cap; accepted, it takes the next train alone; merged on the build branch, it is live while the lanes queued with it are still landing
decision: the express rule is one predicate, train.is_express(b) in train.py: type PERFORMANCE or SECURITY, or priority urgent (T-5023); triggers.py exempt holds fields, not a brief, so it keeps the same terms and a test pins it to train.is_express for the discovered and followup sources
decision: express never skips a gate: it changes order and batch size only; origin still receives only heads the full suite passed (T-4232)
decision: the batch it was found in is the land queue waiting when the lane was accepted; taking the first train means no ordinary train that started after its accept merged before it
decision: big.py adopt and fold refuse an express item unless --anyway: inside a big task it lands on big/PARENT (T-5007) and waits for the whole big; the one --anyway flag passes both this refusal and the planned-or-started one of fold, and its help in cli.py says it now serves adopt too
decision: hooks.py offers a planned express task before other side work, and lanes_free counts a lane free for it past the unmerged cap exactly where lane brief takes it (T-5024); the builders cap, economy and host strain still hold
decision: express-behind needs each train start, so the land_train event records it (now minus the train wall time, at _train_times); at minus seconds would misplace it once T-5004 makes at the moment of the fast-forward
decision: the ledger field and the measures are two children (ledger: train.py; measure: measure.py with its cli.py help) that meet only at the field names below, so neither waits on the other and no child owns more than three files
interface: train.py _train_times writes express (the ids of the merged lanes train.is_express names) and start (the epoch the train began) on each land_train event; an older event without express names none
interface: measure.py MEASURES gains express-to-live (median minutes from accept to the merge, express lanes only) and express-behind (seconds an express lane waited behind ordinary trains, ones holding no express lane, that started after its accept and merged before its own train started), and a measure may name its statistic: express-behind is held at its maximum, the rest at the median; sampo measure --help names both and the statistic each is held at
relies on: T-5023 (express lanes in the first queue train next and alone, in a lane), T-5024 (express lanes briefed past the unmerged cap, planned), T-5004 (lane_live and the merge time on land_train, in a lane), T-5005 (sampo measure and its MEASURES registry, in a lane), T-4246 (big adopt and big fold, in a lane)
note: in-flight lanes also rewrite these files: T-5007 (train.py and big.py, big children land on the integration branch), T-5010 (big.py, big close), T-5008 (big.py, big review); a child that shares a file names the lane among its dependencies so it is briefed on the merged tree
note: T-4303 (captured) is an accepted lane forgotten when the land restarts on new code; an express lane must survive a restart too, so adopt T-4303 once planned rather than re-plan it here
## Breakdown
[fold] A discovered performance fix is never folded, appended or held
type: FEATURE
tier: S
files: plugin/lib/sampo/triggers.py, plugin/tests/test_express_fold.py
covers: 3
criterion: a discovered PERFORMANCE capture naming a file in an open task scope is filed as its own task, never held past the allowance, and for the discovered and followup sources triggers.exempt equals train.is_express for every type and priority :: python3 plugin/tests/run.py test_express_fold
step: triggers.exempt returns True for type PERFORMANCE as it does for SECURITY and urgent; its docstring and the fold docstring name the express rule
step: tests in plugin/tests/test_express_fold.py: the append the fold would make, the hold past the allowance, the agreement with train.is_express

[adopt] Big adopt and big fold leave an express item on its own
type: FEATURE
tier: S
files: plugin/lib/sampo/big.py, plugin/lib/sampo/cli.py, plugin/tests/test_express_adopt.py
after: measure
covers: 3
criterion: sampo big adopt and sampo big fold refuse a PERFORMANCE, SECURITY or urgent item with the reason and the way past it, change nothing when they refuse, and take it with --anyway :: python3 plugin/tests/run.py test_express_adopt
step: in big.py _adopt and _fold_refusal refuse an item train.is_express names unless args.anyway, before anything is written, saying it would wait on big/PARENT instead of taking the first train
step: the --anyway help of sampo big in cli.py names adopt as well as fold
step: tests in plugin/tests/test_express_adopt.py

[drive] The drive starts express work first, past the unmerged cap
type: FEATURE
tier: S
files: plugin/lib/sampo/hooks.py, plugin/tests/test_express_drive.py
covers: 4
criterion: with the unmerged cap reached the drive offers a planned S PERFORMANCE task ahead of an earlier ordinary one and tells it sampo lane brief, while an ordinary task still gets no lane :: python3 plugin/tests/run.py test_express_drive
step: hooks.py lanes_free takes an optional candidate and skips the unmerged cap for an express one (the builders cap, economy and host strain still hold); _side_work tries express candidates first, in queue order, and judges each with its own lanes_free; the _start_how call in the drive passes the offer
step: tests in plugin/tests/test_express_drive.py, built like test_drive_side.py

[ledger] Land train events name their express lanes and the train start
type: FEATURE
tier: S
files: plugin/lib/sampo/train.py, plugin/tests/test_express_ledger.py
covers: 5
criterion: a train that merges an express lane and an ordinary one writes a land_train event whose express lists only the express id and whose start is the train start; a train of ordinary lanes writes an empty express :: python3 plugin/tests/run.py test_express_ledger
step: train.py _train_times adds express (the merged ids train.is_express names) and start (now minus wall) to the land_train event
step: tests in plugin/tests/test_express_ledger.py

[measure] Express measures read from the land ledger
type: FEATURE
tier: M
files: plugin/lib/sampo/measure.py, plugin/lib/sampo/cli.py, plugin/tests/test_express_measure.py
covers: 5
criterion: from land_train events that name their express lanes, sampo measure express-to-live prints their median, express-behind is held at its maximum and exits 1 when an express lane waited behind an ordinary train started after its accept, and an event without express counts no lane :: python3 plugin/tests/run.py test_express_measure
step: measure.py registers express-to-live and express-behind and lets a measure name its statistic (max for express-behind, median by default), the printed line naming it
step: the sampo measure help in cli.py names the two measures and says a bound holds the statistic of the measure
step: tests in plugin/tests/test_express_measure.py on synthetic land_train events
## Integration
criterion: the express pieces hold together on the merged tree: first-queue order, brief cap, fold, adopt, drive, ledger and measures :: python3 plugin/tests/run.py test_express_lane test_express_brief test_express_fold test_express_adopt test_express_drive test_express_ledger test_express_measure
criterion: over the last week no express lane waited behind an ordinary train that started after its accept :: sampo measure express-behind --max 0 --window 7
covers: 1, 2
## Children
fold → T-5192  A discovered performance fix is never folded, appended or h…  (block b9ff40f2)
drive → T-5193  The drive starts express work first, past the unmerged cap  (block 14c8ed46)
ledger → T-5194  Land train events name their express lanes and the train st…  (block 51bd75ec)
measure → T-5195  Express measures read from the land ledger  (block c1741fcc)
adopt → T-5196  Big adopt and big fold leave an express item on its own  (block 7dad1dc4)
