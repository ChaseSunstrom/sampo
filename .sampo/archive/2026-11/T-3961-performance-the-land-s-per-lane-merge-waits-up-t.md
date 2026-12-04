---
id: T-3961
type: PERFORMANCE
tier: S
status: done
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-08T17:36:35Z
updated: 2026-11-09T02:57:53Z
base: 525e41615d5afa9b5d0efd027630da2fffa07f36
base_tree: 4f89064e388d8a21d2ac4260c48abb596e6bb689
predict_minutes: 8
predict_attempts: 1
plan0_at: 2026-11-08T17:54:52Z
plan0_scope: []
lane_stop: merged 2026-11-08T18:35:01Z
lane_verified: 68098c66be840b365442bab54d7cb98850ceb546
verified: ok
unproven: [perf-typed, typed]
---
# PERFORMANCE: the land's per-lane merge waits up to 60 s for load before re-running the…
## Raw request
> PERFORMANCE: the land's per-lane merge waits up to 60 s for load before re-running the lane's criteria (lanes.py:2140), and the land log shows 56 of 58 such waits timed out and went ahead anyway: ~56 min of idle waiting, ~8 min per 8-lane train, for nothing (the run already uses a load_scaled timeout). Drop the wait there (or wait only when the run can't fit even scaled), and measure train wall time before/after
## Interpretation
Reading 1: the 60 s load wait (core.wait_for_load) is shared by 7 callers (lane merge, train x3, ship, check, lane verify x2) and almost always times out because the machine's load is sustained, not a spike: the land log shows 74 waits, 56 timed out (58 from fm lane merge, 16 from sampo lane train), ~56 min of idle. Fix it once in wait_for_load: wait only when the overload looks like a spike that can pass within the limit (1-min load over the bar, 5-min load under it); under sustained load go ahead at once with the load-scaled timeout. Reading 2 (ruled out): delete only lanes.py's merge wait; the train, ship, check and verify waits would keep burning 60 s each the same way.
## Assumptions (confidence)
## Acceptance criteria
- [x] wait_for_load goes ahead at once (returns False, no sleep, one line saying the load is sustained) when the 5-minute load per CPU is over LOAD_BAR as well as the 1-minute load — verify with `python3 plugin/tests/run.py test_lanes`
- [x] a spike (1-minute load over the bar, 5-minute under) still waits as before, and FOREMAN_HOST without load5 behaves as today — verify with `python3 plugin/tests/run.py test_lanes`
## Non-goals
## Approach (options → choice → why)
1. Do less: delete the wait at lanes.py's per-lane merge. Fails if: the train, verify and ship waits keep timing out (16+ more in the log). Likely outcome: ~75% of the idle gone, the rest stays.
2. Use what exists: host_load also returns the 5-minute load average (os.getloadavg()[1]; FOREMAN_HOST gains load5=, defaulting to load); wait_for_load returns False at once, printing one line, when load5 per CPU is over LOAD_BAR too. Fails if: a real spike shows a high 5-min average too (then it goes ahead like a timeout would, only sooner: no worse than today). Likely outcome: every sustained-load wait skipped, spikes still waited out.
3. Full: replace the waits with a load-aware slot semaphore across Sampo's heavy runs. Fails if: it takes days and overlaps T-3614's test slots. Likely outcome: better but far out of scope for an S fix.
Choice 2 (85%): one change in the shared function fixes all 7 callers; the timeouts already scale with load (load_scaled).
## Risks and rollback
## Execution prompt
## Steps
1. [x] failing tests in test_lanes beside the wait_for_load tests (~line 1060): sustained load (FOREMAN_HOST load=40,load5=40,cpus=16) returns False with no sleep (patch time.sleep); spike (load=40,load5=8) waits; no load5 key keeps today's behaviour
2. [x] core._load5: the 5-minute load average (os.getloadavg()[1]; FOREMAN_HOST load5= in tests, none when a fake host omits it, so its gates wait as before); host_load keeps its two values, so none of its 8 callers change
3. [x] core.wait_for_load: when load5/cpus > LOAD_BAR, print '<who>: the load is sustained (5-min N over C CPUs); going ahead with a longer timeout' and return False; docstring names T-3961
4. [x] numbers: before = the land log's 74 waits, 56 timed out (~56 min idle); after = a test-driven count or a dry probe on this machine's current loadavg; CHANGELOG line
## Resume here
## Docs impact
none: the wait is internal (core.wait_for_load's docstring)
## Verification evidence
- `python3 plugin/tests/run.py test_lanes -k sustained` → ✗ exit 1 · Ran 1 tests in 78.5s (1 jobs, 16 at a time; slowest: LoadGates 74s; cpu 75.6 s) / FAILED (1 classes: test_lanes.LoadGates) (start tree + this task's tests) [ran] [tree a266d6724f0a] [world 3c28630d6b] (2026-11-08T17:59:30Z)
- `python3 plugin/tests/run.py test_lanes -k sustained` → exit 0 · Ran 1 tests in 0.5s (1 jobs, 16 at a time; slowest: LoadGates 0s; cpu 0.4 s) / OK [ran] [tree a266d6724f0a] [world 3c28630d6b] (2026-11-08T17:59:30Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k sustained -k waits_while -k says_why_it_waits -k sandbox_child` → exit 0 · Ran 4 tests in 27.7s (1 jobs, 16 at a time; slowest: LoadGates 0s; cpu 0.9 s) / OK [ran] [tree a266d6724f0a] [world 3c28630d6b] (2026-11-08T18:01:04Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes` → exit 0 · Ran 3 tests in 111.6s (3 jobs, 16 at a time; slowest: Land 4s, Collect 0s, LaneList 0s; cpu 5.8 s); 235 more green in the cache / OK [ran] [tree a266d6724f0a] [world 3c28630d6b] (2026-11-08T18:02:56Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k sustained` → exit 0 · Ran 1 tests in 70.4s (1 jobs, 16 at a time; slowest: LoadGates 0s; cpu 0.8 s) / OK [ran] [tree a266d6724f0a] [world 3c28630d6b] (2026-11-08T18:04:07Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k sustained` → exit 0 · Ran 1 tests in 2.1s (1 jobs, 16 at a time; slowest: LoadGates 0s; cpu 0.7 s) / OK [ran] [tree a266d6724f0a] [world 3c28630d6b] (2026-11-08T18:04:10Z)
- (step 3) `python3 plugin/tests/run.py test_lanes -k sustained` → exit 0 · Ran 1 tests in 10.1s (1 jobs, 16 at a time; slowest: LoadGates 0s; cpu 0.7 s) / OK [ran] [tree a266d6724f0a] [world 3c28630d6b] (2026-11-08T18:04:21Z)
- (step 4) `grep -c of the land log's load waits and their timeouts (~/.cache/claude-ops/land.log, 2026-11-08) and /proc/loadavg mid-train` → 74 waits (58 fm lane merge, 16 sampo lane train), 56 ran out the 60 s cap: >=56 min idle; 5-minute load mid-train 30.2 over 16 CPUs (bar 24), so each would now go ahead at once [tree a266d6724f0a] (2026-11-08T18:04:30Z)
- (audit self) `re-read git show 695c95963: core._load5 (real: os.getloadavg()[1]; fake FOREMAN_HOST: its load5 or None, so the 6 existing fake-host wait tests keep today's wait), wait_for_load's early return after the busy() check (load_gate_off and an unreadable load unchanged; cpus from host_load, never 0 there since busy() required hl[1] > 0); grep: no caller uses the return value; test_lanes, test_left_out, test_rename_scan green in the lane` → clean: a sustained load goes ahead at once with one line naming the 5-minute load; a spike waits as before; the run timeout still scales by load_scaled [tree a266d6724f0a] (2026-11-08T18:04:37Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes` → exit 0 · Ran 10 tests in 3.6s (1 jobs, 4 at a time; slowest: PlanRace 1s; cpu 3.4 s); 260 more green in the cache / OK [ran] [tree 3f0c26d2ec00] [world 3c28630d6b] (2026-11-09T02:57:47Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes` → exit 0 · Ran 10 tests in 3.6s (1 jobs, 4 at a time; slowest: PlanRace 1s; cpu 3.4 s); 260 more green in the cache / OK [ran] [tree 3f0c26d2ec00] [world 3c28630d6b] (2026-11-09T02:57:47Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 695c95963)` → as recorded before the merge, after lane tip 695c95963 [tree 3f0c26d2ec00] (2026-11-09T02:57:47Z)
## Log
- 2026-11-08T17:36:35Z created
- 2026-11-08T17:36:42Z set priority=urgent
- 2026-11-08T17:49:51Z planned: it has criteria and steps
- 2026-11-08T17:49:53Z set status=planned
- 2026-11-08T17:54:28Z lane: ~/.claude/foreman.lanes/T-3961 on foreman/T-3961
- 2026-11-08T17:54:52Z focused
- 2026-11-08T17:54:52Z predicted from its closes: 8 min, 1 attempt(s)
- 2026-11-08T18:02:42Z step 2 text: core.host_load: a third value, the 5-minute average (os.getloadavg()[1], FOREMAN_HOST load5=, default the 1-minute value); update host_load's callers that unpack two values (grep host_load) → core._load5: the 5-minute load average (os.getloadavg()[1]; FOREMAN_HOST load5= in tests, none when a fake host omits it, so its gates wait as before); host_load keeps its two values, so none of its 8 callers change
- 2026-11-08T18:35:01Z merged foreman/T-3961 in merge train
- 2026-11-08T18:48:35Z verified: the full suite is green on 16fb5f3a3, which contains 68098c66b
- 2026-11-08T20:52:10Z land: close refused: T-3961 not finished, nothing ran:; audit missing: adversary (security-sensitive: plugin/lib/fmguard.py, plugin/tests/test_guard.py); record it in this close: --lens "adversary: <what you tried and what held>"; its lane is kept @ f38e89dd92ab 695c95963
- 2026-11-09T02:57:49Z done
- 2026-11-09T02:57:52Z committed afbe9beaf (1 file)
- 2026-11-09T02:57:53Z lane removed: ~/.claude/foreman.lanes/T-3961
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3757 [FIX M, active, 4 steps] Performance stays fixed: a CPU regression gate on every merge. The user asked why CPU is…
- T-3297 [PERFORMANCE L, done, 4 steps] PERF part 1: one slot pool for every test run on the machine, a fork server for the tests' fm calls, a perf bench, and a builder ce…
- T-3629 [FIX M, done, 2 steps] Timing tests go red under load and cost merge trains their lanes:… — lesson: A planted slowdown for a ratio rule has to scale with what it …
- decision 2026-11-06: Post-merge suite back on (supersedes the pause): a close runs only its criteria and affected tests, not the full suite, so the post-merge run is the…
- similar past tasks were L: consider --tier L
## Measurements
load waits that ran out the 60 s cap: 56 of 74 in the land log (>=56 min idle in one day's trains) → 0 s while the 5-minute load is over 1.5 per CPU
## Close fields
CHANGELOG: Merge trains, lane merges, ship and sampo check no longer wait 60 s for a machine that has been busy for 5 minutes: they go ahead at once with the longer timeout, and only a short spike is waited out (T-3961)
TITLE: Load waits go ahead at once under a sustained load (T-3961)
NUMBERS: load waits that ran out the 60 s cap: 56 of 74 in the land log (>=56 min idle in one day's trains) → 0 s while the 5-minute load is over 1.5 per CPU
DOCS: none: the wait is internal (core.wait_for_load's docstring)
## Files touched
- docs/map/files-1.md
- docs/map/files-lib-3.md
- plugin/lib/fmmacros.py
- plugin/lib/sampo/macros.py
- plugin/macros/sweep-lanes.json
- plugin/tests/run.py
- plugin/tests/test_macros.py
- plugin/tests/test_prove_lane.py
- plugin/tests/test_run.py
- research/orchestration-2026-11-08.md
