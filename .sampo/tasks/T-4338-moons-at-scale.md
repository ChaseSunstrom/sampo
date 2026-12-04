---
id: T-4338
type: FEATURE
tier: HUGE
status: planned
priority: normal
scope: []
depends_on: [T-4337, T-5178, T-5179, T-5180, T-5181, T-5182, T-5183, T-5184, T-5185, T-5186, T-5187, T-5188, T-5189, T-5190, T-5191]
source: user
created: 2026-11-11T16:56:00Z
updated: 2026-11-26T01:50:50Z
parent: T-4238
inferred_deps: [T-3042]
inferred_why: T-3042: named in its request
big_branch: big/T-4338
big_cut: 8bbc2c773aaad5bc92b7c65a7b1d3967c86ba4cf
batched_in: T-6734
---
# Moons at scale
## Raw request
> Milestone m3 of T-4238 (PROGRAMME 7 Kalevala: Sampo improves itself without being asked, on its own data): Moons at scale. Outcome: ten thousand kept moonshots, grounded, exported and used by the generations (T-3042, T-3310, T-3051)
## Interpretation
ten thousand kept moonshots, grounded, exported and used by the generations (T-3042, T-3310, T-3051)
This milestone is part of T-4238's Design: its own full plan (Design, Breakdown, Integration) is written when it starts: sampo big plan T-4338.
## Assumptions (confidence)
## Acceptance criteria
- [ ] ten thousand kept moonshots, grounded, exported and used by the generations (T-3042, T-3310, T-3051)
- [ ] The fill runs unattended and bounded: grow --keep stops at its deadline, a yield floor or a slipped bar; the night fills its slot by deadline and the hourly tick keeps one fill running while kept is under 10,000 — verify with `python3 plugin/tests/run.py test_moons_fill test_moons_night`
- [ ] The store scales past 250,000 candidates: status, survivors and pace read a snapshot brought up to date from appended bytes only, and vectors live in a compact cache with a bucketed nearest search — verify with `python3 plugin/tests/run.py test_moons_store test_moons_vectors`
- [ ] Every kept moon is grounded: new, partial or built, with task ids, verbs or modules as evidence, model-free, regraded when its text or the ledger changes — verify with `python3 plugin/tests/run.py test_moons_ground`
- [ ] The bar held: a sampled blind re-judge of kept moons records a held rate, and the fill stops when it falls under its floor — verify with `python3 plugin/tests/run.py test_moons_held test_moons_fill`
- [ ] Exported: every kept moon is in the catalogue with its grid taken from its cell, its grounding and its draw, and the Moons page filters by grounding — verify with `python3 plugin/tests/run.py test_moons_export`
- [ ] Used by the generations: each Kalevala generation draws kept new or partial moons into its GIANT task, none drawn twice and never a built one — verify with `python3 plugin/tests/run.py test_moons_draw test_kalevala_moons`
- [ ] Measured: sampo measure moons-kept, moons-kept-per-day, moons-grounded-share, moons-held and moons-drawn read the ledger and exit 1 on a miss — verify with `python3 plugin/tests/run.py test_measure_moons`
- [ ] More of what is written survives: a today line missing only its opening is normalised at write and the old rejects re-admitted — verify with `python3 plugin/tests/run.py test_moons_today`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] write the full plan: sampo big plan T-4338, then sampo big check T-4338  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-11T16:56:00Z created
- 2026-11-19T05:04:40Z big plan: skeleton written (Design, Breakdown, Integration)
- 2026-11-19T06:11:37Z big expand: k1=T-5178, k3=T-5179, k4=T-5180, k5=T-5181, k14=T-5182, k2=T-5183, k8=T-5184, k6=T-5185, k12=T-5186, k7=T-5187, k10=T-5188, k9=T-5189, k11=T-5190, k13=T-5191
- 2026-11-19T06:22:53Z expanded by the milestone planner workflow: k1=T-5178 k3=T-5179 k4=T-5180 k5=T-5181 k14=T-5182 k2=T-5183 k8=T-5184 k6=T-5185 k12=T-5186 k7=T-5187 k10=T-5188 k9=T-5189 k11=T-5190 k13=T-5191; cross-milestone file clashes ordered T-4336 first (owns the measure registry), then by milestone number
- 2026-11-26T01:50:50Z batched into T-6734
## Follow-ups captured
## Design
note: Done = 10,000 moons kept at novelty (the wild tier), each graded against the repo and the task ledger, exported with its grid, grounding and draw to the site's catalogue, and drawn by every Kalevala generation as candidate work; the fill runs unattended to a deadline and stops on its own yield and quality floors; the store and its vectors scale past 250,000 candidates.
note: live store on 2026-11-19: 64,925 candidates, 2,496 kept (about 50 a day since 2026-11-11; 1,828 user grid, 668 sampo grid), 1,173 pooled; vectors.jsonl 523 MB for 60,469 bge-m3 rows; the exported catalogue holds 321 kept from 2026-11-04; no moons_drawn event was ever logged; the night grows with --max-calls 250 once a night (plugin/lib/sampo/night.py:119) and the fill otherwise runs by hand.
note: existing (done): T-3045 write normalisation of with_this, the Sampo grid, kill repair, data-fed prompts; T-3046 grow --keep in rounds, the night counts survivors (night_ready), families from stored links; T-3047 every kept moon exported as sharded moons-catalogue files, the Moons page lists them, promote draws from all and logs moons_drawn (moonscale.py:1923); T-3310 parallel endpoints, yield per model (moons yield), Sampo-aware kill judge, unique low and medium pool; T-3514 keep_pace rate and ETA (moonscale.py:1072).
note: in flight (lanes): T-3051 misses into prompts and a miss rate per generation; T-3130 the live Moons tile sparkline; T-4868 the site's daily stats and genesis export refresh; T-5005 sampo measure and its MEASURES registry (plugin/lib/sampo/measure.py); T-5014 kalevala gen writes a GIANT task (plugin/lib/sampo/kalevala_giant.py); T-5025 kalevala select records what landed; T-3265 night's Kalevala rounds get a wall-clock cap (night.jobs and _kalevala_rounds); T-3971 an Uplift stage on the tower page (32 lines of site/genesis/genesis.js). T-3042 step 4 (the fill to 10,000) is what this milestone's unattended fill completes.
note: in-flight files the children wait on: T-3051 (its lane is dormant) adds 210 lines to moonscale.py and edits rune.py's moonshot branch, so k1, k2, k6, k7, k9 and k10 start after it merges; T-3265 rewrites night.jobs (jobs takes a warn list) and _kalevala_rounds, so k11 starts after it; T-3971's genesis.js change is light, k14 rebases on it; T-5005 and T-5014 own the files k5 and k12 extend.
note: captured items this plan answers without copying them: T-3525 (fill pace), T-3202 (yield measured: moons-kept-per-day), T-3037 (night gate on survivors, met by T-3046), T-3041 and T-3260 (the user's 10,000 ask). T-3622 stays its own fix: each endpoint takes at most FAILS calls at once (moonscale.py:772), so grow --workers 4 to 8 runs 3; the fill's pace gains from it landing first.
note: the exported criterion on the live site needs the daily genesis refresh T-4868 restores (site/genesis/moons-catalogue.json still holds 321).
decision: the count is survivors at novelty (moonscale.survivors, TARGET 10000); the low pool and the promoted moonshot.md blocks never count toward it, and the wild and tier bars stay as they are
decision: the store stays append-only JSONL (candidates, funnel, links); readers get incremental snapshots and caches, never a rewrite of the rows; no numpy, no vector database, no installs
interface: moonstore.py: snapshot(p) brings moons/index.json up to date by reading only the bytes appended to funnel.jsonl and candidates.jsonl since its stored offsets (a replaced or shrunk file is read whole); the index is written with core.write_atomic, so two readers at once leave a whole one; moonscale.status, survivors and pace read it; moonscale.rows and fate keep their names and results
interface: moonvec.py: vectors.bin (float32 rows via the array module) plus vectors.idx (id, model, row), migrated once from vectors.jsonl and appended after; load(p, model, ids) reads only those rows; nearest(method, rep, x, pool) scans random-hyperplane buckets and agrees with the linear scan over the merge bar; moonscale._vectors, _reps and _nearest delegate
interface: moonground.py: ground(p) grades every kept moon not yet graded at its current text digest and ledger mark, appends {id, state new|partial|built, evidence, digest, at} to moons/grounding.jsonl, logs moons_ground {kept, grounded, new, partial, built}; state(p) -> {id: row}; model-free; briefs load once per run, never once per moon
decision: built = a done task restates the moon (recall.nearest_done) or a verb's help does (recall.covered); partial = an open task is near (recall.near_share on _title_tokens) or a module's line in docs/map/files-lib-*.md shares most of its words; else new; grounding filters the draw and never deletes a moon
interface: moonheld.py: held(p, n, local_only) re-judges a seeded sample of n kept moons with moonscale's kill and tier judges on a model other than each one's keeper, appends to moons/held.jsonl, logs moons_held {sample, held, rate}; a moon whose keeper is the only model that answers stays unsampled, never re-judged by its keeper; a moon is sampled again only after every kept one was; latest(p) -> the newest rate or None
interface: moondraw.py: draw(p, gen, n, dry_run) -> up to n kept moons graded new or partial, family leads first, best tier and wildness, user and sampo grids alternating; logs moons_drawn {gen, draws: [{id, block: gen-N}]} under draw_lock(p), a flock on moons/.draw.lock, so moonscale._drawn, promote and later draws all skip them
decision: locks: only grow and funnel take moonscale.store_lock (a grow --keep holds it for its whole run, an hour or more under the tick); ground, held and draw read the append-only store without it, as status does, and write their own files under their own flocks, so a running fill never makes a grounding, a held sample or a generation's draw busy; promote takes moondraw.draw_lock instead of store_lock (k9), so a draw and a promote never draw one moon twice
interface: events the measures read: moons_grow and moons_funnel carry survivors (the kept count after the run); a keep run ends with one moons_grow event whose stopped names the run's stop (deadline, low-yield, bar-slipped, stalled, target); moons_ground, moons_held and moons_drawn as above
interface: sampo measure moons-kept, moons-kept-per-day, moons-grounded-share, moons-held and moons-drawn: one function each in T-5005's MEASURES registry over those events
decision: T-5005's registry measures minutes from land_train and ship_done only (its read asks ledger_tail for those two kinds; cmd_measure divides by 60, takes the median and says no landings in window); k5 gives each measure its ledger kinds, a unit (minutes, count, share or rate) and an aggregate (median, newest or sum), the two minute measures unchanged, so other milestones' measures (T-4314 c4) reuse it
decision: moons-kept is the newest kept count among moons_grow, moons_funnel and moons_ground events in the window; moons-kept-per-day the kept count's rise over the window per day; moons-grounded-share the newest moons_ground grounded over kept; moons-held the newest moons_held rate; moons-drawn the moons drawn with a gen-N block in the window; with a bound given, no event in the window exits 1
decision: grow --keep N --hours H stops at the deadline (deadline), when kept per 100 candidates over the last STALL rounds is under YIELD_FLOOR (low-yield), or when moonheld.latest is under HELD_FLOOR (bar-slipped); grow_line names the stop; YIELD_FLOOR is 1 kept per 100 candidates (the live store keeps about 3.8), HELD_FLOOR is 0.7, both module constants a test may swap
decision: the night's moons grow fills its slot with --hours inside JOB_TIMEOUT instead of 250 calls, then held on a small local sample; moons ground runs every night a kept moon exists, grow or not, so moons-kept and moons-grounded-share have a row each day; the hourly night tick starts one detached grow --keep 10000 --hours 1 --local-only at nice 19 only while kept is under TARGET, no grow holds the store, a local model answers, the box is not busy and the project is not sensitive
decision: only the timer's tick (sampo night --tick) starts the fill, never the Stop hook's sweep (foresight.py calls night.tick too); tick's docstring names this one detached child it never waits on; after a fill stopped on low-yield or bar-slipped the tick starts none for 24 hours, so a floor is not undone an hour later
decision: catalogue rows take the grid from the row's cell (today every sampo-grid moon exports as user, moonscale.py:2026 reads r.get grid, which rows never hold), plus ground (new, partial, built or empty), evidence (at most 3 task ids, verbs or module names) and drawn (the block, M-NN or gen-N); the index counts each ground state
decision: a Kalevala generation's GIANT task carries its draw as input lines in Design (moon id, title, grounding and evidence) so the generation's own plan grounds and picks from them; giant_task picks with a dry-run draw before it takes the project lock and records the draw (moons_drawn, block gen-N) only after the task is saved, so a rerun for a gen whose task exists draws nothing; a child built from one is titled Moon C-NNNNNN, as the 22 hand-made ones are
decision: new verbs live under sampo moons (genesis moonshot): ground, held --sample N, draw --gen N --max K --dry-run, and grow --hours H; each new module gets its plugin/lib/fm shim (test_rename_aliases)
decision: moonscale.py is edited by k1, k2, k6, k7 and k9 only, in that order; rune.py and cli.py by k10 only; night.py by k11 only; site/genesis/genesis.js, site/genesis/index.html and plugin/tests/genesis_page.js by k14 only
## Breakdown
[k1] The moons store reads only what was appended
type: FEATURE
tier: M
files: plugin/lib/sampo/moonstore.py, plugin/lib/fmmoonstore.py, plugin/lib/sampo/moonscale.py, plugin/tests/test_moons_store.py
covers: 3
criterion: moonstore.snapshot brings moons/index.json up to date by reading only the bytes appended to funnel.jsonl and candidates.jsonl (a counting opener shows a warm status after 100 appends to a 20,000-row synthetic store reads under 1 percent of its bytes), equals a full read after appends, a torn last line and a replaced or shrunk file, is written atomically, and moonscale.status, survivors and pace give the same numbers from it as from a full read :: python3 plugin/tests/run.py test_moons_store
step: start after T-3051 merges: its lane adds 210 lines to moonscale.py
step: tests first on a synthetic store; moonstore.snapshot with stored offsets and compact fates
step: moonscale.status, survivors and pace read the snapshot; rows and fate keep their results

[k2] Moon vectors in a compact cache with a bucketed nearest search
type: PERFORMANCE
tier: M
files: plugin/lib/sampo/moonvec.py, plugin/lib/fmmoonvec.py, plugin/lib/sampo/moonscale.py, plugin/tests/test_moons_vectors.py
after: k1
covers: 3
criterion: vectors.jsonl migrates once to vectors.bin and vectors.idx and later embeds append to both; load reads only the ids asked; on a seeded 20,000-vector fixture of 64 dimensions the bucketed nearest finds the linear scan's neighbour for every query whose neighbour is over the merge bar while comparing under a tenth of the pool; the shingle fallback is unchanged :: python3 plugin/tests/run.py test_moons_vectors
step: on moonscale.py as T-3051 left it
step: tests first: migration, append, partial load, agreement with the linear scan
step: moonscale._vectors, _reps and _nearest delegate to moonvec

[k3] Every kept moon graded new, partial or built against tasks, verbs and modules
type: FEATURE
tier: M
files: plugin/lib/sampo/moonground.py, plugin/lib/fmmoonground.py, plugin/tests/test_moons_ground.py
covers: 4
criterion: on a fixture project a kept moon a done task restates is built with that task id, one a verb's help restates is built with the verb, one near an open task or a module's map line is partial with that evidence, the rest new; briefs load once per run; a moon is regraded only when its text digest or the newest closed task changed; a run completes while another process holds moonscale.store_lock; moons_ground logs the counts; no model is called :: python3 plugin/tests/run.py test_moons_ground
step: tests first with fixture briefs, verb docs and a map file
step: moonground.ground and state over moons/grounding.jsonl, reusing recall.nearest_done, recall.covered and recall.near_share; reads rows and fates without store_lock

[k4] The bar held: a sampled blind re-judge of kept moons
type: FEATURE
tier: S
files: plugin/lib/sampo/moonheld.py, plugin/lib/fmmoonheld.py, plugin/tests/test_moons_held.py
covers: 5
criterion: held re-asks the kill and tier judges (faked) for a seeded sample of kept moons on a model other than each one's keeper, leaves a moon whose keeper is the only answering model unsampled, appends held.jsonl rows and a moons_held event with the rate, samples no moon twice until every kept one was sampled, runs while another process holds moonscale.store_lock, and latest returns the newest rate or None :: python3 plugin/tests/run.py test_moons_held
step: tests first with a fake moonscale._ask; held reuses moonscale's kill and tier prompts read-only

[k5] Measures of the moons in sampo measure
type: FEATURE
tier: M
files: plugin/lib/sampo/measure.py, plugin/tests/test_measure_moons.py
covers: 8
criterion: each measure names its ledger kinds, unit and aggregate; sampo measure moons-kept, moons-kept-per-day, moons-grounded-share, moons-held and moons-drawn read synthetic moons_grow, moons_funnel, moons_ground, moons_held and moons_drawn events in the window, print the value in its unit (not minutes), exit 1 when it misses --min or --max or when no event is in the window with a bound given; accept-to-live and accept-to-pushed print and judge as before :: python3 plugin/tests/run.py test_measure_moons test_measure
step: on T-5005's registry once it is merged
step: tests first with synthetic ledger events in and out of the window
step: per-measure kinds, unit and aggregate in MEASURES; read asks the ledger for the measure's kinds; one function per moons measure

[k6] The fill stops on a deadline, a yield floor or a slipped bar
type: FEATURE
tier: M
files: plugin/lib/sampo/moonscale.py, plugin/tests/test_moons_fill.py
after: k2, k4
covers: 2, 5
criterion: grow --keep with hours stops at the deadline (deadline), when kept per 100 candidates over the last STALL rounds is under YIELD_FLOOR (low-yield) and when moonheld.latest is under HELD_FLOOR (bar-slipped); grow_line names each stop; the run ends with one moons_grow event whose stopped is that stop; the moons_grow and moons_funnel events carry survivors :: python3 plugin/tests/run.py test_moons_fill
step: on moonscale.py as T-3051 left it
step: tests first with a fake clock and faked grow and funnel rounds
step: _keep and grow take hours; the three stops; survivors in both events

[k7] A today line missing only its opening is kept
type: FEATURE
tier: S
files: plugin/lib/sampo/moonscale.py, plugin/tests/test_moons_today.py
after: k6
covers: 9
criterion: the openings Today you cannot, Today, you can't, You can't and You cannot are written in the Today you can't form admit requires, as T-3045 did for with_this (2,521 rows were rejected for the today opening by 2026-11-19), and rows shows the normalised today line to every reader; old write rejects that now pass get a new write event through readmit; a today line saying something else stays rejected :: python3 plugin/tests/run.py test_moons_today
step: on moonscale.py as T-3051 left it
step: tests first; extend the opening rule to the today line and readmit's reason match

[k8] A generation draws kept, grounded moons
type: FEATURE
tier: M
files: plugin/lib/sampo/moondraw.py, plugin/lib/fmmoondraw.py, plugin/tests/test_moons_draw.py
after: k3
covers: 7
criterion: draw returns up to n kept moons graded new or partial, family leads first, best tier and wildness, alternating the user and sampo grids; it logs moons_drawn with block gen-N under draw_lock so a second draw, promote and moonscale._drawn all skip them; a draw completes while another process holds moonscale.store_lock; a built moon is never drawn; a dry run records nothing :: python3 plugin/tests/run.py test_moons_draw
step: tests first on a fixture store with grounding rows
step: moondraw.draw and draw_lock (a flock on moons/.draw.lock), reusing moonscale families and _drawn; no store_lock

[k9] The catalogue carries grid, grounding and draw; promote shares the draw lock
type: FEATURE
tier: M
files: plugin/lib/sampo/moonscale.py, plugin/tests/test_moons_export.py
after: k7, k3, k8
covers: 6, 7
criterion: a catalogue row takes its grid from its cell (a sampo-grid moon exports as sampo), carries ground, evidence and drawn (M-NN or gen-N); the index counts each ground state; promote takes moondraw.draw_lock instead of store_lock, so it promotes while a keep run holds the store and never takes a moon a draw already took :: python3 plugin/tests/run.py test_moons_export
step: on moonscale.py as T-3051 left it
step: tests first: a fixture store with both grids, grounding and a draw, exported to a temp folder; promote with store_lock held elsewhere
step: catalogue and _write_catalogue fields; promote's lock

[k14] The Moons page filters by grounding and badges a drawn moon
type: FEATURE
tier: S
files: site/genesis/genesis.js, site/genesis/index.html, plugin/tests/genesis_page.js, plugin/tests/test_moons_page.py
covers: 6
criterion: in a new grounding mode of genesis_page.js (the catalogue mode's output unchanged, test_genesis asserts it whole), a Grounding select (any, new, partial, built) filters the rows with the other filters, a drawn moon shows its block as a badge, rows without ground or drawn still render, and the new text goes in through textContent only :: python3 plugin/tests/run.py test_moons_page test_genesis
step: rebase on T-3971's genesis.js change if it merged first
step: tests first through node and genesis_page.js on synthetic catalogue rows with the fields Design names
step: the select in index.html, the filter and badge in genesis.js's moonsCatalogue

[k10] The moons verbs: ground, held, draw and grow --hours
type: FEATURE
tier: M
files: plugin/lib/sampo/rune.py, plugin/lib/sampo/cli.py, plugin/tests/test_moons_verbs.py
after: k6, k3, k4, k8
covers: 2, 4, 5, 7
criterion: sampo moons ground, held --sample N, draw --gen N --max K --dry-run and grow --keep N --hours H reach their functions with those arguments and print one line each and their --json; funnel --status adds the grounded and held counts; grow --hours on a held store exits with the busy code, while ground, held and draw run with the store held :: python3 plugin/tests/run.py test_moons_verbs
step: on rune.py as T-3051 left it (it edits the moonshot branch)
step: tests first through the CLI entry with the functions faked
step: choices and flags in cli.py, dispatch in rune.py's moonshot branch

[k11] The fill runs unattended: the night by deadline, the hourly tick when idle
type: FEATURE
tier: M
files: plugin/lib/sampo/night.py, plugin/tests/test_moons_night.py
after: k10
covers: 2, 4, 5
criterion: the night's moons grow runs --keep 10000 --hours inside JOB_TIMEOUT instead of 250 calls, then a small local moons held, and moons ground runs every night a kept moon exists; the timer's tick (never the Stop hook's sweep) starts one detached grow --keep 10000 --hours 1 --local-only at nice 19 only while kept is under TARGET, no grow holds the store, a local model answers, the box is not busy, the project is not sensitive and no fill stopped on low-yield or bar-slipped in the last 24 hours :: python3 plugin/tests/run.py test_moons_night
step: start after T-3265 merges: it rewrites night.jobs and _kalevala_rounds
step: tests first on night.jobs and night.tick with the model probe, store lock, load and the last moons_grow event faked
step: the jobs and tick changes; the started fill's pid kept so the next tick sees it running; tick's docstring names the child

[k12] A Kalevala generation's GIANT task carries its moon draw
type: FEATURE
tier: S
files: plugin/lib/sampo/kalevala_giant.py, plugin/tests/test_kalevala_moons.py
after: k8
covers: 7
criterion: kalevala gen's GIANT task Design gains one input line per drawn moon (id, title, grounding and evidence); the draw is picked dry before the project lock and recorded with block gen-N only after the task is saved, so a rerun for the same gen draws nothing; a project with no kept moon writes none and the task still passes big check :: python3 plugin/tests/run.py test_kalevala_moons
step: tests first on T-5014's fixture once it is merged; giant_task calls moondraw.draw

[k13] End to end: kept, grounded, exported, drawn and measured
type: FEATURE
tier: S
files: plugin/tests/test_moons_at_scale.py
after: k5, k9, k11, k12
covers: 1
criterion: on a temp project with faked models a keep run fills a small target, ground grades every kept moon, export writes them all with grid and grounding, a Kalevala gen draws from them while a keep run holds the store, and sampo measure moons-kept passes at that target and fails one above it :: python3 plugin/tests/run.py test_moons_at_scale
step: one test class driving the verbs through the CLI on a temp project, on T-5005's measure and T-5014's GIANT task
## Integration
criterion: every part green together with the moons, night, measure and genesis suites it changes :: python3 plugin/tests/run.py test_moons_store test_moons_vectors test_moons_ground test_moons_held test_measure_moons test_measure test_moons_fill test_moons_today test_moons_draw test_moons_export test_moons_page test_moons_verbs test_moons_night test_kalevala_moons test_kalevala_giant test_moons_at_scale test_moons_scale test_night test_genesis test_rename_aliases
covers: 1, 2, 3, 4, 5, 6, 7, 8, 9
criterion: ten thousand moons kept on the live store :: sampo measure moons-kept --min 10000 --window 1
covers: 1
criterion: the kept moons are graded: at least 95 percent of them carry a grounding :: sampo measure moons-grounded-share --min 0.95 --window 1
covers: 1, 4
criterion: exported: the site's catalogue index holds ten thousand kept moons :: python3 -c "exit(__import__('json').load(open('site/genesis/moons-catalogue.json'))['total'] < 10000)"
covers: 1, 6
criterion: the generations use them: Kalevala generations drew kept moons in the last 30 days :: sampo measure moons-drawn --min 1 --window 30
covers: 1, 7
## Children
k1 → T-5178  The moons store reads only what was appended  (block 1c1ff049)
k3 → T-5179  Every kept moon graded new, partial or built against tasks,…  (block a9eb14b6)
k4 → T-5180  The bar held: a sampled blind re-judge of kept moons  (block 1e6fae7a)
k5 → T-5181  Measures of the moons in sampo measure  (block b29ad7bc)
k14 → T-5182  The Moons page filters by grounding and badges a drawn moon  (block 5b31d5c3)
k2 → T-5183  Moon vectors in a compact cache with a bucketed nearest sea…  (block 462c60a9)
k8 → T-5184  A generation draws kept, grounded moons  (block 0bcfb0f7)
k6 → T-5185  The fill stops on a deadline, a yield floor or a slipped bar  (block 54063772)
k12 → T-5186  A Kalevala generation's GIANT task carries its moon draw  (block 1738228a)
k7 → T-5187  A today line missing only its opening is kept  (block cbdeb3a9)
k10 → T-5188  The moons verbs: ground, held, draw and grow --hours  (block 4fb75cb8)
k9 → T-5189  The catalogue carries grid, grounding and draw; promote sha…  (block 6cc504ad)
k11 → T-5190  The fill runs unattended: the night by deadline, the hourly…  (block a6c1088d)
k13 → T-5191  End to end: kept, grounded, exported, drawn and measured  (block 7ca07211)
