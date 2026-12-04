---
id: T-5985
type: FIX
tier: S
status: done
priority: urgent
scope: [docs/map/files-lib-6.md, plugin/lib/sampo/release.py, plugin/lib/sampo/train.py, plugin/tests/run.py, plugin/tests/test_land_ship.py, plugin/tests/test_ship_waits_for_ship.py, plugin/lib/sampo/lanes.py]
depends_on: []
source: discovered
created: 2026-11-22T21:11:43Z
updated: 2026-11-22T23:46:14Z
asked: derived
builder_model: sonnet
base: 44361973ef4d81d2f9027435b208080d39085649
base_tree: 021931f7cb52f05bc57122b4bf64e7bf8ef8a56e
predict_minutes: 25
predict_attempts: 1
plan0_at: 2026-11-22T21:12:09Z
plan0_scope: []
pilot_for: 2026-11-22T22:12:32Z
review_tree: 46dacc3b3bb9
pilot_tip: 61c3281ee9884dfad6349eded96e5683bf7e6ee4
pilot_done_for: 2026-11-22T22:12:32Z
changes_asked: a8f726ad0f996a2e6
changes_asked_at: 2026-11-22T21:28:28Z
changes_asked_tree: f9bf4012ec54
builder_returned: 2026-11-22T22:12:32Z
reviewed_tip: ad7dca742c57a3b4830ad87c3e2e66f5f1fdb97a
ptier: small
ptier_why: claimed S
accepted_at: 1795385564.4
lane_stop: merged 2026-11-22T22:28:36Z
verified: strong
unproven: [docs]
---
# A land's ship is never killed for time it spent waiting: its 7200 s cap counts its own test run only, and a dead earlier ship is not waited on
## Raw request
> A land's ship is never killed for time it spent waiting: its 7200 s cap counts its own test run only, and a dead earlier ship is not waited on
## Interpretation
ship.log 15:08:30: the land's ship on T-5938's grant (pid 426930, started about 13:08) was 'ended after 7200s' after waiting about 1 h 45 min on an earlier ship (pid 194225, already gone) and then running the full suite (710 test files, 12,871 recorded s, -j 6, waiting for CPU slots) — so it never pushed, and origin main stays 2 days behind. The cap covers wait + hook bench + suite. Reading 1 (chosen): the land's ship timeout starts when its own test run starts (wait and the self-gate excluded, each with its own bound), a waiting ship checks the earlier ship's pid liveness each poll and goes ahead the moment it is gone (T-5938's _ship_reap does this for the marker; check the release-side wait loop too), and a timed-out ship logs which phase ran out. Reading 2: raise the cap; ruled out, the wait is unbounded by load.
## Assumptions (confidence)
## Acceptance criteria
- [x] a fixture ship that waits on a dead earlier ship goes ahead at once, a ship whose wait plus suite exceeds the cap but whose suite alone fits is not killed, and a timeout names its phase — verify with `python3 plugin/tests/run.py test_land_ship test_ship_waits_for_ship -k Phase -k DeadWait`
## Non-goals
## Approach (options → choice → why)
1) Use what exists: the train's _ship_run timeout and release's waiting loop; split the clock per phase. fails if: a hung suite runs forever (its own bound stays). 2) Ship only on a recorded full pass (T-5938's auto ship). fails if: no full pass exists for days, as now. 3) Do less: log the phase only. fails if: still never pushes. Choice 1 (85%).
## Risks and rollback
## Execution prompt
## Steps
1. [x] test-first with fixture timings; split the clock; liveness in the wait loop
## Resume here
<!-- auto -->
- 2026-11-22T21:36:29Z steps 1/1 done
- git: worktree-agent-ac2d29f19613854e2; 8 uncommitted: plugin/lib/sampo/ambient.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, plugin/lib/sampo/doctor.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/release.py, plugin/lib/sampo/train.py, plugin/tests/test_land_ship.py
- touched since last checkpoint: plugin/lib/sampo/lanes.py, plugin/lib/sampo/ambient.py, plugin/lib/sampo/doctor.py, plugin/lib/sampo/train.py, plugin/lib/sampo/core.py, plugin/lib/sampo/release.py, plugin/tests/test_land_ship.py
## Docs impact
docs/map/files-lib-6.md (ship phase bounds bullet, claim span)
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_land_ship test_ship_waits_for_ship -k Phase -k DeadWait 2>&1 | tail -40` → ✗ exit 1 · Ran 16 tests in 20.1s (3 jobs, 16 at a time; slowest: ShipPhases 16s, DeadWait 2s, Phases 1s; cpu 6.4 s) / FAILED (1 classes: test_ship_waits_for_ship.Phases) [ran] [tree 6812f3a6286e] [world c30dcdb9a4] (2026-11-22T21:18:07Z)
- (ac 1) `python3 plugin/tests/run.py test_land_ship test_ship_waits_for_ship -k Phase -k DeadWait 2>&1 | tail -8` → exit 0 · Ran 16 tests in 16.3s (3 jobs, 16 at a time; slowest: ShipPhases 16s, DeadWait 2s, Phases 1s; cpu 2.4 s) / OK [ran] [tree ca56ea63eeb4] [world c30dcdb9a4] (2026-11-22T21:18:27Z)
- (step 1) `python3 plugin/tests/run.py test_land_ship test_ship_waits_for_ship -k Phase -k DeadWait 2>&1 | tail -8` → exit 0 · Ran 16 tests in 16.3s (3 jobs, 16 at a time; slowest: ShipPhases 16s, DeadWait 2s, Phases 1s; cpu 2.4 s) / OK [ran] [tree ca56ea63eeb4] [world c30dcdb9a4] (2026-11-22T21:18:27Z)
- (step 1) `python3 plugin/tests/run.py test_land_ship test_ship_waits_for_ship -k Phase -k DeadWait` → exit 0 · Ran 16 tests in 16.6s (3 jobs, 16 at a time; slowest: ShipPhases 16s, DeadWait 3s, Phases 1s; cpu 3.2 s; waited 8 s of 17 s wall for a slot (46%), 13 s summed over jobs) / OK [ran] [tree ca56ea63eeb4] [world c30dcdb9a4] (2026-11-22T21:18:46Z)
- `python3 plugin/tests/run.py test_land_ship test_ship_waits_for_ship -k Phase -k DeadWait` → ✗ exit 1 · Ran 16 tests in 96.0s (3 jobs, 16 at a time; slowest: ShipPhases 90s, DeadWait 3s, Phases 1s; cpu 7.5 s; left free slots to others: a priority run 1 s of 96 s wall) / FAILED (3 classes: test_land_ship.ShipPhases, test_ship_waits_for_ship.DeadWait, test_ship_waits_for_ship.Phases) (start tree + this task's tests) [ran] [tree ca56ea63eeb4] [world c30dcdb9a4] (2026-11-22T21:20:47Z)
- `python3 plugin/tests/run.py test_land_ship test_ship_waits_for_ship -k Phase -k DeadWait` → exit 0 · Ran 16 tests in 22.9s (3 jobs, 16 at a time; slowest: ShipPhases 16s, DeadWait 6s, Phases 3s; cpu 3.8 s; waited 16 s of 23 s wall for a slot (70%), 23 s summed over jobs) / OK [ran] [tree ca56ea63eeb4] [world c30dcdb9a4] (2026-11-22T21:20:47Z)
- `python3 plugin/tests/run.py test_land_ship test_ship_waits_for_ship -k Phase -k DeadWait -k Cycle -k Liveness -k Bounds` → ✗ exit 1 · Ran 35 tests in 130.9s (29 jobs, 16 at a time; slowest: Cycle.test_a_ship_whose_claim_holder_is_its_own_parent_yields_at_once 87s, ShipPhases.test_pha … wait_plus_a_suite_past_the_cap_is_not_ended_when_the_suite_alone_fits, test_ship_waits_for_ship.Liveness.test_no_pid_only_check_is_left_outside_the_listed_ones, test_ship_waits_for_ship.Liveness.test_the_converted_waits_do_not_use_a_pid_alone, test_ship_waits_for_ship.Cycle.test_a_holders_child_that_waits_on_somebody_else_is_no_cycle, test_land_ship.ShipPhases.test_phase_a_suite_past_its_own_cap_is_ended_and_the_line_names_the_suite, +23 more) (start tree + this task's tests) [ran] [tree 46dacc3b3bb9] [world c30dcdb9a4] (2026-11-22T22:10:52Z)
- `python3 plugin/tests/run.py test_land_ship test_ship_waits_for_ship -k Phase -k DeadWait -k Cycle -k Liveness -k Bounds` → exit 0 · Ran 35 tests in 22.7s (29 jobs, 16 at a time; slowest: ShipPhases.test_phase_a_wait_plus_a_suite_past_the_cap_is_not_ended_when_the_suite_alone_fits 7s, Liveness.test_the_converted_waits_do_not_use_a_pid_alone 6s, Liveness.test_no_pid_only_check_is_left_outside_the_listed_ones 6s; cpu 20.2 s; waited 14 s of 23 s wall for a slot (62%), 138 s summed over jobs) / OK [ran] [tree 46dacc3b3bb9] [world c30dcdb9a4] (2026-11-22T22:10:52Z)
- (step 1) `python3 plugin/tests/run.py test_land_ship test_ship_waits_for_ship -k Phase -k DeadWait -k Cycle -k Liveness -k Bounds` → exit 0 · Ran 35 tests in 76.2s (29 jobs, 16 at a time; slowest: ShipPhases.test_phase_a_wait_plus_a_suite_past_the_cap_is_not_ended_when_the_suite_alone_fits 7s, Liveness.test_no_pid_only_check_is_left_outside_the_listed_ones 6s, Liveness.test_the_converted_waits_do_not_use_a_pid_alone 6s; cpu 21.2 s; waited 70 s of 76 s wall for a slot (92%), 412 s summed over jobs) / OK [ran] [tree 46dacc3b3bb9] [world c30dcdb9a4] (2026-11-22T22:12:13Z)
- (audit intent) `round-1 fm-reviewer (sonnet) found 3 MEDIUM + 4 LOW; fix ad7dca742 per builder evidence: 35 criterion tests OK, prove red->green, neighbours 137+432+448 OK, lanes, left_out, docs, EnvClassified OK` → met: per-phase bounds, verify yields for a ship's whole life, start-tick liveness, wait cycles broken (T-5992/T-5993 folded), in-line ship bounded [tree 46dacc3b3bb9] (2026-11-22T22:12:42Z)
- (audit adversary) `round-1 adversary lens plus fix: phase file O_NOFOLLOW|O_NONBLOCK, regular file, 256 bytes, PHASES names only` → ok after fix: a child cannot stall the land loop or reset the clock [tree 46dacc3b3bb9] (2026-11-22T22:12:42Z)
- (audit edge) `round-1 edge lens plus fix: rerun scaled timeout bounded, prepare named before replan` → ok after fix [tree 46dacc3b3bb9] (2026-11-22T22:12:42Z)
- (audit self) `builder self-review with races lens; Cycle tests use real processes` → ok; residual: Cycle tests seed the registry rather than run the live standing-ship loop [tree 46dacc3b3bb9] (2026-11-22T22:12:43Z)
- (ac 1) `python3 plugin/tests/run.py test_land_ship test_ship_waits_for_ship -k Phase -k DeadWait` → exit 0 · Ran 20 tests in 9.5s (15 jobs, 16 at a time; slowest: ShipPhases.test_phase_a_wait_plus_a_suite_past_the_cap_is_not_ended_when_the_suite_alone_fits 7s, ShipPhases.test_phase_a_stray_ship_line_never_resets_the_clock 5s, ShipPhases.test_phase_a_suite_past_its_own_cap_is_ended_and_the_line_names_the_suite 5s; cpu 5.5 s) / OK [ran] [tree fb3c787162db] [world c30dcdb9a4] (2026-11-22T22:29:07Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip ad7dca742)` → as recorded before the merge, after lane tip ad7dca742 [tree fb3c787162db] (2026-11-22T22:29:07Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip ad7dca742)` → as recorded before the merge, after lane tip ad7dca742 [tree fb3c787162db] (2026-11-22T22:29:07Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip ad7dca742)` → as recorded before the merge, after lane tip ad7dca742 [tree fb3c787162db] (2026-11-22T22:29:07Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip ad7dca742)` → as recorded before the merge, after lane tip ad7dca742 [tree fb3c787162db] (2026-11-22T22:29:07Z)
## Log
- 2026-11-22T21:11:43Z created
- 2026-11-22T21:11:48Z set priority=urgent
- 2026-11-22T21:11:49Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5985.builder.md
- 2026-11-22T21:12:09Z focused
- 2026-11-22T21:12:09Z predicted from its closes: 25 min, 1 attempt(s)
- 2026-11-22T21:24:55Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, lenses
- 2026-11-22T21:28:24Z lane pilot: pilot could not run: no JSON answer
- 2026-11-22T21:28:55Z steer: fix round 1 folds T-5992 (pid-only liveness) and T-5993 (ship wait deadlock) plus the reviewer's 7 findings
- 2026-11-22T21:28:56Z set scope=['docs/map/files-lib-6.md', 'plugin/lib/sampo/release.py', 'plugin/lib/sampo/train.py', 'plugin/tests/run.py', 'plugin/tests/test_land_ship.py', 'plugin/tests/test_ship_waits_for_ship.py', 'plugin/lib/sampo/lanes.py']
- 2026-11-22T22:12:32Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-22T22:13:30Z lane pilot: pilot could not run: exit 1: sampo: T-5985: exception: fm audit run: no verdict for self
- 2026-11-22T22:28:36Z merged worktree-agent-ac2d29f19613854e2 in merge train
- 2026-11-22T22:28:45Z scope: widened by the lane diff reviewed and merged at tip ad7dca742 (land)
- 2026-11-22T22:29:40Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T22:29:46Z done
- 2026-11-22T22:29:46Z land: close commit pending
- 2026-11-22T22:29:56Z committed ea7913dff (1 file)
- 2026-11-22T22:29:57Z land: close committed
- 2026-11-22T22:29:57Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-ac2d29f19613854e2
- 2026-11-22T23:46:14Z includes T-5992: c.gates_live is pid-only (no start ticks): a reused pid delays ship wait_while up to 600…
- 2026-11-22T23:46:14Z includes T-5993: Two ships deadlock: a hand ship waits on the claim marker's living standing-ship loop…
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- research T-4718-review: Verdict: approve with nits.** None of the findings below blocks the merge. I did not run `python3 plugin/tests/run.py test_train_ship_order`, so …
- T-4239 [PERFORMANCE M, done, 4 steps] Fast path part 1: the land never waits for a ship; every land line carries its time — lesson: core.mirror_env renames SAMPO_X to FO…
- T-4645 [FIX M, done, 1 steps] A train's own ship (sampo lane land: shipping on the grant) started while an earlier… — lesson: A wait that reads one writer's marker misse…
- decision 2026-10-30: [cites: user steer 2026-10-29: push to main without asking] Push grant (the user's own words, after gen-0): "feel free to push to main at any time w…
## Close fields
CHANGELOG: A land's ship is no longer killed for time it spent waiting on an earlier ship: its 7200 s cap counts its test run only, each phase has its own bound, and a timeout names the phase that ran out (T-5985).
TITLE: A land's ship is never ended for time spent waiting: each phase has its own bound (T-5985)
LESSON: One deadline from a child's start covers every wait inside it; give each phase its own clock, driven by a channel the phase's own output cannot forge.
NUMBERS: none: a bound change, no rate measured
DOCS: docs/map/files-lib-6.md (ship phase bounds bullet, claim span)
LENSES: cost: one 256-byte file read per 0.4 s poll x one ship per land x ~100 agents, negligible; error: an unreadable or forged phase file leaves the old single cap, fails closed; races: a half-written line is ignored until its newline; test: ShipPhases.test_phase_a_wait_plus_a_suite_past_the_cap_is_not_ended_when_the_suite_alone_fits; input: the phase file is a mkstemp 0600 file opened O_NOFOLLOW, stdout cannot name a phase, and unknown names are ignored.
## Measurements
none: a bound change, no rate measured
## Lessons
- One deadline from a child's start covers every wait inside it; give each phase its own clock, driven by a channel the phase's own output cannot forge.
## Files touched
- plugin/lib/sampo/release.py
- plugin/lib/sampo/train.py
- plugin/tests/run.py
- plugin/tests/test_land_ship.py
- plugin/tests/test_ship_waits_for_ship.py
- docs/map/files-lib-6.md
- plugin/lib/sampo/lanes.py
- plugin/lib/sampo/core.py
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/ambient.py
- plugin/lib/sampo/doctor.py
- .fm-scratch/sites.py
- plugin/tests/test_train_ship_order.py
