---
id: T-4788
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-16T06:40:23Z
updated: 2026-11-17T08:43:09Z
builder_model: haiku
base: 8ce2848a92fcb6443f0e2609c407f821e9a9d2d0
base_tree: 8f80f1164e78d2331139a52abef5793b127dc008
predict_minutes: 62
predict_attempts: 1
plan0_at: 2026-11-16T09:20:36Z
plan0_scope: []
builder_returned: 2026-11-16T09:46:25Z
lane_stop: merged 2026-11-16T16:37:40Z
verified: strong
unproven: [docs]
lane_verified: d4af73760c17cd67a1625473b9168b23acc559eb
---
# Sampo ship's affected-tests stage stops at a ~880 s deadline: with 208 affected files…
## Raw request
> sampo ship's affected-tests stage stops at a ~880 s deadline: with 208 affected files (6429 tests, 3846 CPU-s) on a machine at load 13-16 it cannot finish, two classes were 10 s in when it ended, and the message blames them as 'hung or too slow, not waiting for slots'. Scale the stage's deadline with the affected set's known CPU time and the load (or skip straight to the full check when the affected set is over a third of the suite), and word the message from the run's own totals (ship-1116a, 2026-11-16)
## Interpretation
sampo ship runs the affected tests first (plugin/lib/sampo/release.py _affected_first, about line 661) with a fixed 900 s limit (c.run_command(wt, cmd, 900, …)). On 2026-11-16 a ship had 208 affected test files (6429 tests, 3846 CPU-seconds by run.py's own totals) on a machine at load 13 to 16: the run could not finish in 900 s, two classes were about 10 s into their run when the limit hit, and the ship stopped with 'still running at the run's deadline (hung or too slow, not waiting for slots); nothing was pushed', which blames two healthy classes. The full check that follows would have run the same tests anyway. Reading 1 (taken): the affected stage is a fast early warning, so (a) when the affected set is a large share of the suite (measured: by known CPU time from run.py's timing record where it exists, else by file count) skip it with one line and go straight to the full check; (b) otherwise give it a limit scaled from the set's known CPU time and the slots it can get, with a floor and a ceiling; (c) a class killed at the limit is called hung only when its own run time is far over its recorded time, else the message says the stage ran out of time, with the run's totals (classes done, not run, running and for how long), and the ship goes on to the full check instead of stopping, since no test failed. Reading 2 (ruled out): only raise 900 to a bigger constant; the next larger set or busier machine fails the same way.
## Assumptions (confidence)
## Acceptance criteria
- [x] with an affected set over the threshold the stage is skipped with one line naming the counts; with a smaller set the limit follows its recorded CPU time; a run cut at its limit with healthy classes running is worded from its totals, blames no class, and the ship goes on to the full check; a real FAIL still stops it — verify with `python3 plugin/tests/run.py test_land_ship test_release`
## Non-goals
No change to the full check, to what counts as a red test, or to the slot scheduler (T-4789 owns that).
## Approach (options → choice → why)
1) In _affected_first: compute the affected set's expected CPU seconds from the timing record run.py already keeps (find it: the per-class seconds it uses for 'slowest' lines and ordering); if the share of the suite is over a threshold (start at one third, a named constant) print 'affected set is N of M files: the full check covers it' and return; else limit = clamp(expected CPU / slots it can expect × a margin, floor 300, ceiling well under the full check's own limit); on exit 124 with no FAIL/ERROR, classify each still-running class by elapsed against its recorded time, word the line from the totals, and return to let the full check judge. likely outcome: about 60 lines in release.py plus tests with a fake run output and a fake timing record. fails if: there is no usable timing record in a fresh scratch tree (then fall back to file-count share and say so) or going on after a cut hides a truly hung class (the full check has its own deadline and names it: verify that in a test). 2) Drop the affected stage from ship entirely: the post-merge verify and the full check cover it; likely outcome: fewer lines, a ship that is slower to its first red on a small change. fails if: the early red on small ships is worth keeping (T-2323 added it for that). 3) use what exists: _cut_only, _hung, SLOTS_CUT, lanes.pm_rerun_cmd, run.py's timing record and its exit-124 output lines. likely outcome: no new parsing, only a new decision on top; fails if: the output lacks per-class elapsed at the kill (then add one field to run.py's kill line). 4) do less: only reword the message; fails if: the ship still stops for nothing, which cost two ship attempts on 2026-11-16. Choice 1 with 3 (80%).
## Risks and rollback
Risk: going on after a cut lets a ship push with a hung test: the full check must still run and judge; a test pins that a cut affected stage never returns 'green' to a caller that skips the full check. Risk: a real FAIL beside a cut must still stop the ship (existing _TEST_RED rule kept). Rollback: revert the commit.
Blast radius (sampo graph blast): co-changes plugin/tests/test_ship.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/train.py, plugin/lib/sampo/lanes.py, CHANGELOG.md; past FIXes T-2955, T-2963.
## Execution prompt
## Steps
1. [x] find run.py's timing record; failing tests with fake outputs for skip, scaled limit, cut-with-healthy-classes, cut-with-a-FAIL; change _affected_first; report the limit it would have chosen for the 208-file case; map note
## Resume here
<!-- auto -->
- 2026-11-16T09:45:03Z steps 1/1 done
- git: worktree-agent-ab505567de5ea4912; 2 uncommitted: plugin/lib/sampo/release.py, plugin/tests/test_train_ship_order.py
- touched since last checkpoint: docs/map/ops-3.md, plugin/tests/test_train_ship_order.py, plugin/lib/sampo/release.py
## Docs impact
docs/map/ops-3.md
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_land_ship test_release test_train_ship_order test_nice_runs` → exit 0 · Ran 39 tests in 37.8s (15 jobs, 8 at a time; slowest: Sha.test_sha_the_ship_pushes_the_head_it_read_while_later_trains_land 8s, ReleaseProof 4s, BoardVerbs 4s; cpu 25.3 s; waited 26 s of 38 s wall for a slot (70%), 144 s summed over jobs); 85 more green in the cache / OK [ran] [tree 4d368f6a6db3] [world c30dcdb9a4] (2026-11-16T09:27:56Z)
- (step 1) `python3 plugin/tests/run.py test_train_ship_order test_land_ship test_release test_nice_runs` → exit 0 · Ran 48 tests in 18.7s (9 jobs, 8 at a time; slowest: Behind.test_behind_a_train_lands_while_the_previous_ships_push_is_held_and_trains_cost_one_more_ship 8s, BoardVerbs 3s, Behind.test_behind_a_refused_ship_is_a_line_and_an_event_never_a_stopped_land 2s; cpu 17.9 s; waited 7 s of 19 s wall for a slot (37%), 29 s summed over jobs); 93 more green in the cache / OK [ran] [tree fafd29d95836] [world c30dcdb9a4] (2026-11-16T09:39:59Z)
- (step 1) `python3 plugin/tests/run.py test_train_ship_order test_land_ship test_release test_nice_runs` → exit 0 · Ran 15 tests in 39.2s (10 jobs, 8 at a time; slowest: Sha.test_sha_the_ship_pushes_the_head_it_read_while_later_trains_land 9s, BoardVerbs 4s, Sha.test_sha_the_marker_holds_pid_and_start_time_of_the_running_ship 4s; cpu 23.7 s; waited 28 s of 39 s wall for a slot (73%), 170 s summed over jobs); 128 more green in the cache / OK [ran] [tree 9bc7fea68b92] [world c30dcdb9a4] (2026-11-16T09:46:13Z)
- `python3 plugin/tests/run.py test_train_ship_order test_land_ship test_release` → ✗ exit 1 · Ran 78 tests in 30.5s (20 jobs, 8 at a time; slowest: Sha 16s, BoardVerbs.test_release_check_runs_doctor_and_demo_in_a_temporary_home 4s, ReleaseProof 3s; cpu 34.8 s; waited 18 s of 30 s wall for a slot (60%), 88 s summed over jobs); 64 more green in the cache / FAILED (1 classes: test_train_ship_order.Scaled) (start tree + this task's tests) [ran] [tree 3e266d1e5d6d] [world c30dcdb9a4] (2026-11-16T16:38:59Z)
- `python3 plugin/tests/run.py test_train_ship_order test_land_ship test_release` → exit 0 · Ran 2 tests in 7.9s (1 jobs, 8 at a time; slowest: BoardVerbs 4s; cpu 7.4 s); 140 more green in the cache / OK [ran] [tree 3e266d1e5d6d] [world c30dcdb9a4] (2026-11-16T16:38:59Z)
- (ac 1) `python3 plugin/tests/run.py test_land_ship test_release` → exit 0 · Ran 28 tests in 16.3s (24 jobs, 8 at a time; slowest: BoardVerbs 5s, Release.test_the_canary_runs_detached_and_its_failure_lands_in_the_inbox_and_the_notify_hook 4s, AnyRepo 1s; cpu 19.4 s; waited 6 s of 16 s wall for a slot (35%), 29 s summed over jobs); 58 more green in the cache / OK [ran] [tree 3e266d1e5d6d] [world c30dcdb9a4] (2026-11-16T16:39:22Z)
- (audit intent) `self: one reviewer over two rounds (round 1: no path to a push with a red or hung test unjudged; six fixes incl. a zero-total crash and an older files-only hole where a killed class counted as passed; round 2 confirmed all, two low nits fixed); train 1116d's gate passed with it merged` → the ship's affected-tests stage is sized from run.py's recorded seconds and the free workers (300-1500 s), skipped when the set is over a third of the suite, and a cut with healthy classes goes on to the full check instead of stopping the ship [tree 3e266d1e5d6d] (2026-11-16T16:39:22Z)
- (audit adversary) `self: one reviewer over two rounds (round 1: no path to a push with a red or hung test unjudged; six fixes incl. a zero-total crash and an older files-only hole where a killed class counted as passed; round 2 confirmed all, two low nits fixed); train 1116d's gate passed with it merged` → no return value of the stage is read as a pass by a caller that then skips the full check; a real FAIL still stops the ship; the timing reader runs in its own session with the ship's filtered environment and its group is killed on every exit [tree 3e266d1e5d6d] (2026-11-16T16:39:22Z)
- (audit edge) `self: one reviewer over two rounds (round 1: no path to a push with a red or hung test unjudged; six fixes incl. a zero-total crash and an older files-only hole where a killed class counted as passed; round 2 confirmed all, two low nits fixed); train 1116d's gate passed with it merged` → a zero, NaN or missing record falls back to the old 900 s; the free-worker estimate uses the 1-minute load and can skip the stage more often than needed, which only costs the full check's time [tree 3e266d1e5d6d] (2026-11-16T16:39:22Z)
## Log
- 2026-11-16T06:40:23Z created
- 2026-11-16T09:20:22Z planned: it has criteria and steps
- 2026-11-16T09:20:23Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4788.builder.md
- 2026-11-16T09:20:36Z focused
- 2026-11-16T09:20:36Z predicted from its closes: 62 min, 1 attempt(s)
- 2026-11-16T09:32:49Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-16T09:41:48Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-16T09:42:53Z review (one reviewer, two rounds): approved; round 1 found no path to a push with a red or hung test unjudged, six fixes (zero-total crash, NaN records, reader env and session, wall seconds and -j cap, docstring, the older only-path hole where a killed class counted as passed), all confirmed fixed in round 2; two low nits returned (KeyError, group kill in finally)
- 2026-11-16T09:46:26Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-16T16:37:40Z merged worktree-agent-ab505567de5ea4912 in merge train
- 2026-11-16T16:39:42Z done
- 2026-11-16T17:19:43Z verified: the full suite is green on cd8313e16, which contains d4af73760
- 2026-11-17T08:43:09Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-ab505567de5ea4912
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4789 [PERFORMANCE M, active, 1 steps] PERF: fair test slots (T-4688) cut the runs that gate everything to a crawl when several…
- research T-4718-review: Verdict: approve with nits.** None of the findings below blocks the merge. I did not run `python3 plugin/tests/run.py test_train_ship_order`, so …
- T-4267 [PERFORMANCE M, done, 4 steps] Tests cost part A (T-4266): two runs never run the same test class on the same inputs at once — lesson: A shortcut around a cache m…
- decision 2026-10-30: [cites: user steer 2026-10-29: push to main without asking] Push grant (the user's own words, after gen-0): "feel free to push to main at any time w…
- the similar finished task took 4 steps
## Close fields
CHANGELOG: The ship's affected-tests stage is sized from run.py's recorded test time and the free CPUs, skips a set the full check covers, and reports a cut with healthy classes as running out of time instead of a hang (T-4788).
TITLE: Size the ship's affected stage from recorded time; a cut is not a hang (T-4788)
LESSON: A fixed time limit on work whose size varies will eventually cut healthy work. Size the limit from the work's recorded cost and the machine's free capacity, and blame a class only when it is far over its own record.
NUMBERS: affected-stage limit: fixed 900 s → 300-1500 s scaled from recorded time and free CPUs, or skipped when the set is over a third of the suite or would pass 1500 s (ship-1116a's 208 files: 900 s cut and a false hang → skipped; fake-output tests)
DOCS: docs/map/ops-3.md (the affected stage's sizing, skip and cut rules)
WHY-NOT-CAUGHT: none: the 900 s limit and the "hung or too slow" wording were written against a smaller suite and a quiet machine. No test modelled a large affected set under load, and the new Scaled tests now do.
## Measurements
ship-1116a's affected stage: 208 files, a 900 s cut and a false hang → skipped (the full check covers it); fake-output tests
## Why not caught
the 900 s limit and the 'hung or too slow' wording were written against a smaller suite on a quiet machine; no test modelled a large affected set under load
## Lessons
- a fixed limit on work whose size varies cuts healthy work once the work or the load grows: size it from the work's recorded cost, and blame a class only when it is far over its own record
## Files touched
- plugin/tests/test_train_ship_order.py
- .fm-scratch/edit1.json
- plugin/lib/sampo/release.py
- docs/map/ops-3.md
