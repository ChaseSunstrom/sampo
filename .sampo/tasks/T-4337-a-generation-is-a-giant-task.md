---
id: T-4337
type: FEATURE
tier: XL
status: planned
priority: normal
scope: []
depends_on: [T-4336, T-5325, T-5326, T-5327, T-5328, T-5329, T-5330]
source: user
created: 2026-11-11T16:56:00Z
updated: 2026-11-26T01:50:50Z
parent: T-4238
batched_in: T-6734
---
# A generation is a GIANT task
## Raw request
> Milestone m2 of T-4238 (PROGRAMME 7 Kalevala: Sampo improves itself without being asked, on its own data): A generation is a GIANT task. Outcome: sampo kalevala gen writes a GIANT task: plan, check, expand, run, review; its close records what landed and each item's measured effect
## Interpretation
sampo kalevala gen writes a GIANT task: plan, check, expand, run, review; its close records what landed and each item's measured effect
This milestone is part of T-4238's Design: its own full plan (Design, Breakdown, Integration) is written when it starts: sampo big plan T-4337.
## Assumptions (confidence)
## Acceptance criteria
- [ ] sampo kalevala gen writes a GIANT task: plan, check, expand, run, review; its close records what landed and each item's measured effect
- [ ] gen expands its GIANT at once, one milestone task per tower naming its tower and the exam run it starts from, and each kalevala step round closes a tower's milestone once that tower grades a new exam run (blocked while the tower is paused)
- [ ] a judged generation has a review: what shipped in its window and the user's avoidable steers as its misses, in gen-N/review.md and the GIANT's Review section, with no model call
- [ ] select N reviews, judges and closes the gen's GIANT: its Landed rows and landed share go on the gen record, the ledger and the GIANT's brief; it waits while the share is under the floor and a milestone can still land; a round runs it once every milestone has closed
- [ ] sampo measure generation-landed-share reads each judged generation's landed share and exits 1 under --min
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] write the full plan: sampo big plan T-4337, then sampo big check T-4337  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-11T16:56:00Z created
- 2026-11-18T21:00:11Z slice: T-5014 kalevala gen writes a GIANT task
- 2026-11-18T21:00:13Z slice: T-5025 select records landed + measured effect
- 2026-11-19T05:22:56Z big plan: skeleton written (Design, Breakdown, Integration)
- 2026-11-19T06:13:55Z big expand: c1=T-5325, c2=T-5326, c4=T-5327, c5=T-5328, c3=T-5329, c6=T-5330
- 2026-11-19T06:24:09Z expanded by the milestone planner workflow: c1=T-5325 c2=T-5326 c4=T-5327 c5=T-5328 c3=T-5329 c6=T-5330; cross-milestone file clashes ordered T-4336 first (owns the measure registry), then by milestone number
- 2026-11-26T01:50:50Z batched into T-6734
## Follow-ups captured
## Design
The finished milestone: sampo kalevala gen makes one GIANT task per generation and the generation lives in it through five stages, each with one owner and a caller on the default path (night runs kalevala.loop, which runs step: plugin/lib/sampo/night.py):
decision: plan and check at gen: T-5014 (in flight) writes the GIANT with Design, one XL milestone per tower and Integration (sampo kalevala select N), passing big check; the id goes on the gen record as giant (plugin/lib/sampo/kalevala_giant.py giant_task, kalevala._giant_for)
decision: expand at gen, right after the GIANT is made (c1); run by kalevala step rounds (c5); review at select N (c2); judge and close at select N (c3); the landed floor and the automatic select (c6); the Landed rows are T-5025's (in flight, plugin/lib/sampo/kalevala_landed.py landed, render, lineage_lines)
decision: the GIANT and its milestones are driven by Kalevala, never by a session: both carry the meta driver: kalevala, and core.order_queue leaves a driver-marked brief out of its runnable list, so sampo next, the drive, sampo run and the lane briefs never offer one (today a planned XL milestone with an empty plan would be offered as write the full plan, and T-5014's GIANT step says sampo big expand then sampo big run, which would brief a tower milestone into a builder lane); the GIANT's step names kalevala step and sampo kalevala select N instead
interface: kalevala_giant.expand(p, n) -> {tower: milestone id}: big.task_expand on gen n's GIANT with no project lock held (the lock is not reentrant); task_expand prints through cli.out and returns nothing, so its printout is kept out of gen's own output (sampo kalevala gen --json stays one JSON object) and the ids are read back with big.kids_of; each milestone then gets meta tower: NAME (what kalevala_landed._tower reads first), tower_run: its tower's newest graded exam run id when the gen opened (rune.exam_lines, train split, as kalevala._tower_scores reads it) or none, and driver: kalevala; its Interpretation and step say kalevala step runs it (no big plan); idempotent; an expand that raises is logged on the GIANT and never loses its id (giant_task still returns the GIANT), and advance retries expand for a GIANT with no milestones
interface: kalevala_giant.advance(p, rows) -> [(milestone id, status)], called at the end of kalevala.step (never on a dry run) with the watch rows the round already read: for the newest unjudged gen with a GIANT, an open milestone closes (done, a Log line naming the new run id and its closed train count) when its tower's newest graded run differs from tower_run; it is blocked with the reason while its tower is paused or stalled (kalevala.watch state stalled: no step for STALL_HOURS) and goes back to planned when the tower runs again; under the project lock, so two machines' rounds close a milestone once; nothing else changes
decision: a milestone and the GIANT close through cli.mutate with their own ledger events (kalevala_milestone, kalevala_landed), never sampo task done or finish and never a task_done event: kalevala.registry (what shipped), the changelog and the close stats never count a tower run as shipped work
interface: kalevala_review.review(p, n) -> {"shipped", "misses", "milestones"}: kalevala.registry rows whose at is at or after gen n's at (what shipped); steermeter.rows read rows marked avoidable at or after it (the user's avoidable steers in the gen: its misses, each with its at and text, counted as steermeter.rate counts them: rate itself returns only the two counts); each milestone's id, tower and status; kalevala_review.write(p, n, res) writes gen-N/review.md in Kalevala's home and the GIANT's Review section, with no project lock held
interface: kalevala_landed.close(p, n, res): landed share = done milestones over all milestones; it goes on the gen record (landed_share), into one ledger event kalevala_landed with data gen, giant, share, landed, total, and into the GIANT's brief (a Landed section with T-5025's rows); open milestones are dropped with why, then the GIANT is set done with a Log line naming the verdict; with no project lock held, idempotent
decision: select N runs in this order: the floor (c6; a refusal writes nothing), kalevala_review.write, the verdict under Kalevala's own lock as today, then close after that lock is released; a select of a judged gen whose GIANT is still open runs the close again, so a close cut off by a kill is finished by the next select
decision: LANDED_FLOOR 0.6 in kalevala.py: select N refuses (ValueError naming the share and the milestones that can still land) while the share is under it and a milestone can still land (open and not blocked: its tower neither paused nor stalled); gen N+1 already waits for select N (kalevala.py gen, the not selected yet refusal), so a generation never opens past one under the floor while any of its milestones can still land; a gen judged under the floor keeps its share on the record and generation-landed-share --min 0.6 shows it
decision: kalevala.step runs select N once no milestone of gen N can still land (every one done, or blocked by a pause or a stall), so the close is automatic in night rounds and a stalled tower never holds Kalevala for good; a select that raises is logged on the round, never fails it
interface: sampo measure generation-landed-share reads kalevala_landed events, one value per judged gen in the window, median held to --min, in its own unit (a share printed as a fraction, not minutes); it registers in MEASURES in the shape T-4336's inputs-measures child gives a project reader with its own unit (T-4319 c1 plans the same shape: whichever lands first), with no registry machinery of its own; measure.py itself is T-5005 (in flight)
decision: no stage calls a model or runs an exam: the towers' own steps do that; a GIANT from before T-5014 (no giant on the gen record) is never held by the floor
note: relied on: T-5014 (GIANT made, plan and check), T-5025 (Landed rows, each item's tower score delta), T-5005 (sampo measure), T-4336 (milestone m1: the measure registry's units and project readers, measure.summary); T-5010 (sampo big close) and T-5008 (sampo big review) are for code GIANTs on big/ID and are not used here: a generation's milestones are tower runs, not lanes
note: external dependencies per child: c1 T-5014; c5 T-5014, T-3843; c2 T-5014; c3 T-5014, T-5025, T-5037; c6 T-5037, T-3843; c4 T-5005, T-4336. T-5037 and T-3843 (lanes) rewrite kalevala.select, kalevala.step and plugin/tests/test_kalevala.py; c6 updates the existing select tests there, which select right after gen and would meet the floor
note: not a duplicate: T-2501 writes a tower's own genesis gen-N/review.md with a model in the tower's home; c2's review is Kalevala's, model-free, in Kalevala's home. T-3051's misses are moon prediction misses, not steers
note: the hourly blocked review (plugin/lib/sampo/blocked.py review) reads a blocked milestone like any other block: one cached read of its reason, and a tower paused or stalled for 48 hours is named on the Next line, which is wanted
## Breakdown
[c1] The generation's GIANT is expanded at gen and kept off the session queue
type: FEATURE
tier: M
files: plugin/lib/sampo/kalevala_giant.py, plugin/lib/sampo/core.py, plugin/tests/test_kalevala_giant_run.py
covers: 2
criterion: gen expands its GIANT into one milestone per tower with tower, tower_run and driver meta, a second call makes none twice, sampo kalevala gen --json prints one JSON object, the GIANT's step names kalevala step and select, and core.order_queue and next_for offer neither the GIANT nor a milestone while another planned task stays offered :: python3 plugin/tests/run.py test_kalevala_giant_run
step: failing tests first in plugin/tests/test_kalevala_giant_run.py on a temp project with sealed towers and graded exam lines
step: expand(p, n) in kalevala_giant.py; giant_task calls it after its own write with no lock held, logs an expand failure on the GIANT and still returns it; the GIANT's step text and the driver mark
step: core.order_queue leaves a driver-marked brief out of its runnable list (one predicate beside batched)

[c5] Each kalevala step round closes or blocks the generation's milestones
type: FEATURE
tier: M
files: plugin/lib/sampo/kalevala_giant.py, plugin/lib/sampo/kalevala.py, plugin/tests/test_kalevala_giant_run.py
after: c1
covers: 2
criterion: a step round with a fake runner closes the milestone whose tower graded a new exam run (a Log line naming the run and its closed count, a kalevala_milestone event, no task_done event), leaves one whose tower did not, blocks one whose tower is paused or stalled with the reason and returns it to planned once the tower runs again, retries expand for a GIANT with no milestones, and a dry run changes nothing :: python3 plugin/tests/run.py test_kalevala_giant_run
step: failing tests first in plugin/tests/test_kalevala_giant_run.py
step: advance(p, rows) in kalevala_giant.py; kalevala.step calls it at the end of a round that is not a dry run and returns what it changed

[c2] The generation's review: what shipped and its misses
type: FEATURE
tier: M
files: plugin/lib/sampo/kalevala_review.py, docs/map/files-lib-2.md, plugin/tests/test_kalevala_review.py
covers: 3
criterion: review lists the behaviour-changing closes since the gen opened, each milestone's status and the avoidable steers in the gen with their count, and write puts them in gen-N/review.md and the GIANT's Review section, with every model call patched to raise :: python3 plugin/tests/run.py test_kalevala_review
step: failing tests first in plugin/tests/test_kalevala_review.py over a seeded ledger and steers book in a temp state
step: new module kalevala_review.py with review(p, n) and write(p, n, res), reading kalevala.registry and steermeter.rows; no fm shim (a new module has no old import path, and a shim needs its own MASTER.md bullet, which test_docs checks); one line in docs/map/files-lib-2.md under the fmkalevala entry

[c3] Select reviews, judges and closes the generation's GIANT
type: FEATURE
tier: M
files: plugin/lib/sampo/kalevala_landed.py, plugin/lib/sampo/kalevala.py, plugin/tests/test_kalevala_generation.py
after: c2, c5
covers: 4
criterion: end to end on a temp project: gen, step rounds with a fake runner and graded exam lines, then select N writes the review, records the landed share on the gen record, one kalevala_landed event and the GIANT's Landed section, drops the open milestones with why and closes the GIANT; a select whose close was cut off finishes it on the next call; a gen with no giant closes nothing :: python3 plugin/tests/run.py test_kalevala_generation
step: failing tests first in plugin/tests/test_kalevala_generation.py
step: close(p, n, res) in kalevala_landed.py; select calls kalevala_review.write before its own lock and close after it, both with no project lock held, and runs the close again for a judged gen whose GIANT is still open

[c6] The landed floor holds select, and a round selects the generation once nothing more can land
type: FEATURE
tier: M
files: plugin/lib/sampo/kalevala.py, plugin/tests/test_kalevala_generation.py, plugin/tests/test_kalevala.py
after: c3
covers: 4
criterion: select under LANDED_FLOOR with a milestone that can still land refuses, naming the share and those milestones, and writes nothing; it judges once they are blocked by a pause or a stall; a step round runs select N once no milestone can still land and logs a refusal on the round without failing it; the existing gen and select tests in test_kalevala still pass :: nice -n 10 python3 plugin/tests/run.py test_kalevala_generation test_kalevala
step: failing tests first in plugin/tests/test_kalevala_generation.py
step: LANDED_FLOOR and the refusal in kalevala.select; kalevala.step runs select N for the newest unjudged gen once none of its milestones can still land
step: the select tests in plugin/tests/test_kalevala.py grade their towers after gen (or step a round first), so the floor sees their milestones land

[c4] sampo measure generation-landed-share
type: FEATURE
tier: S
files: plugin/lib/sampo/measure.py, plugin/tests/test_measure_generation.py
covers: 5
criterion: generation-landed-share prints the median landed share of the judged gens in the window from seeded kalevala_landed events as a fraction, exits 1 under --min and with no judged gen in the window, and accept-to-live still reads minutes :: python3 plugin/tests/run.py test_measure_generation
step: failing tests first in plugin/tests/test_measure_generation.py
step: one reader and one MEASURES line in the registry shape T-4336 gives a project reader with its own unit; no registry machinery of its own
## Integration
criterion: a generation runs plan, check, expand, run, review and close end to end, and its landed share is a measure :: python3 plugin/tests/run.py test_kalevala_generation test_kalevala_giant test_kalevala_landed test_kalevala_giant_run test_kalevala_review test_measure_generation
covers: 1
criterion: the Kalevala and measure suites the children change still pass beside it :: nice -n 10 python3 plugin/tests/run.py test_kalevala test_measure
covers: 1
## Children
c1 → T-5325  The generation's GIANT is expanded at gen and kept off the …  (block 316535ce)
c2 → T-5326  The generation's review: what shipped and its misses  (block 3018d4b1)
c4 → T-5327  sampo measure generation-landed-share  (block c19c4343)
c5 → T-5328  Each kalevala step round closes or blocks the generation's …  (block 7aadaae8)
c3 → T-5329  Select reviews, judges and closes the generation's GIANT  (block ff1798ea)
c6 → T-5330  The landed floor holds select, and a round selects the gene…  (block 6e852218)
