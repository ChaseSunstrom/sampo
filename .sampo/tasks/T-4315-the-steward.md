---
id: T-4315
type: FEATURE
tier: HUGE
status: planned
priority: normal
scope: []
depends_on: [T-4314, T-5120, T-5121, T-5122, T-5123, T-5124, T-5125, T-5126, T-5127, T-5128, T-5129, T-5130]
source: user
created: 2026-11-11T16:55:58Z
updated: 2026-11-26T01:50:47Z
parent: T-4233
big_branch: big/T-4315
big_cut: fdf50b3b0d21fdb1db6d19c8e42cf4a5f22654ba
batched_in: T-6730
---
# The steward
## Raw request
> Milestone m3 of T-4233 (PROGRAMME 2 Local minds: small local models finish real tasks alone (the AI architecture)): The steward. Outcome: Sampo's own tiny models (milliseconds, CPU) classify, tier, fold, dedupe, triage, pick the gate and watch the event stream for stalls; trained here; a new project works at once
## Interpretation
Sampo's own tiny models (milliseconds, CPU) classify, tier, fold, dedupe, triage, pick the gate and watch the event stream for stalls; trained here; a new project works at once
This milestone is part of T-4233's Design: its own full plan (Design, Breakdown, Integration) is written when it starts: sampo big plan T-4315.
## Assumptions (confidence)
## Acceptance criteria
- [ ] Sampo own tiny models (milliseconds, CPU) classify, tier, fold, dedupe, triage, pick the gate and watch the event stream for stalls; trained here; a new project works at once
- [ ] every learned steward decision answers in milliseconds on the CPU with no model call, from one shared hashed feature step and one abstaining head kit
- [ ] training rows come from what happened: type as closed, tier from the size that shipped (not the guessed tag), triage from finder outcomes, the gate from audits that found fixes, dedupe from tasks dropped as duplicates
- [ ] triage: each lead sampo find --rank lists gets real or noise from the triage head, recorded beside the finder-precision rule
- [ ] pick the gate: the gate head adds a review lens the rules missed when the history says that lens pays off, and never removes a lens the floor requires
- [ ] a new project works at once: with no finished tasks it answers from a shared model trained over every non-sensitive project on this machine, then the priors; its own rows take over as they come
- [ ] trained here with no clock: every head retrains itself after enough new closes, bounded, in the background
- [ ] live only when measured: each head is scored held out (time split, leave-one-project-out, cold start) against the rule it replaces, and answers live in models.decide only when it wins and a decision row cites that exam; otherwise its guess rides in the shadow rows
- [ ] seen: sampo steward status shows every head (rows, held-out score against the rule, live or shadow, median ms), and sampo measure reads steward-ms and steward-heldout
- [ ] docs/steward.md names every steward verb, decision and measure
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] write the full plan: sampo big plan T-4315, then sampo big check T-4315  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-11T16:55:58Z created
- 2026-11-18T21:00:25Z slice: T-5012 Steward core classifier
- 2026-11-18T21:00:32Z slice: T-5015 Steward stall watch
- 2026-11-18T21:00:42Z slice: T-5019 Steward dedupe and fold
- 2026-11-19T05:04:34Z big plan: skeleton written (Design, Breakdown, Integration)
- 2026-11-19T06:10:47Z big expand: head=T-5120, labels=T-5121, triage=T-5122, gate=T-5123, base=T-5124, retrain=T-5125, exam=T-5126, decide=T-5127, status=T-5128, measure=T-5129, whole=T-5130
- 2026-11-19T06:22:33Z expanded by the milestone planner workflow: head=T-5120 labels=T-5121 triage=T-5122 gate=T-5123 base=T-5124 retrain=T-5125 exam=T-5126 decide=T-5127 status=T-5128 measure=T-5129 whole=T-5130; cross-milestone file clashes ordered T-4336 first (owns the measure registry), then by milestone number
- 2026-11-26T01:50:47Z batched into T-6730
## Follow-ups captured
## Design
The finished steward: tiny pure-Python models, one per decision that is not writing code, each answering in milliseconds on the CPU, trained on this machine from Sampo history, served at once on a new project from a shared model and priors, live only where a held-out exam shows it beats the rule it replaces, and seen in one status verb and two measures.
relies on: T-5012 (in flight, lane) steward core: plugin/lib/sampo/steward.py classify and train for type and tier, features(title, raw) over 4096 crc32 buckets, _bayes, subs() and the sampo steward verb that runs steward_SUB.run(p, args) for any other sub, weights in the project state research/models/steward.json
relies on: T-5015 (in flight, lane) stall watch: plugin/lib/sampo/steward_stall.py, stalled(p, args) rows from per-kind median and MAD gaps over events.jsonl and the ledger, defaults on an empty history
relies on: T-5019 (in flight, lane) dedupe and fold: plugin/lib/sampo/steward_dup.py, find(briefs), vectors, similar and run(p, args) over a hashed word and bigram TF-IDF cosine, DUP 0.8 duplicate, FOLD 0.45 foldable
relies on: T-5005 (in flight, lane, slice of T-4307) sampo measure: plugin/lib/sampo/measure.py, MEASURES registry of (events, since) -> values; today read() asks the ledger for land_train and ship_done only and cmd_measure prints minutes with --max and --min in minutes
relies on: T-4314 (this milestone's depends_on) its child c3 gives measures their own unit in plugin/lib/sampo/measure.py; the measure child reuses that unit field when it has landed and adds it when not, plus the event kinds each measure reads
reuses, not rebuilt: T-2976 (done) the leave-one-project-out bench in plugin/lib/sampo/louhi.py: loo_models(p, rows, contestants) with a per-row path baseline, _gate (bootstrap lower bound over held-out projects, no project worse) and m-run ids that models.EXAM_RUN matches; steward_exam.py enters the steward heads as contestants of that bench (T-4109 asks for exactly this) instead of writing a second exam
reuses, not rebuilt: T-2970 (done) plugin/lib/sampo/jeffexport.py tier_of maps a file count to S, M or L and _rows_of labels intake-type from the user tag; steward_labels.py applies tier_of to the changed count task_done logs (cli.py task done: changed and planned), the scope count when no close row has it, the tag last
reuses, not rebuilt: plugin/lib/sampo/cost.py yields (the _HIT, _FP and _CLEAN reading of audit ledger events) labels audit-LENS, and plugin/lib/sampo/find.py precision (done and not reverted is real, dropped is noise) labels lead-triage, so a label never disagrees with the report beside it
interface: steward_head.train(rows, classes) -> model; predict(model, text, bar) -> {choice, p, probs, ms} or None under the bar; evaluate(rows) -> held-out {model, rule}; save and load under the project state research/models/steward/USE.json; HEADS maps a use to its classes and its labels reader; features come from steward.features (one shared feature step)
interface: steward_labels.rows(p, use) -> [(text, label, at, project)] for intake-type, intake-tier, dedupe, lead-triage and audit-LENS; type as closed, tier from the shipped size as above
interface: steward_base: shared weights per head in the machine Sampo state dir (c.state_dir), never in a repo; lake.py gives projects() (the sensitive and opt-out filter collect uses today) so steward_base reads steward_labels.rows only for kept projects; blend: project head share n/(n+K), shared head the rest, priors when neither exists
interface: steward_exam.run(p, args) builds rows per use with the rule answer as each row path, runs louhi.loo_models with a steward contestant plus a time-split arm and a cold-start arm, writes bench rows with backend steward and one steward_exam ledger event {use: {heldout, rule, loo, cold, p50_ms}}; --adopt writes the model-live decision row for steward-USE through models._set_state citing the m-run id
interface: models.decide asks the live steward head for its kind first, then the caller rule, then backends as today; models.shadow rows gain a steward field {choice, p, ms}
interface: steward_gate.pick(p, brief, files, diff) -> lenses to add, with the why; audit prep in cli.py calls it
decision: no numpy, no model call, weights bounded by the hashing buckets; a test bounds each head p50 under 5 ms scaled by the box cpu_scale
decision: a head's live state is its own use name steward-USE (models.live(p, steward-intake-type) and so on; the name pattern there takes hyphens): a Jeff or backend adoption of intake-type never turns the steward on, and the steward's adoption never turns on a backend; live also needs its own held-out score above the rule, else it runs in shadow and changes nothing
decision: the gate head may add a lens or order lenses, never remove one that REQUIRED_AUDITS, core.sensitive or ui_paths requires: a misroute costs one extra review, never a missed gate
decision: no clock schedules: retraining starts at a close once K (default 20) new finished tasks exist since the last train, detached at nice 19 and bounded; a close below K pays a count only
decision: every steward_X.py defines run(p, args), because steward.subs() lists each such file as a sub and the verb refuses one without run: head lists HEADS, labels counts rows per label, triage judges one lead text, gate shows the pick for a task id, base trains or shows the shared weights, retrain shows the count since the last train
decision: each new module brings its fm shim (plugin/lib/fmsteward_X.py) and its MASTER.md and docs/map/files-lib-4.md bullet in the same lane
boundary: T-4105 (captured, urgent) wires capture type, tier and placement through models.decide; no capture calls decide for intake-type or intake-tier today (cli.py _shadow_intake only writes shadow rows), so a live steward head reaches captures through T-4105, while this milestone proves the decide step itself in test_steward_decide
boundary: T-4127 part 2 (retrain the small heads after about 20 new labels at nice 19) is this milestone's retrain child, as T-4326's Design records; T-4326 carries parts 3 and 4
boundary: T-4324 (T-5011 place.py, T-5021) places captures through models.decide kind capture-place and may read steward_dup; the steward answers inside decide, place.py stays theirs
boundary: T-4320 (Nothing sits) acts on stalls and reads steward_stall.stalled; the steward only detects
boundary: T-4325 (The fold) owns the fold page; T-4309 owns test selection by reach; the steward gate picks review lenses, not tests
note: source ask T-4109 (the steward) is covered by this plan and can be closed against it; T-4117's every-project-at-once half is the base child, its half about training on another machine's session data is not (the shared model reads this machine's projects only)
## Breakdown
[head] Steward head kit: one shared feature step and an abstaining head for any decision
type: FEATURE
tier: M
files: plugin/lib/sampo/steward_head.py, plugin/lib/fmsteward_head.py, plugin/tests/test_steward_head.py
covers: 2
criterion: a head trained on planted text and label rows beats the majority rule on held-out rows, abstains under its bar, round-trips its weights, and answers under 5 ms p50 scaled by cpu_scale :: python3 plugin/tests/run.py test_steward_head
step: plugin/lib/sampo/steward_head.py: train(rows, classes), predict(model, text, bar), evaluate(rows) time split against the majority rule, save and load under research/models/steward/USE.json, the HEADS registry, run(p, args) listing HEADS; features and the smoothed naive Bayes come from steward.features and steward._bayes
step: plugin/tests/test_steward_head.py: planted rows, abstain bar, weight round trip, empty rows, millisecond bound

[labels] Steward labels: training rows for every decision from what actually happened
type: FEATURE
tier: M
files: plugin/lib/sampo/steward_labels.py, plugin/lib/fmsteward_labels.py, plugin/tests/test_steward_labels.py
covers: 3
criterion: on a planted project rows(p, use) gives type as closed, tier from the shipped size in task_done (the changed count through jeffexport.tier_of) not the tag, lead-triage real for a done finder task and noise for a dropped or reverted one, audit-LENS paid off when the audit result reads as a hit by the cost.yields rule, dedupe same for a task dropped or done-in as a duplicate of another; every row carries its time for a time split :: python3 plugin/tests/run.py test_steward_labels
step: plugin/lib/sampo/steward_labels.py: one reader per use over briefs, the ledger (task_done, task_drop, task_done_in, audit events) and outcomes.outcomes, reusing jeffexport.tier_of, the cost.yields hit rule and the find.precision fate rule, bounded reads, and run(p, args) printing rows per use and label
step: plugin/tests/test_steward_labels.py: a planted ledger and briefs per use, missing sizes fall back to the scope count then the tag, empty project gives no rows

[triage] Steward triage: the lead head says real or noise for each ranked find lead
type: FEATURE
tier: M
files: plugin/lib/sampo/steward_triage.py, plugin/lib/fmsteward_triage.py, plugin/lib/sampo/find.py, plugin/tests/test_steward_triage.py
after: head, labels
covers: 4
criterion: trained on planted finder outcomes the triage head separates real leads from noise better than the finder-precision rule on held-out rows, and sampo find --rank records its answer in the lead-triage shadow row without dropping or hiding any lead while in shadow; live (steward-lead-triage), a noise call over the bar holds the lead back and lists it last as a muted finder's, never drops it :: python3 plugin/tests/run.py test_steward_triage
step: plugin/lib/sampo/steward_triage.py: the lead-triage head over the lead text (kind, file, symbol, says), trained from steward_labels; judge(p, lead) -> real or noise with p; run(p, args) judges one lead text
step: plugin/lib/sampo/find.py: the rank pass beside models.shadow lead-triage asks steward_triage.judge; holds a lead only when models.live(p, steward-lead-triage)

[gate] Steward gate pick: the gate head adds a review lens the rules miss, never removes one
type: FEATURE
tier: M
files: plugin/lib/sampo/steward_gate.py, plugin/lib/fmsteward_gate.py, plugin/lib/sampo/cli.py, plugin/tests/test_steward_gate.py
after: head, labels
covers: 5
criterion: with a planted audit history where adversary kept finding fixes on S tasks in one module, a live gate head makes sampo audit prep for a new S task there list adversary with its why; in shadow it only records the pick; a lens the floor requires is never removed; with no history the lens list equals the rules :: python3 plugin/tests/run.py test_steward_gate
step: plugin/lib/sampo/steward_gate.py: one audit-LENS head per lens over task text, type, tier and changed paths; pick(p, brief, files, diff) -> lenses to add with the why, live per lens through models.live(p, steward-audit-LENS); run(p, args) shows the pick for a task id
step: plugin/lib/sampo/cli.py: audit prep (the lenses line beside c.sensitive and c.ui_paths) unions the live pick in, after the rules, never removing one

[base] Steward shared model: a new project answers at once from every project on this machine
type: FEATURE
tier: M
files: plugin/lib/sampo/steward_base.py, plugin/lib/fmsteward_base.py, plugin/lib/sampo/steward.py, plugin/lib/sampo/lake.py, plugin/tests/test_steward_base.py
after: head, labels
covers: 6
criterion: sampo steward train --shared trains each head over the projects lake.projects() keeps into the machine state dir and never a repo; a project with no finished tasks classifies from the shared model, one with history leans on its own rows by share n/(n+K); a sensitive or opted-out project rows never enter the shared weights :: python3 plugin/tests/run.py test_steward_base
step: plugin/lib/sampo/lake.py: projects(projects=None) returns the kept projects (the sensitive and lake_optout filter collect runs today), and collect uses it, its rows unchanged
step: plugin/lib/sampo/steward_base.py: steward_labels.rows over lake.projects() to per-head shared weights, the blend order project then shared then priors, load bounded and cached per process, run(p, args) trains or shows the shared weights
step: plugin/lib/sampo/steward.py: classify blends the shared model between the project model and the priors; train --shared calls steward_base

[retrain] Steward trains itself at the close: every head after K new finished tasks, no clock
type: FEATURE
tier: M
files: plugin/lib/sampo/steward_retrain.py, plugin/lib/fmsteward_retrain.py, plugin/lib/sampo/steward.py, plugin/lib/sampo/cli.py, plugin/tests/test_steward_retrain.py
after: gate, base
covers: 7
criterion: closing the Kth task (default 20) since the last train starts one detached train of every registered head at nice 19 under a time bound and logs a steward_train ledger event; a close below K costs only a count; sampo steward train trains every head, not only type and tier; a second close during a running train starts none :: python3 plugin/tests/run.py test_steward_retrain
step: plugin/lib/sampo/steward_retrain.py: train_all(p) over steward.train and each HEADS head, due(p) from the last steward_train event, a lock so one train runs at a time, maybe(p) at the close, run(p, args) shows the count since the last train
step: plugin/lib/sampo/cli.py: the task done path calls steward_retrain.maybe(p) after the close is recorded, never failing the close; plugin/lib/sampo/steward.py cmd_train calls train_all

[exam] Steward exam: each head scored held out against the rule it replaces on the existing model bench, live only when it wins
type: FEATURE
tier: M
files: plugin/lib/sampo/steward_exam.py, plugin/lib/fmsteward_exam.py, plugin/lib/sampo/louhi.py, plugin/tests/test_steward_exam.py
after: head, labels, base
covers: 8
criterion: sampo steward exam scores every head through louhi.loo_models (a steward contestant, each row path the rule it replaces) plus a time-split arm and a cold-start arm (a held-out project first 20 tasks), writes bench rows with backend steward and a steward_exam ledger event with held-out score, rule score and p50 ms per head, and --adopt writes a model-live decision row for steward-USE citing the m-run id (models.live then holds) only for a head that louhi._gate adopts and that beats its rule on the time split; a losing head gets none :: python3 plugin/tests/run.py test_steward_exam
step: plugin/lib/sampo/louhi.py: loo_models takes the uses and the label key per use (defaults BENCH_USES and type or tier, today's callers unchanged)
step: plugin/lib/sampo/steward_exam.py: rows from steward_labels over lake.projects() with the rule per use as path (core.guess_tier, the steward keyword priors, find.precision, the lens floor), the time-split and cold-start arms, run(p, args) with --adopt through models._set_state
step: plugin/tests/test_steward_exam.py: planted lake with a head that wins and one that loses; only the winner gets a decision row and models.live holds for it alone

[decide] Steward inside decide: a live head answers before any model, shadow rows carry its guess
type: FEATURE
tier: M
files: plugin/lib/sampo/models.py, plugin/tests/test_steward_decide.py
after: head, triage, gate, exam
covers: 8
criterion: for intake-type, intake-tier, dedupe and lead-triage, models.decide asks the steward head first when models.live(p, steward-KIND) holds and answers with backend steward and no model call when it clears the bar; a head in shadow, under the bar or with broken weights falls through to the rule and backends unchanged; a backend adoption of intake-type alone never makes the steward answer; every models.shadow row carries the steward choice, p and ms :: python3 plugin/tests/run.py test_steward_decide
step: plugin/lib/sampo/models.py: a steward step in decide (dedupe answered by the steward_dup cosine on the pair) and a steward field in shadow, both failure-safe
step: plugin/tests/test_steward_decide.py: live head answers, shadow head falls through, live intake-type for a backend only falls through, broken weights fall through, ms recorded

[status] sampo steward status: every head, its rows, held-out score, live or shadow, median ms
type: FEATURE
tier: S
files: plugin/lib/sampo/steward_status.py, plugin/lib/fmsteward_status.py, plugin/tests/test_steward_status.py
after: base, exam
covers: 9
criterion: sampo steward status lists type, tier, dedupe, triage, gate and stall with rows trained, held-out score against the rule, live or shadow (models.live of steward-USE), last train and p50 ms, also as --json, and says priors only on a project with no history :: python3 plugin/tests/run.py test_steward_status
step: plugin/lib/sampo/steward_status.py: run(p, args) reads the weights files, the last steward_exam and steward_train events and models.live per steward-USE

[measure] Steward measures: sampo measure steward-ms and steward-heldout
type: FEATURE
tier: M
files: plugin/lib/sampo/measure.py, plugin/tests/test_steward_measure.py
after: exam
covers: 9
criterion: sampo measure steward-ms --max 5 exits 1 on planted steward_exam events whose slowest head p50 is 8 ms and 0 at 2 ms, printing ms not minutes; steward-heldout --min reads the lowest head held-out score the same way; both are in MEASURES and accept-to-live still prints minutes :: python3 plugin/tests/run.py test_steward_measure
step: plugin/lib/sampo/measure.py: each MEASURES entry names the ledger kinds it reads and its unit (the unit field T-4314 c3 adds, or added here if it has not landed); read() asks the ledger for those kinds; cmd_measure prints and bounds in the entry unit; two functions over steward_exam events
step: plugin/tests/test_steward_measure.py: planted events over and under each bound, an empty window, the minute measures unchanged

[whole] Steward docs and the whole-steward test
type: FEATURE
tier: M
files: docs/steward.md, plugin/tests/test_steward_whole.py
after: triage, retrain, decide, status, measure
covers: 10
criterion: docs/steward.md names every steward sub, head and measure (checked against steward.subs(), HEADS and MEASURES), and on a planted project train, exam, decide, audit prep, find --rank and status work end to end with each head under its ms bound :: python3 plugin/tests/run.py test_steward_whole
step: docs/steward.md: what each head decides, its labels, how it trains, cold start, how a head goes live, the verbs and measures
step: plugin/tests/test_steward_whole.py: one planted project through every head and the docs inventory check
## Integration
criterion: every steward organ works together on one project: the core, stall watch, dedupe and fold, head kit, labels, triage, gate, shared model, retrain, exam, decide, status, measures and the whole test pass :: python3 plugin/tests/run.py test_steward test_steward_stall test_steward_dup test_steward_head test_steward_labels test_steward_triage test_steward_gate test_steward_base test_steward_retrain test_steward_exam test_steward_decide test_steward_status test_steward_measure test_steward_whole
covers: 1
## Children
head → T-5120  Steward head kit: one shared feature step and an abstaining…  (block 4d479c11)
labels → T-5121  Steward labels: training rows for every decision from what …  (block ab923c9b)
triage → T-5122  Steward triage: the lead head says real or noise for each r…  (block cc23632f)
gate → T-5123  Steward gate pick: the gate head adds a review lens the rul…  (block a9ac758b)
base → T-5124  Steward shared model: a new project answers at once from ev…  (block 8142c769)
retrain → T-5125  Steward trains itself at the close: every head after K new …  (block 31060fbc)
exam → T-5126  Steward exam: each head scored held out against the rule it…  (block da30507e)
decide → T-5127  Steward inside decide: a live head answers before any model…  (block 43de34ac)
status → T-5128  sampo steward status: every head, its rows, held-out score,…  (block 082a7a92)
measure → T-5129  Steward measures: sampo measure steward-ms and steward-held…  (block bd12457a)
whole → T-5130  Steward docs and the whole-steward test  (block 929b815f)
