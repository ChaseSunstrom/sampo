---
id: T-6778
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/fmmoonstore.py, plugin/lib/sampo/doctor.py, plugin/lib/sampo/foresight.py, plugin/lib/sampo/louhi.py, plugin/lib/sampo/moonscale.py, plugin/lib/sampo/moonstore.py, plugin/lib/sampo/regen.py, plugin/lib/sampo/smith.py, plugin/lib/sampo/vsearch.py, plugin/tests/test_moons_export.py, plugin/tests/test_moons_fill.py, plugin/tests/test_moons_store.py, plugin/tests/test_moons_today.py, plugin/tests/test_placebench_live.py, plugin/tests/test_purpose_named.py, plugin/tests/test_smith_purpose.py, plugin/tests/test_vsearch_trigger.py]
depends_on: [T-3010, T-3051, T-4313, T-5131, T-5136, T-5138, T-5139, T-5179, T-5180, T-5183, T-5184, T-5241, T-5247]
source: user
created: 2026-11-26T01:51:12Z
updated: 2026-11-26T01:51:12Z
asked: derived
batch: [T-5135, T-5141, T-5144, T-5178, T-5185, T-5187, T-5189, T-5248]
---
# Batch: The purpose scan, and the shared local …; Sampo Code and the exam route by purpose; Verifier-guided search on an…
## Raw request
> T-5135: Child h3 of T-4316 (Hands): The purpose scan, and the shared local picker carries the job
> T-5141: Child h4 of T-4316 (Hands): Sampo Code and the exam route by purpose
> T-5144: Child h7 of T-4316 (Hands): Verifier-guided search on any failing check, the default only when measured
> T-5178: Child k1 of T-4338 (Moons at scale): The moons store reads only what was appended
> T-5185: Child k6 of T-4338 (Moons at scale): The fill stops on a deadline, a yield floor or a slipped bar
> T-5187: Child k7 of T-4338 (Moons at scale): A today line missing only its opening is kept
> T-5189: Child k9 of T-4338 (Moons at scale): The catalogue carries grid, grounding and draw; promote shares the draw lock
> T-5248: Child bench-live of T-4324 (Placed at capture): Capture-place adopt runs in the exam, and the doctor names each live use with its exam run
## Interpretation
Reading 1: do T-5135, T-5141, T-5144, T-5178, T-5185, T-5187, T-5189, T-5248 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6778. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-5135: an AST scan of plugin/lib/sampo, with models imported under any name, finds no complete call without purpose outside an allowlist of the modules later children convert (ahead, steermeter, playbooks, selfaware, hooks, bench_swe, benchtb, callcards, smith, louhi), and a planted module with such a call fails the scan; moonscale's _locals, _local and _ask pick through route for the purpose they are given, and regen and foresight name theirs — verify with `python3 plugin/tests/run.py test_purpose_named`
- [ ] T-5141: a Sampo Code run with no model named acts on route code for the whole run and asks its plan and close notes of route reasoning when no planner is named, never a profile whose avoid names the job; louhi's model calls name theirs; the test_purpose_named allowlist is empty and the scan passes — verify with `python3 plugin/tests/run.py test_smith_purpose test_purpose_named`
- [ ] T-5144: with a fake model the search fires on a failing check of a step that has no verify of its own and once half the turn budget passes with no green check; search auto is the local default only when stub paired exam rows show search beating search 1 at p below 0.05 by callcards.sign_test, else it stays off and the run says why — verify with `python3 plugin/tests/run.py test_vsearch_trigger`
- [ ] T-5178: moonstore.snapshot brings moons/index.json up to date by reading only the bytes appended to funnel.jsonl and candidates.jsonl (a counting opener shows a warm status after 100 appends to a 20,000-row synthetic store reads under 1 percent of its bytes), equals a full read after appends, a torn last line and a replaced or shrunk file, is written atomically, and moonscale.status, survivors and pace give the same numbers from it as from a full read — verify with `python3 plugin/tests/run.py test_moons_store`
- [ ] T-5185: grow --keep with hours stops at the deadline (deadline), when kept per 100 candidates over the last STALL rounds is under YIELD_FLOOR (low-yield) and when moonheld.latest is under HELD_FLOOR (bar-slipped); grow_line names each stop; the run ends with one moons_grow event whose stopped is that stop; the moons_grow and moons_funnel events carry survivors — verify with `python3 plugin/tests/run.py test_moons_fill`
- [ ] T-5187: the openings Today you cannot, Today, you can't, You can't and You cannot are written in the Today you can't form admit requires, as T-3045 did for with_this (2,521 rows were rejected for the today opening by 2026-11-19), and rows shows the normalised today line to every reader; old write rejects that now pass get a new write event through readmit; a today line saying something else stays rejected — verify with `python3 plugin/tests/run.py test_moons_today`
- [ ] T-5189: a catalogue row takes its grid from its cell (a sampo-grid moon exports as sampo), carries ground, evidence and drawn (M-NN or gen-N); the index counts each ground state; promote takes moondraw.draw_lock instead of store_lock, so it promotes while a keep run holds the store and never takes a moon a draw already took — verify with `python3 plugin/tests/run.py test_moons_export`
- [ ] T-5248: the exam models --loo --adopt path, run with stub contestants on planted rows, calls placebench.adopt with its own run id and capture-place turns live only through it; the doctor model backends line names every use whose newest decision row is model-live, capture-place and steward uses included, each with the exam run it cites, and none when none is — verify with `python3 plugin/tests/run.py test_placebench_live`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] T-5135: test_purpose_named with the alias-aware scan, the planted-module case and a stub route for the picker  <- CURRENT
2. [ ] T-5135: purpose through moonscale's picker and _ask (text when left out), then at the regen and foresight call sites
3. [ ] T-5141: test first with stub profiles
4. [ ] T-5141: purpose at the smith and louhi model call sites, then empty the allowlist
5. [ ] T-5144: test first with a fake model and stub rows
6. [ ] T-5144: vsearch.should_search and default_on, and the two trigger points in smith
7. [ ] T-5178: start after T-3051 merges: its lane adds 210 lines to moonscale.py
8. [ ] T-5178: tests first on a synthetic store; moonstore.snapshot with stored offsets and compact fates
9. [ ] T-5178: moonscale.status, survivors and pace read the snapshot; rows and fate keep their results
10. [ ] T-5185: on moonscale.py as T-3051 left it
11. [ ] T-5185: tests first with a fake clock and faked grow and funnel rounds
12. [ ] T-5185: _keep and grow take hours; the three stops; survivors in both events
13. [ ] T-5187: on moonscale.py as T-3051 left it
14. [ ] T-5187: tests first; extend the opening rule to the today line and readmit's reason match
15. [ ] T-5189: on moonscale.py as T-3051 left it
16. [ ] T-5189: tests first: a fixture store with both grids, grounding and a draw, exported to a temp folder; promote with store_lock held elsewhere
17. [ ] T-5189: catalogue and _write_catalogue fields; promote's lock
18. [ ] T-5248: plugin/lib/sampo/louhi.py: the exam models --loo --adopt branch calls placebench.adopt with the run id of the loo run, beside adopt_models
19. [ ] T-5248: plugin/lib/sampo/doctor.py: check_model_backends lists the live uses from the decision rows (not only models.shadow_uses()), each with the run models.EXAM_RUN finds in its row
20. [ ] T-5248: plugin/tests/test_placebench_live.py: the exam branch with stub contestants, the doctor line with none, one and two live uses
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-26T01:51:12Z created
## Follow-ups captured
