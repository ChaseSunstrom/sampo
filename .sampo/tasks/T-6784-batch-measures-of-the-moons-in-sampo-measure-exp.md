---
id: T-6784
type: FEATURE
tier: M
status: planned
priority: normal
scope: [docs/map/files-lib-3.md, docs/map/files-lib-4.md, plugin/lib/sampo/bench.py, plugin/lib/sampo/big.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/measure.py, plugin/lib/sampo/update.py, plugin/lib/sampo/yardrun.py, plugin/tests/test_express_adopt.py, plugin/tests/test_express_measure.py, plugin/tests/test_measure_moons.py, plugin/tests/test_measure_reach.py, plugin/tests/test_measure_yardstick.py, plugin/tests/test_update_from.py, plugin/tests/test_yardrun.py]
depends_on: [T-3881, T-4246, T-5005, T-5006, T-5007, T-5008, T-5009, T-5010, T-5023, T-5104, T-5116, T-5118, T-5198, T-5201, T-5203, T-5323, T-5327]
source: user
created: 2026-11-26T01:51:15Z
updated: 2026-11-26T01:51:15Z
asked: derived
batch: [T-5181, T-5195, T-5196, T-5200, T-5202, T-5204, T-5205, T-5206]
---
# Batch: Measures of the moons in sampo measure; Express measures read from the land led…; Big adopt and big fold leave a…
## Raw request
> T-5181: Child k5 of T-4338 (Moons at scale): Measures of the moons in sampo measure
> T-5195: Child measure of T-4310 (The express lane): Express measures read from the land ledger
> T-5196: Child adopt of T-4310 (The express lane): Big adopt and big fold leave an express item on its own
> T-5200: Child c6 of T-4311 (Other machines within a minute): A box takes a head this machine pushed
> T-5202: Child c5 of T-4311 (Other machines within a minute): Two measures hold the minute
> T-5204: Child c4 of T-4314 (The yardstick): The gap is a measure every milestone holds
> T-5205: Child c2 of T-4314 (The yardstick): yardrun pins one task set and runs it on either arm
> T-5206: Child c3 of T-4314 (The yardstick): sampo bench yardstick pin and run on the command line
## Interpretation
Reading 1: do T-5181, T-5195, T-5196, T-5200, T-5202, T-5204, T-5205, T-5206 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6784. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-5181: each measure names its ledger kinds, unit and aggregate; sampo measure moons-kept, moons-kept-per-day, moons-grounded-share, moons-held and moons-drawn read synthetic moons_grow, moons_funnel, moons_ground, moons_held and moons_drawn events in the window, print the value in its unit (not minutes), exit 1 when it misses --min or --max or when no event is in the window with a bound given; accept-to-live and accept-to-pushed print and judge as before — verify with `python3 plugin/tests/run.py test_measure_moons test_measure`
- [ ] T-5195: from land_train events that name their express lanes, sampo measure express-to-live prints their median, express-behind is held at its maximum and exits 1 when an express lane waited behind an ordinary train started after its accept, and an event without express counts no lane — verify with `python3 plugin/tests/run.py test_express_measure`
- [ ] T-5196: sampo big adopt and sampo big fold refuse a PERFORMANCE, SECURITY or urgent item with the reason and the way past it, change nothing when they refuse, and take it with --anyway — verify with `python3 plugin/tests/run.py test_express_adopt`
- [ ] T-5200: sampo update --from REF --json in a fixture clone fast-forwards the checked-out branch, whatever its name, to REF without fetching origin, writes the update record and event, refuses a dirty tree, a diverged history and a missing REF with one line each and changes nothing, and after a move calls reach.tell for the old head to REF — verify with `python3 plugin/tests/run.py test_update_from`
- [ ] T-5202: sampo measure merge-to-sessions and merge-to-boxes print the windowed medians from seeded reach_sessions and box_live events, exit 1 over --max 1, count a refused or unreachable box as a miss, and exit 1 on an empty window under a bound — verify with `python3 plugin/tests/run.py test_measure_reach`
- [ ] T-5204: sampo measure yardstick-gap, yardstick-gap:KIND and yardstick-suites read the newest paired recorded row in the window (an unpaired row is passed over), print points, exit 1 past --max, under --min or with no row, and an unknown kind is a usage error naming the kinds — verify with `python3 plugin/tests/run.py test_measure_yardstick`
- [ ] T-5205: yardrun.pin writes one set; yardrun.run on arm local and on arm claude hands the same SWE ids, Terminal-Bench ids and long exam run to fake runners (the claude replay with a limit of every pinned goal); a suite that cannot run is skipped with its reason in the run record; the recorded gap is paired, counts only the newest run of each arm on the pinned ids and names both models — verify with `python3 plugin/tests/run.py test_yardrun`
- [ ] T-5206: sampo bench yardstick pin and sampo bench yardstick run --arm local or --arm claude reach yardrun with their flags and print the set and the run record (or --json); a bad --arm is a usage error; run is refused while Sampo is paused; plain sampo bench yardstick still prints the table — verify with `python3 plugin/tests/run.py test_yardrun`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] T-5181: on T-5005's registry once it is merged  <- CURRENT
2. [ ] T-5181: tests first with synthetic ledger events in and out of the window
3. [ ] T-5181: per-measure kinds, unit and aggregate in MEASURES; read asks the ledger for the measure's kinds; one function per moons measure
4. [ ] T-5195: measure.py registers express-to-live and express-behind and lets a measure name its statistic (max for express-behind, median by default), the printed line naming it
5. [ ] T-5195: the sampo measure help in cli.py names the two measures and says a bound holds the statistic of the measure
6. [ ] T-5195: tests in plugin/tests/test_express_measure.py on synthetic land_train events
7. [ ] T-5196: in big.py _adopt and _fold_refusal refuse an item train.is_express names unless args.anyway, before anything is written, saying it would wait on big/PARENT instead of taking the first train
8. [ ] T-5196: the --anyway help of sampo big in cli.py names adopt as well as fold
9. [ ] T-5196: tests in plugin/tests/test_express_adopt.py
10. [ ] T-5200: failing tests over a fixture clone holding a sampo-latest ref, with a dirty case, a diverged case and a stand-in reach.tell
11. [ ] T-5200: a --from REF source in update.py beside origin main (no fetch, no branch rule; the dirty, diverged, lock, record and undo rules kept), the flag in the update parser in cli.py, and reach.tell after a move
12. [ ] T-5202: failing tests over a seeded ledger
13. [ ] T-5202: two functions and two MEASURES lines, and the event filter of measure.read widened to the two new events
14. [ ] T-5204: write test_measure_yardstick on a temp state dir with recorded rows (paired and unpaired, in and out of the window), then the file-backed measures and their unit in measure.py and the measure line in docs/map/files-lib-3.md
15. [ ] T-5205: write test_yardrun with fake bench_swe.run, benchtb.run_bench, long.run, long.grade and a fake budget check, then yardrun.pin, yardrun.run and the run record
16. [ ] T-5205: record the paired gap row through the T-5009 ledger and add the yardrun line to docs/map/files-lib-4.md
17. [ ] T-5206: add a CLI class to test_yardrun that calls the bench verb in process with yardrun patched, then the pin and run sub-verbs under the yardstick parser in cli.py and their dispatch in bench.cmd_bench
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-26T01:51:15Z created
## Follow-ups captured
