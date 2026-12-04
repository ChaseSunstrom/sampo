---
id: T-4339
type: FEATURE
tier: XL
status: planned
priority: normal
scope: []
depends_on: [T-4337, T-5331, T-5332, T-5333, T-5334, T-5335, T-5336, T-5337, T-5338]
source: user
created: 2026-11-11T16:56:00Z
updated: 2026-11-26T01:50:50Z
parent: T-4238
inferred_deps: [T-3312]
inferred_why: T-3312: named in its request
batched_in: T-6734
---
# Depth
## Raw request
> Milestone m4 of T-4238 (PROGRAMME 7 Kalevala: Sampo improves itself without being asked, on its own data): Depth. Outcome: Kalevala of Kalevala: a generation can improve the generation process itself to a chosen depth, and shows it runs on across compactions (T-3312)
## Interpretation
Kalevala of Kalevala: a generation can improve the generation process itself to a chosen depth, and shows it runs on across compactions (T-3312)
This milestone is part of T-4238's Design: its own full plan (Design, Breakdown, Integration) is written when it starts: sampo big plan T-4339.
## Assumptions (confidence)
## Acceptance criteria
- [ ] Kalevala of Kalevala: a generation can improve the generation process itself to a chosen depth, and shows it runs on across compactions (T-3312)
- [ ] a level above 2 chooses among setups of the generation process (towers at once, Kalevala share fraction, capabilities per seed, stage model), each variant one knob from its parent, and its chosen setup becomes the live process of the level below as an act with an undo; nothing is adopted below the signal floor
- [ ] at depth N of 3 or more each Kalevala round ticks the levels due on it: a level gathers its units graded results through the shared cache (no graded setup and scenario pair runs twice), selects behind the signal floor, spends inside its geometric budget share and wall-clock cap, and records its choice or not enough signal; depth 1 and 2 behave as today
- [ ] the stack progress lives in an append-only journal and the manifest, never in a session: a fresh process, as after a compaction, resumes at the next due tick and never repeats a tick or a graded pair; each journal line names the session that ran it and each compaction is marked
- [ ] sampo kalevala status shows one line per level (round, last choice or not enough signal, spent of its share) and how many sessions and compactions the run went across; after a compaction the session start context names the next tick of the stack
- [ ] candidates are screened cheaply first (successive halving over exam subsets and local-model rungs; only the promising few get full runs), and sampo kalevala step --dry-run at depth 4 projects Claude spend, local GPU hours and wall time per level, the Claude spend falling level over level
- [ ] the Rune page shows the stack, one ring per level with its round and last choice, from the kalevala block of genesis.json
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] write the full plan: sampo big plan T-4339, then sampo big check T-4339  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-11T16:56:00Z created
- 2026-11-18T21:01:55Z slice: T-5041 Kalevala levels: generic level and signal floor
- 2026-11-18T21:02:22Z slice: T-5043 Kalevala result cache and geometric level budget
- 2026-11-19T05:25:27Z big plan: skeleton written (Design, Breakdown, Integration)
- 2026-11-19T06:14:02Z big expand: setups=T-5331, journal=T-5332, screen=T-5333, trials=T-5334, export=T-5335, stack=T-5336, ring=T-5337, wire=T-5338
- 2026-11-19T06:24:11Z expanded by the milestone planner workflow: setups=T-5331 journal=T-5332 screen=T-5333 trials=T-5334 export=T-5335 stack=T-5336 ring=T-5337 wire=T-5338; cross-milestone file clashes ordered T-4336 first (owns the measure registry), then by milestone number
- 2026-11-26T01:50:50Z batched into T-6734
## Follow-ups captured
## Design
The finished milestone: sampo kalevala start --depth N runs Kalevala of Kalevala. Level 1 is a Rune tower, level 2 is Kalevala gens chosen by their exams, level k of 3 or more chooses among setups of the generation process run at level k-1 and adopts the best as the live process of the level below, so a generation improves how generations are made. Each Kalevala round ticks the levels due on it; every tick is one line of an append-only journal, so the run continues in any later process or session, and status shows the stack and the sessions and compactions it went across.
interface: levels.Level(name, units), levels.select(level, floor) gives a unit id or levels.NOT_ENOUGH, levels.stack(level, n, floor), in plugin/lib/sampo/levels.py (T-5041, in a lane)
interface: levelcache.run(d, setup, scenario, runner, on_error=None), has, put, count, budget(level, base, frac), split, total, ticks, due(level, rnd, every), in plugin/lib/sampo/levelcache.py (T-5043, in a lane)
interface: the manifest key depth, written by kalevala.start(p, depth) and start --depth N; status prints a depth line (T-5018, in a lane)
interface: kalevala_setups (new): KNOBS, the generation process settings a level may vary: k (towers at once, kalevala.step at kalevala.py:354), share (the fraction in kalevala.share, kalevala.py:297), caps_max (CAPS_MAX, kalevala.py:470) and stage_model (the model a tower exam run answers on, sampo exam run RUN --model); a setup is a dict id, level, parent, knobs with the id a hash of the knobs; variants(setup, n); adopt(p, level, setup_id, gain) writes kalevala/levels/L/live.json through kalevala._act (kalevala.py:690) with an undo and appends its live span (setup id, from round, at); live(p, level) reads it, defaults when none; history(p, level) gives the spans in order
interface: kalevala_journal (new): append(p, row) to kalevala/depth.jsonl, one row per level and round, a second refused; a row holds level, round (the manifest rounds count), session (c.session_id, core.py:3570), chosen or not enough signal, units, budget, spent, cache_hits, the measured wall seconds and local-model seconds, at; rows(p), resume_point(p), mark_compaction(p, sid), across(p) gives sessions, compactions, rounds; lines(p) for status; note(p) for the start context after a compaction
interface: kalevala_screen (new): halving(rungs, keep) for successive halving over cheap rungs (a scenario subset on a local stage model, then the full set on the production model) before a full run; rates(rows) gives per rung Claude spend, local seconds and wall seconds per graded pair measured from journal and cache rows, else a stated default per rung marked default; project(depth, base, frac, rates) gives per level Claude spend, local GPU hours and wall time from levelcache budget and ticks
interface: kalevala_trials (new): results(p, level, setup_id) gives per scenario closed or not from the tower exam lines (rune.exam_lines, read as kalevala._tower_scores at kalevala.py:451 does: train split, a scenario counts when every graded line of its run closed it) whose at falls inside that setup live spans; runner(p, level) is the levelcache runner, a result or pending; next(p, level, candidates) names the candidate to make live for the next span
interface: kalevala_stack (new): tick(p, rnd, runner=None, dry_run=False, deadline=None), called by kalevala.step after its round when the manifest depth is 3 or more; level k units are kalevala_setups.variants of the live setup of level k-1, screened by kalevala_screen.halving, graded through levelcache.run with the kalevala_trials runner, chosen by levels.select behind the floor and adopted by kalevala_setups.adopt; dry_run returns the projection rows and writes nothing
decision: one select (levels.py) and one cache and budget (levelcache.py); kalevala_levels.py of T-5013 duplicates both, so nothing here imports it; its wall-clock cap moves into kalevala_stack (level k cap is a base times every to the power k-1)
decision: depth 1 and 2 run exactly as today; the stack runs only at depth 3 or more
decision: budgets are a backstop, never the method: the cache, cheap screening and local models first, and the work still completes (the T-3312 steer)
decision: the stack state lives in the journal and the manifest, never in a session; a fresh process, as after a compaction, resumes from them alone
decision: an adopted setup changes what kalevala.step and kalevala.gen use, recorded as an act with an undo; nothing is adopted below the signal floor or on a tie
decision: a candidate setup gets real results only by trial: it is made live for its span of level k-1 rounds and the exam lines graded inside that span are its results; a cheap span (a scenario subset on a local stage model) screens before a full span; at the end of a tick the best behind the floor is adopted, else the parent is live again
decision: the live knobs are read where the process uses them: step takes k when --k is not given, share(p) gives its fraction of the day cap (share() with no argument stays as today for rune._kalevala, rune.py:1263), the capabilities writer takes caps_max (kalevala.py:499), and the exam run command a blocked stage names carries --model with the stage model; with no live setup each is as today
decision: local GPU hours and wall time are measured, never guessed: each journal row carries its tick wall and local-model seconds and the projection reads those rates; a rung with no measured row shows its default and says so (no rate source exists: models.note_call rows carry no duration, models.py:74)
decision: hooks stay cheap: PreCompact and the compact branch of SessionStart do one existence check and return when there is no journal
note: relied on, in lanes: T-5041 (levels: stack), T-5043 (levelcache: screen, trials, stack), T-5018 (the depth key: journal, wire), T-3265 (step deadline and loop, which rewrite kalevala.step: wire passes the per-level wall-clock cap through that deadline). T-3312 is the original request this plan delivers and closes with it; T-5013 overlaps T-5041 and T-5043 and is left to fold or drop at merge
note: each new module gets its fm shim, a MASTER.md bullet and a docs/map line (the lane brief standing rule); docs/map/files-lib-2.md has about 3.5 KB of its 90 KB cap left and T-5041, T-4336 and T-4337 add lines there, so the Depth modules map lines go to docs/map/files-lib-3.md
note: kalevala.py also changes in lanes T-3843, T-3326, T-5037, T-5014 and T-5025 (additions, none a rewrite; the last three land first through the milestone chain T-4336, T-4337); only wire edits kalevala.py here and it lands last, so it merges onto them once
## Breakdown
[setups] Generation-process setups a level chooses among
type: FEATURE
tier: M
files: plugin/lib/sampo/kalevala_setups.py, plugin/tests/test_kalevala_setups.py
covers: 2
criterion: a setup is the generation process knobs (k, share, caps_max, stage_model) with an id hashed from its knobs and a parent; variants each change one knob to a neighbouring allowed value and never repeat a known setup; an unknown knob or a value outside its range is refused; adopt writes the level live setup as a kalevala act whose undo restores the parent and appends its live span; live reads it back and gives the defaults when none; history gives the spans in order :: python3 plugin/tests/run.py test_kalevala_setups
step: write plugin/tests/test_kalevala_setups.py red first (ids stable by knob content, one-knob variants, refusals, adopt act and undo, spans, live defaults), then plugin/lib/sampo/kalevala_setups.py with KNOBS, variants, adopt, live, history

[journal] The depth journal: the stack runs on across sessions and compactions
type: FEATURE
tier: M
files: plugin/lib/sampo/kalevala_journal.py, plugin/lib/sampo/hooks.py, plugin/tests/test_kalevala_journal.py
covers: 4, 5
criterion: append writes one row per level and round to kalevala/depth.jsonl and refuses a second; a fresh process reads resume_point from the journal alone; a torn last line is skipped; mark_compaction and the rows session ids give across() its sessions and compactions; lines() prints one row per level (round, last choice or not enough signal, spent of its share); after a compaction SessionStart adds one line naming the next tick at depth 3 or more and nothing otherwise; PreCompact with no journal does one existence check and returns :: python3 plugin/tests/run.py test_kalevala_journal
step: tests first, then kalevala_journal.py: append, rows, resume_point, mark_compaction, across, lines, note
step: hooks.py: pre_compact calls kalevala_journal.mark_compaction and the compact branch of SessionStart appends kalevala_journal.note(p), each inside try, one existence check when there is no journal

[screen] Cheap screening first and the measured per-level projection
type: FEATURE
tier: M
files: plugin/lib/sampo/kalevala_screen.py, plugin/tests/test_kalevala_screen.py
covers: 6
criterion: halving keeps the top share at each cheaper rung (a scenario subset on a local stage model, then the full set) so only the promising few reach a full run, ties kept in a stable order; rates reads per rung Claude spend, local seconds and wall seconds per graded pair from journal and cache rows and marks a rung with none as default; project(depth, base, frac, rates) gives per level Claude spend, local GPU hours and wall time, the Claude spend falling level over level and the total under twice the level 1 budget :: python3 plugin/tests/run.py test_kalevala_screen
step: tests first, then kalevala_screen.py: halving(rungs, keep), rates(rows) and project(depth, base, frac, rates) on levelcache budget and ticks

[trials] A candidate setup is graded by trial spans of real rounds
type: FEATURE
tier: M
files: plugin/lib/sampo/kalevala_trials.py, plugin/tests/test_kalevala_trials.py
after: setups
covers: 3
criterion: on a fixture project with fake tower exam lines and two live spans, results gives each setup only the scenarios closed by runs graded inside its own spans (train split, a scenario counts when every graded line of its run closed it); a setup never live is pending; the runner through levelcache.run grades no setup and scenario pair twice across rounds or processes; next names an untried candidate first and none once all are graded :: python3 plugin/tests/run.py test_kalevala_trials
step: tests first, then kalevala_trials.py: results, runner, next, on kalevala_setups.history and rune.exam_lines

[stack] The level stack ticks the due levels and changes the process below
type: FEATURE
tier: M
files: plugin/lib/sampo/kalevala_stack.py, plugin/tests/test_kalevala_stack.py
after: setups, journal, screen, trials
covers: 2, 3, 4, 6
criterion: on a fixture project at depth 3 with a fake runner, tick runs level 3 only on its due rounds; its units are one-knob variants of the live setup, screened by halving before full spans and chosen by levels.select behind the floor; the chosen setup is adopted as an act with an undo, below the floor or on a tie the parent stays live and the journal row says not enough signal; a tick stops at its budget share or deadline and records its spend, wall and local seconds and cache hits; a new process between rounds resumes from the journal and repeats no tick and no graded pair; dry_run returns per-level projection rows and writes nothing :: python3 plugin/tests/run.py test_kalevala_stack
step: tests first, then kalevala_stack.tick(p, rnd, runner, dry_run, deadline) with the per-level wall-clock cap and budget share

[wire] Kalevala step runs the stack and reads the live setup
type: FEATURE
tier: M
files: plugin/lib/sampo/kalevala.py, plugin/tests/test_kalevala_depth_run.py
after: stack
covers: 2, 3, 5, 6
criterion: with no live setup step, share, the capabilities file and the stage commands are as today; with a live setup step runs at most its k towers, share(p) gives its fraction of the day cap, a tower capabilities.md holds its caps_max newest rows and the exam run command a blocked stage names carries --model with its stage model; at depth 3 step ticks the stack after its round, at depth 1 and 2 it never calls tick; status prints one line per level and the sessions and compactions the run went across; step --dry-run at depth 4 prints per level Claude spend, local GPU hours and wall time and writes nothing :: python3 plugin/tests/run.py test_kalevala_depth_run
step: tests first, then kalevala.py reads the live knobs: k in step, share(p), caps_max in the capabilities writer, the stage model on the exam run command
step: step calls kalevala_stack.tick at depth 3 or more inside its deadline; status prints kalevala_journal.lines and across, step --dry-run prints the projection

[export] genesis.json carries the level stack
type: FEATURE
tier: M
files: plugin/lib/sampo/rune.py, plugin/tests/test_genesis_levels.py
after: journal
covers: 7
criterion: the kalevala block of genesis.json carries levels from the journal (level, round, last choice or not enough signal, spent of its share, sessions, compactions), absent below depth 3, and a damaged or torn journal never breaks the export :: python3 plugin/tests/run.py test_genesis_levels
step: tests first; rune._kalevala (rune.py:1227) adds the levels block from kalevala_journal.rows and across

[ring] The Rune page draws the stack, one ring per level
type: FEATURE
tier: M
files: site/genesis/genesis.js, site/genesis/genesis.css, plugin/tests/test_genesis_rings.py
after: export
covers: 7
criterion: genesis.js run under node with a stub DOM draws one ring per level of the kalevala block with its round and last choice or not enough signal, nothing when the block has no levels, and escapes a hostile choice text :: python3 plugin/tests/run.py test_genesis_rings
step: tests first, with the stub DOM in the test itself (plugin/tests/genesis_page.js belongs to T-4338 k14), then genesis.js draws the rings in the Kalevala section and genesis.css styles them in both themes and at phone width
## Integration
criterion: every Depth part is green together with the Kalevala, Rune and hook suites it touches, the in-lane level, cache and depth-flag slices included :: python3 plugin/tests/run.py test_kalevala_setups test_kalevala_journal test_kalevala_screen test_kalevala_trials test_kalevala_stack test_kalevala_depth_run test_genesis_levels test_genesis_rings test_levels test_levelcache test_kalevala_depth test_kalevala test_kalevala_live test_kalevala_fleet test_genesis test_hooks
covers: 1
## Children
setups → T-5331  Generation-process setups a level chooses among  (block c1bd8ccf)
journal → T-5332  The depth journal: the stack runs on across sessions and co…  (block 0eddbd97)
screen → T-5333  Cheap screening first and the measured per-level projection  (block 7108f4f3)
trials → T-5334  A candidate setup is graded by trial spans of real rounds  (block 6abff6ec)
export → T-5335  genesis.json carries the level stack  (block 6aa9b942)
stack → T-5336  The level stack ticks the due levels and changes the proces…  (block 1650c762)
ring → T-5337  The Rune page draws the stack, one ring per level  (block 93abf0d2)
wire → T-5338  Kalevala step runs the stack and reads the live setup  (block 1d52cdc2)
