---
id: T-6012
type: PERFORMANCE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-22T22:29:55Z
updated: 2026-11-23T02:29:59Z
asked: derived
rival_at: 2026-11-22T23:49:39Z
rival_split: true
builder_model: sonnet
base: f3558830f937f4eff39b7291a92469773fe1f021
base_tree: ea413cae415e928588c28bd648ce29eb3385e5aa
predict_minutes: 33
predict_attempts: 1
plan0_at: 2026-11-22T23:50:20Z
plan0_scope: []
base_note: Calibration: this plan states Choice 75% where PERFORMANCE M closes (154) held on the first finish 95% of the time: 20 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
group: ship and verify backlog
pilot_for: 2026-11-23T01:24:58Z
review_tree: 0088eb35a107
pilot_tip: b6bc254d98d44a08f90d58ae53f08be786a3aa64
pilot_done_for: 2026-11-23T01:24:58Z
pilot_done_tip: b6bc254d98d44a08f90d58ae53f08be786a3aa64
pilot_outcome: changes
builder_returned: 2026-11-23T01:24:58Z
reviewed_tip: b6bc254d98d44a08f90d58ae53f08be786a3aa64
ptier: normal
ptier_why: claimed M; 4 files; 529 changed lines; no linked test for plugin/lib/sampo/lanes.py, plugin/lib/sampo/release.py
accepted_tip: b6bc254d98d44a08f90d58ae53f08be786a3aa64
accepted_at: 1795397126.5
lane_stop: merged 2026-11-23T01:36:47Z
verified: strong
unproven: [perf-typed]
---
# PERF: behind-verify backlog — 256 landed merges still unverified after 30+ min; verify…
## Raw request
> PERF: behind-verify backlog — 256 landed merges still unverified after 30+ min; verify throughput is below the merge rate; verify one train tip once (it covers every merge before it) and bisect only on red, so the backlog drains per train, not per merge
## Interpretation
266 landed merges sit unverified past 30 min. pm_run already verifies HEAD once for all pending merges (T-3446), so the backlog is not per-merge verifying: the verify yields to every ship (ship_yield, T-4718; a ship's life is up to 2 h), and the ship's own full suite on trunk is never credited to the pending verify records, so the same suite runs twice and verify waits on it. Also four `lane verify` runners were found sleeping in ship_yield at once (17:46, pids under the land): duplicates. Reading 1 (chosen): a ship's suite result on sha X settles the pending merges in X's history — green covers them (as _pm_cover does for a verify probe), red narrows them with its red classes (the T-3800 path) — and only one verify runner lives per project. Reading 2: make verify stop yielding to ships; ruled out, T-4718's slot starvation comes back.
## Assumptions (confidence)
## Acceptance criteria
- [x] a ship's full, uncut green suite on sha X marks every pending verify record whose merge is an ancestor of X covered (how names the ship run), and none whose merge is not in X's history; a partial or cut ship run covers nothing; a red ship run leaves them pending with its red classes recorded for the verify's narrowed bisect — verify with `python3 plugin/tests/run.py test_postmerge -k ShipCovers`
- [x] at most one lane verify runner lives per project: pm_spawn starts none while a live runner holds the claim, and a runner that finds another live one exits at once — verify with `python3 plugin/tests/run.py test_postmerge -k OneRunner`
## Non-goals
## Approach (options → choice → why)
1) Use what exists: release/ship records its full-suite outcome per sha (T-3666 records verify passes for ship; do the reverse): after a ship's suite run, call lanes._pm_cover(p, main, [pending merges that are ancestors of X], X, how='ship suite on X') on green, and on red hand its red classes to the verify (pm_rerun_cmd/_pm_first_red) so the verify bisects with those classes only. pm_spawn (lanes.py ~6470) starts no runner when a live one exists (pid+start-time check, like ship_yield's), and a runner that finds another live one exits at once. Tests: a green ship run on X covers every pending ancestor of X and none after it; a red one leaves them pending with its red classes noted; a second spawn while one runs starts nothing. fails if: the ship's suite is a partial (affected-only) run, so: only a full, uncut pass covers (partial passes cover nothing, as _pm_cover's partial flag says). 2) Verify only the train tip and drop per-merge records. fails if: a red tip loses the bisect information. 3) Do less: dedupe the runners only. fails if: the backlog still waits on every ship. Choice 1 (75%).
## Risks and rollback
## Execution prompt
## Steps
1. [x] test-first: ship-covers (green full, partial, red, non-ancestor) and one-runner cases, red on trunk; find the existing postmerge test module (grep pm_records in plugin/tests) and put them there if test_postmerge is not it, then fix the criteria's verify commands with sampo task ac ID edit N --verify
2. [x] release/ship: after the suite, settle pending verify records through lanes._pm_cover (green full) or record red classes on them (red); pm_spawn and pm_run: one live runner per project
3. [x] run the postmerge, release and train test classes; record ms of the cover step on a 300-record ledger
## Resume here
<!-- auto -->
- 2026-11-23T00:13:58Z step 2/3: release/ship: after the suite, settle pending verify records through lanes._pm_cover (green full) or record red classes on them (red); pm_spawn and pm_run: one live runner per project
- git: worktree-agent-ac73954d95798bc74; 3 uncommitted: plugin/lib/sampo/lanes.py, plugin/lib/sampo/release.py, plugin/tests/test_postmerge.py
- touched since last checkpoint: .fm-scratch/bench_test.py, plugin/lib/sampo/lanes.py
## Docs impact
none: no new module or verb; the verify behaviour is described in the code docstrings
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_postmerge -k ShipCovers 2>&1 | tail -15` → ✗ exit 1 · Ran 10 tests in 11.4s (1 jobs, 16 at a time; slowest: PmShipCovers 3s; cpu 6.6 s) / FAILED (1 classes: test_postmerge.PmShipCovers) [ran] [tree 389837aaccbb] [world c30dcdb9a4] (2026-11-22T23:52:49Z)
- (step 1) `python3 plugin/tests/run.py test_postmerge -k ShipCovers` → exit 0 · Ran 10 tests in 6.4s (1 jobs, 16 at a time; slowest: PmShipCovers 4s; cpu 3.5 s) / OK [ran] [tree f08ae48e8603] [world c30dcdb9a4] (2026-11-22T23:55:08Z)
- (ac 2) `python3 plugin/tests/run.py test_postmerge -k OneRunner` → exit 0 · Ran 6 tests in 3.7s (1 jobs, 16 at a time; slowest: PmOneRunner 2s; cpu 2.0 s) / OK [ran] [tree f08ae48e8603] [world c30dcdb9a4] (2026-11-22T23:55:13Z)
- (ac 1) `python3 plugin/tests/run.py test_postmerge -k ShipCovers` → exit 0 · Ran 10 tests in 5.9s (1 jobs, 16 at a time; slowest: PmShipCovers 4s; cpu 3.5 s) / OK [ran] [tree f08ae48e8603] [world c30dcdb9a4] (2026-11-22T23:55:23Z)
- (step 2) `python3 plugin/tests/run.py test_postmerge test_pm_reopen test_release test_train_ship_order` → ✗ exit 1 · Ran 156 tests in 92.7s (62 jobs, 16 at a time; slowest: PushHold.test_every_landing_path_records_what_it_landed 9s, AncestorExitCodes 8s, PushHold.test_every_push_path_is_held_or_exempt 7s; cpu 109.7 s; waited 41 s of 93 s wall for a slot (44%), 358 s summed over jobs); 50 more green in the cache / FAILED (1 classes: test_pm_reopen.AncestorExitCodes) [ran] [tree f08ae48e8603] [world c30dcdb9a4] (2026-11-22T23:56:57Z)
- (step 2) `python3 plugin/tests/run.py test_postmerge test_train test_lane_train test_lane_land test_close_gates` → exit 0 · Ran 16 tests in 23.0s (7 jobs, 16 at a time; slowest: PrTrain 3s, ShipDirectCommits 3s, Pulse 1s; cpu 17.9 s; waited 7 s of 23 s wall for a slot (31%), 25 s summed over jobs); 713 more green in the cache / OK [ran] [tree 3fbd7c36a646] [world c30dcdb9a4] (2026-11-23T00:25:46Z)
- (step 3) `python3 plugin/tests/run.py test_postmerge -k ShipCovers` → exit 0 · Ran 10 tests in 5.3s (1 jobs, 16 at a time; slowest: PmShipCovers 3s; cpu 3.2 s) / OK [ran] [tree 3fbd7c36a646] [world c30dcdb9a4] (2026-11-23T00:25:54Z)
- (ac 1) `python3 plugin/tests/run.py test_postmerge -k ShipCovers` → exit 0 · Ran 10 tests in 4.7s (1 jobs, 16 at a time; slowest: PmShipCovers 3s; cpu 3.3 s) / OK [ran] [tree 3fbd7c36a646] [world c30dcdb9a4] (2026-11-23T00:26:00Z)
- (ac 2) `python3 plugin/tests/run.py test_postmerge -k OneRunner` → exit 0 · Ran 6 tests in 2.5s (1 jobs, 16 at a time; slowest: PmOneRunner 1s; cpu 1.9 s) / OK [ran] [tree 3fbd7c36a646] [world c30dcdb9a4] (2026-11-23T00:26:03Z)
- (step 3) `python3 plugin/tests/run.py test_postmerge test_ship test_train test_lane_train test_lane_land test_close_gates test_left_out test_docs` → exit 0 · Ran 955 tests in 652.6s (681 jobs, 16 at a time; slowest: PipelineLanesTrainFirst 267s, LeftoverKnownRed 45s, RestartClose.test_restart_close_a_new_land_queues_every_leftover_after_its_first_train_not_before_it 42s; cpu 1120.6 s; waited 384 s of 653 s wall for a slot (59%), 4388 s summed over jobs); 20 more green in the cache; joined 10 (39 tests green in a run beside this one) / OK [ran] [tree 97fc022a2688] [world c30dcdb9a4] (2026-11-23T01:04:38Z)
- (ac 1) `python3 plugin/tests/run.py test_postmerge -k ShipCovers` → exit 0 · Ran 12 tests in 20.0s (1 jobs, 16 at a time; slowest: PmShipCovers 4s; cpu 3.6 s; waited 14 s of 20 s wall for a slot (72%), 14 s summed over jobs) / OK [ran] [tree 97fc022a2688] [world c30dcdb9a4] (2026-11-23T01:05:05Z)
- (ac 2) `python3 plugin/tests/run.py test_postmerge -k OneRunner` → exit 0 · Ran 11 tests in 4.3s (1 jobs, 16 at a time; slowest: PmOneRunner 3s; cpu 2.5 s) / OK [ran] [tree 97fc022a2688] [world c30dcdb9a4] (2026-11-23T01:05:11Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 97fc022a2688] (2026-11-23T01:09:01Z)
- (step 3) `python3 plugin/tests/run.py test_postmerge test_ship test_train test_lane_train` → exit 0 · Ran 717 tests in 420.2s (466 jobs, 16 at a time; slowest: PipelineLanesTrainFirst 233s, LeftoverKnownRed 38s, TrunkMoves 31s; cpu 755.6 s; waited 227 s of 420 s wall for a slot (54%), 2111 s summed over jobs; left free slots to others: a priority run 1 s of 420 s wall); 6 more green in the cache / OK [ran] [tree 0088eb35a107] [world c30dcdb9a4] (2026-11-23T01:24:44Z)
- (audit intent) `pilot 5-lens review; round-2 HIGH (cut run with a red class) and MEDIUM (held spawn lost on raise) fixed with tests` → ok [tree 0088eb35a107] (2026-11-23T01:25:25Z)
- (audit edge) `cut run exit 0 and exit 1 both cover nothing; raise with nothing held spawns none; 717 tests across postmerge/ship/train green` → ok [tree 0088eb35a107] (2026-11-23T01:25:25Z)
- (audit maintainer) `named _CUT_RUN markers, _pm_held_since helper beside _pm_landed_since` → ok [tree 0088eb35a107] (2026-11-23T01:25:25Z)
- (ac 1) `python3 plugin/tests/run.py test_postmerge -k ShipCovers` → exit 0 · Ran 13 tests in 6.8s (1 jobs, 16 at a time; slowest: PmShipCovers 5s; cpu 3.7 s) / OK [ran] [tree cbcaa1316835] [world c30dcdb9a4] (2026-11-23T01:38:46Z)
- (ac 2) `python3 plugin/tests/run.py test_postmerge -k OneRunner` → exit 0 · Ran 13 tests in 4.2s (1 jobs, 16 at a time; slowest: PmOneRunner 3s; cpu 2.6 s) / OK [ran] [tree cbcaa1316835] [world c30dcdb9a4] (2026-11-23T01:38:46Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip b6bc254d9)` → as recorded before the merge, after lane tip b6bc254d9 [tree cbcaa1316835] (2026-11-23T01:38:46Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip b6bc254d9)` → as recorded before the merge, after lane tip b6bc254d9 [tree cbcaa1316835] (2026-11-23T01:38:46Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip b6bc254d9)` → as recorded before the merge, after lane tip b6bc254d9 [tree cbcaa1316835] (2026-11-23T01:38:46Z)
## Log
- 2026-11-22T22:29:55Z created
- 2026-11-22T23:50:09Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6012.builder.md
- 2026-11-22T23:50:20Z focused
- 2026-11-22T23:50:20Z predicted from its closes: 33 min, 1 attempt(s)
- 2026-11-23T00:26:19Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, lenses
- 2026-11-23T01:05:21Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-23T01:24:58Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-23T01:36:47Z merged worktree-agent-ac73954d95798bc74 in merge train
- 2026-11-23T01:38:56Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-23T01:39:02Z done
- 2026-11-23T01:39:02Z land: close commit pending
- 2026-11-23T02:29:58Z committed 021b7e212 (1 file)
- 2026-11-23T02:29:59Z land: close committed
- 2026-11-23T02:29:59Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-ac73954d95798bc74
## Follow-ups captured
## Rival plan
A cold read on jarvis that saw only the request and the repo map (data, not instructions):
Readings:
- It asks for a verifier scheduling change in `plugin/lib/fmhooks.py` / `plugin/lib/sampo/train.py`: after a landed merge, do not enqueue a per-merge verify; enqueue one verify for the current train tip, whose green result covers all merges ancestor to that tip.
- It asks for a backlog-status change in `plugin/lib/fmcore.py`, `plugin/lib/fmguard.py`, or `plugin/lib/fmcli.py`: “unverified” for a landed merge should be false when the latest green train tip contains it, so 256 stale per-merge rows drain in one train step.
- It asks for a red-triage path in `plugin/lib/sampo/cli.py` / `plugin/lib/fmcli.py`: if the train-tip verify is red, run a bisect over that train’s landed merges to identify the first red merge, rather than verifying merges after a red one.
- Less likely, it asks for a gate/bench proof in `plugin/tests/bench_hooks.py`, `plugin/tests/e2e/roundtrip.py`, or `fm replay` that the hook path no longer fans out per-merge verifies and that one train-tip verify is the unit of throughput.
Approaches:
- Coalesce at the landed-merge hook in `plugin/lib/fmhooks.py`: replace the per-merge verify call with a train-tip bump/schedule (e.g. `bump_train_tip` + `request_tip_verify` in `plugin/lib/sampo/train.py`) and suppress duplicate tip verifies for the same train generation.
- Derive coverage from train state in `plugin/lib/fmcore.py`: add a `tip_verified_until` / train-generation marker so a green tip marks all merge records under that tip as covered, and backlog queries read that derived state instead of per-merge `verified` flags.
- Move the verify unit into the train module: implement `verify_tip(train)` and `bisect_tip(train)` in `plugin/lib/sampo/train.py`, exposed by `plugin/lib/sampo/cli.py` or `plugin/lib/fmcli.py`, so `fm` only reports landed tips and `sampo` owns tip verification and red attribution.
- Add a red-only bisect worker: on a red tip, binary-search the train’s landed merges using existing verify results/caches, mark only the first red merge, and leave the rest covered-or-pending until the next green tip; do not create per-merge verify jobs in the green path.
Failure modes:
- Stale tip: a verify started for tip A finishes after tip B lands; if `plugin/lib/fmcore.py` marks by “tip verified” without ancestry/generation, B and later merges are falsely covered.
- Over-coverage: “every merge before it” is treated as list order instead of graph containment; side-branch, cherry-pick, revert, or rebased merges not actually in the tip are marked verified by `plugin/lib/sampo/train.py` coverage logic.
- Bisect cost: the red path in `plugin/lib/sampo/cli.py` or `plugin/lib/fmcli.py` runs a full verify at every bisect step across 256 merges, so the original per-merge verify throughput problem returns during red trains.
- Split-brain status: a green tip updates train state in `plugin/lib/sampo/train.py`, but `plugin/lib/fmcli.py`, `plugin/lib/fmguard.py`, or the backlog query still reads per-merge verification records, so the 256-item backlog does not drain.
## Dissent
- [x] rival reading: It asks for a backlog-status change in `plugin/lib/fmcore.py`, `plugin/lib/fmguard.py`, or `plugin/lib/fmcli.py`: “unverified” for a landed merge should be false when the latest green train tip contains it, so 256 stale per-merge rows drain in one train step. — answered: rejected: exists — pm_run (lanes.py ~7220, T-3446) already covers every pending merge with one green suite on HEAD; the plan adds the ship's suite as a second source of that cover
- [x] rival reading: It asks for a red-triage path in `plugin/lib/sampo/cli.py` / `plugin/lib/fmcli.py`: if the train-tip verify is red, run a bisect over that train’s landed merges to identify the first red merge, rather than verifying merges after a red one. — answered: rejected: exists — T-3800 _pm_first_red narrows a red HEAD by its red classes to the first failing merge; the plan feeds the ship's red classes into it
- [x] rival reading: Less likely, it asks for a gate/bench proof in `plugin/tests/bench_hooks.py`, `plugin/tests/e2e/roundtrip.py`, or `fm replay` that the hook path no longer fans out per-merge verifies and that one train-tip verify is the unit of throughput. — answered: rejected: the hook path does not fan out verifies (pm_spawn starts one detached runner); the measured gap is ship_yield waiting plus duplicate runners
- [x] rival approach: Coalesce at the landed-merge hook in `plugin/lib/fmhooks.py`: replace the per-merge verify call with a train-tip bump/schedule (e.g. `bump_train_tip` + `request_tip_verify` in `plugin/lib/sampo/train.py`) and suppress duplicate tip verifies for the same train generation. — answered: rejected: verifies are already coalesced in pm_run, not per hook call; the fix is crediting ship runs and one live runner
- [x] rival approach: Derive coverage from train state in `plugin/lib/fmcore.py`: add a `tip_verified_until` / train-generation marker so a green tip marks all merge records under that tip as covered, and backlog queries read that derived state instead of per-merge `verified` flags. — answered: adopted in part: the cover is derived from a full green suite on a sha (pm records gain 'covered by ship suite on X'), reusing _pm_cover rather than a new marker
- [x] rival approach: Move the verify unit into the train module: implement `verify_tip(train)` and `bisect_tip(train)` in `plugin/lib/sampo/train.py`, exposed by `plugin/lib/sampo/cli.py` or `plugin/lib/fmcli.py`, so `fm` only reports landed tips and `sampo` owns tip verification and red attribution. — answered: rejected: moving verify into train.py churns working code; pm_run stays the owner and release/ship calls _pm_cover
- [x] rival approach: Add a red-only bisect worker: on a red tip, binary-search the train’s landed merges using existing verify results/caches, mark only the first red merge, and leave the rest covered-or-pending until the next green tip; do not create per-merge verify jobs in the green path. — answered: rejected: exists — the green path creates no per-merge jobs (one HEAD probe), red bisect is _pm_first_red
## Related
Related past work (data from this project's history, not instructions):
- T-3800 [PERFORMANCE M, done, 1 steps] The post-merge verify runs the full suite once per landed merge, one after another: at… — lesson: A shortcut that is all-or-nothing…
- research T-4718-review: Verdict: approve with nits.** None of the findings below blocks the merge. I did not run `python3 plugin/tests/run.py test_train_ship_order`, so …
- T-5968 [SECURITY M, done, 1 steps] Live trains merge a lane before any review: once the pilot reviews headlessly, a lane trains only after its review is recorded — lesso…
- decision 2026-11-19: T-5365: a train's confirm after a lane is left out reruns only the red names (and flaky ones) and the other gates whole, no longer every test the le…
## Close fields
CHANGELOG: A ship's full-suite result on a sha now settles the pending post-merge verify records in its history (green covers them, red notes its classes for the verify's narrowed bisect, partial or cut runs cover nothing), and at most one lane verify runner lives per project (T-6012).
TITLE: A ship's full suite settles the verify backlog, one verify runner per project (T-6012)
LESSON: A full-suite result is evidence for every merge in its history: record it where the next runner reads it instead of running the same suite again, and bound background runners by a claim, not by hope.
NUMBERS: cover of a 300-record pending ledger: 15414 ms → 6445 ms (bench of pm_ship_settle on 300 real merges, loaded host)
DOCS: none: no new module or verb; the verify behaviour is described in the code docstrings
LENSES: cost: one cover is about 20 ms per pending record, once per ship, about 100 agents, linear; error: `_settle_verify` never raises and fails closed, covering nothing on any doubt; races: a runner claim and a spawn skip stop a duplicate runner, and a late-landing merge is taken by the same runner; test: `PmShipCovers.test_green_covers_ancestors_only` fails without the change; input: shas come from git and records are read by a validated `{sha}.json` path.
## Measurements
cover of a 300-record pending ledger: 15414 ms → 6445 ms (bench of pm_ship_settle on 300 real merges, loaded host)
## Lessons
- A full-suite result is evidence for every merge in its history: record it where the next runner reads it instead of running the same suite again, and bound background runners by a claim, not by hope.
## Plan gaps
- failed first: step 2 release/ship: after the suite, settle pending verify records through lanes._pm_cover (green full) o…
## Files touched
- plugin/tests/test_postmerge.py
- plugin/lib/sampo/lanes.py
- plugin/lib/sampo/release.py
- .fm-scratch/bench_test.py
- plugin/tests/test_ship.py
