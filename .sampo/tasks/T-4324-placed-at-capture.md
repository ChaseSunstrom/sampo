---
id: T-4324
type: FEATURE
tier: XL
status: planned
priority: normal
scope: []
depends_on: [T-4323, T-5245, T-5246, T-5247, T-5248, T-5249, T-5250, T-5251]
source: user
created: 2026-11-11T16:55:59Z
updated: 2026-11-26T01:50:46Z
parent: T-4235
inferred_deps: [T-4105, T-4106]
inferred_why: T-4105: named in its request; T-4106: named in its request
big_branch: big/T-4324
big_cut: 8bbc2c773aaad5bc92b7c65a7b1d3967c86ba4cf
batched_in: T-6728
---
# Placed at capture
## Raw request
> Milestone m2 of T-4235 (PROGRAMME 4 Work shaping: one request is one unit of work, sized and run as such): Placed at capture. Outcome: every capture is classified, tiered and placed (a line, a task, a child) at capture time by a local model, with the reason shown (T-4105, T-4106)
## Interpretation
every capture is classified, tiered and placed (a line, a task, a child) at capture time by a local model, with the reason shown (T-4105, T-4106)
This milestone is part of T-4235's Design: its own full plan (Design, Breakdown, Integration) is written when it starts: sampo big plan T-4324.
## Assumptions (confidence)
## Acceptance criteria
- [ ] every capture is classified, tiered and placed (a line, a task, a child) at capture time by a local model, with the reason shown (T-4105, T-4106)
- [ ] an untagged capture takes its type and tier from models.decide (intake-type, intake-tier) when that use is live, the rule answering below the bar or in shadow; a type or tier the user typed always stands
- [ ] place_capture also says child (an open big task whose plan covers the capture) and keeps the model answer it got (choice, probability, backend), in shadow too
- [ ] every capture shows one placement record (type, tier and where, each with backend, probability and reason) in its reply, on the new brief and on its capture event; a child verdict folds the capture into its big task and the reply names it
- [ ] capture-place goes live or back to shadow only by its own score over what happened to past captures (adopted in sampo exam models --loo --adopt), and sampo doctor names each live use with the exam run that made it live
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] write the full plan: sampo big plan T-4324, then sampo big check T-4324  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-11T16:55:59Z created
- 2026-11-18T21:00:15Z slice: T-5011 Capture placement verdict (place.py)
- 2026-11-18T21:00:17Z slice: T-5021 Capture shows placement and joins a small ask
- 2026-11-19T05:15:58Z big plan: skeleton written (Design, Breakdown, Integration)
- 2026-11-19T06:13:02Z big expand: classify=T-5245, child=T-5246, bench=T-5247, bench-live=T-5248, wire-type=T-5249, wire=T-5250, whole=T-5251
- 2026-11-19T06:23:27Z expanded by the milestone planner workflow: classify=T-5245 child=T-5246 bench=T-5247 bench-live=T-5248 wire-type=T-5249 wire=T-5250 whole=T-5251; cross-milestone file clashes ordered T-4336 first (owns the measure registry), then by milestone number. note: deadlock, wire-type wire and whole wait on T-5021, whose inferred dep names T-4324; veto it with sampo relate --drop T-5021 T-4324
- 2026-11-26T01:50:46Z batched into T-6728
## Follow-ups captured
## Design
The finished milestone: every request that enters by sampo capture or sampo intake gets its type, its tier and its place (a line on an open task, a task of its own, or a child of an open big task) at capture time, each from models.decide with the rule as the answer under the bar, so a local model or a live steward head answers once its use is proven live; the reply, the new brief and the capture event carry one placement record with backend, probability and reason, and the capture-place use goes live by its own score over what happened to past captures
relies on: T-5011 (in flight, lane, built and audited) plugin/lib/sampo/place.py place_capture(p, text, type_, scope, backends, timeout) gives where new, join, merge or duplicate with target, reason, backend and probability, from recall.near_tasks candidates and models.decide kind capture-place, the rule under BAR 0.8, a model replacing it only when models.live(p, capture-place); the same lane adds models.own_backends(n) (local and own backends only), which capclass reuses
relies on: T-5021 (planned, builder briefed, no lane yet) cmd_capture calls place_capture for user captures, prints the Placed line with its reason, and a join adds a step on the target with a log line on both briefs; test plugin/tests/test_capture_place.py
relies on: T-4246 (in flight, lane, slice of T-4323) sampo big fold PARENT ITEM: an open item closes as dropped with folded_into, is listed in the Folded section of the parent, and a started or planned item is refused (adopt it instead); the fold is a CLI action (big.task_fold through cli.mutate, which takes the project lock, printing through cli.out), and big.gate_gaps re-checks the Folded section of a big task even after it started
relies on: T-5012 and the plan of T-4315 (the steward): a live steward head answers inside models.decide for intake-type and intake-tier, live under its own use name steward-intake-type or steward-intake-tier; this milestone only asks decide, it never trains or serves a head
interface: capclass.classify(p, text, type_=None, tier=None, backends=None, timeout=8) gives type and tier, each as choice, backend, probability, reason and rule (the rule answer, kept for the shadow row), plus left (the seconds of the deadline still unspent); a type the user tagged or a tier the user passed answers with backend user, probability 1.0 and no model call; else the rule (FEATURE untagged, core.guess_tier of the chosen type) answers, and models.decide(intake-type or intake-tier, text, models.shadow_uses() choices, rule=...) is asked only when models.live(p, use) or models.live(p, steward-use) holds, and replaces the rule only above the bar
interface: place_capture gains the verdict child (target: an open big task) and a field model: the best answer a model gave as choice, probability, backend and cleared, or None; kept in shadow too so the bench can score it
interface: the placement record is type, tier and place, each with its choice (or where and target), backend, probability and reason; written as data.placed on the capture ledger event (task: the new brief, or the target for a join or a fold), as one Placed line on the log of the new brief or target, and shown in the capture reply and its --json
interface: placebench.rows(p) gives (text, rule verdict, model answer, truth, at) per capture event with data.placed; truth from what happened: a capture closed with done_in HOST (sampo task drop --done-in) gives merge when HOST was open at capture and duplicate when it was done, folded_into BIG gives child, a join whose target closed done with the joined step kept gives join, a task closed done on its own gives new; open work, a drop with no host and anything unknown give no row
interface: placebench.score(rows) gives n, rule hits, model hits, model n and the Wilson lower bound; placebench.adopt(p, res, run) writes model-live: capture-place citing that run id (the exam form m, date and time digits) only when the lower bound of the model beats the rule on the same rows over at least models.LIVE_MIN rows, and model-shadow for a live use that no longer does; sampo exam models --loo --adopt calls it with its own run id
interface: the doctor model backends line lists every use whose newest decision row is model-live (capture-place, the shadow uses and steward uses alike), each with the exam run that row cites
decision: a type, tier or tag the user typed is never overridden by any model, and --anyway stands: a merge or duplicate verdict files the capture as its own task and the reply names the task it repeats and how to fold it (merging two open tasks stays with T-4106)
decision: models advise, proof decides: a use answers live only after a model-live decision row citing an exam run; below the bar or in shadow the rule answers, so a placement is never worse than today
decision: a use in shadow costs the capture no model call for type and tier: its row goes to shadow.jsonl for shadow_pass as today; only a live use is asked at capture; the shadow row keeps the rule answer as its path even when a live model answered, so the exam keeps scoring models against the rule
decision: every model call at capture shares one deadline of 8 s: classify spends from it first and place_capture gets only what is left; calls go to local or own backends only, none on a sensitive project, and any failure leaves the rule answer
decision: the classifier runs right after the tag is read and before the near-duplicate check, so _near, place_capture and the tier rule read the classified type
decision: child is offered only for an open big task (big.is_big) whose scope covers a file the capture names or whose title nearly repeats it; a join or merge target that is a big task becomes child; a child verdict folds the capture through the fold of T-4246 after the capture lock is released, its printed output kept out of the reply, and a refused fold files the capture as new with the refusal as its reason
decision: a folded capture holds the gate of its big task (gate_gaps through _fold_gaps) until a block names it or the Folded section answers it, so the reply names the big task and sampo big check BIG as the next step there; nothing folded is lost and nothing is folded unseen
decision: the requests of the user are never folded away silently: the reply names where each went and how to move it
decision: each new module brings its fm shim (plugin/lib/fmNAME.py), its MASTER.md bullet and its docs/map line in the same lane
boundary: T-4315 (the steward) trains and serves heads inside models.decide and owns models.py; this milestone does not edit models.py
boundary: merging two open tasks and retiering at focus and after each step (the rest of T-4106) are not capture time and stay with T-4106 and T-4325 (the fold); rerunning the exam on need is T-4326 (day-time rhythm)
note: the bench truth comes only from what was done with each placement and from its corrections (done_in, folded_into, a moved step), so it leans to the verdict that was applied; a model goes live only when it also gets the corrections right, the conservative reading of proof decides
note: depends_on for the expand stage beyond the after lines: classify T-5011; child T-5011; bench none; bench-live none; wire-type T-5011 and T-5021 (both edit cmd_capture); wire T-5011, T-5021 and T-4246; whole T-5011, T-5021 and T-4246
note: bench-live edits only the exam models --loo --adopt branch of louhi.py and check_model_backends of doctor.py; T-3010 (in a lane) adds about 230 lines elsewhere in louhi.py, so a train may need a rebase there, not a redesign
note: source asks T-4105 and the capture-time half of T-4106 are delivered by this plan and can be adopted or closed against it
## Breakdown
[classify] Capture classifier: type and tier from one models.decide call each, the tag of the user first, the rule under the bar
type: FEATURE
tier: M
files: plugin/lib/sampo/capclass.py, plugin/lib/fmcapclass.py, plugin/tests/test_capclass.py
covers: 2
criterion: classify gives a tagged type and a passed tier with backend user and no model call; the rule (FEATURE, guess_tier of the chosen type) when no backend answers or the use is in shadow; a live use answer above the bar with its backend and probability, asked when intake-type or steward-intake-type is live; the rule answer kept beside a model answer and the unspent deadline returned; the rule again when a backend raises, runs past the deadline or the project is sensitive :: python3 plugin/tests/run.py test_capclass
step: plugin/lib/sampo/capclass.py: classify(p, text, type_, tier, backends, timeout) over models.decide for intake-type then intake-tier with models.shadow_uses() choices, asked only when models.live(p, use) or models.live(p, steward-use), backends from models.own_backends, one shared deadline, a reason per part, the rule answer kept and the time left returned
step: plugin/tests/test_capclass.py: user tag, passed tier, no backend, shadow use, live use and live steward use with a stub backend, raising and slow backends, sensitive project, rule kept, time left

[child] Child placement: place_capture offers an open big task and keeps the model answer it got
type: FEATURE
tier: M
files: plugin/lib/sampo/place.py, plugin/tests/test_place_child.py
covers: 3
criterion: on a planted project with an open HUGE task whose scope covers a file the capture names, place_capture says child with that target and a reason; a closed or non-big task is never a child target; a join or merge target that is big becomes child; the model field holds the model answer in shadow and live and None when no backend answers :: python3 plugin/tests/run.py test_place_child
step: plugin/lib/sampo/place.py: candidates gain child (open big task by big.is_big, scope covering a named file or a near title), a join or merge candidate that is big turns into child, WHERE and RULE_P gain child under BAR, the verdict gains the model field
step: plugin/tests/test_place_child.py: child by scope and by title, closed big task skipped, big join and merge targets, model field in shadow, live and none

[bench] Capture-place bench: what happened to each capture scores the rule and the model, adopt writes the live or shadow row
type: FEATURE
tier: M
files: plugin/lib/sampo/placebench.py, plugin/lib/fmplacebench.py, plugin/tests/test_placebench.py
covers: 5
criterion: on planted capture events and briefs, rows give truth merge or duplicate from done_in (host open or done at capture), child from folded_into, join from a joined step kept on a target closed done, new from a task closed done on its own, and no row for open work or a drop with no host; score gives rule and model hits and the Wilson lower bound on the same rows; adopt writes model-live: capture-place citing the run only when the model lower bound beats the rule over at least LIVE_MIN rows, model-shadow when a live one falls under, and nothing on too few rows :: python3 plugin/tests/run.py test_placebench
step: plugin/lib/sampo/placebench.py: rows(p) from capture events with data.placed and the briefs they name, score(rows), adopt(p, res, run) through models._set_state in the decision-row form models.live reads
step: plugin/tests/test_placebench.py: each truth, open work and hostless drops skipped, a model that beats the rule, one that does not, too few rows, a live use demoted

[bench-live] Capture-place adopt runs in the exam, and the doctor names each live use with its exam run
type: FEATURE
tier: M
files: plugin/lib/sampo/louhi.py, plugin/lib/sampo/doctor.py, plugin/tests/test_placebench_live.py
after: bench
covers: 5
criterion: the exam models --loo --adopt path, run with stub contestants on planted rows, calls placebench.adopt with its own run id and capture-place turns live only through it; the doctor model backends line names every use whose newest decision row is model-live, capture-place and steward uses included, each with the exam run it cites, and none when none is :: python3 plugin/tests/run.py test_placebench_live
step: plugin/lib/sampo/louhi.py: the exam models --loo --adopt branch calls placebench.adopt with the run id of the loo run, beside adopt_models
step: plugin/lib/sampo/doctor.py: check_model_backends lists the live uses from the decision rows (not only models.shadow_uses()), each with the run models.EXAM_RUN finds in its row
step: plugin/tests/test_placebench_live.py: the exam branch with stub contestants, the doctor line with none, one and two live uses

[wire-type] Capture and intake take type and tier from the classifier; a typed type or tier stands
type: FEATURE
tier: M
files: plugin/lib/sampo/cli.py, plugin/tests/test_capture_classified.py
after: classify
covers: 2
criterion: an untagged capture with a stub live backend takes its type and tier from capclass and the reply shows the backend and probability; a tagged one keeps its tag and a passed tier stands; the near-duplicate check reads the classified type; sampo intake tiers each item the same way; the intake-type and intake-tier shadow rows keep the rule answer as path :: python3 plugin/tests/run.py test_capture_classified
step: plugin/lib/sampo/cli.py: cmd_capture calls capclass.classify right after the tag is read and before _near and _create; cmd_intake calls it per item for the tier; _shadow_intake writes the rule answer the classifier kept
step: plugin/tests/test_capture_classified.py: untagged, tagged, passed tier, live stub, near check on the classified type, intake items, shadow path is the rule

[wire] Capture writes the placement record on the reply, the brief and the event; a child verdict folds into its big task
type: FEATURE
tier: M
files: plugin/lib/sampo/cli.py, plugin/tests/test_capture_placement.py
after: wire-type, child
covers: 4
criterion: each capture reply (and its --json), one Placed line on the log of the new brief or target and data.placed on the capture event carry type, tier and where with backend, probability and reason; place_capture gets only the time the classifier left; a child verdict folds the capture into its big task and the reply names the big task and sampo big check; a refused fold files it as new with the refusal as reason; a merge or duplicate verdict keeps the capture as its own task and names the task it repeats :: python3 plugin/tests/run.py test_capture_placement
step: plugin/lib/sampo/cli.py: one placement record from the classifier and the place_capture verdict of T-5021, written to the reply, the log and the capture event; a child verdict folds through big.task_fold after the capture lock is released, its printed output kept out of the reply
step: plugin/tests/test_capture_placement.py: record on reply, log, event and json; shared deadline; child fold; refused fold; merge and duplicate kept with the target named

[whole] Placed at capture end to end, documented
type: FEATURE
tier: S
files: docs/placement.md, plugin/tests/test_placed_at_capture.py
after: wire, bench-live
covers: 1
criterion: on one planted project five captures land as new, join, merge (with --anyway), duplicate and child, each with type, tier, backend, probability and reason on reply, brief and event; with a stub backend made live by placebench.adopt the model answers and its name shows; with the backend down the rule answers; docs/placement.md names every verdict, every record field and how a use goes live :: python3 plugin/tests/run.py test_placed_at_capture
step: plugin/tests/test_placed_at_capture.py: the five placements, a live and a down backend, the docs check
step: docs/placement.md: the verdicts, the placement record, the live rule, how to move a placement
## Integration
criterion: every part of placement works together: the verdict, the reply and join, the classifier, the child verdict, the bench, the exam and doctor, the capture wiring and the end-to-end capture pass in one run :: python3 plugin/tests/run.py test_place test_capture_place test_capclass test_place_child test_placebench test_placebench_live test_capture_classified test_capture_placement test_placed_at_capture
covers: 1
## Children
classify → T-5245  Capture classifier: type and tier from one models.decide ca…  (block 5934ad0d)
child → T-5246  Child placement: place_capture offers an open big task and …  (block 6e68a291)
bench → T-5247  Capture-place bench: what happened to each capture scores t…  (block 02ec4704)
bench-live → T-5248  Capture-place adopt runs in the exam, and the doctor names …  (block 8dc75b5b)
wire-type → T-5249  Capture and intake take type and tier from the classifier; …  (block c2ada1f1)
wire → T-5250  Capture writes the placement record on the reply, the brief…  (block f77a2b7d)
whole → T-5251  Placed at capture end to end, documented  (block 40046bea)
