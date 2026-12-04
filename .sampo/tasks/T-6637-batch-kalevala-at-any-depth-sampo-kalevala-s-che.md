---
id: T-6637
type: FEATURE
tier: L
status: blocked
priority: normal
scope: [plugin/lib/sampo/kalevala_screen.py, plugin/lib/sampo/kalevala_stack.py, plugin/lib/sampo/kalevala_trials.py, plugin/tests/test_genesis_rings.py, plugin/tests/test_kalevala_screen.py, plugin/tests/test_kalevala_stack.py, plugin/tests/test_kalevala_trials.py, site/genesis/genesis.css, site/genesis/genesis.js]
depends_on: [T-3249, T-3265, T-3282, T-5041, T-5043, T-5182, T-5331, T-5332, T-5335]
source: user
created: 2026-11-26T01:49:54Z
updated: 2026-12-03T12:49:50Z
asked: derived
batch: [T-3312, T-5333, T-5334, T-5336, T-5337]
---
# Batch: Kalevala at any depth: sampo kalevala s…; Cheap screening first and the measured …; A candidate setup is graded …
## Raw request
> T-3312: Kalevala at any depth: sampo kalevala start --depth N stacks N levels of genesis, each level choosing among setups of the level below by their measured results
> T-5333: Child screen of T-4339 (Depth): Cheap screening first and the measured per-level projection
> T-5334: Child trials of T-4339 (Depth): A candidate setup is graded by trial spans of real rounds
> T-5336: Child stack of T-4339 (Depth): The level stack ticks the due levels and changes the process below
> T-5337: Child ring of T-4339 (Depth): The Rune page draws the stack, one ring per level
## Interpretation
Reading 1: do T-3312, T-5333, T-5334, T-5336, T-5337 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6637. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-3312: depth 1 is Rune (one genesis), depth 2 is today's Kalevala (towers chosen by their exams), depth N adds a level whose units are whole level-(N-1) setups; one generic level type, no per-depth code — verify with `python3 plugin/tests/run.py test_kalevala`
- [ ] T-3312: a level only selects when the level below has graded results with enough samples to tell setups apart (the exam-signal floor from T-3282); below the floor it reports 'not enough signal' instead of choosing — verify with `python3 plugin/tests/run.py test_kalevala`
- [ ] T-3312: each level gets a budget share and a wall-clock cap; the live Rune page shows the stack (T-3266's city view, one ring per level) — verify with `python3 plugin/tests/run.py test_kalevala test_site`
- [ ] T-3312: every depth does all its work, fast and cheap per result, not by being capped: no level reruns a graded setup (one shared cache of results keyed by setup and scenario, reused by every level above), candidates are screened by local GPU models and exam subsets and only the promising few get full runs and Claude sessions (successive halving), upper levels act on lower results as they land rather than waiting for whole rounds, and idle local capacity is used first; a depth-4 dry run reports projected Claude spend, local GPU hours and wall time per level, and the Claude spend per kept improvement falls level over level — verify with `python3 plugin/tests/run.py test_kalevala`
- [ ] T-5333: halving keeps the top share at each cheaper rung (a scenario subset on a local stage model, then the full set) so only the promising few reach a full run, ties kept in a stable order; rates reads per rung Claude spend, local seconds and wall seconds per graded pair from journal and cache rows and marks a rung with none as default; project(depth, base, frac, rates) gives per level Claude spend, local GPU hours and wall time, the Claude spend falling level over level and the total under twice the level 1 budget — verify with `python3 plugin/tests/run.py test_kalevala_screen`
- [ ] T-5334: on a fixture project with fake tower exam lines and two live spans, results gives each setup only the scenarios closed by runs graded inside its own spans (train split, a scenario counts when every graded line of its run closed it); a setup never live is pending; the runner through levelcache.run grades no setup and scenario pair twice across rounds or processes; next names an untried candidate first and none once all are graded — verify with `python3 plugin/tests/run.py test_kalevala_trials`
- [ ] T-5336: on a fixture project at depth 3 with a fake runner, tick runs level 3 only on its due rounds; its units are one-knob variants of the live setup, screened by halving before full spans and chosen by levels.select behind the floor; the chosen setup is adopted as an act with an undo, below the floor or on a tie the parent stays live and the journal row says not enough signal; a tick stops at its budget share or deadline and records its spend, wall and local seconds and cache hits; a new process between rounds resumes from the journal and repeats no tick and no graded pair; dry_run returns per-level projection rows and writes nothing — verify with `python3 plugin/tests/run.py test_kalevala_stack`
- [ ] T-5337: genesis.js run under node with a stub DOM draws one ring per level of the kalevala block with its round and last choice or not enough signal, nothing when the block has no levels, and escapes a hostile choice text — verify with `python3 plugin/tests/run.py test_genesis_rings`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] T-3312: generic level: units, select, budget, cap  <- CURRENT
2. [ ] T-3312: signal floor gate from T-3282
3. [ ] T-3312: depth flag and status; page view
4. [ ] T-5333: tests first, then kalevala_screen.py: halving(rungs, keep), rates(rows) and project(depth, base, frac, rates) on levelcache budget and ticks
5. [ ] T-5334: tests first, then kalevala_trials.py: results, runner, next, on kalevala_setups.history and rune.exam_lines
6. [ ] T-5336: tests first, then kalevala_stack.tick(p, rnd, runner, dry_run, deadline) with the per-level wall-clock cap and budget share
7. [ ] T-5337: tests first, with the stub DOM in the test itself (plugin/tests/genesis_page.js belongs to T-4338 k14), then genesis.js draws the rings in the Kalevala section and genesis.css styles them in both themes and at phone width
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-26T01:49:54Z created
- 2026-12-03T12:49:50Z blocked: L task: lane brief refuses L tiers until T-10304 (lane brief takes an L task) lands; it is accepted and in the priority landing wave; unblock and brief it to a Sonnet builder then
## Follow-ups captured
