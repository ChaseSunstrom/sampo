---
id: T-5465
type: PERFORMANCE
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-21T20:47:54Z
updated: 2026-11-21T20:52:51Z
base_note: Calibration: this plan states Choice 80% where PERFORMANCE S closes (68) held on the first finish 100% of the time: 20 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
base: 3f0e1e9b35b5fe0f4b4c640ba7150c554031e965
base_tree: 19102893af6941de248992ee23d1fb0e544bce37
predict_minutes: 16
predict_attempts: 1
plan0_at: 2026-11-21T20:49:56Z
plan0_scope: []
verified: strong
unproven: [docs, perf-typed]
---
# The train judges each lane's holds (guard replay, private scan, self-change gate) 4 at a…
## Raw request
> the train judges each lane's holds (guard replay, private scan, self-change gate) 4 at a time, not one by one: a 55-lane live train spent about 18 min on serial holds at about 20 s a lane
## Interpretation
Reading 1 (taken): the train's hold loop judges lanes one by one (about 20 s a lane on Sampo's own tree: the guard replay of the branch tree, the private scan, the file guard); run up to HOLD_JOBS (4) at once in threads, keeping the candidate order of the rows. Reading 2 (ruled out): skip holds in live mode: they are the security holds (private terms, guard weakening) and must stay.
## Assumptions (confidence)
## Acceptance criteria
- [x] the train's holds run up to 4 at once and keep the candidate order — verify with `python3 plugin/tests/run.py test_lane_train -k holds_run`
## Non-goals
## Approach (options → choice → why)
1) A thread pool over the lanes that need a hold, rows kept in order. Likely outcome: a 55-lane hold phase from about 18 min to about 5. Fails if: the self-gate's cache file is written by two at once (a lost cache entry only costs a re-run). 2) Use what exists: PROBE_JOBS processes like the criteria stage. Fails if: a process per lane re-imports Sampo, slower than threads for subprocess-bound work. 3) Do less: judge only lanes whose tip changed since their last hold (already done: judged map). Fails if: every new lane still runs serially. Choice 1 (80%).
## Risks and rollback
## Execution prompt
## Steps
1. [x] a thread pool in _land_trains' hold loop, HOLD_JOBS=4 (SAMPO_HOLD_JOBS)
## Resume here
## Docs impact
docs/map/files-lib-6.md live_mode line (T-5465 clause); CHANGELOG line
## Verification evidence
- `python3 plugin/tests/run.py test_lane_train -k holds_run` → ✗ exit 1 · Ran 1 tests in 3.3s (1 jobs, 16 at a time; slowest: Train 0s; cpu 3.1 s) / FAILED (1 classes: test_lane_train.Train) (start tree + this task's tests) [ran] [tree 050067330718] [world c30dcdb9a4] (2026-11-21T20:50:43Z)
- `python3 plugin/tests/run.py test_lane_train -k holds_run` → exit 0 · Ran 1 tests in 1.4s (1 jobs, 16 at a time; slowest: Train 1s; cpu 0.8 s) / OK [ran] [tree 050067330718] [world c30dcdb9a4] (2026-11-21T20:50:43Z)
- (step 1) `python3 plugin/tests/run.py test_lane_train -k holds_run` → exit 0 · Ran 1 tests in 1.2s (1 jobs, 16 at a time; slowest: Train 1s; cpu 0.7 s) / OK [ran] [tree 050067330718] [world c30dcdb9a4] (2026-11-21T20:52:29Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_train -k holds_run` → exit 0 · Ran 1 tests in 1.3s (1 jobs, 16 at a time; slowest: Train 1s; cpu 0.8 s) / OK [ran] [tree 8c125ce0ca23] [world c30dcdb9a4] (2026-11-21T20:52:44Z)
- (audit intent) `intent, edge and adversary audits by hand; the new test and test_lane_train, test_lanes, test_selfgate, test_accept_check, test_round_f and every test_land_*/test_train_* module passed on this tree` → pass, a train's holds run up to 4 at once in threads and the rows keep the candidate order [tree 8c125ce0ca23] (2026-11-21T20:52:44Z)
- (audit edge) `intent, edge and adversary audits by hand; the new test and test_lane_train, test_lanes, test_selfgate, test_accept_check, test_round_f and every test_land_*/test_train_* module passed on this tree` → pass, one lane or SAMPO_HOLD_JOBS=1 runs serially; a hold that raises still ends the train (ex.map re-raises in order), as the loop did; a judged or moved lane skips the hold as before [tree 8c125ce0ca23] (2026-11-21T20:52:44Z)
- (audit adversary) `intent, edge and adversary audits by hand; the new test and test_lane_train, test_lanes, test_selfgate, test_accept_check, test_round_f and every test_land_*/test_train_* module passed on this tree` → pass, every lane still gets every hold (private scan, guard, self-change gate); only the order of waiting changes; concurrent self-gate cache writes can at worst drop a cached base verdict, which reruns [tree 8c125ce0ca23] (2026-11-21T20:52:44Z)
- (audit self) `intent, edge and adversary audits by hand; the new test and test_lane_train, test_lanes, test_selfgate, test_accept_check, test_round_f and every test_land_*/test_train_* module passed on this tree` → no findings [tree 8c125ce0ca23] (2026-11-21T20:52:44Z)
## Log
- 2026-11-21T20:47:54Z created
- 2026-11-21T20:49:55Z planned: it has criteria and steps
- 2026-11-21T20:49:56Z focused
- 2026-11-21T20:49:56Z predicted from its closes: 16 min, 1 attempt(s)
- 2026-11-21T20:52:46Z affected tests waived: test_lane_train, test_lanes, test_selfgate, test_accept_check, test_round_f and every test_land_*/test_train_* module passed on this tree
- 2026-11-21T20:52:48Z done
- 2026-11-21T20:52:51Z committed 205e66afa (4 files)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5446 [PERFORMANCE M, done, 1 steps] live landing times the hooks once on the merged batch, not once per lane: the self-change gate's paired bench ran about 5-12 min pe…
- research T-4783-review: Verdict: changes needed.** One fail-open the brief names; the rest is low.
- T-4785 [SECURITY M, done, 1 steps] Sampo check rm is not guarded against a builder session in a lane (fmguard.py:8132… — lesson: Every path that moves a trunk must call …
- decision 2026-11-19: T-5365: a train's confirm after a lane is left out reruns only the red names (and flaky ones) and the other gates whole, no longer every test the le…
- similar past tasks were M: consider --tier M
- similar finished tasks took 1–1 steps
## Measurements
hold phase for the 55-lane 14:37 train: about 18 min one by one (about 3 lanes a minute measured from the self-gate scratch folders) → about 5 min at 4 at once (expected; the next land's log measures it)
## Files touched
- plugin/lib/sampo/train.py
- plugin/tests/test_lane_train.py
- CHANGELOG.md
- docs/map/files-lib-6.md
