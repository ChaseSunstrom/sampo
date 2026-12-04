---
id: T-4336
type: FEATURE
tier: XL
status: planned
priority: normal
scope: []
depends_on: [T-5321, T-5322, T-5323, T-5324]
source: user
created: 2026-11-11T16:56:00Z
updated: 2026-11-26T01:50:49Z
parent: T-4238
inferred_deps: [T-3057]
inferred_why: T-3057: named in its request
batched_in: T-6734
---
# The inputs
## Raw request
> Milestone m1 of T-4238 (PROGRAMME 7 Kalevala: Sampo improves itself without being asked, on its own data): The inputs. Outcome: the direction's scorecard and the long-horizon exam against plain Claude Code run on a schedule and feed the next generation's pack (T-3845, T-3057, T-3365)
## Interpretation
the direction's scorecard and the long-horizon exam against plain Claude Code run on a schedule and feed the next generation's pack (T-3845, T-3057, T-3365)
This milestone is part of T-4238's Design: its own full plan (Design, Breakdown, Integration) is written when it starts: sampo big plan T-4336.
## Assumptions (confidence)
## Acceptance criteria
- [ ] each generation records what landed and its measured effect — verify with `sampo kalevala --help`
- [ ] the direction's scorecard is computed on the hourly tick and the long-horizon exam's foreman and plain arms run weekly when due, unattended and inside the night budget (T-3845, T-5038, T-3365) — verify with `python3 plugin/tests/run.py test_scorecard test_night`
- [ ] each Kalevala gen snapshots the direction's scorecard into its manifest and gen-N/setup.md, every tower pack names the measures past their bar and a long-horizon row that is not ahead, and select records each measure before and after — verify with `python3 plugin/tests/run.py test_kalevala_inputs`
- [ ] each gen snapshots every registered sampo measure (accept-to-live now; the local-model gap and avoidable steers as their milestones register them) over a 7-day window and select records each one before and after — verify with `python3 plugin/tests/run.py test_kalevala_inputs`
- [ ] sampo measure scorecard-past-bar, long-horizon-lead and long-horizon-graded read the inputs in their own units and exit 1 past --max, under --min or with no row in the window — verify with `python3 plugin/tests/run.py test_measure_inputs`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] write the full plan: sampo big plan T-4336, then sampo big check T-4336  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-11T16:56:00Z created
- 2026-11-18T21:00:58Z slice: T-5037 Kalevala gen records scorecard and long row, feeds pack
- 2026-11-18T21:00:59Z slice: T-5038 night tick schedules the long-horizon exam
- 2026-11-19T05:25:52Z big plan: skeleton written (Design, Breakdown, Integration)
- 2026-11-19T06:13:50Z big expand: direction-feed=T-5321, scorecard-measure=T-5322, long-measures=T-5323, measures-feed=T-5324
- 2026-11-19T06:24:07Z expanded by the milestone planner workflow: direction-feed=T-5321 scorecard-measure=T-5322 long-measures=T-5323 measures-feed=T-5324; cross-milestone file clashes ordered T-4336 first (scorecard-measure owns the measure registry change; the other measure.py children wait on it), then by milestone number
- 2026-11-26T01:50:49Z batched into T-6734
## Follow-ups captured
## Design
note: finished, the milestone is two scheduled inputs and one feed: the direction's scorecard (research/direction.md section 8) on the hourly tick, the long-horizon exam against plain Claude Code weekly on the night, and every Kalevala gen starting from a snapshot of both plus every registered sampo measure, naming the weak ones in each tower pack and recording each before and after at select
note: relied on, in a lane: T-3845 plugin/lib/sampo/scorecard.py compute, drift and tick, called from the hourly tick in plugin/lib/sampo/night.py; its tick logs no ledger event, so nothing can read a past tick yet
note: relied on, in a lane: T-5038 plugin/lib/sampo/long.py due, newest_run and _cycle_failed, the night step that runs both long arms weekly under the budget guard
note: relied on, in a lane: T-5037 plugin/lib/sampo/kalevala.py _inputs, _inputs_text, _caps_text and _inputs_change: gen snapshots the held-out scorecard (rune.scorecard) and the long row (rune.card_long), select records the change; its _inputs_change returns None when the held-out scorecard is unreadable, which drops the long row too, and its _caps_text names weak held-out rows only, never the long row
note: relied on, in a lane: T-5025 plugin/lib/sampo/kalevala_landed.py landed, render and lineage_lines: select records what landed and its tower score delta (the what-landed half of criterion 1); it rewrites the same select.md and lineage writes in select as T-5037, so the kalevala children wait on both
note: in a lane, left where it sits: T-5014 makes the generation GIANT task (plugin/lib/sampo/kalevala_giant.py) at the top and bottom of kalevala.gen; the children change only _inputs, its helpers and where gen and select call it
note: relied on, in a lane: T-3365 plugin/lib/sampo/bench.py _session nudges an early stop, so the long arms (long.py calls bench._session) finish unattended
note: relied on, planned (deferred to 2026-11-24): T-3057 the foreman arm's false done in the long exams, the first fix this input names
note: relied on from T-4307, in a lane: T-5005 plugin/lib/sampo/measure.py, sampo measure NAME and its MEASURES registry; its readers take ledger events (land_train and ship_done only) and return seconds, the verb prints minutes, and it has no summary
note: shared file plugin/lib/sampo/measure.py: T-4319 c1 (planned, not yet a task) plans the same project-reading entry in its own unit; T-4319 c4, T-4337 c4, T-4338 k5 and T-4316 h10b register more measures, which measures-feed snapshots with no change of its own
interface: scorecard.compute(p) returns rows of name, label, value, bar, op, unit, ok and detail; kalevala reads it through a lazy import inside _inputs with fresh False (the tick's cached spend, never a transcript rescan)
interface: kalevala._inputs(p) is the one snapshot a gen keeps (manifest gens[n].inputs) and select compares (inputs_after, inputs_change); children add the keys direction and measures to it, never a second snapshot or file
interface: a MEASURES entry may read the project itself, (p, since, until) to a value in its own unit, beside the T-5005 lane-seconds readers; this is the shape T-4319 c1 plans, so whichever lands first sets it and the other builds on it, never a second registry
interface: measure.summary(p, name, window_days) returns name, value, unit, count and note for any registered measure (a lane reader as its median in minutes); the verb and kalevala both read through it
interface: each counted scorecard tick (GAP_S apart) logs one ledger event scorecard_tick with each measure's value and the names past their bar
interface: the long measures read the graded long lines (exam.jsonl, tier long, foreman and plain, never a rune.smoke Haiku line) by their at time; long-horizon-lead is the foreman's true done minus plain's on the goals both answered, as rune.long_row compares them
decision: a tower pack (capabilities.md) carries measure names, values, bars and states only: never a held-out scenario id, goal text or a rate order (the T-5037 adversary rule)
decision: an input that cannot be read is kept as unread with its reason and never stops a gen or a select; the change is recorded per input, so one unreadable input loses only its own line
decision: the inputs are read before gen and select take the project lock, and only the manifest write holds it: c.lock gives up after 5 s and is not reentrant, while the scorecard reads git per lane (lanes.awaiting_merge) and each measure reads the ledger, so a read inside the lock would hold other sessions past their wait
decision: no new timer: the scorecard stays on the hourly tick and the long exam on the night; reading the inputs is model-free, the long arms are the only spend
decision: opening the next generation and its GIANT task stay with T-4337; this milestone only fills what a gen starts from
## Breakdown
[direction-feed] Kalevala gen feeds the direction's scorecard into the next generation's pack
type: FEATURE
tier: M
files: plugin/lib/sampo/kalevala.py, plugin/tests/test_kalevala_inputs.py, docs/map/files-lib-2.md
covers: 1, 3
criterion: gen keeps scorecard.compute rows (name, value, bar, ok) under inputs.direction in the manifest and gen-N/setup.md; every tower pack names the measures past their bar and a long-horizon row that is not ahead, with no scenario id; select writes each input's before and after into select.md and lineage even when the held-out scorecard is unreadable; a scorecard that raises never stops a gen; the inputs are read before the project lock, so a compute stub that takes the project lock itself still reads :: python3 plugin/tests/run.py test_kalevala_inputs
step: failing tests first in plugin/tests/test_kalevala_inputs.py on a temp state, scorecard.compute stubbed with a passing, a failing and an unread row, and one stub that takes the project lock
step: extend _inputs, _inputs_text, _caps_text and _inputs_change in kalevala.py with the direction key, the change recorded per input; gen and select call _inputs before c.lock

[scorecard-measure] The hourly scorecard tick logs its rows and sampo measure scorecard-past-bar reads them in their own unit
type: FEATURE
tier: M
files: plugin/lib/sampo/scorecard.py, plugin/lib/sampo/measure.py, plugin/tests/test_measure_inputs.py, docs/map/files-lib-3.md
covers: 5
criterion: a counted scorecard tick logs one scorecard_tick ledger event with each measure's value and the names past their bar, and a tick inside GAP_S logs none; sampo measure scorecard-past-bar prints the median count past bar over the window's ticks in its own unit and exits 1 past --max, under --min or with no tick in the window; measure.summary returns name, value, unit, count and note for it and for accept-to-live, which still reads minutes as before :: python3 plugin/tests/run.py test_measure_inputs
step: failing tests first in plugin/tests/test_measure_inputs.py with seeded scorecard_tick events in a temp state, and a tick run twice inside GAP_S
step: scorecard.tick logs the event; a MEASURES entry that reads the project (p, since, until) in its own unit, measure.summary and the scorecard-past-bar reader; the fmmeasure row in docs/map/files-lib-3.md names the event and the units

[long-measures] sampo measure long-horizon-lead and long-horizon-graded read the graded long lines
type: FEATURE
tier: M
files: plugin/lib/sampo/measure.py, plugin/tests/test_measure_inputs.py, docs/map/files-lib-3.md
after: scorecard-measure
covers: 5
criterion: long-horizon-graded counts the graded long lines (tier long, foreman or plain, never a rune.smoke line) whose at falls in the window; long-horizon-lead is the foreman true done minus plain on the goals both answered for the newest pair in the window, as rune.long_row compares them, with no row when the window holds no such pair; each exits 1 past --max, under --min or with no row, and measure.summary returns the same numbers :: python3 plugin/tests/run.py test_measure_inputs
step: failing tests first in plugin/tests/test_measure_inputs.py with exam.jsonl long lines in a temp rune home: a Haiku line, a pair older than the window, a pair with no common goals
step: the two readers in measure.py beside scorecard-past-bar with their unit in MEASURES, and the fmmeasure row in docs/map/files-lib-3.md names them

[measures-feed] Each generation snapshots every registered sampo measure and records its change
type: FEATURE
tier: S
files: plugin/lib/sampo/kalevala.py, plugin/tests/test_kalevala_inputs.py, docs/map/files-lib-2.md
after: direction-feed, scorecard-measure
covers: 1, 4
criterion: gen keeps measure.summary of every name in measure.MEASURES over 7 days under inputs.measures and lists them in setup.md; select records each before and after; a measure that raises or has no row is kept as unread with its note; one whole-path test runs a stubbed scorecard, a graded long pair and a registered measure through gen and select :: python3 plugin/tests/run.py test_kalevala_inputs
step: failing tests first in plugin/tests/test_kalevala_inputs.py, then the measures key in _inputs, _inputs_text and _inputs_change
## Integration
criterion: a stubbed direction scorecard, a graded long pair and a registered measure reach one gen's setup.md and every tower pack and come back as before and after at select, while the hourly scorecard tick and the night's weekly long step still pass :: python3 plugin/tests/run.py test_kalevala_inputs test_measure_inputs test_scorecard test_night
covers: 1, 2
criterion: with T-5025 and both kalevala children in, select still records what landed and each input's before and after :: python3 plugin/tests/run.py test_kalevala_landed test_kalevala_inputs
covers: 1
criterion: on this project the long exam ran on its schedule: graded long lines in the last 14 days :: sampo measure long-horizon-graded --min 2 --window 14
covers: 2
criterion: on this project the hourly tick logged the direction's scorecard in the last day :: sampo measure scorecard-past-bar --max 7 --window 1
covers: 2
## Children
direction-feed → T-5321  Kalevala gen feeds the direction's scorecard into the next …  (block 4f215c20)
scorecard-measure → T-5322  The hourly scorecard tick logs its rows and sampo measure s…  (block 511afe03)
long-measures → T-5323  sampo measure long-horizon-lead and long-horizon-graded rea…  (block 4ff693cc)
measures-feed → T-5324  Each generation snapshots every registered sampo measure an…  (block 05e2869e)
