---
id: T-3994
type: FIX
tier: S
status: done
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-08T19:36:40Z
updated: 2026-11-08T21:31:57Z
base: b9fd56321c020770d4b43da7b03b7e0352921934
base_tree: 54305b6155c1cbe56fcb3b10aac91c8bf04c98b9
predict_minutes: 18
predict_attempts: 1
plan0_at: 2026-11-08T19:37:40Z
plan0_scope: []
verified: strong
lane_stop: merged 2026-11-08T21:27:56Z
lane_verified: 69adf91e45eb3f2c216cdf3d2887c7fdbdfa8d2a
---
# FIX: a lane fixed while its train ran stays parked forever: the land stamps every park at its own end, and parked() compares commit times to that stamp
## Raw request
> FIX: a lane fixed while its train ran stays parked forever: the land stamps every park at its own end, and parked() compares commit times to that stamp
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] a lane whose tip moved after the tip the land tested is not parked, whatever the commit time; the same tip stays parked — verify with `python3 plugin/tests/run.py test_lane_land`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] record the tested tip with each park (train.py: tips before each train and in sort's conflict park; stop_mark carries it as lane_stop_tip)
2. [x] lanes.parked: a recorded tip parks only while the lane head equals it; no tip recorded keeps the time rule
3. [x] test: park at T with tip A, commit B dated before T, parked() is False; head still A, True
## Resume here
## Docs impact
none: internal land bookkeeping; the brief's Log says why a lane was parked
## Verification evidence
- (ac 1) `python3 -m unittest -q test_lane_land.Land.test_a_lane_fixed_after_the_tip_the_land_tested_is_not_parked_whatever_its_commit_date` → ✗ exit 1 · Ran 1 test in 0.000s / FAILED (errors=1) (start tree + this task's tests) [ran] [tree a555888a5fdd] [world 3c28630d6b] (2026-11-08T19:39:07Z)
- (ac 1) `python3 -m unittest -q test_lane_land.Land.test_a_lane_fixed_after_the_tip_the_land_tested_is_not_parked_whatever_its_commit_date` → ✗ exit 1 · Ran 1 test in 0.000s / FAILED (errors=1) [ran] [tree a555888a5fdd] [world 3c28630d6b] (2026-11-08T19:39:07Z)
- (step 1) `python3 plugin/tests/run.py test_lane_land test_lane_train` → exit 0 · Ran 68 tests in 312.7s (7 jobs, 4 at a time; slowest: Train 47s, Land 43s, AffectedGate 16s; cpu 55.7 s) / OK [ran] [tree a555888a5fdd] [world 3c28630d6b] (2026-11-08T19:44:20Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_land.Land` → ✗ exit 1 · Ran 20 tests in 219.3s (1 jobs, 4 at a time; slowest: Land 68s; cpu 30.4 s) / FAILED (1 classes: test_lane_land.Land) (start tree + this task's tests) [ran] [tree a555888a5fdd] [world 3c28630d6b] (2026-11-08T19:48:23Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_land.Land` → exit 0 · Ran 0 tests in 3.3s (0 jobs, 4 at a time; slowest: ; cpu 0.8 s); 20 more green in the cache / OK [ran] [tree a555888a5fdd] [world 3c28630d6b] (2026-11-08T19:48:23Z)
- (audit self) `read the diff: train.py records each lane's tip at sort and before its train, stop_mark stores it, parked() compares heads; the two direct lane_stop writers drop a stale tip` → no issues; a tip the land couldn't read is empty, so the date rule judges as before [tree a555888a5fdd] (2026-11-08T19:48:43Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_land` → exit 0 · Ran 0 tests in 1.9s (0 jobs, 4 at a time; slowest: ; cpu 1.1 s); 27 more green in the cache / OK [ran] [tree a555888a5fdd] [world 3c28630d6b] (2026-11-08T19:48:50Z)
- (step 2) `python3 plugin/tests/run.py test_lane_land` → exit 0 · Ran 0 tests in 1.9s (0 jobs, 4 at a time; slowest: ; cpu 1.1 s); 27 more green in the cache / OK [ran] [tree a555888a5fdd] [world 3c28630d6b] (2026-11-08T19:48:50Z)
- (step 3) `python3 plugin/tests/run.py test_lane_land` → exit 0 · Ran 0 tests in 1.9s (0 jobs, 4 at a time; slowest: ; cpu 1.1 s); 27 more green in the cache / OK [ran] [tree a555888a5fdd] [world 3c28630d6b] (2026-11-08T19:48:50Z)
- (audit edge) `one self pass over the diff and the new test: red on the start tree, green now; 68 land and train tests pass` → a train that read no tip (rev-parse failed) parks with no tip and the old date rule; a lane_merge conflict or a post-merge red drops any older tip so a stale one never frees a refused lane [tree a555888a5fdd] (2026-11-08T19:48:50Z)
- (audit self) `one self pass over the diff and the new test: red on the start tree, green now; 68 land and train tests pass` → no findings [tree a555888a5fdd] (2026-11-08T19:48:50Z)
- (audit self) `red-green proof and 68 land and train tests` → clean [tree a555888a5fdd] (2026-11-08T19:56:25Z)
- (audit edge) `a fix committed while its train ran; the parked check compares heads` → the new land test passes [tree a555888a5fdd] (2026-11-08T20:16:27Z)
## Log
- 2026-11-08T19:36:40Z created
- 2026-11-08T19:36:44Z set priority=urgent
- 2026-11-08T19:36:44Z evidence: T-3701 (the user's Board pane for the Claude Code mod) was left out of a train at 05:01Z, fixed by its builder at 05:57:50Z, and parked by the land at 06:09:33Z with the old verdict; parked() saw the 05:57 commit as older than the 06:09 stamp and kept it out for 14 h until the user asked why the mod UI never updated
- 2026-11-08T19:37:35Z lane: ~/.claude/foreman.lanes/T-3994 on foreman/T-3994
- 2026-11-08T19:37:40Z focused
- 2026-11-08T19:37:40Z predicted from its closes: 18 min, 1 attempt(s)
- 2026-11-08T19:56:07Z done
- 2026-11-08T19:56:11Z committed 61cdc5c49 (3 files)
- 2026-11-08T21:27:56Z merged foreman/T-3994 in merge train
- 2026-11-08T21:27:59Z lane removed: ~/.claude/foreman.lanes/T-3994
- 2026-11-08T21:31:57Z verified: the full suite is green on ef69471fa, which contains 69adf91e4
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3907 [FIX S, active, 1 steps] A task closed inside its own lane (sampo task finish in foreman.lanes/T-N) is never…
- T-3726 [FIX S, done, 1 steps] Restore the 37 files a reboot left empty in the main checkout (Sampo's cli.py, core.py, the live page, tests: everything the last train mer…
- T-3973 [FIX M, active, 3 steps] sampo lane land restarts itself on new code at a train boundary: a land outlives the trains that merge changes to Sampo's own modules (tr…
- decision 2026-11-08: [costly] Parked T-3926 at a one-way, ambiguous step: implement sampo safe / safe off (cli verb reusing serve.panic_stop and c.set_panic; land/train …
- the similar finished task took 1 steps
## Lessons
- A verdict about a moving branch names the commit it judged, never the time it was written: a fix landing mid-judgment is older than the verdict but was never judged.
## Files touched
- plugin/lib/sampo/lanes.py
- plugin/lib/sampo/train.py
- plugin/tests/test_lane_land.py
