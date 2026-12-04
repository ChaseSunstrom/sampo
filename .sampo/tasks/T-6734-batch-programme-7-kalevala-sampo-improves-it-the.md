---
id: T-6734
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/kalevala_giant.py, plugin/lib/sampo/night.py, plugin/tests/test_kalevala_moons.py, plugin/tests/test_moons_at_scale.py, plugin/tests/test_moons_night.py]
depends_on: [T-3265, T-5005, T-5014, T-5178, T-5179, T-5180, T-5181, T-5182, T-5183, T-5184, T-5185, T-5187, T-5188, T-5189, T-5293, T-5321, T-5322, T-5323, T-5324, T-5325, T-5326, T-5327, T-5328, T-5329, T-5330, T-5331, T-5332, T-5333, T-5334, T-5335, T-5336, T-5337, T-5338]
source: user
created: 2026-11-26T01:50:49Z
updated: 2026-11-26T01:50:49Z
asked: derived
batch: [T-4238, T-4336, T-4337, T-4338, T-4339, T-5186, T-5190, T-5191]
inferred_deps: [T-3042, T-3057]
inferred_why: T-3042: named in its request; T-3057: named in its request
---
# Batch: PROGRAMME 7 Kalevala: Sampo improves it…; The inputs; A generation is a GIANT task; Moons at scale; Depth; A Kal…
## Raw request
> T-4238: PROGRAMME 7 Kalevala: Sampo improves itself without being asked, on its own data
> T-4336: Milestone m1 of T-4238 (PROGRAMME 7 Kalevala: Sampo improves itself without being asked, on its own data): The inputs. Outcome: the direction's scorecard and the long-horizon exam against plain Claude Code run on a schedule and feed the next generation's pack (T-3845, T-3057, T-3365)
> T-4337: Milestone m2 of T-4238 (PROGRAMME 7 Kalevala: Sampo improves itself without being asked, on its own data): A generation is a GIANT task. Outcome: sampo kalevala gen writes a GIANT task: plan, check, expand, run, review; its close records what landed and each item's measured effect
> T-4338: Milestone m3 of T-4238 (PROGRAMME 7 Kalevala: Sampo improves itself without being asked, on its own data): Moons at scale. Outcome: ten thousand kept moonshots, grounded, exported and used by the generations (T-3042, T-3310, T-3051)
> T-4339: Milestone m4 of T-4238 (PROGRAMME 7 Kalevala: Sampo improves itself without being asked, on its own data): Depth. Outcome: Kalevala of Kalevala: a generation can improve the generation process itself to a chosen depth, and shows it runs on across compactions (T-3312)
> T-5186: Child k12 of T-4338 (Moons at scale): A Kalevala generation's GIANT task carries its moon draw
> T-5190: Child k11 of T-4338 (Moons at scale): The fill runs unattended: the night by deadline, the hourly tick when idle
> T-5191: Child k13 of T-4338 (Moons at scale): End to end: kept, grounded, exported, drawn and measured
## Interpretation
Reading 1: do T-4238, T-4336, T-4337, T-4338, T-4339, T-5186, T-5190, T-5191 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6734. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-4238: each generation records what landed and its measured effect — verify with `sampo kalevala --help`
- [ ] T-4336: each generation records what landed and its measured effect — verify with `sampo kalevala --help`
- [ ] T-4336: the direction's scorecard is computed on the hourly tick and the long-horizon exam's foreman and plain arms run weekly when due, unattended and inside the night budget (T-3845, T-5038, T-3365) — verify with `python3 plugin/tests/run.py test_scorecard test_night`
- [ ] T-4336: each Kalevala gen snapshots the direction's scorecard into its manifest and gen-N/setup.md, every tower pack names the measures past their bar and a long-horizon row that is not ahead, and select records each measure before and after — verify with `python3 plugin/tests/run.py test_kalevala_inputs`
- [ ] T-4336: each gen snapshots every registered sampo measure (accept-to-live now; the local-model gap and avoidable steers as their milestones register them) over a 7-day window and select records each one before and after — verify with `python3 plugin/tests/run.py test_kalevala_inputs`
- [ ] T-4336: sampo measure scorecard-past-bar, long-horizon-lead and long-horizon-graded read the inputs in their own units and exit 1 past --max, under --min or with no row in the window — verify with `python3 plugin/tests/run.py test_measure_inputs`
- [ ] T-4337: sampo kalevala gen writes a GIANT task: plan, check, expand, run, review; its close records what landed and each item's measured effect
- [ ] T-4337: gen expands its GIANT at once, one milestone task per tower naming its tower and the exam run it starts from, and each kalevala step round closes a tower's milestone once that tower grades a new exam run (blocked while the tower is paused)
- [ ] T-4337: a judged generation has a review: what shipped in its window and the user's avoidable steers as its misses, in gen-N/review.md and the GIANT's Review section, with no model call
- [ ] T-4337: select N reviews, judges and closes the gen's GIANT: its Landed rows and landed share go on the gen record, the ledger and the GIANT's brief; it waits while the share is under the floor and a milestone can still land; a round runs it once every milestone has closed
- [ ] T-4337: sampo measure generation-landed-share reads each judged generation's landed share and exits 1 under --min
- [ ] T-4338: ten thousand kept moonshots, grounded, exported and used by the generations (T-3042, T-3310, T-3051)
- [ ] T-4338: The fill runs unattended and bounded: grow --keep stops at its deadline, a yield floor or a slipped bar; the night fills its slot by deadline and the hourly tick keeps one fill running while kept is under 10,000 — verify with `python3 plugin/tests/run.py test_moons_fill test_moons_night`
- [ ] T-4338: The store scales past 250,000 candidates: status, survivors and pace read a snapshot brought up to date from appended bytes only, and vectors live in a compact cache with a bucketed nearest search — verify with `python3 plugin/tests/run.py test_moons_store test_moons_vectors`
- [ ] T-4338: Every kept moon is grounded: new, partial or built, with task ids, verbs or modules as evidence, model-free, regraded when its text or the ledger changes — verify with `python3 plugin/tests/run.py test_moons_ground`
- [ ] T-4338: The bar held: a sampled blind re-judge of kept moons records a held rate, and the fill stops when it falls under its floor — verify with `python3 plugin/tests/run.py test_moons_held test_moons_fill`
- [ ] T-4338: Exported: every kept moon is in the catalogue with its grid taken from its cell, its grounding and its draw, and the Moons page filters by grounding — verify with `python3 plugin/tests/run.py test_moons_export`
- [ ] T-4338: Used by the generations: each Kalevala generation draws kept new or partial moons into its GIANT task, none drawn twice and never a built one — verify with `python3 plugin/tests/run.py test_moons_draw test_kalevala_moons`
- [ ] T-4338: Measured: sampo measure moons-kept, moons-kept-per-day, moons-grounded-share, moons-held and moons-drawn read the ledger and exit 1 on a miss — verify with `python3 plugin/tests/run.py test_measure_moons`
- [ ] T-4338: More of what is written survives: a today line missing only its opening is normalised at write and the old rejects re-admitted — verify with `python3 plugin/tests/run.py test_moons_today`
- [ ] T-4339: Kalevala of Kalevala: a generation can improve the generation process itself to a chosen depth, and shows it runs on across compactions (T-3312)
- [ ] T-4339: a level above 2 chooses among setups of the generation process (towers at once, Kalevala share fraction, capabilities per seed, stage model), each variant one knob from its parent, and its chosen setup becomes the live process of the level below as an act with an undo; nothing is adopted below the signal floor
- [ ] T-4339: at depth N of 3 or more each Kalevala round ticks the levels due on it: a level gathers its units graded results through the shared cache (no graded setup and scenario pair runs twice), selects behind the signal floor, spends inside its geometric budget share and wall-clock cap, and records its choice or not enough signal; depth 1 and 2 behave as today
- [ ] T-4339: the stack progress lives in an append-only journal and the manifest, never in a session: a fresh process, as after a compaction, resumes at the next due tick and never repeats a tick or a graded pair; each journal line names the session that ran it and each compaction is marked
- [ ] T-4339: sampo kalevala status shows one line per level (round, last choice or not enough signal, spent of its share) and how many sessions and compactions the run went across; after a compaction the session start context names the next tick of the stack
- [ ] T-4339: candidates are screened cheaply first (successive halving over exam subsets and local-model rungs; only the promising few get full runs), and sampo kalevala step --dry-run at depth 4 projects Claude spend, local GPU hours and wall time per level, the Claude spend falling level over level
- [ ] T-4339: the Rune page shows the stack, one ring per level with its round and last choice, from the kalevala block of genesis.json
- [ ] T-5186: kalevala gen's GIANT task Design gains one input line per drawn moon (id, title, grounding and evidence); the draw is picked dry before the project lock and recorded with block gen-N only after the task is saved, so a rerun for the same gen draws nothing; a project with no kept moon writes none and the task still passes big check — verify with `python3 plugin/tests/run.py test_kalevala_moons`
- [ ] T-5190: the night's moons grow runs --keep 10000 --hours inside JOB_TIMEOUT instead of 250 calls, then a small local moons held, and moons ground runs every night a kept moon exists; the timer's tick (never the Stop hook's sweep) starts one detached grow --keep 10000 --hours 1 --local-only at nice 19 only while kept is under TARGET, no grow holds the store, a local model answers, the box is not busy, the project is not sensitive and no fill stopped on low-yield or bar-slipped in the last 24 hours — verify with `python3 plugin/tests/run.py test_moons_night`
- [ ] T-5191: on a temp project with faked models a keep run fills a small target, ground grades every kept moon, export writes them all with grid and grounding, a Kalevala gen draws from them while a keep run holds the store, and sampo measure moons-kept passes at that target and fails one above it — verify with `python3 plugin/tests/run.py test_moons_at_scale`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] T-4238: the scorecard (T-3845) and the long-horizon exam as the loop's inputs  <- CURRENT
2. [ ] T-4238: a generation is a GIANT task: plan, expand, run, review
3. [ ] T-4238: moons at scale, kept and used (T-3042, T-3310, T-3051)
4. [ ] T-4238: depth: Kalevala of Kalevala (T-3312)
5. [ ] T-4336: write the full plan: sampo big plan T-4336, then sampo big check T-4336
6. [ ] T-4337: write the full plan: sampo big plan T-4337, then sampo big check T-4337
7. [ ] T-4338: write the full plan: sampo big plan T-4338, then sampo big check T-4338
8. [ ] T-4339: write the full plan: sampo big plan T-4339, then sampo big check T-4339
9. [ ] T-5186: tests first on T-5014's fixture once it is merged; giant_task calls moondraw.draw
10. [ ] T-5190: start after T-3265 merges: it rewrites night.jobs and _kalevala_rounds
11. [ ] T-5190: tests first on night.jobs and night.tick with the model probe, store lock, load and the last moons_grow event faked
12. [ ] T-5190: the jobs and tick changes; the started fill's pid kept so the next tick sees it running; tick's docstring names the child
13. [ ] T-5191: one test class driving the verbs through the CLI on a temp project, on T-5005's measure and T-5014's GIANT task
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-26T01:50:49Z created
## Follow-ups captured
