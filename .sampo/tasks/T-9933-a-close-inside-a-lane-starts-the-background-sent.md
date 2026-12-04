---
id: T-9933
type: FIX
tier: M
status: done
priority: urgent
scope: [plugin/lib/sampo/cli.py, plugin/lib/sampo/sentinel.py, plugin/lib/sampo/core.py, plugin/tests/test_sentinel.py]
depends_on: []
source: discovered
created: 2026-12-02T06:27:25Z
updated: 2026-12-02T12:04:19Z
asked: derived
plan_verify: [python3 plugin/tests/run.py test_lanepilot_fix -k SpentRounds, python3 -m unittest plugin.tests.test_lanepilot_trigger]
base: cf9abf896f32f58562692d68f72c306be040783d
base_tree: bf17d31617667ae97b1142a22f9a6956f98f73f2
lane_born: 2026-12-02T08:40:47Z
predict_minutes: 39
predict_attempts: 1
plan0_at: 2026-12-02T08:40:50Z
plan0_scope: [plugin/lib/sampo/cli.py, plugin/lib/sampo/sentinel.py, plugin/lib/sampo/core.py, plugin/tests/test_sentinel.py]
builder_model: haiku
review_tree: 42e151106d21
changes_asked: a7be840bbc5009ff1
changes_asked_at: 2026-12-02T09:58:41Z
changes_asked_tree: 48fc42967573
recoveries: [run_unfinished@2026-12-02T09:41:00Z]
ptier: normal
ptier_why: claimed M; 6 files; 213 changed lines; no linked test for plugin/lib/sampo/cli.py, plugin/lib/sampo/doctor.py
verified: strong
unproven: [meaning]
builder_returned: 2026-12-02T10:15:22Z
returned_tip: cf3b44d371f2208bca8f4b985ca4541bf30dce1b
pilot_outcome: exception
pilot_reason: sampo: refused: T-9933 not accepted, nothing recorded: the close would refuse this lane: edited outside scope [plugin/lib/sampo/cli.py, plugin/lib/sampo/sentinel.py, plugin/lib/sampo/core.py, plugin/tests/test_sentinel.py]: CHANGELOG.md; widen it (sampo task set T-9933 scope=…) or say why after your
lane_stop: merged 2026-12-02T12:04:07Z
---
# A close inside a lane starts the background sentinel (cli.py _sentinel, fm check = the…
## Raw request
> FIX: a close inside a lane starts the background sentinel (cli.py _sentinel, fm check = the full suite) on that lane's tree; it ran 2 h 04 m after T-9625 had landed (pids 2813001/4107763, load 28 on 13 cores while a train ran its gates); sentinel.pid counts as stale after 3600 s so a second can start. Done when: a close in a lane worktree starts no sentinel (post-merge verify covers trunk), a sentinel's run is bounded (timeout and niced), and a stale pid file is rechecked by process, not mtime
## Interpretation
Reading 1 (taken): a close made inside a lane worktree starts no sentinel, since the lane's own gates and the post-merge verify cover it; the trunk sentinel keeps its trigger rules. The sentinel's pid guard is rechecked by process identity (core.ps_start, core.py:4078, against a start stamp written beside sentinel.pid) instead of the 3600 s mtime, and the background run is bounded by timeout and nice. Reading 2 (ruled out): only bound the run and leave lanes alone; ruled out because the task's done-when says a lane close starts no sentinel, and the reported 2 h 04 m run was on a lane tree under load 28 while a train ran its gates.
## Assumptions (confidence)
## Acceptance criteria
- [x] A close in a lane worktree starts no sentinel (no Popen from _sentinel) — verify with `python3 plugin/tests/run.py test_sentinel -k LaneClose`
- [x] A sentinel.pid whose pid is dead, or alive with a different start time, is rechecked by process and a new sentinel starts before 3600 s have passed — verify with `python3 plugin/tests/run.py test_sentinel -k StalePid`
- [x] The background sentinel argv starts with nice and a timeout bound — verify with `python3 plugin/tests/run.py test_sentinel -k BoundedRun`
## Non-goals
## Approach (options → choice → why)
1) Use what exists: _sentinel (cli.py:2813) returns None at its top when p.root is a lane worktree (the same lane check the close path uses); core.ps_start answers whether the pid is still that process; timeout(1) and nice are already in the argv at cli.py:2835. Likely outcome: no sentinel from lane closes, and a stale pid file is recognised at once. Fails if: a lane tree under a path the lane check does not match (an agent worktree under .claude/worktrees) still starts one. 2) Lane check only, keep the mtime test. Likely outcome: lane load stops. Fails if: a crashed sentinel's pid file blocks the trunk sentinel for up to 3600 s, which the done-when rejects. 3) Do less: bound the run with timeout and nice, leave lanes starting sentinels. Fails if: a lane close still runs the full suite on a loaded host, the reported cause. Choice 1 (80%): it is the only option that meets all three done-when clauses; the path miss is covered by a test on a .claude/worktrees root.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/lanes.py, CHANGELOG.md, plugin/tests/test_lanes.py, plugin/lib/sampo/hooks.py, plugin/tests/test_evidence_quality.py; past FIXes T-6188, T-6677, T-6723, T-6745, T-6756.
## Execution prompt
## Steps
1. [x] Write failing tests in plugin/tests/test_sentinel.py: new classes LaneClose (a root under foreman.lanes and a .claude/worktrees root start no Popen), StalePid (dead pid and restarted-pid cases start one before 3600 s), BoundedRun (argv carries nice and timeout); confirm each is red on the current code
2. [x] Fix _sentinel in plugin/lib/sampo/cli.py: return None first for a lane root; replace the mtime test with a core.ps_start check against a start stamp written beside the pid; add the timeout bound to the argv; leave FOREMAN_SENTINEL=sync and off unchanged
## Resume here
<!-- auto -->
- 2026-12-02T09:57:27Z steps 2/2 done
- git: foreman/T-9933; 4 uncommitted: CHANGELOG.md, plugin/lib/sampo/cli.py, plugin/tests/test_close_gates.py, plugin/tests/test_sentinel.py
- touched since last checkpoint: plugin/lib/sampo/cli.py, plugin/tests/test_sentinel.py
## Docs impact
CHANGELOG bullet for the lane sentinel change; doctor.py FSCK_LOCK_AGE comment reworded for the stamp-then-age rule
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_sentinel -k LaneClose -k StalePid -k BoundedRun` → ✗ exit 1 · Ran 8 tests in 3.4s (3 jobs, 14 at a time; slowest: LaneClose 0s, BoundedRun 0s, StalePid 0s; cpu 1.6 s) / FAILED (3 classes: test_sentinel.LaneClose, test_sentinel.StalePid, test_sentinel.BoundedRun) [ran] [tree de3422a60a65] [world c30dcdb9a4] (2026-12-02T08:42:59Z)
- (step 2) `python3 plugin/tests/run.py test_sentinel -k LaneClose -k StalePid -k BoundedRun` → exit 0 · Ran 8 tests in 2.5s (3 jobs, 14 at a time; slowest: StalePid 0s, LaneClose 0s, BoundedRun 0s; cpu 1.6 s) / OK [ran] [tree 70e675b8b900] [world c30dcdb9a4] (2026-12-02T08:50:07Z)
- (audit intent) `fm-reviewer: intent lens on the diff vs the brief` → Lane close starts none (LaneClose met). Stale pid rechecked by process start time; no-reading case bounded by age. Changelog states the 3 h live-block. Gate-bound gap captured as T-9980. [tree ccdf5a8f0e99] (2026-12-02T08:58:03Z)
- (audit adversary) `/security-review` → Reviewer adversary lens: ps-missing guard inert (fixed: proc_ticks + alive/age fallback); no-timeout unbounded (fixed: watchdog on the shell group); gates in own sessions escape the bound (captured T-9980); lane path substring accepted (matches lanes homes). No injection: script args are quoted pidf/argv/stampf. [tree ccdf5a8f0e99] (2026-12-02T08:58:05Z)
- (audit edge) `fm-reviewer: edge lens` → Stamp TZ-independent via proc_ticks (fixed); pid-before-stamp window covered by the age bound (fixed); dead pid with stamp or none starts a run (tests). Watchdog ends with the run: kill of the watchdog checked in a live shell (exits in 1 s, not 30 s). [tree ccdf5a8f0e99] (2026-12-02T08:58:06Z)
- (audit operator) `NUMBERS: none: the close path adds one /proc read only when sentinel.pid exists, in place of an mtime check; no new fork on the common path; a lane close now starts no full run at all` → Operator: a wedged background run ends at 3 h under timeout -k 60, or a watchdog on the shell's group without timeout. A gate in its own session still outlives the bound (T-9980). Stale sentinel files are harmless: a dead pid fails the stamp and the next close starts. [tree ccdf5a8f0e99] (2026-12-02T08:58:12Z)
- (audit maintainer) `fm-reviewer findings + own read` → Maintainer: the no-reading fallback is one branch in _sentinel with _alive() beside it; the timeout/watchdog choice is one script string covered by BoundedRun for both shapes; test_close_gates stamp uses proc_ticks, the same reading _write_pid writes. Lane check by path substring kept, matching lanes._lane_homes. [tree ccdf5a8f0e99] (2026-12-02T08:58:13Z)
- `python3 plugin/tests/run.py test_sentinel -k LaneClose -k StalePid -k BoundedRun` → ✗ exit 1 · Ran 11 tests in 10.9s (3 jobs, 14 at a time; slowest: StalePid 0s, LaneClose 0s, BoundedRun 0s; cpu 7.0 s) / FAILED (3 classes: test_sentinel.StalePid, test_sentinel.LaneClose, test_sentinel.BoundedRun) (start tree + this task's tests) [ran] [tree ccdf5a8f0e99] [world c30dcdb9a4] (2026-12-02T08:58:51Z)
- `python3 plugin/tests/run.py test_sentinel -k LaneClose -k StalePid -k BoundedRun` → exit 0 · Ran 11 tests in 15.3s (3 jobs, 14 at a time; slowest: BoundedRun 0s, StalePid 0s, LaneClose 0s; cpu 1.7 s; waited 13 s of 15 s wall for a slot (86%), 25 s summed over jobs) / OK [ran] [tree ccdf5a8f0e99] [world c30dcdb9a4] (2026-12-02T08:58:51Z)
- (ac 1) `python3 plugin/tests/run.py test_sentinel -k LaneClose` → exit 0 · Ran 4 tests in 19.0s (1 jobs, 14 at a time; slowest: LaneClose 0s; cpu 1.4 s; waited 17 s of 19 s wall for a slot (87%), 17 s summed over jobs) / OK [ran] [tree 86edd08ae370] [world c30dcdb9a4] (2026-12-02T09:50:24Z)
- (ac 2) `python3 plugin/tests/run.py test_sentinel -k StalePid` → exit 0 · Ran 5 tests in 6.0s (1 jobs, 14 at a time; slowest: StalePid 0s; cpu 1.4 s) / OK [ran] [tree 86edd08ae370] [world c30dcdb9a4] (2026-12-02T09:50:32Z)
- (ac 3) `python3 plugin/tests/run.py test_sentinel -k BoundedRun` → exit 0 · Ran 2 tests in 9.7s (1 jobs, 14 at a time; slowest: BoundedRun 0s; cpu 1.4 s; waited 7 s of 10 s wall for a slot (75%), 7 s summed over jobs) / OK [ran] [tree 86edd08ae370] [world c30dcdb9a4] (2026-12-02T09:50:44Z)
- (step 1) `python3 plugin/tests/run.py test_sentinel -k LaneClose -k StalePid -k BoundedRun` → exit 0 · Ran 11 tests in 22.6s (3 jobs, 14 at a time; slowest: BoundedRun 0s, LaneClose 0s, StalePid 0s; cpu 1.8 s; waited 20 s of 23 s wall for a slot (89%), 42 s summed over jobs) / OK [ran] [tree 86edd08ae370] [world c30dcdb9a4] (2026-12-02T09:53:12Z)
- (ac 1) `python3 plugin/tests/run.py test_sentinel -k LaneClose` → exit 0 · Ran 5 tests in 9.0s (1 jobs, 14 at a time; slowest: LaneClose 0s; cpu 1.4 s; waited 6 s of 9 s wall for a slot (69%), 6 s summed over jobs) / OK [ran] [tree 42e151106d21] [world c30dcdb9a4] (2026-12-02T10:03:18Z)
- (ac 2) `python3 plugin/tests/run.py test_sentinel -k StalePid` → exit 0 · Ran 5 tests in 6.8s (1 jobs, 14 at a time; slowest: StalePid 0s; cpu 1.4 s) / OK [ran] [tree 42e151106d21] [world c30dcdb9a4] (2026-12-02T10:03:26Z)
- (ac 3) `python3 plugin/tests/run.py test_sentinel -k BoundedRun` → exit 0 · Ran 2 tests in 2.8s (1 jobs, 14 at a time; slowest: BoundedRun 0s; cpu 1.3 s) / OK [ran] [tree 42e151106d21] [world c30dcdb9a4] (2026-12-02T10:03:32Z)
- (audit intent) `fm-reviewer intent lens on the diff vs the brief` → Lane close starts none (AC1); stale pid rechecked by start stamp, age only when no stamp can be read (AC2); argv niced and timeout-bounded, watchdog without timeout (AC3). Fixed from review: the registry test's PID_ONLY entry moved to cli.py _alive, the one pid-only check now; registry, sentinel and close-gate tests pass. Wording gap: the timeout sits in the sh string, so 'niced and bounded' is what holds. [tree 42e151106d21] (2026-12-02T10:03:47Z)
- (audit adversary) `fm-reviewer adversary lens; /security-review earlier` → Gate processes in their own session escape the 3 h bound (timeout/watchdog signal only the shell group): captured as T-9980, not fixed here. Fixed: _alive catches OverflowError for a garbled pid. Sinks cleared: script args quoted, kill -TERM aims at the shell's own group, _alive is signal 0 only, test stubs never reach killpg. [tree 42e151106d21] (2026-12-02T10:03:48Z)
- (audit edge) `fm-reviewer edge lens` → Fixed: a trunk under a folder named like X.lanes (work.lanes/app) was taken for a lane and got no sentinel; lane homes now need a .git file (linked worktree) plus the lanes-home path shape, with a test. doctor.py comment now describes the stamp-then-age rule. Accepted: a pid written after the run ended leaves no stamp; only a reused pid in that window blocks, bounded by 3 h. [tree 42e151106d21] (2026-12-02T10:03:49Z)
- (audit operator) `fm-reviewer operator lens; NUMBERS: none` → NUMBERS: none: a lane close now skips the background full run and its up-to-20 s wait; the close path adds a realpath, an isfile and a basename; a started sentinel adds two atomic writes. Wedged background run ends at 3 h (timeout -k 60, or a watchdog without timeout); a gate in its own session outlives it (T-9980); the no-timeout watchdog's sleep child lingers until it ends, harmless. [tree 42e151106d21] (2026-12-02T10:03:50Z)
- (ac 1) `python3 plugin/tests/run.py test_sentinel -k LaneClose` → exit 0 · reused: the same command passed on this tree and world at 2026-12-02T10:03:18Z [ran] [tree 42e151106d21] [world c30dcdb9a4] (2026-12-02T10:04:22Z)
- (ac 2) `python3 plugin/tests/run.py test_sentinel -k StalePid` → exit 0 · reused: the same command passed on this tree and world at 2026-12-02T10:03:26Z [ran] [tree 42e151106d21] [world c30dcdb9a4] (2026-12-02T10:04:22Z)
- (ac 3) `python3 plugin/tests/run.py test_sentinel -k BoundedRun` → exit 0 · reused: the same command passed on this tree and world at 2026-12-02T10:03:32Z [ran] [tree 42e151106d21] [world c30dcdb9a4] (2026-12-02T10:04:22Z)
- (audit edge) `fm-reviewer passes (intent, adversary, edge, operator) on the final tree; criteria LaneClose, StalePid, BoundedRun and the registry test pass; test_sentinel + test_close_gates 172 OK on the pre-fix tree` → lane homes need a .git file; a trunk under work.lanes gets a sentinel (test added) [tree 42e151106d21] (2026-12-02T10:04:22Z)
- (ac 1) `python3 plugin/tests/run.py test_sentinel -k LaneClose` → exit 0 · Ran 5 tests in 2.6s (1 jobs, 14 at a time; slowest: LaneClose 0s; cpu 1.4 s) / OK [ran] [tree 42e151106d218a117a79a4bc3798503e999769aa] [world c30dcdb9a4] (2026-12-02T10:15:43Z)
- (ac 2) `python3 plugin/tests/run.py test_sentinel -k StalePid` → exit 0 · Ran 5 tests in 4.8s (1 jobs, 14 at a time; slowest: StalePid 0s; cpu 1.4 s) / OK [ran] [tree 42e151106d218a117a79a4bc3798503e999769aa] [world c30dcdb9a4] (2026-12-02T10:15:43Z)
- (ac 3) `python3 plugin/tests/run.py test_sentinel -k BoundedRun` → exit 0 · Ran 2 tests in 3.4s (1 jobs, 14 at a time; slowest: BoundedRun 0s; cpu 1.5 s) / OK [ran] [tree 42e151106d218a117a79a4bc3798503e999769aa] [world c30dcdb9a4] (2026-12-02T10:15:43Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 42e151106d21] (2026-12-02T10:19:13Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 42e151106d21] (2026-12-02T10:19:14Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 42e151106d21] (2026-12-02T10:19:15Z)
## Log
- 2026-12-02T06:27:25Z created
- 2026-12-02T08:40:44Z planning pass: scope plugin/lib/sampo/cli.py, plugin/lib/sampo/sentinel.py, plugin/lib/sampo/core.py, plugin/tests/test_sentinel.py
- 2026-12-02T08:40:47Z lane: ~/.claude/foreman.lanes/T-9933 on foreman/T-9933
- 2026-12-02T08:40:50Z focused
- 2026-12-02T08:40:50Z predicted from its closes: 39 min, 1 attempt(s)
- 2026-12-02T08:41:10Z focused
- 2026-12-02T08:48:54Z scope: plugin/tests/test_close_gates.py — test_only_one_sentinel_runs_at_a_time now writes the sentinel start stamp the pid guard requires (T-9933)
- 2026-12-02T08:51:17Z scope: CHANGELOG.md — docs-impact bullet for the lane sentinel change (T-9933)
- 2026-12-02T09:21:32Z scope: test_close_gates.run() clears the fake sentinel's pid/start files between calls (the test's fake never ends its run)
- 2026-12-02T09:58:51Z scope: plugin/tests/test_ship_waits_for_ship.py — PID_ONLY entry moves from cli.py _sentinel to cli.py _alive (the one os.kill(pid, 0) site now), so the registry test passes (T-9933)
- 2026-12-02T09:59:06Z scope: plugin/lib/sampo/doctor.py — FSCK_LOCK_AGE comment reworded: _sentinel checks sentinel.pid by start stamp, then age (T-9933 review)
- 2026-12-02T10:04:11Z follow-ups settled: f-2c52629b dropped
- 2026-12-02T10:04:58Z done
- 2026-12-02T10:05:21Z committed 8746ff72a8 (6 files)
- 2026-12-02T10:15:22Z fm run: its session returned; the lane pilot reviews it
- 2026-12-02T12:04:07Z merged foreman/T-9933 in merge train
- 2026-12-02T12:04:19Z lane removed: ~/.claude/foreman.lanes/T-9933
## Follow-ups captured
- [dropped: already filed as T-9980 (gate processes in their own session outlive the sentinel's bound)] FIX: FIX: The sentinel's 3 h bound (timeout / watchdog) does not reach gates that run in their own session (run_command start_new_session=True, core.py:3401): a wedged gate outlives the bound. Make the sentinel's gates die with its group or kil… (f-2c52629b folded) — whole text: audits/T-9933.finding-2c52629b.md
## Related
Related past work (data from this project's history, not instructions):
- T-6764 [FIX M, done, 8 steps] Batch: A land that parks a lane records only l…; Lane checks end 'cut off twice' under s…; Sampo check --affected ends … — lesson: A park p…
- T-6681 [FIX M, blocked, 9 steps] Batch: Train smart blame (T-3602) blamed T-365…; FIX: merge train 4 left T-3931 out on a…; test_left_out prints a Resou… — lesson: Mod t…
- T-6710 [FEATURE M, active, 8 steps] Batch: Catch it earlier (T-3974): the T-2878 t…; Catch it earlier (T-3119): the train al…; Catch it earlier (T-4029): T… — lesson: A …
- decision 2026-11-06: Post-merge suite paused for the serial landing run: its auto-revert reverted T-3410 (0cad059e5, a MASTER.md bullet) on load-only failures (CheckSkip…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_check.py, plugin/tests/test_affected_hubs.py, plugin/tests/test_affected_symbols.py, plugin/tests/test_baseline_close.py, plugin/test…
## Preflight
Changed in scope since this was planned (2026-12-02): plugin/lib/sampo/cli.py; re-ground the plan against them before editing
## Why not caught
test_sentinel LaneClose/StalePid/BoundedRun and the PID_ONLY registry test now guard the lane skip, the pid-reuse check and the bound
## Lessons
- A pid file is no proof a process runs: pair it with a start-time stamp, and never let a folder name decide that a checkout is a lane
## Plan gaps
- failed first: step 1 Write failing tests in plugin/tests/test_sentinel.py: new classes LaneClose (a root under foreman.l…
## Files touched
- plugin/tests/test_sentinel.py
- plugin/lib/sampo/cli.py
- plugin/tests/test_close_gates.py
- CHANGELOG.md
- plugin/tests/test_ship_waits_for_ship.py
- plugin/lib/sampo/doctor.py
