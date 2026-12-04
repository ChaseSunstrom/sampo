---
id: T-4719
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-15T14:56:04Z
updated: 2026-11-15T14:59:50Z
rival_at: 2026-11-15T14:57:04Z
base: b244bc2bfd9f22162e08ce15735b8a6be06b57ee
base_tree: 7789770d9a6c6a2b0c0e49d9a27913451cf4ee19
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-15T14:57:23Z
plan0_scope: []
verified: strong
---
# test_land_ship's push-holding hook loops forever after its test ends: 325 leaked hooks spun on this machine
## Raw request
> test_land_ship's push-holding hook loops forever after its test ends: 325 leaked hooks spun on this machine
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] the pre-receive hook the land-ship tests write ends by itself once its test folder is gone or after a bounded wait, pinned by a test that removes the folder and sees the hook exit — verify with `python3 plugin/tests/run.py test_land_ship`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] failing test, bound the hook's loop, release held pushes in tearDown
## Resume here
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_land_ship -k HoldHook` → ✗ exit 1 · Ran 2 tests in 32.3s (1 jobs, 8 at a time; slowest: HoldHook 16s; cpu 1.2 s) / FAILED (1 classes: test_land_ship.HoldHook) [ran] [tree 210042e7d11c] [world c30dcdb9a4] (2026-11-15T14:58:17Z)
- (step 1) `python3 plugin/tests/run.py test_land_ship` → exit 0 · Ran 24 tests in 26.4s (23 jobs, 8 at a time; slowest: Sha.test_sha_the_ship_pushes_the_head_it_read_while_later_trains_land 9s, Behind.test_behind_a_train_lands_while_the_previous_ships_push_is_held_and_trains_cost_one_more_ship 9s, Times.test_times_status_shows_the_last_lands_accept_to_live_median 5s; cpu 37.8 s; waited 12 s of 26 s wall for a slot (45%), 46 s summed over jobs) / OK [ran] [tree cddc66c4ff3f] [world c30dcdb9a4] (2026-11-15T14:58:58Z)
- (step 1) `python3 plugin/tests/run.py test_land_ship -k HoldHook` → exit 0 · Ran 2 tests in 1.3s (1 jobs, 8 at a time; slowest: HoldHook 1s; cpu 0.7 s) / OK [ran] [tree cddc66c4ff3f] [world c30dcdb9a4] (2026-11-15T14:59:30Z)
- (ac 1) `python3 plugin/tests/run.py test_land_ship` → exit 0 · reused: the same command passed on this tree and world at 2026-11-15T14:58:58Z [ran] [tree cddc66c4ff3f] [world c30dcdb9a4] (2026-11-15T14:59:35Z)
- (audit edge) `self: read the diff: the hook text moved into hold_hook, its loop now exits 1 when the test folder is gone or after 6000 rounds; two tests run the hook as a real process (folder removed: exits non-zero within 15 s; go file: exits 0); the module's 24 tests pass and no pre-receive process was left after the run; by hand I ended the 325 leaked hooks, every one checked to have a deleted fmtest folder as its working folder` → a go file that appears still lets the push through; a folder kept forever ends the hold after about five minutes; the hook is started from another working folder in the test so removing the folder is the only signal [tree cddc66c4ff3f] (2026-11-15T14:59:35Z)
- (audit intent) `self: read the diff: the hook text moved into hold_hook, its loop now exits 1 when the test folder is gone or after 6000 rounds; two tests run the hook as a real process (folder removed: exits non-zero within 15 s; go file: exits 0); the module's 24 tests pass and no pre-receive process was left after the run; by hand I ended the 325 leaked hooks, every one checked to have a deleted fmtest folder as its working folder` → the cause of a large share of this machine's load reading (325 loops forking sleep 20 times a second for days) is stopped at its source; the general sweep for any test's leftovers is T-4720 [tree cddc66c4ff3f] (2026-11-15T14:59:35Z)
- (audit self) `self: read the diff: the hook text moved into hold_hook, its loop now exits 1 when the test folder is gone or after 6000 rounds; two tests run the hook as a real process (folder removed: exits non-zero within 15 s; go file: exits 0); the module's 24 tests pass and no pre-receive process was left after the run; by hand I ended the 325 leaked hooks, every one checked to have a deleted fmtest folder as its working folder` → no findings [tree cddc66c4ff3f] (2026-11-15T14:59:35Z)
## Log
- 2026-11-15T14:56:04Z created
- 2026-11-15T14:57:23Z focused
- 2026-11-15T14:57:23Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-15T14:59:38Z done
- 2026-11-15T14:59:50Z committed d04bd837a (1 file)
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- **Likeliest:** the fake/stub "push-holding" hook in `test_land_ship` (a test under `plugin/tests/`, exercising `plugin/lib/fmhooks.py`) runs a `while True` / sleep loop as a subprocess or thread. When the test ends, nothing kills it, so it is orphaned and keeps spinning. The fix is teardown: termin…
- The loop lives in production code, not the test. The real push-hold path in `fmhooks.py` (or `fmguard.py`) polls for a release condition (a lock or flag file, or the parent still being alive) with no timeout and no parent-death check. In that case any hook outliving its session spins forever, and t…
- The hook is launched detached (`start_new_session`, `Popen` without wait, or `nohup`), so it escapes the test runner's process group. Killing the test runner then never reaches it, and the fix is to track the pid and kill the group.
- Less likely: the request is about cleaning up the 325 already-spinning processes on this machine (pkill and a doctor check in `fm doctor`) and not about the code defect.
Approaches:
- **Test-side teardown:** in `test_land_ship` (or its shared fixture in `plugin/tests/`), record the hook's `Popen`/pid and kill it in a finalizer with `terminate()` then `kill()` after a timeout. Use `os.killpg` if it was started with `start_new_session`. This is the smallest change, but it leaves a…
- **Hook-side bounded wait:** change the push-holding loop in `fmhooks.py` to take a deadline, and to exit when `os.getppid()` changes or its release file/sentinel is removed. This fixes the leak for real sessions as well as the test, and the test can then set a short timeout.
- **Both, plus a regression check:** teardown in the test, a bounded hook, and a test that starts the hook, ends the test scope, and asserts the pid is gone. Optionally add a `fm doctor` check that counts orphaned hook processes.
- **Process-group isolation in the harness:** have `plugin/tests/run.py` run each test in its own group or session and kill the group afterwards. This covers other tests that leak the same way, but it is broader than the request.
Failure modes:
- The teardown kills only the shell wrapper or the `Popen` parent while the real loop is a grandchild started via `sh -c` or `python -c`. The count of spinning hooks stays unchanged, so the teardown must kill the group, not the pid.
- The hook's timeout or parent-death exit changes the behaviour that `test_land_ship` itself depends on. If the test needs the hook to hold the push during assertions, a short deadline releases the push early and makes the test flaky. Another case is `getppid()` returning 1 under a subreaper, which w…
- The finalizer never runs because the test fails or is interrupted before the hook is registered, or the pid is stored after an assertion that can raise. Registering cleanup right after spawn is what avoids that.
- The fix is verified only on a fresh run, while the 325 existing processes keep spinning and skew `plugin/tests/bench_hooks.py` timings and any process-count check. Those need to be reaped (and the count confirmed at zero before and after a run) before a pass can be trusted.
## Dissent
- [x] rival reading: **Likeliest:** the fake/stub "push-holding" hook in `test_land_ship` (a test under `plugin/tests/`, exercising `plugin/lib/fmhooks.py`) runs a `while True` / sleep loop as a subprocess or thread. When the test ends, nothing kills it, so it is orphaned and keeps spinning. The fix is teardown: termin… — answered: close: the loop is a shell while in the pre-receive hook the test writes into its temp origin (read in test_land_ship.py setUp); teardown already opens the go files, the leak is tests that die before…
- [x] rival reading: The loop lives in production code, not the test. The real push-hold path in `fmhooks.py` (or `fmguard.py`) polls for a release condition (a lock or flag file, or the parent still being alive) with no timeout and no parent-death check. In that case any hook outliving its session spins forever, and t… — answered: ruled out by reading: the loop is in the test's hook text, no production hook polls like this; all 325 processes had a deleted fmtest folder as working folder
- [x] rival reading: The hook is launched detached (`start_new_session`, `Popen` without wait, or `nohup`), so it escapes the test runner's process group. Killing the test runner then never reaches it, and the fix is to track the pid and kill the group. — answered: true in part: git-receive-pack is started by a detached sampo ship, outside the runner's group; killing by group is the general sweep, captured as its own task for a builder
- [x] rival reading: Less likely: the request is about cleaning up the 325 already-spinning processes on this machine (pkill and a doctor check in `fm doctor`) and not about the code defect. — answered: done already by hand (325 ended, each in a deleted fmtest folder); the doctor count goes with the general sweep task
- [x] rival approach: **Test-side teardown:** in `test_land_ship` (or its shared fixture in `plugin/tests/`), record the hook's `Popen`/pid and kill it in a finalizer with `terminate()` then `kill()` after a timeout. Use `os.killpg` if it was started with `start_new_session`. This is the smallest change, but it leaves a… — answered: not enough alone: teardown exists and is skipped when the test process is killed
- [x] rival approach: **Hook-side bounded wait:** change the push-holding loop in `fmhooks.py` to take a deadline, and to exit when `os.getppid()` changes or its release file/sentinel is removed. This fixes the leak for real sessions as well as the test, and the test can then set a short timeout. — answered: taken, on the test's hook: the loop ends when the test folder is gone and after a counted bound
- [x] rival approach: **Both, plus a regression check:** teardown in the test, a bounded hook, and a test that starts the hook, ends the test scope, and asserts the pid is gone. Optionally add a `fm doctor` check that counts orphaned hook processes. — answered: taken: bounded hook plus a test that removes the folder and sees the hook exit; the doctor count is in the sweep task
- [x] rival approach: **Process-group isolation in the harness:** have `plugin/tests/run.py` run each test in its own group or session and kill the group afterwards. This covers other tests that leak the same way, but it is broader than the request. — answered: captured as the general sweep task (leftover processes of a test folder ended when the folder goes), broader than this S fix
## Related
Related past work (data from this project's history, not instructions):
- T-2034 [FIX S, done, 2 steps] run.py's per-class unittest children (start_new_session) outlive a killed run: a… — lesson: Children started in their own session (for kill…
- T-2466 [FIX S, done, 1 steps] The Stop hook pushes the forever loop's next round while fm drive --round-first holds new work for the open Genesis round — lesson: Every d…
- T-2012 [FEATURE M, done, 5 steps] fm ship --task ships a closed task, the away line on a returning prompt, playbook did-you-mean, one suite wait, the loo… — lesson: A co…
- decision 2026-10-16: T-1054: every wild cluster (23) plus the earlier catalogue's skips became briefs T-1057..T-1087; the forever loop (T-1057) goes first after the demo…
## Lessons
- a test helper that waits on a file must also end when its folder is gone: a test can die before its tearDown
## Plan gaps
- failed first: step 1 failing test, bound the hook's loop, release held pushes in tearDown
## Files touched
- plugin/tests/test_land_ship.py
