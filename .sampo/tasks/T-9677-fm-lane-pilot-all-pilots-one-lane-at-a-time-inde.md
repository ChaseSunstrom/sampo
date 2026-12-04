---
id: T-9677
type: PERFORMANCE
tier: M
status: active
priority: normal
scope: [plugin/lib/sampo/lanepilot.py, plugin/tests/test_lane_pilot.py, plugin/tests/test_lanepilot.py, CHANGELOG.md]
depends_on: []
source: discovered
created: 2026-12-01T20:57:23Z
updated: 2026-12-03T23:36:41Z
asked: derived
builder: 2026-12-01T21:01:39Z
builder_model: haiku
builder_proc: archbox-hardened|pid:[4026531836]|70132|36316
lane: ~/.claude/foreman.lanes/T-9677
lane_branch: foreman/T-9677
base: 6cb83238f2204ea6dea7cc00345ed47f287f7c07
base_tree: 9381bab070d3d04095d05110147c9a544f58992e
lane_born: 2026-12-03T05:00:29Z
predict_minutes: 35
predict_attempts: 1
plan0_at: 2026-12-03T05:00:39Z
plan0_scope: [plugin/lib/sampo/lanepilot.py, plugin/tests/test_lane_pilot.py]
lane_started: 2026-12-03T05:00:51Z
reviewed_tip: 4ba16c71446bf15496967c3933618dcf56487909
ptier: normal
ptier_why: claimed M; 115 changed lines
accepted_tip: 4ba16c71446bf15496967c3933618dcf56487909
accepted_at: 1796341001.9
---
# fm lane pilot --all pilots one lane at a time; independent lanes should pilot in parallel (bounded by the load gate) so a sweep over 30 built lanes takes minutes, not hours
## Raw request
> fm lane pilot --all pilots one lane at a time; independent lanes should pilot in parallel (bounded by the load gate) so a sweep over 30 built lanes takes minutes, not hours
## Interpretation
Reading 1 (taken): pilot --all walks built lanes one at a time, 3-7 minutes each, so lanes that hold 40-task clusters wait behind unrelated ones; lanes with disjoint files can pilot at once under the existing load gate, roots first. Reading 2 (ruled out): pilots are slow because each review is slow, so the fix is a faster review; ruled out as this task because even instant reviews would still run serially, and review speed has its own tasks.
## Assumptions (confidence)
## Acceptance criteria
- [ ] pilot --all runs independent lanes concurrently and orders roots by how many tasks wait on them — verify with `python3 plugin/tests/run.py test_lanepilot -k PilotAllParallel`
## Non-goals
## Approach (options → choice → why)
1. A bounded worker pool in pilot --all: width from the runner's width and the load gate, lanes sharing a file kept in turn, ordered by how many planned tasks wait on each lane's task; fails if: two pilots write the same task file at once, so each pilot keeps its per-task lock. 2. Use what exists: the runner (serve.py) already starts pilots per lane with its own pool; have pilot --all hand the lanes to it; fails if: the runner is not running, so keep 1 as the fallback. 3. Start each lane's pilot from the runner as soon as it is built, so no --all sweep is needed; fails if: a lane built while the runner is down waits for the next sweep anyway. 4. Do less: order the serial walk by blocked count only; fails if: 30 lanes still take two hours. Choice 1 (65%): it works with or without the runner and makes the sweep minutes, ordering included.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_lanepilot.py, plugin/tests/test_lanepilot_fix.py, CHANGELOG.md, plugin/lib/sampo/cli.py, plugin/lib/sampo/lanes.py; past FIXes T-6188, T-6239, T-6496, T-6570, T-6845.
## Execution prompt
## Steps
1. [x] Failing test: two fixture lanes with disjoint files pilot concurrently, two sharing a file pilot in turn
2. [x] A bounded pool in pilot --all, ordered by blocked count
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_lanepilot -k PilotAllParallel` → ✗ exit 1 · run.py: no test matches test_lanepilot with -k PilotAllParallel [ran] [world c30dcdb9a4] (2026-12-01T21:01:23Z)
- (step 1) `python3 plugin/tests/run.py test_lanepilot -k PilotAllParallel` → exit 0 · Ran 4 tests in 19.4s (1 jobs, 14 at a time; slowest: PilotAllParallel 11s; cpu 2.8 s; waited 5 s of 19 s wall for a slot (27%), 5 s summed over jobs) / OK [ran] [tree 1b7eee483887] [world c30dcdb9a4] (2026-12-03T05:29:36Z)
- (ac 1) `cd ~/.claude/foreman.lanes/T-9677 && nice -n 15 python3 plugin/tests/run.py test_lanepilot -k PilotAllParallel 2>&1 | tail -15` → exit 0 · Ran 4 tests in 13.5s (1 jobs, 16 at a time; slowest: PilotAllParallel 8s; cpu 3.6 s) / OK [ran] [tree d19f52725615] [world c30dcdb9a4] (2026-12-03T14:59:01Z)
- (step 2) `cd ~/.claude/foreman.lanes/T-9677 && nice -n 15 python3 plugin/tests/run.py test_lanepilot -k PilotAllParallel 2>&1 | tail -15` → exit 0 · Ran 4 tests in 13.5s (1 jobs, 16 at a time; slowest: PilotAllParallel 8s; cpu 3.6 s) / OK [ran] [tree d19f52725615] [world c30dcdb9a4] (2026-12-03T14:59:01Z)
- (audit intent) `builder self-review at tip 4ba16c7144; lead check: trunk merged, criteria and repo-shape re-run in the lane` → nice test_lanepilot -k PilotAllParallel: 4 tests OK; diff matches task: parallel sweep width 8 under host_strain gate, roots ordered by waiters, file-overlap lanes held [tree d19f52725615] (2026-12-03T14:59:32Z)
- (audit adversary) `builder self-review at tip 4ba16c7144; lead check: trunk merged, criteria and repo-shape re-run in the lane` → no guard/auth/exec code touched (lanepilot.py sweep only, no secfindings for T-9677); read the diff: no new subprocess args, file names from lane_diff only used as set keys [tree d19f52725615] (2026-12-03T14:59:32Z)
- (audit edge) `builder self-review at tip 4ba16c7144; lead check: trunk merged, criteria and repo-shape re-run in the lane` → PilotAllParallel OK; unreadable diff holds while any lane active, first child always starts (no deadlock), skipped lanes re-listed next read [tree d19f52725615] (2026-12-03T14:59:33Z)
- (ac 1) `cd ~/.claude/foreman.lanes/T-9677 && nice -n 15 python3 plugin/tests/run.py test_lanepilot -k PilotAllParallel 2>&1 | tail -8` → exit 0 · Ran 4 tests in 20.2s (1 jobs, 16 at a time; slowest: PilotAllParallel 13s; cpu 2.9 s) / OK [ran] [tree d19f52725615] [world c30dcdb9a4] (2026-12-03T23:07:43Z)
- (audit intent) `builder self-review at tip 4ba16c7144; lead check: trunk merged, criteria and repo-shape re-run in the lane` → test_lanepilot -k PilotAllParallel 4 OK; test_docs test_left_out test_fast_equiv OK (175 ran, 59 cached); diff matches task: parallel sweep width 8 under host_strain gate, roots ordered by waiters, file-overlap lanes held [tree d19f52725615] (2026-12-03T23:36:32Z)
- (audit adversary) `builder self-review at tip 4ba16c7144; lead check: trunk merged, criteria and repo-shape re-run in the lane` → no guard/auth/exec code touched, no secfindings for T-9677; read lanepilot.py diff: no new subprocess args, file names only used as set keys [tree d19f52725615] (2026-12-03T23:36:32Z)
## Log
- 2026-12-01T20:57:23Z created
- 2026-12-01T21:01:39Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-9677.builder.md
- 2026-12-03T05:00:29Z lane: ~/.claude/foreman.lanes/T-9677 on foreman/T-9677
- 2026-12-03T05:00:39Z focused
- 2026-12-03T05:00:39Z predicted from its closes: 35 min, 1 attempt(s)
- 2026-12-03T05:01:14Z focused
- 2026-12-03T05:05:44Z set scope=['plugin/lib/sampo/lanepilot.py', 'plugin/tests/test_lane_pilot.py', 'plugin/tests/test_lanepilot.py']
- 2026-12-03T05:05:52Z scope widened to plugin/tests/test_lanepilot.py: the pilot sweep tests live there (test_lane_pilot.py does not exist); new PilotAllParallel class + SweepHarness split
- 2026-12-03T05:29:47Z set scope=['plugin/lib/sampo/lanepilot.py', 'plugin/tests/test_lane_pilot.py', 'plugin/tests/test_lanepilot.py', 'CHANGELOG.md']
- 2026-12-03T05:29:49Z scope widened to CHANGELOG.md: one Unreleased highlight for lane pilot --all (docs impact)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-7145 [PERFORMANCE M, blocked, 4 steps] Pilot's Haiku review of an M lane takes 255-469 s and 100k-150k output tokens per round (5 lenses): run the lenses concurrently …
- T-6681 [FIX M, blocked, 9 steps] Batch: Train smart blame (T-3602) blamed T-365…; FIX: merge train 4 left T-3931 out on a…; test_left_out prints a Resou… — lesson: Mod t…
- T-8419 [FIX M, done, 3 steps] Batch: Lanes past RECOVERIES_MAX or blocked ge…; train.EXCEPTION_TRIES dead-ends a lane …; A verify command that matche… — lesson: Full tes…
- decision 2026-11-28: T-6587: lane pilot takes several ids and --all-held; several ids run through the sweep's pass at sweep width, each in its own process; --all-held is…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_baseline_close.py, plugin/tests/test_lanepilot.py, plugin/tests/test_lanepilot_fix.py
## Preflight
Changed in scope since this was planned (2026-12-01): plugin/lib/sampo/lanepilot.py; re-ground the plan against them before editing
## Measurements
none: sweep wall time over 30 real lanes not measured here; the PilotAllParallel fixture shows disjoint lanes review concurrently (4 tests, 8 s)
