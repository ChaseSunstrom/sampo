---
id: T-5446
type: PERFORMANCE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-21T20:33:04Z
updated: 2026-11-21T20:37:07Z
base: f00e5469c0569fb7af6951943a0b1dd485fd3fd9
base_tree: 3d562741a42f387f9d5586ad7eef77076d52e4d9
predict_minutes: 44
predict_attempts: 1
plan0_at: 2026-11-21T20:33:25Z
plan0_scope: []
verified: strong
unproven: [docs, perf-typed]
---
# live landing times the hooks once on the merged batch, not once per lane: the self-change gate's paired bench ran about 5-12 min per lane, hours per train
## Raw request
> live landing times the hooks once on the merged batch, not once per lane: the self-change gate's paired bench ran about 5-12 min per lane, hours per train
## Interpretation
Reading 1 (taken): in live mode the self-change gate's hook timing (3 paired benches of base and branch, about 1.5-2 min each) runs once on the whole merged batch instead of once per lane; the guard replay, case check, footprint and verb rows stay per lane (cheap); a merged timing hold lands nothing and makes the next land time each lane so the culprit is found. Reading 2 (ruled out): drop hook timing in live mode entirely: loses the latency guarantee the user asked for (T-2358).
## Assumptions (confidence)
## Acceptance criteria
- [x] a live train runs the per-lane holds without the hook timing and times the merged batch once; a merged timing hold lands nothing and the next land times each lane — verify with `python3 plugin/tests/run.py test_lane_train -k live_selfgate`
## Non-goals
## Approach (options → choice → why)
1) Time the merged batch once, fall back to per-lane timing after a merged hold. Likely outcome: one 5-10 min bench per train instead of one per lane. Fails if: a merged hold repeats every land (then per-lane timing finds the lane, as today). 2) Use what exists: the user's standing core yes already passes quality rows (T-3219). Likely outcome: no bench refusals. Fails if: it is the user's grant, never mine, and the bench still runs per lane. 3) Do less: PAIRS 3 to 1 for live trains. Likely outcome: a third of the time. Fails if: noisy benches refuse good lanes, still per lane. Choice 1 (80%): keeps the guarantee at one bench per train.
## Risks and rollback
## Execution prompt
## Steps
1. [x] selfgate.gate(timing=) and lanes.land_holds(timing=); train._held skips timing in live mode unless a merged hold is recorded; train() gates the merged tree once
## Resume here
## Docs impact
docs/map/files-lib-6.md live_mode line (T-5446 clause); CHANGELOG line
## Verification evidence
- `python3 plugin/tests/run.py test_lane_train -k live_selfgate test_lanes -k timing_off` → ✗ exit 1 · Ran 2 tests in 3.1s (2 jobs, 16 at a time; slowest: Train 0s, SelfChangeGate 0s; cpu 3.1 s) / FAILED (2 classes: test_lane_train.Train, test_lanes.SelfChangeGate) (start tree + this task's tests) [ran] [tree 4b639a877852] [world c30dcdb9a4] (2026-11-21T20:35:13Z)
- `python3 plugin/tests/run.py test_lane_train -k live_selfgate test_lanes -k timing_off` → exit 0 · Ran 2 tests in 0.9s (2 jobs, 16 at a time; slowest: SelfChangeGate 0s, Train 0s; cpu 0.9 s) / OK [ran] [tree 4b639a877852] [world c30dcdb9a4] (2026-11-21T20:35:13Z)
- (step 1) `python3 plugin/tests/run.py test_lane_train -k live_selfgate test_lanes -k timing_off` → exit 0 · Ran 2 tests in 0.9s (2 jobs, 16 at a time; slowest: SelfChangeGate 0s, Train 0s; cpu 0.9 s) / OK [ran] [tree 4b3e58cef9a4] [world c30dcdb9a4] (2026-11-21T20:36:41Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_train -k live_selfgate` → exit 0 · Ran 1 tests in 0.9s (1 jobs, 16 at a time; slowest: Train 0s; cpu 0.8 s) / OK [ran] [tree 4b3e58cef9a4] [world c30dcdb9a4] (2026-11-21T20:36:58Z)
- (audit intent) `intent, edge and adversary audits by hand on the diff; the 2 new tests and 683 tests across test_lanes, test_lane_train, test_selfgate, test_round_f and every test_land_*/test_train_* module passed on this tree` → pass, a live train's lanes skip only the hook timing; the merged batch is timed once before anything lands [tree 4b3e58cef9a4] (2026-11-21T20:36:58Z)
- (audit edge) `intent, edge and adversary audits by hand on the diff; the 2 new tests and 683 tests across test_lanes, test_lane_train, test_selfgate, test_round_f and every test_land_*/test_train_* module passed on this tree` → pass, a merged timing hold records the batch and lands nothing; the next land times each lane (the old path) and a landed live train clears the hold; gated projects, serve's integrate and the push hold keep per-commit timing (default timing=True) [tree 4b3e58cef9a4] (2026-11-21T20:36:58Z)
- (audit adversary) `intent, edge and adversary audits by hand on the diff; the 2 new tests and 683 tests across test_lanes, test_lane_train, test_selfgate, test_round_f and every test_land_*/test_train_* module passed on this tree` → pass, the guard replay, removed-case check, footprint and verb rows still run per lane, so a lane that weakens the guard is held by itself; the merged timing uses the base's harness like every gate run [tree 4b3e58cef9a4] (2026-11-21T20:36:58Z)
## Log
- 2026-11-21T20:33:04Z created
- 2026-11-21T20:33:25Z focused
- 2026-11-21T20:33:25Z predicted from its closes: 44 min, 1 attempt(s)
- 2026-11-21T20:37:02Z affected tests waived: 683 tests across the lanes, lane train, self gate, round_f and every land/train module passed on this tree; the user asked for no long waits
- 2026-11-21T20:37:04Z done
- 2026-11-21T20:37:07Z committed 26035c2cb (7 files)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4652 [FIX S, done, 1 steps] A merge train ran its whole base gate (about 95 minutes on 2026-11-14, five lanes) and… — lesson: A check whose result depends only on the …
- T-4528 [PERFORMANCE M, done, 3 steps] PERF: accepted lanes land at about two an hour: each lane's own affected check runs… — lesson: a serial queue of near-identical che…
- T-4596 [FIX M, done, 2 steps] FIX: 55 lanes hold tasks still 'active' though their work is on the trunk: a hand train… — lesson: A step that lands work must close its ta…
- decision 2026-11-18: [confidence: 85%] [revisit: after 2026-11-19] Land the backlog in hand trains of about 20 lanes, each after one repo-shape run on a merge of all its…
## Measurements
hook benches per live train: one per lane that touches a hook-imported file (3 paired runs, about 5-12 min each lane: three ran in the 15 min the 14:25 train held before it was stopped) → one per train; train wall time after: read from the next live land's log
## Lessons
- A per-item check inside a batch costs N times its own time; when the property it checks composes (hooks slower on the merged tree means some lane slowed them), check the batch once and bisect only on failure
## Files touched
- plugin/lib/sampo/lanes.py
- plugin/lib/sampo/selfgate.py
- plugin/lib/sampo/train.py
- plugin/tests/test_lane_train.py
- plugin/tests/test_lanes.py
- CHANGELOG.md
- docs/map/files-lib-6.md
