---
id: T-4720
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-15T14:57:25Z
updated: 2026-12-03T17:30:36Z
builder_model: haiku
base: c9f8c6e4a13a0f06c90e784164f0d718315a2270
base_tree: 80972fb1a2fb8b3d59c0abcf7d8642a7e877d034
predict_minutes: 76
predict_attempts: 1
plan0_at: 2026-11-15T15:01:05Z
plan0_scope: []
builder_returned: 2026-11-15T18:52:27Z
lane_stop: merged 2026-11-15T19:19:34Z
verified: strong
unproven: [docs, meaning]
lane_verified: fe11f24c3d847754f7b755ddc0a9cb1d0c3b7177
---
# Leftover processes of a test's temp folder outlive the test: on 2026-11-15, 325…
## Raw request
> Leftover processes of a test's temp folder outlive the test: on 2026-11-15, 325 pre-receive hooks from test_land_ship (273 over a day old) were still looping in deleted /tmp/fmtest-* folders, each forking sleep 20 times a second, adding real CPU and about 40 to the load average that Sampo's own load gate, slot waits and lane briefs then read as 'the host is loaded'. T-4719 bounds that one hook. General tripwire wanted: when plugin/tests/run.py removes a test folder (and at run end, and when its parent dies), it ends every process whose working folder or open files are inside that folder (found from /proc on Linux, by process group or ps elsewhere), detached ones included; sampo doctor counts processes whose working folder is a deleted fmtest folder and names them, and sampo tidy --apply ends them; a test pins it by starting a detached looping child in a test folder and seeing it gone after the run. Also seven shells with sleep loops still run in removed lane worktrees: lane removal should end processes whose working folder is the removed lane.
## Interpretation
Measured 2026-11-15: 325 pre-receive hook processes started by test_land_ship (273 over a day old) were still looping in deleted /tmp/fmtest-* folders; after they were ended by hand the one-minute load average fell from about 140 to 24 within minutes, and a task close that had taken minutes took 20 s. Sampo's load gate, slot waits and lane briefs had been reading that leak as a loaded host for days. T-4719 bounds that one hook. Wanted, the general tripwire: plugin/tests/run.py ends every process that still lives in a test folder when it removes the folder, at the run's end and when the run is cut (deadline, parent gone: T-4538's path), detached children included; sampo doctor counts processes whose working folder is a deleted Sampo test folder and names them; sampo tidy --apply ends them; removing a lane ends processes whose working folder is the removed worktree (seven shells with sleep loops were found in removed lane folders). Reading two (ruled out): only a doctor line; the leak then still costs days before anyone reads it. Reading three (ruled out): kill by process name; a name match can hit a live test or another project.
## Assumptions (confidence)
## Acceptance criteria
- [x] a detached child looping in a test folder is gone once run.py removes that folder; doctor counts and tidy ends processes whose working folder is a deleted test folder; lane removal ends processes living in the removed worktree; processes elsewhere are left alone — verify with `python3 plugin/tests/run.py test_leftover_procs`
## Non-goals
Never end a process whose working folder still exists and belongs to a live run; never match by process name; never end another user's process; no change to what tests do.
## Approach (options → choice → why)
Option A: use what exists: run.py's test folder creation and removal (grep fmtest), its end-of-run and parent-gone paths from T-4538, doctor's checks, tidy's reclaim list, the lane removal code. Failing tests first: a test starts a detached child (its own session) that loops inside a test folder, the folder is removed through run.py's own removal helper, and the child is gone within a few seconds (red today); a child in another folder is left alone; doctor's check counts a process whose working folder is a deleted test folder (a fake /proc reader injected, plus one real case on Linux); tidy --apply ends it; lane removal ends a process whose working folder is the lane and leaves others. Find the processes from /proc working-folder links on Linux and from the process group and ps on other systems (the macOS shard must pass: no /proc there). Ending is a terminate, then a kill after a short wait, only for processes of the same user. Likely outcome: 150 lines over run.py, doctor, tidy and lanes, one new test module. fails if: a detached child changes its working folder away (then the open-files read catches it on Linux, and the rest is the bounded-helper rule T-4719 set). Option B: only run.py's sweep. Likely outcome: new leaks stop. fails if: leftovers from before or from killed runs stay unseen. Option C: do less: doctor line only. fails if: nothing ends them. Choice A (80%).
## Risks and rollback
Risk: ending a process of a live test (only folders this run itself is removing, or folders already deleted, qualify; pinned by tests). Rollback: revert the commits.
Blast radius (sampo graph blast): co-changes plugin/tests/test_run.py, docs/map/ops-1.md, plugin/tests/test_run_cache.py, plugin/tests/test_slots.py, plugin/lib/sampo/core.py; past FIXes T-3246.
## Execution prompt
## Steps
1. [x] failing tests, then the sweep in run.py, the doctor count, tidy, lane removal; modules green; map note
## Resume here
<!-- auto -->
- 2026-11-15T18:46:50Z steps 1/1 done
- git: worktree-agent-a1003e6223d49caf8; 36 uncommitted: CHANGELOG.md, MASTER.md, docs/map/files-lib-4.md, docs/map/ops-2.md, docs/map/ops-3.md, plugin/lib/fmguard.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, plugin/lib/sampo/doctor.py, plugin/lib/sampo/hooks.py
- touched since last checkpoint: CHANGELOG.md, MASTER.md, docs/map/files-lib-4.md, docs/map/ops-2.md, docs/map/ops-3.md, plugin/lib/fmguard.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, plugin/lib/sampo/doctor.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/release.py, plugin/lib/sampo/tidy.py, plugin/lib/sampo/train.py, plugin/tests/forkcli.py
## Docs impact
docs/map/ops-1.md
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_leftover_procs` → ✗ exit 1 (never ran: no tests ran) · Ran 0 tests in 4.7s (1 jobs, 8 at a time; slowest: loader._FailedTest 0s; cpu 3.9 s) / FAILED (1 classes: unittest.loader._FailedTest) [ran] [tree 5a74e9d1ec9e] [world c30dcdb9a4] (2026-11-15T15:05:20Z)
- (ac 1) `python3 plugin/tests/run.py test_leftover_procs` → ✗ exit 1 · Ran 26 tests in 6.7s (5 jobs, 8 at a time; slowest: RunClearsFolder 2s, LaneRemoval 1s, RunSweeps 1s; cpu 5.4 s) / FAILED (3 classes: test_leftover_procs.RunClearsFolder, test_leftover_procs.DoctorAndTidy, test_leftover_procs.LibReadsAndEnds) [ran] [tree e7d7da136323] [world c30dcdb9a4] (2026-11-15T15:08:04Z)
- (ac 1) `python3 plugin/tests/run.py test_leftover_procs` → exit 0 · Ran 26 tests in 5.9s (5 jobs, 8 at a time; slowest: RunClearsFolder 2s, RunSweeps 1s, LaneRemoval 1s; cpu 5.0 s) / OK [ran] [tree a5f0c60e09fd] [world c30dcdb9a4] (2026-11-15T15:08:36Z)
- (step 1) `python3 plugin/tests/run.py test_leftover_procs` → exit 0 · Ran 26 tests in 5.9s (5 jobs, 8 at a time; slowest: RunClearsFolder 2s, RunSweeps 1s, LaneRemoval 1s; cpu 5.0 s) / OK [ran] [tree a5f0c60e09fd] [world c30dcdb9a4] (2026-11-15T15:08:36Z)
- (step 1) `python3 plugin/tests/run.py test_leftover_procs` → exit 0 · Ran 0 tests in 3.6s (0 jobs, 8 at a time; slowest: ; cpu 2.0 s); 27 more green in the cache / OK [ran] [tree 9e5b548dc752] [world c30dcdb9a4] (2026-11-15T15:30:17Z)
- (ac 1) `python3 plugin/tests/run.py test_leftover_procs 2>&1 | tail -60` → ✗ exit 1 · Ran 45 tests in 15.6s (9 jobs, 8 at a time; slowest: LaneRemoval 4s, RunClearsFolder 2s, RunSweeps 1s; cpu 8.5 s; waited 7 s of 16 s wall for a slot (42%), 23 s summed over jobs) / FAILED (5 classes: test_leftover_procs.PersonsAreKept, test_leftover_procs.CostPerClass, test_leftover_procs.DoctorAndTidy, test_leftover_procs.EndToEnd, test_leftover_procs.OneAnswer) [ran] [tree 19f5641ab91c] [world c30dcdb9a4] (2026-11-15T15:51:58Z)
- (step 1) `python3 plugin/tests/run.py test_leftover_procs` → exit 0 · Ran 1 tests in 5.2s (1 jobs, 8 at a time; slowest: EndToEnd 1s; cpu 4.2 s); 44 more green in the cache / OK [ran] [tree 3947ebd843a7] [world c30dcdb9a4] (2026-11-15T15:58:04Z)
- (audit intent) `one reviewer pass on the diff, then the builder's round on its five findings` → the ask was the general tripwire for test leftovers after 325 leaked hooks: run.py ends what stands in a test folder it removes, doctor counts and tidy ends processes in deleted test folders, lane removal ends leftovers in the removed worktree and says so [tree fad6560d6949] (2026-11-15T16:26:50Z)
- (audit adversary) `reviewer pressed on which processes can be signalled` → blocker fixed: a process with a controlling terminal is never ended, only listed; same user only; matched by working folder under a temp root's fmtest- folder or the removed lane, never by name; the caller and its ancestors excluded; another mount namespace skipped; pid re-read each round [tree fad6560d6949] (2026-11-15T16:26:50Z)
- (audit edge) `reviewer findings on cost and coverage` → one /proc scan per class on Linux (about 5 ms), nothing per class without /proc; an end-to-end test with the default reader on a real detached child; macOS lsof path unverified until CI runs it [tree fad6560d6949] (2026-11-15T16:26:50Z)
- (audit self) `re-read the builder's merge of trunk after T-4728 and T-4717 landed` → a folder a live run holds by lock is never swept and its processes never ended; the run's own held folders are tracked in a set so its own cleanup still works; doctor and tidy keep both the cargo rows and the leftover rows; 812 tests green in the combined run [tree 80972fb1a2fb] (2026-11-15T18:51:26Z)
- (ac 1) `python3 plugin/tests/run.py test_leftover_procs` → exit 0 · Ran 10 tests in 8.5s (1 jobs, 8 at a time; slowest: RunClearsFolder 3s; cpu 5.1 s); 39 more green in the cache / OK [ran] [tree f5966095b3f9] [world c30dcdb9a4] (2026-11-15T19:52:04Z)
- (audit intent) `self: one reviewer pass (blocker: lane removal could end a person's terminal process; fixed), the builder's round, then its merge of trunk after T-4728 and T-4717 landed, re-read; the train's gate passed with it merged` → after 325 leaked test hooks, the run ends what stands in a test folder it removes, doctor counts and tidy ends processes in deleted test folders, lane removal ends leftovers in the removed worktree and says so [tree f5966095b3f9] (2026-11-15T19:52:04Z)
- (audit adversary) `self: one reviewer pass (blocker: lane removal could end a person's terminal process; fixed), the builder's round, then its merge of trunk after T-4728 and T-4717 landed, re-read; the train's gate passed with it merged` → a process with a controlling terminal is never ended, only listed; same user only; matched by working folder, never by name; the caller and its ancestors excluded; another mount namespace skipped; a folder a live run holds by lock is never swept [tree f5966095b3f9] (2026-11-15T19:52:04Z)
- (audit edge) `self: one reviewer pass (blocker: lane removal could end a person's terminal process; fixed), the builder's round, then its merge of trunk after T-4728 and T-4717 landed, re-read; the train's gate passed with it merged` → without flock (macOS) the lock guard does nothing and the pid check applies; the macOS lsof path is unverified until CI runs it [tree f5966095b3f9] (2026-11-15T19:52:04Z)
## Log
- 2026-11-15T14:57:25Z created
- 2026-11-15T15:00:40Z planned: it has criteria and steps
- 2026-11-15T15:00:43Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4720.builder.md
- 2026-11-15T15:01:05Z focused
- 2026-11-15T15:01:05Z predicted from its closes: 76 min, 1 attempt(s)
- 2026-11-15T15:30:34Z close lines not stored: the sampo:fm-builder's report held changelog, title, lesson, numbers, docs, why_not_caught lines that do not end it (quoted, in a fence, or followed by prose)
- 2026-11-15T16:03:02Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-15T18:50:06Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-15T19:19:34Z merged worktree-agent-a1003e6223d49caf8 in merge train
- 2026-11-15T19:19:44Z land: close refused: T-4720 not finished, nothing ran:; audit missing: --lens 'intent: <result>'; audit missing: --lens 'adversary: <result>' (or edge, maintainer, operator); audit missing: adversary or edge or maintainer or operator (files changed since the audit; re-audit) (security-sensitive: plugin/lib/fmguard.py, plugin/tests/test_guard_interp_leftovers.py); record it in this close: --lens "adversary: <what you … @ f96320bd81e7 68a3c3c24 74506c1533ce
- 2026-11-15T19:59:14Z done
- 2026-11-15T20:02:39Z verified: the full suite is green on cec00e01b, which contains fe11f24c3
- 2026-11-16T08:37:56Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a1003e6223d49caf8
- 2026-12-03T17:30:36Z includes T-4432: FIX: a test that holds a push leaks its pre-receive hook: 91 '/bin/sh hooks/pre-receive'…
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4295 [FEATURE M, done, 3 steps] FEATURE: sampo code closes a request for an end state after part of it: in the three-arm… — lesson: A step that follows an already-file…
- T-4267 [PERFORMANCE M, done, 4 steps] Tests cost part A (T-4266): two runs never run the same test class on the same inputs at once — lesson: A shortcut around a cache m…
- T-4152 [FIX M, planned, 3 steps] FIX: the budget gate denied subagents 'while usage is ahead of pace' 9 times against the…
- decision 2026-11-13: [confidence: 90%] Snapshot before a one-way step: failing tests in plugin/tests/test_disk_pressure.py (doctor thresholds with a patched disk reading…
- similar finished tasks took 3–4 steps
## Close fields
CHANGELOG: Test leftovers: processes a test left in its deleted /tmp folder are ended by the run, tidy and lane removal, never a person's terminal process or another sandbox's, and doctor counts them (T-4720).
TITLE: End processes a test left in its deleted folder, sparing terminals and other sandboxes (T-4720)
LESSON: A cleanup that ends processes must match on working folder, spare anything with a terminal or in another mount namespace, and read the process table once per run where each read is costly.
NUMBERS: leftover hooks and added load: 325 and about 40 → 0 (a test run now ends them); scan cost 5 ms by working folder, 60 ms with open files (measured on this machine)
DOCS: docs/map/ops-1.md
WHY-NOT-CAUGHT: no test checked for processes outliving a test's temp folder, and `shutil.rmtree` hid them.
## Measurements
leaked test hooks: 325 → 0 after the hand reap of 2026-11-15; scan cost about 5 ms per class on Linux (builder's measure)
## Why not caught
no test checked for processes outliving a test's temp folder, and `shutil.rmtree` hid them.
## Lessons
- a cleanup that ends processes matches on working folder and spares terminals, other namespaces and held folders
## Files touched
- plugin/tests/test_leftover_procs.py
- plugin/tests/run.py
- plugin/lib/sampo/lanes.py
- plugin/lib/sampo/tidy.py
- plugin/lib/sampo/doctor.py
- docs/map/ops-1.md
- plugin/tests/helpers.py
- CHANGELOG.md
- MASTER.md
- docs/map/files-lib-4.md
- docs/map/ops-2.md
- docs/map/ops-3.md
- plugin/lib/fmguard.py
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/core.py
- plugin/lib/sampo/hooks.py
- plugin/lib/sampo/release.py
- plugin/lib/sampo/train.py
- plugin/tests/forkcli.py
- plugin/tests/speed_promises.py
- plugin/tests/test_cargo_disk.py
- plugin/tests/test_close_one_view.py
- plugin/tests/test_disk_pressure.py
- plugin/tests/test_drive_during_train.py
- plugin/tests/test_guard_interp_leftovers.py
- plugin/tests/test_hand_close_covered.py
- plugin/tests/test_land_merged.py
- plugin/tests/test_land_refused_active.py
- plugin/tests/test_lane_cargo_target.py
- plugin/tests/test_lane_land.py
