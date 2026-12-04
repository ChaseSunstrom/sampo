---
id: T-5736
type: FEATURE
tier: M
status: done
priority: urgent
scope: [.sampo/README.md]
depends_on: []
source: user
created: 2026-11-22T07:51:23Z
updated: 2026-11-27T17:18:17Z
builder_model: haiku
door_seen: [f90dd48deb7a]
predict_minutes: 63
predict_attempts: 1
plan0_at: 2026-11-22T08:31:30Z
plan0_scope: []
pilot_for: 2026-11-27T02:20:41Z
ptier: risky
ptier_why: sensitive: sha1(
resolves: [merge_conflict@2026-11-22T16:18:34Z, merge_conflict@2026-11-22T18:07:00Z, uncommitted@2026-11-27T01:32:50Z, uncommitted@2026-11-27T02:19:22Z]
recoveries: [merge_conflict@2026-11-22T18:58:26Z, run_unfinished@2026-11-27T02:10:31Z]
plan_verify: [sampo measure cpu-per-lane --help, sampo measure cpu-per-lane --day 2026-11-25, sampo measure --help]
base: d234b9fbcbb58b0c99bc85eda95f62649840775a
base_tree: f33f23469adef975bf9080f25a1b2de89479f26e
pilot_started: 1795745962
builder_returned: 2026-11-27T02:20:41Z
returned_tip: 615b7ef7c3fe2d23df21f825cb99924a1e61c9b3
review_tree: e2f26ffe6304
pilot_tip: feb861399764ad981b2b333d739187148d696ca4
pilot_code: 23c226cd2c60
pilot_ok: [adversary:615b7ef7c3fe2d23df21f825cb99924a1e61c9b3]
changes_asked: lane-pilot
changes_asked_at: 2026-11-27T02:23:02Z
changes_asked_tree: 53153a38df4c
pilot_done_at: 2026-11-27T05:04:42Z
pilot_exc_tip: 615b7ef7c3fe2d23df21f825cb99924a1e61c9b3
pilot_exc_tries: 1
run_kept: ~/.claude/foreman.lanes/T-5736
resolve_reported: cap
deferred_to: T-7149
deferred_tree: e2f26ffe6304
reviewed_tip: 8befde0425bba85ccfcb752e2b714cee3bf6960d
accepted_tip: 8befde0425bba85ccfcb752e2b714cee3bf6960d
accepted_at: 1795755881.9
pilot_outcome: accepted
pilot_done_for: 2026-11-27T02:20:41Z
pilot_done_tip: b547a62d8fcd68b3dd635274e60a7929f99e6196
lane_stop: merged 2026-11-27T05:10:26Z
resume_why: the lane pilot gave up resolving its park
verified: strong
unproven: [docs]
---
# `sampo measure cpu-per-lane`: CPU core-minutes per merged lane each day, split by where…
## Raw request
> FEATURE!: `sampo measure cpu-per-lane`: CPU core-minutes per merged lane each day, split by where they go: builder test runs, close reruns, train gates, the behind suite, builds, hooks. Alongside it, the main session's turns per lane and builder tokens per lane. All of it is read from records that already exist (ledger, run cache, close records, process accounting), with no new sampling loop. `sampo status` shows the trend and the largest share. The next-fix pick (T-5709's outcome targets) ranks pipeline tasks by the share they cut. Each pipeline fix's measured gain is written on its task at close, so the next pick uses real numbers, not estimates.
> CONTEXT: the user 2026-11-22: "But why isn't it all that much better? And what about when fixes are made that allow more fixes to be made quicker, etc. Thats what I meant by compound growth" and "How come the compound stuff takes forever to start going into effect?". Measured: throughput is CPU-bound (load 45-50 on 16 cores at ~72 merged lanes a day, about 256 core-minutes per lane) and bound by the main session's turns (~125 lanes a day). A fix only compounds once it is in use. T-5368 (the land's closes take seconds) was filed 2026-11-19 13:57Z and went into use 2026-11-22 07:46Z, 65 hours later, because it sat in the slow land it fixes. It was forced first by hand with a one-off train. In an hourly model, a 65 h filed-to-in-use time with 0.3% gain per fix doubles throughput by day 12. A 2 h time with the biggest measured cost cut first (about 1% per fix) doubles it by day 3.
## Interpretation
Reading 1: a `sampo measure cpu-per-lane` that reports CPU core-minutes per merged lane for each recent day, split by where the CPU went (builder test runs, close reruns, train gates and holds, the behind suite, builds, hooks, unattributed), plus main-session turns and builder tokens per lane. It is read from records that already exist, `sampo status` shows its trend and largest share, and T-5709's targets rank pipeline tasks by the share they cut. Reading 2: a one-off report of tonight's CPU split, with no verb. Chosen: Reading 1, because the user wants compounding, and that needs a meter the loop reads each day to pick the next fix and score the last one.
## Assumptions (confidence)
## Acceptance criteria
- [x] sampo measure cpu-per-lane prints core-minutes per merged lane for each of the last N days, with shares for test runs, closes, gates, the behind suite and unattributed, plus turns and tokens per lane, and --json gives the same — verify with `python3 plugin/tests/run.py test_measure -k cpu_per_lane`
- [x] sampo status shows the trend and the largest share in one line, and T-5709's target ranking reads the largest share — verify with `python3 plugin/tests/run.py test_measure -k cpu_per_lane_status`
- [x] All of it is read from records that already exist (ledger, run cache, pm records, task files): no new collector runs, and the measure reads only those — verify with `python3 plugin/tests/run.py test_measure -k existing_records`
- [x] Each pipeline fix's measured gain is written on its task at close, so a closed pipeline task's file carries a Measured gain line with before/after numbers — verify with `python3 plugin/tests/run.py test_measure -k gain_on_close`
## Non-goals
## Approach (options → choice → why)
1) use what exists: the measure family (measure.py MEASURES: accept-to-live and accept-to-pushed, T-5005) plus records that already carry CPU: the run cache's per-run cpu seconds (run.py prints 'cpu 5.1 s'), close records ('Close steps (37.8 s)'), the train ledger's gate minutes, and /proc/stat totals for the day, with the remainder shown as unattributed. Outcome: one new measure with no sampling loop. Fails where a consumer is unrecorded (cargo builds, hook time), which then shows as unattributed rather than hidden. 2) do less: total CPU from /proc/stat divided by merges per day. Outcome: one number. Fails because it can't say where the CPU goes, so it can't pick the next fix. 3) a sampling daemon recording per-process CPU every few seconds. Outcome: complete. Fails the cost goal with a new always-on loop, and it duplicates the run cache. 4) cgroup accounting per lane. Outcome: precise. Fails because builders aren't in per-lane cgroups, and it needs systemd changes. Choice 1 (80%): it reuses the measure family and records that already hold CPU seconds, and the unattributed share shows its own gap.
## Risks and rollback
Blast radius (sampo graph blast): co-changes docs/map/files-lib-4.md, plugin/lib/sampo/cli.py, docs/map/files-lib-2.md, docs/map/files-lib-3.md, docs/map/files-lib-1.md; past FIXes T-3707, T-5470, T-5472.
## Execution prompt
## Steps
1. [x] Red tests first on fixture records, then add the cpu_per_lane measure in measure.py reading the run cache, close records, train ledger and the kernel's per-process CPU counters
2. [x] Add the status line and the share feed for T-5709's target ranking
3. [x] Add docs/map and MASTER.md lines
## Resume here
<!-- auto -->
- 2026-11-27T02:38:43Z steps 3/3 done
- git: foreman/T-5736; 0 uncommitted
- touched since last checkpoint: plugin/lib/sampo/measure.py, plugin/lib/sampo/selfcheck.py, plugin/tests/test_measure.py, plugin/lib/sampo/lanes.py
- failures met: failed class: test_measure.cpuperlane; python0: can't open file 'run.py': [errno 0] no such file or directory; sampo: not in a sampo project; run `sampo init` here or pass -p slug
## Docs impact
MASTER.md fmmeasure bullet, docs/map/files-lib-3.md fmmeasure line
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_measure -k cpu_per_lane 2>&1 | tail -8` → ✗ exit 1 · Ran 7 tests in 8.2s (1 jobs, 16 at a time; slowest: CpuPerLane 1s; cpu 4.7 s) / FAILED (1 classes: test_measure.CpuPerLane) [ran] [tree 1cf9b4e708b2] [world c30dcdb9a4] (2026-11-22T08:42:20Z)
- (ac 1) `python3 plugin/tests/run.py test_measure -k cpu_per_lane 2>&1 | tail -40` → ✗ exit 1 · Ran 7 tests in 6.5s (1 jobs, 16 at a time; slowest: CpuPerLane 1s; cpu 1.6 s) / FAILED (1 classes: test_measure.CpuPerLane) [ran] [tree 8f19b147daeb] [world c30dcdb9a4] (2026-11-22T08:44:34Z)
- (ac 4) `python3 plugin/tests/run.py test_measure -k gain_on_close 2>&1 | tail -30` → exit 0 · Ran 3 tests in 4.0s (1 jobs, 16 at a time; slowest: CpuPerLane 3s; cpu 2.5 s) / OK [ran] [tree 740be7beb689] [world c30dcdb9a4] (2026-11-22T08:45:40Z)
- (step 1) `python3 plugin/tests/run.py test_measure -k gain_on_close 2>&1 | tail -30` → exit 0 · Ran 3 tests in 4.0s (1 jobs, 16 at a time; slowest: CpuPerLane 3s; cpu 2.5 s) / OK [ran] [tree 740be7beb689] [world c30dcdb9a4] (2026-11-22T08:45:40Z)
- (step 1) `python3 plugin/tests/run.py test_measure -k cpu_per_lane` → exit 0 · Ran 7 tests in 8.4s (1 jobs, 16 at a time; slowest: CpuPerLane 1s; cpu 1.7 s; waited 6 s of 8 s wall for a slot (70%), 6 s summed over jobs) / OK [ran] [tree 8da9b7537ed7] [world c30dcdb9a4] (2026-11-22T08:49:38Z)
- (step 2) `python3 plugin/tests/run.py test_measure -k cpu_per_lane_status` → exit 0 · Ran 2 tests in 2.5s (1 jobs, 16 at a time; slowest: CpuPerLane 1s; cpu 1.4 s) / OK [ran] [tree 8da9b7537ed7] [world c30dcdb9a4] (2026-11-22T08:49:43Z)
- (step 3) `python3 plugin/tests/run.py test_docs -k MapShards` → exit 0 · Ran 4 tests in 2.3s (1 jobs, 16 at a time; slowest: MapShards 0s; cpu 1.3 s) / OK [ran] [tree 8da9b7537ed7] [world c30dcdb9a4] (2026-11-22T08:49:50Z)
- (ac 1) `python3 plugin/tests/run.py test_measure -k cpu_per_lane` → exit 0 · Ran 7 tests in 3.4s (1 jobs, 16 at a time; slowest: CpuPerLane 1s; cpu 1.7 s) / OK [ran] [tree 8da9b7537ed7] [world c30dcdb9a4] (2026-11-22T08:49:58Z)
- (ac 2) `python3 plugin/tests/run.py test_measure -k cpu_per_lane_status` → exit 0 · Ran 2 tests in 2.2s (1 jobs, 16 at a time; slowest: CpuPerLane 0s; cpu 1.3 s) / OK [ran] [tree 8da9b7537ed7] [world c30dcdb9a4] (2026-11-22T08:50:02Z)
- (ac 3) `python3 plugin/tests/run.py test_measure -k existing_records` → exit 0 · Ran 3 tests in 2.1s (1 jobs, 16 at a time; slowest: CpuPerLane 1s; cpu 1.3 s) / OK [ran] [tree 8da9b7537ed7] [world c30dcdb9a4] (2026-11-22T08:50:05Z)
- (ac 4) `python3 plugin/tests/run.py test_measure -k gain_on_close` → exit 0 · Ran 3 tests in 5.7s (1 jobs, 16 at a time; slowest: CpuPerLane 3s; cpu 2.6 s) / OK [ran] [tree 8da9b7537ed7] [world c30dcdb9a4] (2026-11-22T08:50:12Z)
- (audit intent) `test_measure test_targets 63 OK, test_left_out test_docs OK, test_run -k EnvClassified OK after merging onto trunk with T-5843's review-cost` → pass: sampo measure cpu-per-lane reports core-minutes per merged lane by where the CPU went, with turns and tokens, trend in status, feeding target ranking [tree 8d59a0dbd3c6] (2026-11-22T14:41:21Z)
- (audit adversary) `builder found and fixed a shadowed _num (lane's boolean helper over review-cost's junk-to-0) that broke 5 ReviewCost tests` → pass: renamed to _isnum at its three call sites; both features' tests green [tree 8d59a0dbd3c6] (2026-11-22T14:41:22Z)
- (audit edge) `checked the shared --window default (7 days cpu-per-lane, 1 otherwise) and review-cost's no --max/--min` → pass: window check runs before the DAILY branch; review-cost's args unchanged [tree 8d59a0dbd3c6] (2026-11-22T14:41:22Z)
- (audit operator) `checked the merged map line` → pass: trimmed under the 2000-character cap [tree 8d59a0dbd3c6] (2026-11-22T14:41:22Z)
- (audit maintainer) `read the cli, measure and test merges` → pass: both classes kept with their own setUp; help names both meters [tree 8d59a0dbd3c6] (2026-11-22T14:41:22Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree bf559d6f5888] (2026-11-27T01:48:27Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree bf559d6f5888] (2026-11-27T01:48:28Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree e463e3c81247] (2026-11-27T01:55:32Z)
- (step 1) `python3 plugin/tests/run.py test_measure -k cpu_per_lane` → exit 0 · Ran 11 tests in 4.4s (1 jobs, 16 at a time; slowest: CpuPerLane 1s; cpu 1.9 s) / OK [ran] [tree 108911e30c6a] [world c30dcdb9a4] (2026-11-27T02:02:51Z)
- (step 2) `python3 plugin/tests/run.py test_measure -k cpu_per_lane_status` → exit 0 · Ran 2 tests in 4.8s (1 jobs, 16 at a time; slowest: CpuPerLane 0s; cpu 1.3 s) / OK [ran] [tree 108911e30c6a] [world c30dcdb9a4] (2026-11-27T02:02:57Z)
- (step 3) `python3 plugin/tests/run.py test_measure -k existing_records` → exit 0 · Ran 3 tests in 2.0s (1 jobs, 16 at a time; slowest: CpuPerLane 0s; cpu 1.3 s) / OK [ran] [tree 108911e30c6a] [world c30dcdb9a4] (2026-11-27T02:03:00Z)
- (step 1) `python3 plugin/tests/run.py test_measure -k cpu_per_lane` → exit 0 · Ran 11 tests in 1.7s (1 jobs, 16 at a time; slowest: CpuPerLane 1s; cpu 1.5 s) / OK [ran] [tree 4e31c9522069] [world c30dcdb9a4] (2026-11-27T02:10:02Z)
- (step 2) `python3 plugin/tests/run.py test_measure -k cpu_per_lane_status` → exit 0 · Ran 2 tests in 1.4s (1 jobs, 16 at a time; slowest: CpuPerLane 0s; cpu 1.2 s) / OK [ran] [tree 4e31c9522069] [world c30dcdb9a4] (2026-11-27T02:10:04Z)
- (step 3) `python3 plugin/tests/run.py test_measure -k existing_records` → exit 0 · Ran 3 tests in 1.3s (1 jobs, 16 at a time; slowest: CpuPerLane 0s; cpu 1.0 s) / OK [ran] [tree 4e31c9522069] [world c30dcdb9a4] (2026-11-27T02:10:06Z)
- (ac 1) `python3 plugin/tests/run.py test_measure -k cpu_per_lane` → exit 0 · Ran 11 tests in 2.4s (1 jobs, 16 at a time; slowest: CpuPerLane 1s; cpu 1.9 s) / OK [ran] [tree 4e31c9522069] [world c30dcdb9a4] (2026-11-27T02:10:58Z)
- (ac 2) `python3 plugin/tests/run.py test_measure -k cpu_per_lane_status` → exit 0 · Ran 2 tests in 1.7s (1 jobs, 16 at a time; slowest: CpuPerLane 0s; cpu 1.4 s) / OK [ran] [tree 4e31c9522069] [world c30dcdb9a4] (2026-11-27T02:11:01Z)
- (ac 3) `python3 plugin/tests/run.py test_measure -k existing_records` → exit 0 · Ran 3 tests in 1.6s (1 jobs, 16 at a time; slowest: CpuPerLane 0s; cpu 1.3 s) / OK [ran] [tree 4e31c9522069] [world c30dcdb9a4] (2026-11-27T02:11:03Z)
- (ac 4) `python3 plugin/tests/run.py test_measure -k gain_on_close` → exit 0 · Ran 5 tests in 3.9s (1 jobs, 16 at a time; slowest: CpuPerLane 3s; cpu 3.2 s) / OK [ran] [tree 4e31c9522069] [world c30dcdb9a4] (2026-11-27T02:11:08Z)
- (step 1) `python3 plugin/tests/run.py test_measure` → exit 0 · Ran 2 tests in 14.0s (2 jobs, 16 at a time; slowest: FinishGaps 0s, FootprintRatchet 0s; cpu 13.3 s); 70 more green in the cache / OK [ran] [tree 4e31c9522069] [world c30dcdb9a4] (2026-11-27T02:12:57Z)
- (step 2) `python3 plugin/tests/run.py test_targets test_measure -k cpu_per_lane_status` → ✗ exit 1 · run.py: no test matches test_targets with -k cpu_per_lane_status [ran] [tree 4e31c9522069] [world c30dcdb9a4] (2026-11-27T02:12:59Z)
- (step 3) `python3 plugin/tests/run.py test_measure test_targets -k docs` → ✗ exit 1 · run.py: no test matches test_measure, test_targets with -k docs [ran] [tree 4e31c9522069] [world c30dcdb9a4] (2026-11-27T02:13:01Z)
- (step 2) `python3 plugin/tests/run.py test_measure -k cpu_per_lane_status && python3 plugin/tests/run.py test_targets` → exit 0 · Ran 1 tests in 12.4s (1 jobs, 16 at a time; slowest: Capture 1s; cpu 11.8 s); 63 more green in the cache / OK [ran] [tree 4e31c9522069] [world c30dcdb9a4] (2026-11-27T02:13:19Z)
- (step 3) `grep -n cpu-per-lane MASTER.md docs/map/files-lib-3.md && python3 plugin/tests/run.py test_measure -k existing_records` → exit 0 · Ran 3 tests in 1.6s (1 jobs, 16 at a time; slowest: CpuPerLane 0s; cpu 1.3 s) / OK [ran] [tree 4e31c9522069] [world c30dcdb9a4] (2026-11-27T02:13:21Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 2cb86c5fc1d8] (2026-11-27T02:27:36Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 2cb86c5fc1d8] (2026-11-27T02:28:11Z)
- (ac 1) `python3 plugin/tests/run.py test_measure -k cpu_per_lane` → exit 0 · Ran 11 tests in 1.5s (1 jobs, 16 at a time; slowest: CpuPerLane 1s; cpu 1.3 s) / OK [ran] [tree 718976d9fe82] [world c30dcdb9a4] (2026-11-27T02:37:11Z)
- (ac 2) `python3 plugin/tests/run.py test_measure -k cpu_per_lane_status` → exit 0 · Ran 2 tests in 1.1s (1 jobs, 16 at a time; slowest: CpuPerLane 0s; cpu 1.0 s) / OK [ran] [tree 718976d9fe82] [world c30dcdb9a4] (2026-11-27T02:37:13Z)
- (ac 3) `python3 plugin/tests/run.py test_measure -k existing_records` → exit 0 · Ran 6 tests in 1.2s (1 jobs, 16 at a time; slowest: CpuPerLane 0s; cpu 1.0 s) / OK [ran] [tree 718976d9fe82] [world c30dcdb9a4] (2026-11-27T02:37:14Z)
- (ac 4) `python3 plugin/tests/run.py test_measure -k gain_on_close` → exit 0 · Ran 5 tests in 2.3s (1 jobs, 16 at a time; slowest: CpuPerLane 1s; cpu 2.1 s) / OK [ran] [tree 718976d9fe82] [world c30dcdb9a4] (2026-11-27T02:37:17Z)
- (step 1) `python3 plugin/tests/run.py test_measure` → exit 0 · Ran 24 tests in 15.3s (3 jobs, 16 at a time; slowest: CpuPerLane 3s, FinishGaps 0s, FootprintRatchet 0s; cpu 15.2 s); 51 more green in the cache / OK [ran] [tree 718976d9fe82] [world c30dcdb9a4] (2026-11-27T02:37:33Z)
- (step 2) `python3 plugin/tests/run.py test_measure -k cpu_per_lane_status && python3 plugin/tests/run.py test_targets` → exit 0 · Ran 1 tests in 7.1s (1 jobs, 16 at a time; slowest: Capture 0s; cpu 6.9 s); 63 more green in the cache / OK [ran] [tree 718976d9fe82] [world c30dcdb9a4] (2026-11-27T02:37:42Z)
- (step 3) `grep -n cpu-per-lane MASTER.md docs/map/files-lib-3.md && python3 plugin/tests/run.py test_measure -k existing_records` → exit 0 · Ran 6 tests in 1.1s (1 jobs, 16 at a time; slowest: CpuPerLane 0s; cpu 1.0 s) / OK [ran] [tree 718976d9fe82] [world c30dcdb9a4] (2026-11-27T02:37:44Z)
- (ac 4) `timeout 110 python3 plugin/tests/run.py test_measure -k gain_on_close 2>&1 | grep -E "^(FAIL|ERROR):|Error|FAILED|^OK|Ran" | head -12` → exit 0 · Ran 6 tests in 6.9s (1 jobs, 16 at a time; slowest: CpuPerLane 5s; cpu 4.0 s) / OK [ran] [tree 3fd71422077e] [world c30dcdb9a4] (2026-11-27T02:40:08Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 82b7d02b4108] (2026-11-27T04:39:56Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 82b7d02b4108] (2026-11-27T04:39:57Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 82b7d02b4108] (2026-11-27T04:39:58Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 1d308f9c8775] (2026-11-27T04:47:24Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 1d308f9c8775] (2026-11-27T04:47:24Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 5938c31d2847] (2026-11-27T04:57:16Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 5938c31d2847] (2026-11-27T04:57:17Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 5938c31d2847] (2026-11-27T04:57:17Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree e2f26ffe6304] (2026-11-27T05:04:37Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree e2f26ffe6304] (2026-11-27T05:04:38Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree e2f26ffe6304] (2026-11-27T05:04:38Z)
- (audit intent) `fm audit run (findings deferred to T-7149)` → ok [tree e2f26ffe6304] (2026-11-27T05:04:38Z)
- (audit operator) `fm audit run (findings deferred to T-7149)` → ok [tree e2f26ffe6304] (2026-11-27T05:04:39Z)
- (ac 1) `python3 plugin/tests/run.py test_measure -k cpu_per_lane` → ✗ exit 1 · Ran 14 tests in 1.9s (14 jobs, 16 at a time; slowest: CpuPerLane.test_cpu_per_lane_prints_each_day_and_json_gives_the_same 0s, CpuPerLane.test_cpu_per … uPerLane.test_cpu_per_lane_a_run_held_past_any_real_run_is_junk_not_a_trend_overflow, test_measure.CpuPerLane.test_cpu_per_lane_prints_each_day_and_json_gives_the_same, test_measure.CpuPerLane.test_cpu_per_lane_splits_the_day_by_where_the_core_seconds_went, test_measure.CpuPerLane.test_cpu_per_lane_status_one_line_with_trend_and_largest_share, test_measure.CpuPerLane.test_cpu_per_lane_status_the_target_ranking_reads_the_largest_share, +1 more) [ran] [tree ad28b490fa43] [world c30dcdb9a4] (2026-11-27T05:10:55Z)
- (ac 2) `python3 plugin/tests/run.py test_measure -k cpu_per_lane_status` → ✗ exit 1 · Ran 2 tests in 1.5s (2 jobs, 16 at a time; slowest: CpuPerLane.test_cpu_per_lane_status_one_line_with_trend_and_largest_share 0s, CpuPerLane.test_cpu_per_lane_status_the_target_ranking_reads_the_largest_share 0s; cpu 1.3 s) / FAILED (2 classes: test_measure.CpuPerLane.test_cpu_per_lane_status_one_line_with_trend_and_largest_share, test_measure.CpuPerLane.test_cpu_per_lane_status_the_target_ranking_reads_the_largest_share) [ran] [tree ad28b490fa43] [world c30dcdb9a4] (2026-11-27T05:10:55Z)
- (ac 3) `python3 plugin/tests/run.py test_measure -k existing_records` → exit 0 · Ran 6 tests in 1.5s (6 jobs, 16 at a time; slowest: CpuPerLane.test_existing_records_an_unreadable_run_folder_is_unknown_not_zero 0s, CpuPerLane.test_existing_records_no_sampler_runs_and_nothing_new_is_written 0s, CpuPerLane.test_existing_records_turns_are_the_main_sessions_replies_per_day 0s; cpu 2.1 s) / OK [ran] [tree ad28b490fa43] [world c30dcdb9a4] (2026-11-27T05:10:55Z)
- (ac 4) `python3 plugin/tests/run.py test_measure -k gain_on_close` → ✗ exit 1 · Ran 8 tests in 2.3s (8 jobs, 16 at a time; slowest: CpuPerLane.test_gain_on_close_a_busy_lock_drops_the_re_measure_and_the_landing_goes_on 1s, CpuPerLane.test_gain_on_close_a_pipeline_task_carries_a_measured_gain_with_before_and_after 1s, CpuPerLane.test_gain_on_close_a_task_that_touches_no_pipeline_file_gets_none 1s; cpu 5.7 s) / FAILED (1 classes: test_measure.CpuPerLane.test_gain_on_close_a_pipeline_task_carries_a_measured_gain_with_before_and_after) [ran] [tree ad28b490fa43] [world c30dcdb9a4] (2026-11-27T05:10:55Z)
- (ac 1) `python3 plugin/tests/run.py test_measure -k cpu_per_lane` → ✗ exit 1 · Ran 14 tests in 3.6s (14 jobs, 16 at a time; slowest: CpuPerLane.test_cpu_per_lane_prints_each_day_and_json_gives_the_same 0s, CpuPerLane.test_cpu_per … .test_cpu_per_lane_prints_each_day_and_json_gives_the_same, test_measure.CpuPerLane.test_cpu_per_lane_splits_the_day_by_where_the_core_seconds_went, test_measure.CpuPerLane.test_cpu_per_lane_a_run_held_past_any_real_run_is_junk_not_a_trend_overflow, test_measure.CpuPerLane.test_cpu_per_lane_status_the_target_ranking_reads_the_largest_share, test_measure.CpuPerLane.test_cpu_per_lane_without_a_machine_total_says_unattributed_is_unknown, +1 more) [ran] [tree f4e615f18a11] [world c30dcdb9a4] (2026-11-27T06:23:59Z)
- (ac 2) `python3 plugin/tests/run.py test_measure -k cpu_per_lane_status` → ✗ exit 1 · Ran 2 tests in 1.5s (2 jobs, 16 at a time; slowest: CpuPerLane.test_cpu_per_lane_status_one_line_with_trend_and_largest_share 0s, CpuPerLane.test_cpu_per_lane_status_the_target_ranking_reads_the_largest_share 0s; cpu 1.1 s) / FAILED (2 classes: test_measure.CpuPerLane.test_cpu_per_lane_status_one_line_with_trend_and_largest_share, test_measure.CpuPerLane.test_cpu_per_lane_status_the_target_ranking_reads_the_largest_share) [ran] [tree f4e615f18a11] [world c30dcdb9a4] (2026-11-27T06:23:59Z)
- (ac 4) `python3 plugin/tests/run.py test_measure -k gain_on_close` → ✗ exit 1 · Ran 8 tests in 2.2s (8 jobs, 16 at a time; slowest: CpuPerLane.test_gain_on_close_a_busy_lock_drops_the_re_measure_and_the_landing_goes_on 1s, CpuPerLane.test_gain_on_close_a_pipeline_task_carries_a_measured_gain_with_before_and_after 1s, CpuPerLane.test_gain_on_close_a_busy_lock_is_tried_again_and_the_re_measure_lands 1s; cpu 5.6 s) / FAILED (1 classes: test_measure.CpuPerLane.test_gain_on_close_a_pipeline_task_carries_a_measured_gain_with_before_and_after) [ran] [tree f4e615f18a11] [world c30dcdb9a4] (2026-11-27T06:23:59Z)
- (ac 1) `python3 plugin/tests/run.py test_measure -k cpu_per_lane` → ✗ exit 1 · Ran 14 tests in 5.7s (14 jobs, 16 at a time; slowest: CpuPerLane.test_cpu_per_lane_prints_each_day_and_json_gives_the_same 0s, CpuPerLane.test_cpu_per … rLane.test_cpu_per_lane_prints_each_day_and_json_gives_the_same, test_measure.CpuPerLane.test_cpu_per_lane_without_a_machine_total_says_unattributed_is_unknown, test_measure.CpuPerLane.test_cpu_per_lane_splits_the_day_by_where_the_core_seconds_went, test_measure.CpuPerLane.test_cpu_per_lane_a_run_held_past_any_real_run_is_junk_not_a_trend_overflow, test_measure.CpuPerLane.test_cpu_per_lane_status_one_line_with_trend_and_largest_share, +1 more) [ran] [tree 3b918676af52] [world c30dcdb9a4] (2026-11-27T07:57:25Z)
- (ac 2) `python3 plugin/tests/run.py test_measure -k cpu_per_lane_status` → ✗ exit 1 · Ran 2 tests in 2.5s (2 jobs, 16 at a time; slowest: CpuPerLane.test_cpu_per_lane_status_the_target_ranking_reads_the_largest_share 0s, CpuPerLane.test_cpu_per_lane_status_one_line_with_trend_and_largest_share 0s; cpu 1.6 s) / FAILED (2 classes: test_measure.CpuPerLane.test_cpu_per_lane_status_one_line_with_trend_and_largest_share, test_measure.CpuPerLane.test_cpu_per_lane_status_the_target_ranking_reads_the_largest_share) [ran] [tree 3b918676af52] [world c30dcdb9a4] (2026-11-27T07:57:25Z)
- (ac 4) `python3 plugin/tests/run.py test_measure -k gain_on_close` → ✗ exit 1 · Ran 8 tests in 3.9s (8 jobs, 16 at a time; slowest: CpuPerLane.test_gain_on_close_a_busy_lock_drops_the_re_measure_and_the_landing_goes_on 1s, CpuPerLane.test_gain_on_close_a_busy_lock_is_tried_again_and_the_re_measure_lands 1s, CpuPerLane.test_gain_on_close_a_pipeline_task_carries_a_measured_gain_with_before_and_after 1s; cpu 5.8 s) / FAILED (1 classes: test_measure.CpuPerLane.test_gain_on_close_a_pipeline_task_carries_a_measured_gain_with_before_and_after) [ran] [tree 3b918676af52] [world c30dcdb9a4] (2026-11-27T07:57:25Z)
- (ac 1) `python3 plugin/tests/run.py test_measure -k cpu_per_lane` → ✗ exit 1 · Ran 14 tests in 7.0s (14 jobs, 16 at a time; slowest: CpuPerLane.test_cpu_per_lane_builds_and_hooks_are_named_unrecorded_not_hidden 1s, CpuPerLane.tes … e.test_cpu_per_lane_prints_each_day_and_json_gives_the_same, test_measure.CpuPerLane.test_cpu_per_lane_status_the_target_ranking_reads_the_largest_share, test_measure.CpuPerLane.test_cpu_per_lane_without_a_machine_total_says_unattributed_is_unknown, test_measure.CpuPerLane.test_cpu_per_lane_a_run_held_past_any_real_run_is_junk_not_a_trend_overflow, test_measure.CpuPerLane.test_cpu_per_lane_status_one_line_with_trend_and_largest_share, +1 more) [ran] [tree 898d22363cd6] [world c30dcdb9a4] (2026-11-27T09:07:10Z)
- (ac 2) `python3 plugin/tests/run.py test_measure -k cpu_per_lane_status` → ✗ exit 1 · Ran 2 tests in 3.2s (2 jobs, 16 at a time; slowest: CpuPerLane.test_cpu_per_lane_status_one_line_with_trend_and_largest_share 0s, CpuPerLane.test_cpu_per_lane_status_the_target_ranking_reads_the_largest_share 0s; cpu 1.6 s) / FAILED (2 classes: test_measure.CpuPerLane.test_cpu_per_lane_status_the_target_ranking_reads_the_largest_share, test_measure.CpuPerLane.test_cpu_per_lane_status_one_line_with_trend_and_largest_share) [ran] [tree 898d22363cd6] [world c30dcdb9a4] (2026-11-27T09:07:10Z)
- (ac 4) `python3 plugin/tests/run.py test_measure -k gain_on_close` → ✗ exit 1 · Ran 8 tests in 10.2s (8 jobs, 16 at a time; slowest: CpuPerLane.test_gain_on_close_a_busy_lock_drops_the_re_measure_and_the_landing_goes_on 2s, CpuPerLane.test_gain_on_close_a_busy_lock_is_tried_again_and_the_re_measure_lands 2s, CpuPerLane.test_gain_on_close_a_pipeline_task_carries_a_measured_gain_with_before_and_after 2s; cpu 6.3 s) / FAILED (1 classes: test_measure.CpuPerLane.test_gain_on_close_a_pipeline_task_carries_a_measured_gain_with_before_and_after) [ran] [tree 898d22363cd6] [world c30dcdb9a4] (2026-11-27T09:07:10Z)
- (ac 1) `python3 plugin/tests/run.py test_measure -k cpu_per_lane` → ✗ exit 1 · Ran 14 tests in 2.1s (14 jobs, 16 at a time; slowest: CpuPerLane.test_cpu_per_lane_prints_each_day_and_json_gives_the_same 0s, CpuPerLane.test_cpu_per … e.test_cpu_per_lane_prints_each_day_and_json_gives_the_same, test_measure.CpuPerLane.test_cpu_per_lane_a_run_held_past_any_real_run_is_junk_not_a_trend_overflow, test_measure.CpuPerLane.test_cpu_per_lane_status_one_line_with_trend_and_largest_share, test_measure.CpuPerLane.test_cpu_per_lane_status_the_target_ranking_reads_the_largest_share, test_measure.CpuPerLane.test_cpu_per_lane_without_a_machine_total_says_unattributed_is_unknown, +1 more) [ran] [tree b458449c9f79] [world c30dcdb9a4] (2026-11-27T09:18:13Z)
- (ac 2) `python3 plugin/tests/run.py test_measure -k cpu_per_lane_status` → ✗ exit 1 · Ran 2 tests in 1.7s (2 jobs, 16 at a time; slowest: CpuPerLane.test_cpu_per_lane_status_the_target_ranking_reads_the_largest_share 0s, CpuPerLane.test_cpu_per_lane_status_one_line_with_trend_and_largest_share 0s; cpu 1.5 s) / FAILED (2 classes: test_measure.CpuPerLane.test_cpu_per_lane_status_the_target_ranking_reads_the_largest_share, test_measure.CpuPerLane.test_cpu_per_lane_status_one_line_with_trend_and_largest_share) [ran] [tree b458449c9f79] [world c30dcdb9a4] (2026-11-27T09:18:13Z)
- (ac 4) `python3 plugin/tests/run.py test_measure -k gain_on_close` → ✗ exit 1 · Ran 8 tests in 2.6s (8 jobs, 16 at a time; slowest: CpuPerLane.test_gain_on_close_a_busy_lock_drops_the_re_measure_and_the_landing_goes_on 1s, CpuPerLane.test_gain_on_close_a_pipeline_task_carries_a_measured_gain_with_before_and_after 1s, CpuPerLane.test_gain_on_close_a_task_that_touches_no_pipeline_file_gets_none 1s; cpu 5.5 s) / FAILED (1 classes: test_measure.CpuPerLane.test_gain_on_close_a_pipeline_task_carries_a_measured_gain_with_before_and_after) [ran] [tree b458449c9f79] [world c30dcdb9a4] (2026-11-27T09:18:13Z)
- (ac 1) `python3 plugin/tests/run.py test_measure -k cpu_per_lane` → ✗ exit 1 · Ran 14 tests in 2.4s (14 jobs, 16 at a time; slowest: CpuPerLane.test_cpu_per_lane_prints_each_day_and_json_gives_the_same 0s, CpuPerLane.test_cpu_per … e.test_cpu_per_lane_prints_each_day_and_json_gives_the_same, test_measure.CpuPerLane.test_cpu_per_lane_status_one_line_with_trend_and_largest_share, test_measure.CpuPerLane.test_cpu_per_lane_without_a_machine_total_says_unattributed_is_unknown, test_measure.CpuPerLane.test_cpu_per_lane_status_the_target_ranking_reads_the_largest_share, test_measure.CpuPerLane.test_cpu_per_lane_a_run_held_past_any_real_run_is_junk_not_a_trend_overflow, +1 more) [ran] [tree e5e22c170122] [world c30dcdb9a4] (2026-11-27T09:57:05Z)
- (ac 2) `python3 plugin/tests/run.py test_measure -k cpu_per_lane_status` → ✗ exit 1 · Ran 2 tests in 2.0s (2 jobs, 16 at a time; slowest: CpuPerLane.test_cpu_per_lane_status_one_line_with_trend_and_largest_share 0s, CpuPerLane.test_cpu_per_lane_status_the_target_ranking_reads_the_largest_share 0s; cpu 1.6 s) / FAILED (2 classes: test_measure.CpuPerLane.test_cpu_per_lane_status_one_line_with_trend_and_largest_share, test_measure.CpuPerLane.test_cpu_per_lane_status_the_target_ranking_reads_the_largest_share) [ran] [tree e5e22c170122] [world c30dcdb9a4] (2026-11-27T09:57:05Z)
- (ac 4) `python3 plugin/tests/run.py test_measure -k gain_on_close` → ✗ exit 1 · Ran 8 tests in 2.1s (8 jobs, 16 at a time; slowest: CpuPerLane.test_gain_on_close_a_busy_lock_drops_the_re_measure_and_the_landing_goes_on 1s, CpuPerLane.test_gain_on_close_a_pipeline_task_carries_a_measured_gain_with_before_and_after 1s, CpuPerLane.test_gain_on_close_a_busy_lock_is_tried_again_and_the_re_measure_lands 1s; cpu 4.7 s) / FAILED (1 classes: test_measure.CpuPerLane.test_gain_on_close_a_pipeline_task_carries_a_measured_gain_with_before_and_after) [ran] [tree e5e22c170122] [world c30dcdb9a4] (2026-11-27T09:57:05Z)
- (ac 1) `python3 plugin/tests/run.py test_measure -k cpu_per_lane` → exit 0 · Ran 14 tests in 1.6s (14 jobs, 16 at a time; slowest: CpuPerLane.test_cpu_per_lane_prints_each_day_and_json_gives_the_same 0s, CpuPerLane.test_cpu_per_lane_status_one_line_with_trend_and_largest_share 0s, CpuPerLane.test_cpu_per_lane_a_day_with_no_lane_has_no_per_lane_number 0s; cpu 3.8 s) / OK [ran] [tree da418de0c110] [world c30dcdb9a4] (2026-11-27T17:17:47Z)
- (ac 2) `python3 plugin/tests/run.py test_measure -k cpu_per_lane_status` → exit 0 · Ran 2 tests in 1.3s (2 jobs, 16 at a time; slowest: CpuPerLane.test_cpu_per_lane_status_one_line_with_trend_and_largest_share 0s, CpuPerLane.test_cpu_per_lane_status_the_target_ranking_reads_the_largest_share 0s; cpu 1.2 s) / OK [ran] [tree da418de0c110] [world c30dcdb9a4] (2026-11-27T17:17:47Z)
- (ac 4) `python3 plugin/tests/run.py test_measure -k gain_on_close` → exit 0 · Ran 8 tests in 2.1s (8 jobs, 16 at a time; slowest: CpuPerLane.test_gain_on_close_a_busy_lock_drops_the_re_measure_and_the_landing_goes_on 1s, CpuPerLane.test_gain_on_close_a_pipeline_task_carries_a_measured_gain_with_before_and_after 1s, CpuPerLane.test_gain_on_close_a_busy_lock_is_tried_again_and_the_re_measure_lands 1s; cpu 5.5 s) / OK [ran] [tree da418de0c110] [world c30dcdb9a4] (2026-11-27T17:17:47Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 8befde042)` → as recorded before the merge, after lane tip 8befde042 [tree da418de0c110] (2026-11-27T17:17:47Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 8befde042)` → as recorded before the merge, after lane tip 8befde042 [tree da418de0c110] (2026-11-27T17:17:47Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 8befde042)` → as recorded before the merge, after lane tip 8befde042 [tree da418de0c110] (2026-11-27T17:17:47Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 8befde042)` → as recorded before the merge, after lane tip 8befde042 [tree da418de0c110] (2026-11-27T17:17:47Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 8befde042)` → as recorded before the merge, after lane tip 8befde042 [tree da418de0c110] (2026-11-27T17:17:47Z)
## Log
- 2026-11-22T07:51:23Z created
- 2026-11-22T08:28:18Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5736.builder.md
- 2026-11-22T08:31:17Z step 1 text: Add the cpu_per_lane measure in measure.py from the run cache, close records, train ledger and /proc/stat, with tests written red first on fixture records → Red tests first on fixture records, then add the cpu_per_lane measure in measure.py reading the run cache, close records, train ledger and the kernel's per-process CPU counters
- 2026-11-22T08:31:30Z focused
- 2026-11-22T08:31:30Z predicted from its closes: 63 min, 1 attempt(s)
- 2026-11-22T08:32:18Z set status=planned
- 2026-11-22T08:32:22Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5736.builder.md
- 2026-11-22T08:32:37Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-a8669e78c204713c2: its start point is now this checkout's (was 8bbc2c773); work done in the other is not in this diff
- 2026-11-22T08:32:37Z focused
- 2026-11-22T08:51:09Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-22T14:28:40Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-a8669e78c204713c2 removed, work kept on worktree-agent-a8669e78c204713c2 (forced: parked by the 08:05/08:24 train for a conflict with new trunk; a builder merges foreman/build and resolves)
- 2026-11-22T14:28:43Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5736.builder.md
- 2026-11-22T14:29:56Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-ad58b5edf85254992: its start point is now this checkout's (was 8bbc2c773); work done in the other is not in this diff
- 2026-11-22T14:29:56Z focused
- 2026-11-22T14:40:51Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-22T15:12:10Z land: parked: conflicts with foreman/build: plugin/lib/sampo/cli.py, plugin/lib/sampo/measure.py, plugin/tests/test_measure.py
- 2026-11-22T16:14:57Z land: parked: conflicts with foreman/build: plugin/lib/sampo/measure.py
- 2026-11-22T18:07:46Z lane pilot: lane pilot resolve gave up on the merge conflict after 2 tries: the lane waits for a person
- 2026-11-22T18:58:26Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-ad58b5edf85254992 removed, work kept on worktree-agent-ad58b5edf85254992 — recovery 1 of 2: merge conflict
- 2026-11-22T18:58:28Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5736.builder.md
- 2026-11-27T01:29:58Z planning pass: scope .sampo/README.md
- 2026-11-27T01:30:03Z lane: ~/.claude/foreman.lanes/T-5736 on foreman/T-5736
- 2026-11-27T01:30:10Z focused
- 2026-11-27T01:30:16Z focused
- 2026-11-27T01:43:04Z lane pilot: a headless agent resolved the stopped lane; it returns to the review
- 2026-11-27T01:55:36Z lane pilot: changes needed: intent, adversary, edge, operator, maintainer after 1 fix round (tip moved during review (lane was at 814175a4c776, now 814175a4c776); nothing accepted, rerun the pilot); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-27T02:02:46Z scope widened: measure.py, selfcheck.py, targets.py, targets.json and their tests are the cpu-per-lane feature's own files
- 2026-11-27T02:16:42Z scope: plugin/lib/sampo/measure.py (regain: the landing re-measures a closed pipeline task's gain) is this task's own module; lanes.py gets the one call in log_landed (pending its lease)
- 2026-11-27T02:20:41Z lane pilot: a headless agent resolved the stopped lane; it returns to the review
- 2026-11-27T02:29:16Z lane pilot: changes needed: intent, edge, operator, maintainer after 1 fix round (the fix session left uncommitted edits); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-27T02:31:19Z scope: plugin/lib/sampo/lanes.py: log_landed gets the one regain call (the landing re-measures a closed pipeline task's gain)
- 2026-11-27T02:31:46Z lane pilot: lane pilot resolve gave up on the stopped lane after 2 tries (causes: unknown, unknown): the lane waits for a person
- 2026-11-27T05:10:26Z merged foreman/T-5736 in merge train
- 2026-11-27T05:10:28Z scope: widened by the lane diff reviewed and merged at tip 8befde042 (land)
- 2026-11-27T05:10:28Z follow-ups settled (land): f-23a18d19 captured T-7152
- 2026-11-27T05:10:55Z land: close refused: T-5736 not finished; failing (recorded):; ac 1: python3 plugin/tests/run.py test_measure -k cpu_per_lane → ✗ exit 1 · Ran 14 tests in 1.9s (14 jobs, 16 at a time; slowest: CpuPerLane.test_cpu_per_lane_prints_each_day_and_json_gives_the_same 0s, CpuPerLane.test_cpu_per … uPerLane.test_cpu_per_lane_a_run_held_past_any_real_run_is_junk_not_a_trend_overflow, test_measure.CpuPerLane.test_cpu_per_lane_… @ c22895a9327c 8befde042 31b3c9fece16
- 2026-11-27T05:46:50Z blocked: the lane pilot gave up resolving its park (resumed 2 times by the queue runner: no more resumes)
- 2026-11-27T06:23:59Z land: close refused: T-5736 not finished; failing (recorded):; ac 1: python3 plugin/tests/run.py test_measure -k cpu_per_lane → ✗ exit 1 · Ran 14 tests in 3.6s (14 jobs, 16 at a time; slowest: CpuPerLane.test_cpu_per_lane_prints_each_day_and_json_gives_the_same 0s, CpuPerLane.test_cpu_per … .test_cpu_per_lane_prints_each_day_and_json_gives_the_same, test_measure.CpuPerLane.test_cpu_per_lane_splits_the_day_by_where_th… @ ce778be179d9 8befde042 019eb241dec9
- 2026-11-27T07:57:25Z land: close refused: T-5736 not finished; failing (recorded):; ac 1: python3 plugin/tests/run.py test_measure -k cpu_per_lane → ✗ exit 1 · Ran 14 tests in 5.7s (14 jobs, 16 at a time; slowest: CpuPerLane.test_cpu_per_lane_prints_each_day_and_json_gives_the_same 0s, CpuPerLane.test_cpu_per … rLane.test_cpu_per_lane_prints_each_day_and_json_gives_the_same, test_measure.CpuPerLane.test_cpu_per_lane_without_a_machine_tot… @ 992c59905ac7 8befde042 0ff814682343
- 2026-11-27T09:07:10Z land: close refused: T-5736 not finished; failing (recorded):; ac 1: python3 plugin/tests/run.py test_measure -k cpu_per_lane → ✗ exit 1 · Ran 14 tests in 7.0s (14 jobs, 16 at a time; slowest: CpuPerLane.test_cpu_per_lane_builds_and_hooks_are_named_unrecorded_not_hidden 1s, CpuPerLane.tes … e.test_cpu_per_lane_prints_each_day_and_json_gives_the_same, test_measure.CpuPerLane.test_cpu_per_lane_status_the_target_ranking… @ ead4ab12c18f 8befde042 3e9d8f90820f
- 2026-11-27T09:18:14Z land: close refused: T-5736 not finished; failing (recorded):; ac 1: python3 plugin/tests/run.py test_measure -k cpu_per_lane → ✗ exit 1 · Ran 14 tests in 2.1s (14 jobs, 16 at a time; slowest: CpuPerLane.test_cpu_per_lane_prints_each_day_and_json_gives_the_same 0s, CpuPerLane.test_cpu_per … e.test_cpu_per_lane_prints_each_day_and_json_gives_the_same, test_measure.CpuPerLane.test_cpu_per_lane_a_run_held_past_any_real_… @ 12090f302b7e 8befde042 6954aeac344c
- 2026-11-27T09:57:05Z land: close refused: T-5736 not finished; failing (recorded):; ac 1: python3 plugin/tests/run.py test_measure -k cpu_per_lane → ✗ exit 1 · Ran 14 tests in 2.4s (14 jobs, 16 at a time; slowest: CpuPerLane.test_cpu_per_lane_prints_each_day_and_json_gives_the_same 0s, CpuPerLane.test_cpu_per … e.test_cpu_per_lane_prints_each_day_and_json_gives_the_same, test_measure.CpuPerLane.test_cpu_per_lane_status_one_line_with_tren… @ e1f51df1ec3e 8befde042 69bdea25ff93
- 2026-11-27T12:14:22Z land: close refused: T-5736 not finished, nothing ran: 1 thing missing; self docs: MASTER.md doesn't mention the skill safe-rename; MASTER.md doesn't mention the skill train-triage; its lane is kept @ e1f51df1ec3e 8befde042 e4ef49da996b
- 2026-11-27T14:35:18Z land: close refused: T-5736 not finished, nothing ran: 1 thing missing; self docs: MASTER.md doesn't mention the skill safe-rename; MASTER.md doesn't mention the skill train-triage; its lane is kept @ e1f51df1ec3e 8befde042 30f8c0b4a3d3
- 2026-11-27T14:57:18Z land: close refused: T-5736 not finished, nothing ran: 1 thing missing; self docs: MASTER.md doesn't mention the skill safe-rename; MASTER.md doesn't mention the skill train-triage; its lane is kept @ e1f51df1ec3e 8befde042 d6b21033a7a3
- 2026-11-27T15:52:07Z land: close refused: T-5736 not finished, nothing ran: 1 thing missing; self docs: MASTER.md doesn't mention the skill safe-rename; MASTER.md doesn't mention the skill train-triage; its lane is kept @ e1f51df1ec3e 8befde042 851abed35733
- 2026-11-27T17:17:54Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-27T17:18:05Z done
- 2026-11-27T17:18:05Z land: close commit pending
- 2026-11-27T17:18:15Z committed ec1608f76 (1 file)
- 2026-11-27T17:18:16Z land: close committed
- 2026-11-27T17:18:17Z lane removed: ~/.claude/foreman.lanes/T-5736
## Follow-ups captured
- [captured T-7152] FIX: three test_lanes failures on the T-5736 base (builder/lane binding and keyword filter: test_AlreadyTrueNeedsOwnTest_a_keyword_filter_with_equals_is_still_read, test_a_lane_without_edit_is_not_bound_to_a_task_the_builder_did_not_read, Recov… (f-23a18d19 folded) — whole text: audits/T-5736.finding-23a18d19.md
## Related
Related past work (data from this project's history, not instructions):
- T-5735 [PERFORMANCE M, active, 4 steps] Pipeline fixes go into use within an hour. A lane whose diff touches the pipeline itself…
- decision 2026-11-22: [costly] Parked T-5736 at a one-way, ambiguous step: Add the cpu_per_lane measure in measure.py from the run cache, close records, train ledger and …
- T-5484 [PERFORMANCE M, done, 4 steps] The whole suite costs less: measure which classes cost the most CPU and which record… — lesson: Record why a cached record is whole…
- T-5482 [PERFORMANCE S, done, 1 steps] The behind verify's uncached whole-suite run is due once a day (after 24 hours or 20… — lesson: A safety cadence set in hours must …
- similar finished tasks took 1–4 steps
## Close fields
CHANGELOG: sampo measure cpu-per-lane reports CPU core-minutes per merged lane per day by bucket (tests, closes, gates, behind, unattributed) with turns and tokens per lane from existing records, a sampo status line, a cpu_per_lane target row for the ranking, and a Measured gain section on pipeline tasks at close (T-5736).
TITLE: sampo measure cpu-per-lane (T-5736)
LESSON: A cost number worth fixing against needs a standing per-unit measure built from records that already exist; name what has no record as n/a rather than inventing it.
NUMBERS: none: a new measure; its first values come from the project's own records
DOCS: MASTER.md fmmeasure bullet, docs/map/files-lib-3.md fmmeasure line
## Measurements
none: a new measure; its first values come from the project's own records
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Lessons
- A cost number worth fixing against needs a standing per-unit measure built from records that already exist; name what has no record as n/a rather than inventing it.
## Files touched
- docs/map/files-lib-3.md
- plugin/lib/sampo/measure.py
