---
id: T-4820
type: FIX
tier: M
status: done
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-16T17:02:00Z
updated: 2026-11-17T08:43:11Z
builder_model: haiku
door_seen: [1e4925e750eb]
base: 83f991e24e593cb156611e9e5263f9bb5bf95ebf
base_tree: 38e936d43d7ccc61b640481856974f929a848708
predict_minutes: 60
predict_attempts: 1
plan0_at: 2026-11-16T17:48:59Z
plan0_scope: []
builder_returned: 2026-11-16T18:25:49Z
lane_stop: merged 2026-11-16T19:04:05Z
lane_verified: ce9adb34efcb8b220390753569d7ce4d33387b0c
verified: strong
---
# FIX: CI red on main 3b427eb9c (run 43849881397): four jobs fail on five causes
## Raw request
> FIX: CI red on main 3b427eb9c (run 43849881397): four jobs fail on five causes
## Interpretation
Reading 1 (chosen): each red is a portability or speed assumption in a test or a small product path (a variable bound too late for a timer that fires early on macOS; a clock and /proc that macOS lacks; a CPU budget a slow runner exceeds), so fix each at its cause and pin it with a test that simulates the other platform on Linux. Reading 2 (ruled out): skip the failing tests on macOS or on CI: that hides the guard crash (step 1 is a real product bug) and the tidy removal question (step 3 may be a real data-loss risk on macOS).
## Assumptions (confidence)
## Acceptance criteria
- [x] the five causes fixed and each pinned by a test that runs on Linux (simulating macOS where needed: no CLOCK_BOOTTIME, no /proc, a budget timer that fires at once) — verify with `python3 plugin/tests/run.py test_guard_exec_vectors test_hooks test_cargo_disk test_run_lend test_tmp_shared_runs`
## Non-goals
## Approach (options → choice → why)
1) One builder fixes all five causes test-first, simulating macOS on Linux; likely outcome: CI green on the next push; fails if a cause only shows on a real macOS runner. 2) Five separate tasks; likely outcome: the same fixes in five lanes and trains; fails on cost. 3) Mark the macOS jobs non-blocking; likely outcome: green badge at once; fails because step 1 is a guard crash on any early timer. 4) Do less: fix only the guard crash; likely outcome: the crash gone; fails because CI stays red for every later ship. 5) Use what exists: the suite's own platform fakes (test_cargo_disk.py:662 and :1043 patch os.path.isdir for /proc/self; hooks.py:250 already falls back to CLOCK_MONOTONIC) and the guard's budget functions (_script_budget, _script_hard) as the seams for the new tests; likely outcome: no new test machinery; fails if a seam does not reach the code path, then option 1 adds the smallest one. Choice 1 with 5 (80%): one lane, existing seams.
## Risks and rollback
## Execution prompt
## Steps
1. [x] fmguard._script_verdict (fmguard.py:7558/7580): 'pre' is unbound when the budget timer fires before 'pre = list(found)' (ScriptCache tests on macOS: UnboundLocalError); set it before the handler and timer are installed; a test with a budget that fires at once
2. [x] test_hooks.StageClock (test_hooks.py:4678, 4713): 'del time.CLOCK_BOOTTIME' fails where the clock does not exist (macOS), and row['start'] is 0.0 on a host with no procfs: make the test and, if right, the product honest per platform
3. [x] test_cargo_disk.TheOldSharedFolder, the tidy apply test at test_cargo_disk.py:1489, is red on macOS CI: on a host with no procfs the test expects tidy's apply to keep the old shared folder and CI shows it did not; decide which rule is right (does tidy have another way to see open files on macOS?) and change tidy's code or the test to match (tracked code and tests only)
4. [x] test_guard_exec_vectors.ScriptReadSpeed on ubuntu: the guard refused plain300.sh as too long to read (0.207 s, then 2.07 s CPU) on the slow runner: check T-4806's landed version (cd8313e16) still reads a size that can pass the guard's own budget there, and make the test immune to the runner's speed without weakening the product budget
5. [x] test_run_lend.Scenario.test_with_the_switch_off_the_second_run_waits_for_the_queue_as_before (macOS, also T-4813 under load here): make its assertion independent of machine speed
## Resume here
<!-- auto -->
- 2026-11-16T18:22:01Z steps 5/5 done
- git: worktree-agent-a61cd50b69cf94940; 4 uncommitted: plugin/lib/fmguard.py, plugin/lib/sampo/hooks.py, plugin/tests/test_guard_exec_vectors.py, plugin/tests/test_hooks.py
- touched since last checkpoint: plugin/tests/test_cargo_disk.py, plugin/lib/fmguard.py, plugin/tests/test_guard_exec_vectors.py, plugin/lib/sampo/hooks.py, plugin/tests/test_hooks.py
## Docs impact
none: no verb, flag or output changed; the fixes are inside the guard, StageClock, tidy's test and a timing test
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_guard_exec_vectors -k fires_the_moment` → exit 0 · Ran 1 tests in 0.7s (1 jobs, 8 at a time; slowest: ScriptCache 0s; cpu 0.6 s) / OK [ran] [tree a7e4a09d0b57] [world c30dcdb9a4] (2026-11-16T17:50:17Z)
- (step 2) `python3 plugin/tests/run.py test_hooks -k StageClock` → exit 0 · Ran 11 tests in 3.8s (1 jobs, 8 at a time; slowest: StageClock 3s; cpu 0.9 s) / OK [ran] [tree 8006fc634f0f] [world c30dcdb9a4] (2026-11-16T17:50:43Z)
- (step 3) `python3 plugin/tests/run.py test_cargo_disk -k TheOldSharedFolder` → exit 0 · Ran 10 tests in 1.4s (1 jobs, 8 at a time; slowest: TheOldSharedFolder 1s; cpu 1.1 s) / OK [ran] [tree 86ac9c39c203] [world c30dcdb9a4] (2026-11-16T17:51:09Z)
- (step 5) `python3 plugin/tests/run.py test_run_lend -k test_with_the_switch_off` → exit 0 · Ran 5 tests in 17.4s (3 jobs, 8 at a time; slowest: Scenario 9s, Stream 5s, Gate 0s; cpu 2.4 s; waited 7 s of 17 s wall for a slot (42%), 9 s summed over jobs; left free slots to others: a priority run 2 s of 17 s wall) / OK [ran] [tree 86ac9c39c203] [world c30dcdb9a4] (2026-11-16T17:52:06Z)
- (step 4) `python3 plugin/tests/run.py test_guard_exec_vectors -k ScriptReadSpeed` → exit 0 · Ran 8 tests in 18.8s (1 jobs, 8 at a time; slowest: ScriptReadSpeed 18s; cpu 18.1 s) / OK [ran] [tree 65a9fa997152] [world c30dcdb9a4] (2026-11-16T17:53:01Z)
- (ac 1) `python3 plugin/tests/run.py test_guard_exec_vectors test_hooks test_cargo_disk test_run_lend test_tmp_shared_runs` → exit 0 · run.py: skipped 9 classes green at the same code; FOREMAN_NO_TEST_CACHE=1 runs them / run.py: waiting for a CPU slot, 5 s [ran] [tree 65a9fa997152] [world c30dcdb9a4] (2026-11-16T17:56:04Z)
- (ac 1) `python3 plugin/tests/run.py test_guard_exec_vectors test_hooks test_cargo_disk test_run_lend test_tmp_shared_runs` → exit 0 · Ran 475 tests in 43.2s (207 jobs, 8 at a time; slowest: ScriptReadSpeed 20s, UserPromptSubmit 7s, NoTaskGateMulti.test_at_stop_the_requests_with_evidence_close_when_every_python_start_takes_0_4_s 6s; cpu 149.6 s; waited 37 s of 43 s wall for a slot (85%), 111 s summed over jobs); 172 more green in the cache / OK [ran] [tree 8408e562ea75] [world c30dcdb9a4] (2026-11-16T18:24:21Z)
- `python3 plugin/tests/run.py test_guard_exec_vectors -k fires_the_moment` → ✗ exit 1 · Ran 1 tests in 4.6s (1 jobs, 8 at a time; slowest: ScriptCache 0s; cpu 3.9 s) / FAILED (1 classes: test_guard_exec_vectors.ScriptCache) (start tree + this task's tests) [ran] [tree c3ab794cedbc] [world c30dcdb9a4] (2026-11-16T19:04:53Z)
- `python3 plugin/tests/run.py test_guard_exec_vectors -k fires_the_moment` → exit 0 · Ran 1 tests in 1.3s (1 jobs, 8 at a time; slowest: ScriptCache 0s; cpu 0.9 s) / OK [ran] [tree c3ab794cedbc] [world c30dcdb9a4] (2026-11-16T19:04:53Z)
- (ac 1) `python3 plugin/tests/run.py test_guard_exec_vectors test_hooks test_cargo_disk test_run_lend test_tmp_shared_runs` → exit 0 · Ran 229 tests in 56.0s (147 jobs, 8 at a time; slowest: ScriptReadSpeed 27s, NoTaskGateQueue 8s, SessionStart.test_budget_holds_with_large_queue 7s; cpu 107.2 s; waited 47 s of 56 s wall for a slot (83%), 229 s summed over jobs); 455 more green in the cache / OK [ran] [tree c3ab794cedbc] [world c30dcdb9a4] (2026-11-16T19:05:54Z)
- (audit intent) `self: one reviewer over two rounds; round 2 approved with two LOW nits (script budget env clamp, ScriptReadSpeed bound and bench n/a: captured as T-4824); train 1116f's gate passed with it merged` → the five causes of the red CI run on the 10:05 push are fixed: the guard's script-read timer no longer crashes when it fires before the read starts (macOS), StageClock and its test run without procfs or CLOCK_BOOTTIME, the tidy test follows the lsof fallback (T-4764), and the guard timing test is sized from a measurement on the runner [tree c3ab794cedbc] (2026-11-16T19:05:54Z)
- (audit adversary) `self: one reviewer over two rounds; round 2 approved with two LOW nits (script budget env clamp, ScriptReadSpeed bound and bench n/a: captured as T-4824); train 1116f's gate passed with it merged` → the timer is disarmed the moment each read ends and the old SIGPROF handler is restored in finally, so a late signal cannot land in unrelated code; pre and read are bound before the timer is armed, so an early fire leaves a defined verdict instead of an UnboundLocalError that read as a refusal [tree c3ab794cedbc] (2026-11-16T19:05:54Z)
- (audit edge) `self: one reviewer over two rounds; round 2 approved with two LOW nits (script budget env clamp, ScriptReadSpeed bound and bench n/a: captured as T-4824); train 1116f's gate passed with it merged` → on a slow runner the timing test takes max(120, measured steps) with a 20 s times scale floor rather than a fixed bound; on Linux the clock test deletes CLOCK_BOOTTIME only where it exists; without lsof tidy keeps the folder the test expects kept [tree c3ab794cedbc] (2026-11-16T19:05:54Z)
## Log
- 2026-11-16T17:02:00Z created
- 2026-11-16T17:02:05Z set priority=urgent
- 2026-11-16T17:02:39Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4820.builder.md
- 2026-11-16T17:13:30Z step 3 text: test_cargo_disk.TheOldSharedFolder.test_tidy_lists_it_and_apply_removes_it (test_cargo_disk.py:1489): on macOS (no /proc) the old shared folder was removed though the test expects it kept: decide which is right (does tidy have a non-/proc way to see open files there?) and fix product or test → test_cargo_disk.TheOldSharedFolder.test_tidy_lists_it_and_apply_removes_it (test_cargo_disk.py:1489) fails on macOS CI: the test expects tidy to keep the old shared folder on a host without /proc, but tidy deleted it there; decide which rule is right (does tidy have a non-/proc way to see open files on macOS?) and change tidy's code or the test to match; the builder edits tracked code and tests only and deletes nothing
- 2026-11-16T17:13:37Z step 3 text: test_cargo_disk.TheOldSharedFolder.test_tidy_lists_it_and_apply_removes_it (test_cargo_disk.py:1489) fails on macOS CI: the test expects tidy to keep the old shared folder on a host without /proc, but tidy deleted it there; decide which rule is right (does tidy have a non-/proc way to see open files on macOS?) and change tidy's code or the test to match; the builder edits tracked code and tests only and deletes nothing → test_cargo_disk.TheOldSharedFolder.test_tidy_lists_it_and_apply_removes_it (test_cargo_disk.py:1489) is red on macOS CI: on a host without /proc the test expects tidy --apply to keep the old shared folder and CI shows it did not; decide which rule is right (does tidy have a non-/proc way to see open files on macOS?) and change tidy's code or the test to match (tracked code and tests only)
- 2026-11-16T17:14:16Z step 3 text: test_cargo_disk.TheOldSharedFolder.test_tidy_lists_it_and_apply_removes_it (test_cargo_disk.py:1489) is red on macOS CI: on a host without /proc the test expects tidy --apply to keep the old shared folder and CI shows it did not; decide which rule is right (does tidy have a non-/proc way to see open files on macOS?) and change tidy's code or the test to match (tracked code and tests only) → test_cargo_disk.TheOldSharedFolder, the tidy apply test at test_cargo_disk.py:1489, is red on macOS CI: on a host with no procfs the test expects tidy's apply to keep the old shared folder and CI shows it did not; decide which rule is right (does tidy have another way to see open files on macOS?) and change tidy's code or the test to match (tracked code and tests only)
- 2026-11-16T17:14:16Z step 2 text: test_hooks.StageClock (test_hooks.py:4678, 4713): 'del time.CLOCK_BOOTTIME' fails where the clock does not exist (macOS), and row['start'] is 0.0 on a host without /proc: make the test and, if right, the product honest per platform → test_hooks.StageClock (test_hooks.py:4678, 4713): 'del time.CLOCK_BOOTTIME' fails where the clock does not exist (macOS), and row['start'] is 0.0 on a host with no procfs: make the test and, if right, the product honest per platform
- 2026-11-16T17:48:59Z focused
- 2026-11-16T17:48:59Z predicted from its closes: 60 min, 1 attempt(s)
- 2026-11-16T17:49:01Z paused: focus moved to T-4581
- 2026-11-16T17:49:13Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4820.builder.md
- 2026-11-16T17:49:23Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-a61cd50b69cf94940: its start point is now this checkout's (was 621de368a); work done in the other is not in this diff
- 2026-11-16T17:49:23Z focused
- 2026-11-16T18:00:27Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-16T18:25:49Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-16T19:04:05Z merged worktree-agent-a61cd50b69cf94940 in merge train
- 2026-11-16T19:11:57Z verified: the full suite is green on ce9adb34e
- 2026-11-16T19:11:57Z done
- 2026-11-16T19:12:01Z includes T-4813: FIX:…
- 2026-11-17T08:43:11Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a61cd50b69cf94940
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- decision 2026-11-16: [costly] Parked T-4820 at a one-way, ambiguous step: test_cargo_disk.TheOldSharedFolder.test_tidy_lists_it_and_apply_removes_it (test_cargo_disk.py:…
- T-1249 [FIX M, done, 5 steps] CI macOS (experimental job): tests that assume Linux fail there: /proc/PID/stat reads, /tm — lesson: A failing portability test is often a …
- T-4778 [FIX M, done, 1 steps] CI failed on this branch: run 43792480212 — lesson: a test that feeds a deliberately broken file must assert what the product then does, no…
- T-4758 [FIX M, done, 1 steps] CI failed on this branch: run 43761008515 — lesson: a guard that stops reading must refuse, and a refusal rule needs its cost measured on r…
## Close fields
CHANGELOG: The guard's script budget timer firing at once no longer crashes with an unbound variable, and the StageClock, old-shared-folder and script-read-speed tests no longer assume Linux or a quiet runner (T-4820).
TITLE: FIX: guard timer that fires at once no longer crashes; macOS and slow-runner test assumptions made honest (T-4820)
LESSON: A variable a signal handler reads must be bound before the timer that can fire it is armed; and a test that mocks one platform's rule must be rewritten when the product gains a fallback (tidy's lsof), or it fails on the other platform.
NUMBERS: none: a correctness and test-portability fix, no metric moves
DOCS: none: no behaviour a user reads changed
WHY-NOT-CAUGHT: no Linux test made the timer fire before `pre` was bound (the 1 µs budget tests fire after the kernel's tick), and CI is the only macOS run; the new `setitimer`-patched test fires at once on any host.
## Measurements
CI jobs red on the 10:05 push: 4 of 12 before; the fix's own modules green on Linux in the lane and in train 1116f's gate; macOS waits for the next push's CI
## Why not caught
no Linux test made the timer fire before pre was bound, and CI is the only macOS run
## Lessons
- a signal timer set around a read must be disarmed the moment the read ends, and a platform fallback needs a test that simulates its absence
## Files touched
- plugin/tests/test_guard_exec_vectors.py
- plugin/lib/fmguard.py
- plugin/tests/test_hooks.py
- plugin/tests/test_cargo_disk.py
- plugin/lib/sampo/hooks.py
