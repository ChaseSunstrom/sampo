---
id: T-6729
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/train.py, plugin/tests/test_land_train_times.py]
depends_on: [T-5004, T-5066, T-5067, T-5082, T-5083, T-5084, T-5085, T-5086, T-5087, T-5088, T-5089, T-5090, T-5091, T-5092, T-5093, T-5094, T-5095, T-5096, T-5097, T-5098, T-5099, T-5100, T-5101, T-5102, T-5103, T-5104, T-5105, T-5106, T-5107, T-5108, T-5109, T-5110, T-5111, T-5112, T-5113, T-5114, T-5115, T-5116, T-5117, T-5118, T-5119, T-5192, T-5193, T-5194, T-5195, T-5196, T-5197, T-5198, T-5199, T-5200, T-5201, T-5202]
source: user
created: 2026-11-26T01:50:47Z
updated: 2026-11-26T01:50:47Z
asked: derived
batch: [T-4232, T-4307, T-4308, T-4309, T-4310, T-4311, T-4312, T-5068]
---
# Batch: PROGRAMME 1 Fast path: a change takes e…; The land never waits for a ship; Live at once, proved behind; Tests co…
## Raw request
> T-4232: PROGRAMME 1 Fast path: a change takes effect in minutes, at a tenth of the CPU
> T-4307: Milestone m1 of T-4232 (PROGRAMME 1 Fast path: a change takes effect in minutes, at a tenth of the CPU): The land never waits for a ship. Outcome: trains run back to back with one coalesced ship behind them; every land line carries its time; sampo measure exists and reports accept-to-live and accept-to-pushed (first child: T-4239)
> T-4308: Milestone m2 of T-4232 (PROGRAMME 1 Fast path: a change takes effect in minutes, at a tenth of the CPU): Live at once, proved behind. Outcome: a lane whose own affected tests and the hook smoke pass is on the build branch within minutes; the full gate runs behind on the merged head; a red head is reverted automatically and the hooks can never be bricked by a bad tree
> T-4309: Milestone m3 of T-4232 (PROGRAMME 1 Fast path: a change takes effect in minutes, at a tenth of the CPU): Tests cost what changed. Outcome: results are cached by content hash across lanes, trains and ship; a change to one function of a hub file selects the tests that reach it; a failure's name and traceback are read from the first run everywhere a second run exists today
> T-4310: Milestone m6 of T-4232 (PROGRAMME 1 Fast path: a change takes effect in minutes, at a tenth of the CPU): The express lane. Outcome: a performance or safety fix takes the first train by rule and is live before the batch it was found in closes
> T-4311: Milestone m4 of T-4232 (PROGRAMME 1 Fast path: a change takes effect in minutes, at a tenth of the CPU): Other machines within a minute. Outcome: a landed change reaches the other sessions and boxes within a minute of the merge, and a running session picks up new hook code without a restart where the harness allows
> T-4312: Milestone m5 of T-4232 (PROGRAMME 1 Fast path: a change takes effect in minutes, at a tenth of the CPU): Ten percent CPU at a hundred agents. Outcome: per-verb CPU budgets are gated at merge, the hook path and the test runner's process fan-out are cut to the measured goal, and each Rust decision is recorded with its number
> T-5068: Child c3 of T-4307 (The land never waits for a ship): Every land summary line names its train's time
## Interpretation
Reading 1: do T-4232, T-4307, T-4308, T-4309, T-4310, T-4311, T-4312, T-5068 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6729. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-4232: accept-to-live median is under 15 minutes over a day of landings, from the ledger — verify with `sampo status --json`
- [ ] T-4307: accept-to-live median is under 15 minutes over a day of landings, from the ledger — verify with `sampo status --json`
- [ ] T-4308: a lane whose own affected tests and the hook smoke pass is on the build branch within minutes; the full gate runs behind on the merged head; a red head is reverted automatically and the hooks can never be bricked by a bad tree
- [ ] T-4308: in live mode a lane whose recorded lane check is green at its tip lands after only its interaction tests (what both it and trunk since its merge-base reach), the hook smoke and the front checks run on the merged tree; every other configured check and the whole suite run behind on the merged head
- [ ] T-4308: the behind gate runs every check the front skipped, and sampo ship pushes a head only when every configured check passed on its code tree (in front, behind, or in its own run)
- [ ] T-4308: a red behind run is pinned on the pending merge whose recorded reach holds the red class and that merge is reverted by code, with no bisection run when one merge alone reaches it
- [ ] T-4308: when the live tree fails to import, or its guard or TaskCompleted gate raises, the hook answers from the newest tree whose hook smoke passed (the green ref), never from a red HEAD and never by blocking every call, and sampo doctor names the fallback
- [ ] T-4309: results are cached by content hash across lanes, trains and ship; a change to one function of a hub file selects the tests that reach it; a failure's name and traceback are read from the first run everywhere a second run exists today
- [ ] T-4309: every place that runs tests a second time (the ship affected and full runs, the train base probe, lane probes and merged-tree gate, the post-merge verify) names each failing test with its first exception line from the first run record, and none reruns to learn them — verify with `python3 plugin/tests/run.py test_first_failure_sites`
- [ ] T-4309: a class cache entry holds across lanes, trains and the ship until something its own process ran changes: an edit to the runner scheduling, cache or report code, or to a bench script beside it, keeps every entry — verify with `python3 plugin/tests/run.py test_run_shared_reads`
- [ ] T-4309: one tree runs the uncached full suite once: the ship clean full pass is kept by tree and the post-merge verify of that tree takes it, as the ship already takes the verify one — verify with `python3 plugin/tests/run.py test_full_pass_shared`
- [ ] T-4309: an edit to one function of a hub file, or to one verb flags, selects only the test modules whose records ran it, and a non-hub module linked tests narrow the same way — verify with `python3 plugin/tests/run.py test_parser_segments test_affected_narrow_links`
- [ ] T-4309: the narrowed selection replayed over the last 30 days of red merges names every class that went red, and says each miss in one line — verify with `python3 plugin/tests/run.py test_select_backtest`
- [ ] T-4310: a performance or safety fix takes the first train by rule and is live before the batch it was found in closes
- [ ] T-4310: an accepted express lane (PERFORMANCE, SECURITY or urgent) trains next and alone from the land queue, and is briefed past the unmerged-lane cap
- [ ] T-4310: a discovered performance or security fix stays its own task: the capture fold never folds, appends or holds it, and big adopt and big fold refuse it without --anyway
- [ ] T-4310: the drive offers a planned express task before other side work and names a builder lane for it while the unmerged cap is reached
- [ ] T-4310: sampo measure express-to-live and express-behind read the express lanes from the land_train ledger events, which name them
- [ ] T-4311: a landed change reaches the other sessions and boxes within a minute of the merge, and a running session picks up new hook code without a restart where the harness allows
- [ ] T-4311: for a change between two commits, Sampo names what a running session must do: nothing (picked up at its next call), /reload-plugins, a restart, or a file to Read
- [ ] T-4311: a merge reaches every live session on this machine within a minute: the land sends one bus note naming the step a reload-, restart- or read-needing change asks for, before it closes any task, and records reach_sessions
- [ ] T-4311: the mail monitor of a running session runs new plugin code within 30 s of a merge without the harness restarting it, losing or repeating no mail line
- [ ] T-4311: a merge of the Sampo checkout the plugin runs from pushes the landed head to every registered box, which takes it with its own sampo update and tells its own sessions the same way, and box_live records the seconds since the merge; an unreachable or refusing box is a recorded line, never a failed land
- [ ] T-4311: sampo measure merge-to-sessions and merge-to-boxes report the medians from reach_sessions and box_live, a refused or unreachable box counting as a miss
- [ ] T-4312: per-verb CPU budgets are gated at merge, the hook path and the test runner's process fan-out are cut to the measured goal, and each Rust decision is recorded with its number
- [ ] T-4312: the 10% goal at 100 agents is data: each surface (hooks, verbs, tests, merge queue, ui) has a share, and each line a CPU allowance per call derived from it
- [ ] T-4312: hook calls, CLI verbs and test runs record their own CPU, and test runs the processes they start, so every number the forecast uses is measured
- [ ] T-4312: sampo cpu forecast gives each line's calls per agent-hour, CPU per call and share of the machine at N agents, exits 1 over --max, and sampo measure cpu-at-100 reads it
- [ ] T-4312: per-verb and per-hook CPU budgets are gated at merge: each hot verb holds a speed promise and each high-rate hook event a CPU ceiling in the suite the train runs
- [ ] T-4312: the hook path is cut: PostToolUse for read-only tools runs without the hook library, and read-only verbs and the context hooks reuse git answers
- [ ] T-4312: the test runner's process fan-out is counted per class and held to its baseline at merge
- [ ] T-4312: each hot path over its allowance carries a Rust decision (keep, port or rejected) with its python and native numbers
- [ ] T-5068: the land output has one line per train with gate minutes, wait minutes and accept-to-live, and a park or refusal line carries its time of day — verify with `python3 plugin/tests/run.py test_land_train_times`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] T-4232: M1 the land never waits for a ship; land lines carry times  <- CURRENT
2. [ ] T-4232: M2 live at once, proved behind, auto-revert, last-known-good fallback
3. [ ] T-4232: M3 tests cost what changed (hash cache everywhere, finer impact, read the first failure)
4. [ ] T-4232: M4 other machines within a minute
5. [ ] T-4232: M5 CPU goal: budgets per verb, hook path, runner fan-out, Rust only where measured
6. [ ] T-4232: M6 express lane for perf and safety fixes by rule
7. [ ] T-4307: write the full plan: sampo big plan T-4307, then sampo big check T-4307
8. [ ] T-4308: write the full plan: sampo big plan T-4308, then sampo big check T-4308
9. [ ] T-4309: write the full plan: sampo big plan T-4309, then sampo big check T-4309
10. [ ] T-4310: write the full plan: sampo big plan T-4310, then sampo big check T-4310
11. [ ] T-4311: write the full plan: sampo big plan T-4311, then sampo big check T-4311
12. [ ] T-4312: write the full plan: sampo big plan T-4312, then sampo big check T-4312
13. [ ] T-5068: failing test over a two-train land, then format each train line and park line through the land's one time formatter
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-26T01:50:47Z created
## Follow-ups captured
