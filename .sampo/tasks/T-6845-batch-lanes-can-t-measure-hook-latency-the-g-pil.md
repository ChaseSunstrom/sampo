---
id: T-6845
type: FIX
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/measure.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/lanepilot.py, plugin/tests/test_measure.py, plugin/tests/test_lanepilot.py, plugin/tests/test_hooks.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/bench.py, plugin/lib/sampo/lanes.py, plugin/tests/test_perf_bench.py]
depends_on: []
source: user
created: 2026-11-26T01:51:49Z
updated: 2026-12-02T07:36:32Z
asked: derived
batch: [T-6181, T-6324]
plan_verify: [python -m pytest plugin/tests/test_measure.py -q, python -m pytest plugin/tests/test_lanepilot.py -q, python -m pytest plugin/tests/test_hooks.py -q]
base: 8fb641ab90345a7f7e90058e32895901b35a202d
base_tree: 4443e5af7b49253ffddd481b4e361a7b09ea6dc5
predict_minutes: 16
predict_attempts: 1
plan0_at: 2026-12-02T06:30:41Z
plan0_scope: [plugin/lib/sampo/measure.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/lanepilot.py, plugin/tests/test_measure.py, plugin/tests/test_lanepilot.py, plugin/tests/test_hooks.py]
builder_model: haiku
ptier: normal
ptier_why: claimed M; 6 files; 146 changed lines; no linked test for plugin/lib/sampo/bench.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/lanepilot.py, 1 left out
verified: strong
builder_returned: 2026-12-02T06:52:18Z
returned_tip: 9fe8fd22328fe1153db1af422beeecfcce929e98
review_tree: 4193910aa2a3
deferred_to: T-9939
deferred_tree: 4193910aa2a3
reviewed_tip: 3c19d856f03fe32b4552972491c8c7c8865c3e58
accepted_tip: 3c19d856f03fe32b4552972491c8c7c8865c3e58
accepted_at: 1796194601.6
pilot_outcome: accepted
pilot_reason: 
lane_stop: merged 2026-12-02T07:36:26Z
---
# Batch: Lanes can't measure hook latency: the g…; Pilot ends a lane's round 'a process is…
## Raw request
> T-6181: Lanes can't measure hook latency: the guard refuses plugin/tests/bench_hooks.py from a lane (it sets FOREMAN_HOME), so every brief that asks for PreToolUse p95 before and after gets no number
> T-6324: Pilot ends a lane's round 'a process is still running in the lane' when the process is a short-lived Claude Code hook (2026-11-25 08:37: pid 276614, a security-guidance plugin hook, 44 s old, cwd in T-6303's lane) — the whole review is voided. Ignore hook processes of any plugin (their argv names a hooks/ script) or wait up to 60 s for the lane to clear before giving up
## Interpretation
Reading 1: do T-6181, T-6324 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6845. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-6181: a builder lane runs one sanctioned hook bench form (sampo bench hooks --json [--hook NAME] [--runs N], scratch state under the lane's own temp dir) that the guard admits, and its output names p50/p95 per hook; the guard still refuses a FOREMAN_HOME pointing at real state — verify with `python3 plugin/tests/run.py test_perf_bench -k LaneHookBench`
- [x] T-6324: a lane whose only process is a plugin hook script, or one that exits within the wait, is reviewed, and a live builder process still stops the round — verify with `python3 plugin/tests/run.py test_lanepilot -k LaneBusyHooks`
## Non-goals
## Approach (options → choice → why)
Options: (a) let a lane run bench_hooks.py itself: refused, it sets FOREMAN_HOME; (b) loosen the guard for that script: rejected, the guard protects real state; (c) a sampo bench hooks verb wrapping bench_hooks.run_bench, which makes its own scratch home under a temp dir. Chosen: (c), its text carries no FOREMAN_HOME so the guard admits it. Busy check (T-6324): (a) ignore hook processes by argv folder hooks/ and poll up to BUSY_WAIT_S=60 s for the rest; (b) skip all processes in the lane: rejected, a builder would then not block a clear. Chosen: the first, with BUSY_WAIT_S a module constant the tests patch to 1.0. Why: the hook processes are short-lived and beside any lane, and the wait lets a short job finish instead of voiding the review.
## Risks and rollback
## Execution prompt
## Steps
1. [x] T-6181: test-first: LaneHookBench red on trunk
2. [x] T-6181: a sampo bench hooks verb wrapping bench_hooks with a lane-scoped scratch home; the guard's FOREMAN_HOME rule admits that verb; builder_brief's speed line names it
3. [x] T-6324: test-first: LaneBusyHooks red on trunk
4. [x] T-6324: the lane-busy check skips hook scripts and waits up to 60 s for others to exit; docs/map line
## Resume here
<!-- auto -->
- 2026-12-02T06:42:25Z step 1/4: T-6181: test-first: LaneHookBench red on trunk
- git: foreman/T-6845; 6 uncommitted: plugin/lib/sampo/bench.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/lanes.py, plugin/tests/test_lanepilot.py, plugin/tests/test_perf_bench.py
- touched since last checkpoint: plugin/tests/test_perf_bench.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/bench.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/lanepilot.py, plugin/tests/test_lanepilot.py
## Docs impact
none: the speed brief line in lanes.py names sampo bench hooks, the doc builders read
## Verification evidence
- (ac 1) `timeout 600 python3 plugin/tests/run.py test_perf_bench -k LaneHookBench 2>&1 | tail -40` → ✗ exit 1 · Ran 2 tests in 7.6s (1 jobs, 14 at a time; slowest: LaneHookBench 0s; cpu 5.9 s) / FAILED (1 classes: test_perf_bench.LaneHookBench) [ran] [tree 9c158ad1f451] [world c30dcdb9a4] (2026-12-02T06:32:04Z)
- (step 1) `python3 plugin/tests/run.py test_perf_bench -k LaneHookBench` → ✗ exit 1 · Ran 2 tests in 6.3s (1 jobs, 14 at a time; slowest: LaneHookBench 0s; cpu 1.4 s) / FAILED (1 classes: test_perf_bench.LaneHookBench) [ran] [tree 9c158ad1f451] [world c30dcdb9a4] (2026-12-02T06:32:14Z)
- (ac 1) `timeout 900 python3 plugin/tests/run.py test_perf_bench -k LaneHookBench 2>&1 | tail -25` → exit 0 · Ran 2 tests in 6.1s (1 jobs, 14 at a time; slowest: LaneHookBench 4s; cpu 4.8 s) / OK [ran] [tree a43703c11976] [world c30dcdb9a4] (2026-12-02T06:33:00Z)
- (step 2) `python3 plugin/tests/run.py test_perf_bench -k LaneHookBench` → exit 0 · Ran 2 tests in 5.8s (1 jobs, 14 at a time; slowest: LaneHookBench 4s; cpu 4.6 s) / OK [ran] [tree a43703c11976] [world c30dcdb9a4] (2026-12-02T06:33:09Z)
- (ac 2) `timeout 900 python3 plugin/tests/run.py test_lanepilot -k LaneBusyHooks 2>&1 | tail -30` → ✗ exit 1 · Ran 4 tests in 1.8s (1 jobs, 14 at a time; slowest: LaneBusyHooks 0s; cpu 1.4 s) / FAILED (1 classes: test_lanepilot.LaneBusyHooks) [ran] [tree 612dd243c6c4] [world c30dcdb9a4] (2026-12-02T06:34:02Z)
- (step 3) `python3 plugin/tests/run.py test_lanepilot -k LaneBusyHooks` → ✗ exit 1 · Ran 4 tests in 1.9s (1 jobs, 14 at a time; slowest: LaneBusyHooks 0s; cpu 1.4 s) / FAILED (1 classes: test_lanepilot.LaneBusyHooks) [ran] [tree 612dd243c6c4] [world c30dcdb9a4] (2026-12-02T06:34:07Z)
- (ac 2) `timeout 900 python3 plugin/tests/run.py test_lanepilot -k LaneBusyHooks 2>&1 | tail -8` → exit 0 · Ran 4 tests in 4.8s (1 jobs, 14 at a time; slowest: LaneBusyHooks 3s; cpu 1.4 s) / OK [ran] [tree 03d4c52889fc] [world c30dcdb9a4] (2026-12-02T06:34:20Z)
- (step 4) `python3 plugin/tests/run.py test_lanepilot -k LaneBusyHooks` → exit 0 · Ran 4 tests in 4.5s (1 jobs, 14 at a time; slowest: LaneBusyHooks 3s; cpu 1.3 s) / OK [ran] [tree 03d4c52889fc] [world c30dcdb9a4] (2026-12-02T06:34:27Z)
- (step 1) `python3 plugin/tests/run.py test_perf_bench -k LaneHookBench` → exit 0 · Ran 2 tests in 4.9s (1 jobs, 14 at a time; slowest: LaneHookBench 4s; cpu 4.4 s) / OK [ran] [tree fc15ca9c6aeb] [world c30dcdb9a4] (2026-12-02T06:50:31Z)
- (step 3) `python3 plugin/tests/run.py test_lanepilot -k LaneBusyHooks` → exit 0 · Ran 4 tests in 4.7s (1 jobs, 14 at a time; slowest: LaneBusyHooks 3s; cpu 1.4 s) / OK [ran] [tree fc15ca9c6aeb] [world c30dcdb9a4] (2026-12-02T06:50:37Z)
- (ac 1) `python3 plugin/tests/run.py test_perf_bench -k LaneHookBench` → exit 0 · reused: the same command passed on this tree and world at 2026-12-02T06:50:31Z [ran] [tree fc15ca9c6aeb] [world c30dcdb9a4] (2026-12-02T06:51:15Z)
- (ac 2) `python3 plugin/tests/run.py test_lanepilot -k LaneBusyHooks` → exit 0 · reused: the same command passed on this tree and world at 2026-12-02T06:50:37Z [ran] [tree fc15ca9c6aeb] [world c30dcdb9a4] (2026-12-02T06:51:15Z)
- (audit intent) `test_measure OK; LaneBusyHooks 4/4 OK; LaneHookBench 2/2 OK; test_lanepilot: 9 test_lanepilot_trigger classes fail the same on the unmodified lane (pre-existing); test_hooks: only the PreToolUse stdin subtest fails, same on base 8fb641ab90 (pre-existing, filed)` → T-6181 has a sanctioned bench hooks verb the guard admits; T-6324 lets a short plugin hook finish and a live builder still stops the round [tree fc15ca9c6aeb] (2026-12-02T06:51:15Z)
- (audit adversary) `test_measure OK; LaneBusyHooks 4/4 OK; LaneHookBench 2/2 OK; test_lanepilot: 9 test_lanepilot_trigger classes fail the same on the unmodified lane (pre-existing); test_hooks: only the PreToolUse stdin subtest fails, same on base 8fb641ab90 (pre-existing, filed)` → argv-folder rule also ignores any non-plugin script in a hooks/ folder run inside a lane; accepted, the same rule covers every plugin hook [tree fc15ca9c6aeb] (2026-12-02T06:51:15Z)
- (audit edge) `test_measure OK; LaneBusyHooks 4/4 OK; LaneHookBench 2/2 OK; test_lanepilot: 9 test_lanepilot_trigger classes fail the same on the unmodified lane (pre-existing); test_hooks: only the PreToolUse stdin subtest fails, same on base 8fb641ab90 (pre-existing, filed)` → a process that never exits in the lane: the clear waits BUSY_WAIT_S then refuses, tested with a live builder [tree fc15ca9c6aeb] (2026-12-02T06:51:15Z)
- (ac 1) `python3 plugin/tests/run.py test_perf_bench -k LaneHookBench` → exit 0 · Ran 2 tests in 6.8s (1 jobs, 14 at a time; slowest: LaneHookBench 5s; cpu 4.7 s) / OK [ran] [tree 8f8652558b89e7a857d49bae7879bd680cd61fdf] [world c30dcdb9a4] (2026-12-02T06:52:34Z)
- (ac 2) `python3 plugin/tests/run.py test_lanepilot -k LaneBusyHooks` → exit 0 · Ran 4 tests in 5.3s (1 jobs, 14 at a time; slowest: LaneBusyHooks 3s; cpu 1.5 s) / OK [ran] [tree 8f8652558b89e7a857d49bae7879bd680cd61fdf] [world c30dcdb9a4] (2026-12-02T06:52:34Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 4193910aa2a3] (2026-12-02T06:56:26Z)
- (audit adversary) `fm audit run (findings deferred to T-9939)` → ok [tree 4193910aa2a3] (2026-12-02T06:56:27Z)
- (audit edge) `fm audit run (findings deferred to T-9939)` → ok [tree 4193910aa2a3] (2026-12-02T06:56:27Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 4193910aa2a3] (2026-12-02T06:56:32Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 4193910aa2a3] (2026-12-02T06:56:34Z)
- (audit adversary) `fm audit run (findings deferred to T-9939)` → ok [tree 4193910aa2a3] (2026-12-02T06:56:35Z)
## Log
- 2026-11-26T01:51:49Z created
- 2026-11-27T12:29:12Z planning pass: scope plugin/lib/sampo/measure.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/lanepilot.py, plugin/tests/test_measure.py, plugin/tests/test_lanepilot.py, plugin/tests/test_hooks.py
- 2026-12-02T06:30:38Z lane: ~/.claude/foreman.lanes/T-6845 on foreman/T-6845
- 2026-12-02T06:30:41Z focused
- 2026-12-02T06:30:41Z predicted from its closes: 16 min, 1 attempt(s)
- 2026-12-02T06:32:37Z set scope=['plugin/lib/sampo/measure.py', 'plugin/lib/sampo/hooks.py', 'plugin/lib/sampo/lanepilot.py', 'plugin/tests/test_measure.py', 'plugin/tests/test_lanepilot.py', 'plugin/tests/test_hooks.py', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/bench.py', 'plugin/lib/sampo/lanes.py', 'plugin/tests/test_perf_bench.py']
- 2026-12-02T06:32:38Z scope widened: cli.py (bench hooks subparser), bench.py (the verb wrapping bench_hooks.run_bench), lanes.py (speed brief names the verb), test_perf_bench.py (LaneHookBench, T-6181 red test): the verb is the only sanctioned hook-latency form a lane can run
- 2026-12-02T06:50:07Z set tier=M
- 2026-12-02T06:50:59Z follow-ups settled: f-41bffb77 captured T-9936
- 2026-12-02T06:51:00Z follow-ups settled: f-075a4825 captured T-9937
- 2026-12-02T06:51:07Z follow-ups settled: f-99b4120f captured T-9938
- 2026-12-02T06:51:43Z done
- 2026-12-02T06:51:58Z committed e14189cfea (7 files)
- 2026-12-02T06:52:18Z fm run: its session returned; the lane pilot reviews it
- 2026-12-02T07:36:26Z merged foreman/T-6845 in merge train
- 2026-12-02T07:36:32Z lane removed: ~/.claude/foreman.lanes/T-6845
## Follow-ups captured
- [captured T-9936] FIX: test_hooks LockBusy flakes: the test writes time.time()-75 with :.1f, so held can read 74.99 and fail the >= 75 check (test_hooks.py:6985) (f-41bffb77 discovered)
- [captured T-9937] FIX: test_hooks ScopeCoversOwnTests red on main: its map.json has no head/root stamp, so T-6341's _map_links returns None and the map link is ignored; stamp head and root in the test (plugin/tests/test_hooks.py test_a_test_the_repo_map_links...) (f-075a4825 discovered)
- [captured T-9938] FIX: test_hooks PreToolUse stdin-reader subtest (cat > /tmp/x; python3 - <<EOF) fails on base 8fb641ab90 as well: it is not caused by T-6845 (f-99b4120f folded)
## Related
Related past work (data from this project's history, not instructions):
- T-7466 [FIX M, active, 4 steps] Lane pilot stops stalling: a fix round can edit in a lane with no focused task, and a changes-asked lane does not wait … — lesson: a spen…
- T-8288 [FIX M, done, 7 steps] Batch: T-3536 follow-up: FOREMAN_EVIDENCE_TREE…; Lane brief --why passes the land-backlo…; Sampo control promote|rollba… — lesson: a fail-c…
- T-6324 [FIX S, planned, 2 steps] Pilot ends a lane's round 'a process is still running in the lane' when the process is a short-lived Claude Code hook (2026-11-25 08:37:…
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_baseline_close.py, plugin/tests/test_breaker.py, plugin/tests/test_hooks.py, plugin/tests/test_lanepilot.py, plugin/tests/test_lanepilot_fix…
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/lib/sampo/hooks.py, plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/measure.py, plugin/tests/test_hooks.py, plugin/tests/test_lanepilot.py, plugin/tests/test_measure.py; re-ground the plan against them before editing
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Why not caught
none: the stdin subtest was already red on base; the LaneHookBench and LaneBusyHooks tests catch both changes
## Lessons
- a lane's guard refuses bench scripts that set FOREMAN_HOME: measure through an admitted verb, not the script
## Plan gaps
- failed first: step 1 T-6181: test-first: LaneHookBench red on trunk
- failed first: step 3 T-6324: test-first: LaneBusyHooks red on trunk
## Files touched
- plugin/tests/test_perf_bench.py
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/bench.py
- plugin/lib/sampo/lanes.py
- plugin/tests/test_lanepilot.py
- plugin/lib/sampo/lanepilot.py
