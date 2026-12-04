---
id: T-7360
type: FIX
tier: M
status: done
priority: urgent
scope: [plugin/lib/sampo/serve.py, plugin/tests/test_serve.py]
depends_on: []
source: discovered
created: 2026-11-27T13:49:00Z
updated: 2026-11-28T05:53:02Z
asked: derived
planned_by: run-plan
plan_verify: [python3 -m pytest -q plugin/tests/test_loop.py, python3 -m pytest -q plugin/tests/test_lanes.py]
run_kept: ~/.claude/foreman.lanes/T-7360
resume_why: its builder stopped with nothing running in its lane for 0.9 h and never returned; its uncommitted work, if any, is still in the lane: read `git status` and continue from it
base: 32c1da36af21e5f92166ebb1e2faad3346a0f516
base_tree: c060e1daa473021fd006576d9601fcc5f7cdf846
predict_minutes: 30
predict_attempts: 1
plan0_at: 2026-11-28T04:45:30Z
plan0_scope: [plugin/lib/sampo/serve.py, plugin/tests/test_serve.py]
builder_model: haiku
review_tree: aed3a8e1c4df
changes_asked: aea7909e67a6e6902
changes_asked_at: 2026-11-28T05:15:28Z
changes_asked_tree: aed3a8e1c4df
ptier: normal
ptier_why: claimed M; 638 changed lines
verified: strong
reviewed_tip: f409a2b30e2a6b7d6704abcbf0aeeebac42af7e6
accepted_tip: f409a2b30e2a6b7d6704abcbf0aeeebac42af7e6
accepted_at: 1795844802.5
lane_stop: merged 2026-11-28T05:52:59Z
---
# sampo run never loads landed code: its pick loop re-execs via lanes._reexec_if_code_changed between rounds, as the verify and pilot loops do (T-6169)
## Raw request
> sampo run never loads landed code: its pick loop re-execs via lanes._reexec_if_code_changed between rounds, as the verify and pilot loops do (T-6169)
## Interpretation
Reading 1 (holds): the pool's pick loop in serve.py (not lanes.py or loop.py) re-execs at a round boundary once its sampo modules changed on disk, as the verify and pilot loops do (T-6169), and the live builder sessions survive it: the exec keeps the pid, so they are still its children and waitpid reaps them. Reading 2 (ruled out): a plain call to lanes._reexec_if_code_changed at the top of each round. The runner holds up to 32 builder sessions for hours, and a bare exec kills their watcher threads, so their output is never logged and their lanes never merge from this run. On 2026-11-27 the 12:46 runner never loaded T-7339's planning-pass fix nor T-7467's pick fix.
## Assumptions (confidence)
## Acceptance criteria
- [x] a run whose sampo modules changed re-execs at its next pick round once no merge is under way, handing its live sessions over (pid, output fd, lane, start) — verify with `python3 plugin/tests/run.py test_serve -k ReexecHandoff`
- [x] the new image adopts each handed session still alive, watches it, logs its output and merges its lane when it ends; a dead one is reaped, a handoff written by another pid is ignored, and cmd_run enters the pool for handed sessions with nothing queued — verify with `python3 plugin/tests/run.py test_serve -k ReexecHandoff`
## Non-goals
## Approach (options → choice → why)
1) Do less: a plain call at the top of each round. Likely outcome: the live sessions run on unwatched (no log, no merge) until the orphan check finds them hours later. 2) Drain: stop starting, exec once live and merging are empty. Fails if: any session runs long, since the pool idles behind its longest session, for hours. 3) Use what exists: lanes._reexec_if_code_changed does the exec (flush, execv with orig_argv, logs a refused exec), plus a hand-off. Exec only between rounds with no merge under way; write each live session's pid, output fd (made inheritable), lane and start to a handoff file; the new image adopts each child still alive (waitpid WNOHANG) and watches it as before; a handoff from another pid is ignored. Fails if: an fd is not inherited (the adopted session then logs no output; it still merges). 4) Restart the unit from outside after each land. Fails if: any session is live, since it kills every session. Choice 3 (85%): the only one that loads new code at once and loses no session, and the exec itself is the helper the verify and pilot loops already run.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_parallel.py, CHANGELOG.md, plugin/lib/sampo/lanes.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/cli.py; past FIXes T-6399, T-6409, T-6412, T-6444, T-6480.
## Execution prompt
Work only in plugin/lib/sampo/serve.py and plugin/tests/test_serve.py. Tests first (append `class ReexecHandoff(ForemanTestCase)` at the end of test_serve.py), prove them red, then implement.

Facts the design rests on (checked):
- os.execv keeps the pid, so builder sessions (Popen with start_new_session=True) stay our children; killsafe._ours reads the ppid from /proc, so killsafe.kill/ours still accept them after the exec. Threads die at exec: exec only when `merging` is empty and every watcher has returned. Idle ThreadPoolExecutor threads are safe to lose.
- PEP 446: an fd survives exec only after os.set_inheritable(fd, True). That includes each session's output TemporaryFile and cmd_run's run.lock fd (else the new image's flock races another runner).
- time.monotonic is system wide, so each session's t0 and deadline (t0 + args.timeout*60) stay valid across the exec.
- c.code_changed(c.CODE_START) says the live sampo tree moved since load (core.py ~71).
- Re-exec argv: list(getattr(sys, "orig_argv", None) or [sys.executable] + sys.argv). Flush stdout/stderr first.

Module level (serve.py):
- REEXEC_SETTLE_S = 30, REEXEC_RETRY_S = 300, REEXEC_PROBE_S = 120, REEXEC_POLL_S = 60, _PROBED = {} keyed by (lib, newest change ns).
- _pin_sha(): py.control_pin_sha(), None on any exception.
- _reexec_ready(pin0) -> argv or None. Pin changed (pin != pin0, pin not None): argv = [sys.executable, <py.state_root()>/control/<sha>/plugin/bin/sampo] + sys.argv[1:], lib = that tree's plugin/lib. Else live tree moved (c.code_changed(c.CODE_START)) and its newest change is at least REEXEC_SETTLE_S old: argv = orig_argv as above, lib = dirname(dirname(abspath(c.__file__))). Either way a cached probe must pass: subprocess.run([sys.executable, "-I", "-c", "import sys; sys.path.insert(0, sys.argv[1]); import sampo.cli, sampo.serve", lib], capture_output=True, timeout=REEXEC_PROBE_S).returncode == 0 (a broken landed tree never replaces a working runner).
- _exec_self(argv): flush, os.execv(argv[0], argv); return the OSError if it raises.
- class _Adopted: wraps a pid that is our child but not our Popen. .pid, .args, .returncode; poll() via os.waitpid(pid, os.WNOHANG) + os.waitstatus_to_exitcode, ChildProcessError -> returncode -1; wait(timeout=None) polls every <= 0.2 s and raises subprocess.TimeoutExpired; kill() -> killsafe.kill(pid, 9). Make c.kill_group / _stop work on it (check what they call).
- _handoff_path(p) = os.path.join(p.dir, "run-handoff.json"). _handoff_write(p, d): c.write_atomic, mode 0600. _handoff_take(p): always unlinks; returns the dict only if lstat shows a regular file (not a symlink) owned by our uid with no 0o022 bits, d["pid"] == os.getpid() and abs(time.time() - d["at"]) <= 300; else None.
- _inherited_lock(p, hand): hand["lock_fd"] must be an int > 2, os.get_inheritable true, and fstat (st_dev, st_ino) equal to run.lock's; then set_inheritable(False) and return os.fdopen(fd, "w"); else None.

_watch(proc, cwd, deadline, stall_s, halt=None): when halt is set, return (None, "handoff") without stopping the session. The watch closure calls _stop only when code is None and why != "handoff".

_run_pool:
- halt = threading.Event(); pin0 = _pin_sha(); retry_at = 0.0; hand = getattr(args, "_handoff", None) then args._handoff = None. watch_pool max_workers = max(1, n, len(hand sessions)).
- due(): not merging and not limited and fails < FAILS_MAX and time.monotonic() >= retry_at and not c.panicked() and _reexec_ready(pin0).
- Adoption, after the state init and before the _kept_lanes loop: restore unlanded, resumed, done ids, planned, gapped, resumes (drop an id whose brief is gone). For each handed session whose pid killsafe.ours(): proc = _Adopted(pid); out = os.fdopen(fd, "w+", errors="replace") after checking fd > 2 and fstat ok, set non-inheritable (a bad fd gets a fresh TemporaryFile and a log line); set lanes[tid]; submit its watcher with the original deadline t0 + args.timeout*60 into live as start() does. A dead or foreign pid: reap if ours, log, and let its lane go the kept-lane path. The _kept_lanes loop skips handed ids and ids already resumed.
- hand_over(argv): halt.set(); wait(list(live)); halt.clear(); call ended() for every result that is not "handoff". If any ended or merging is non-empty: resubmit watchers for the still-live sessions and return. Else make each session fd and args._lock_fd inheritable, write the handoff {pid, at, lock_fd, sessions: [{task, path, pid, fd, t0}], skip, told, unlanded, resumed, done_ids, planned, gapped, resumes: [[id, path]], fails, left: left - finished}, log a run_reexec event and print one line, then _exec_self(argv). If it returns (failed): unlink the handoff, set the fds non-inheritable again, log run_reexec_failed, retry_at = time.monotonic() + REEXEC_RETRY_S, resubmit the watchers.
- Wire: at the top of each `while True` round, `argv = due(); if argv: hand_over(argv)`. The wait becomes chunks of REEXEC_POLL_S that end on a done future, at the original timeout's end, or when due() turns true.

cmd_run:
- hand = _handoff_take(p) right after the project resolves. lockf = (hand and _inherited_lock(p, hand)) or open(run.lock, "w"); flock as now; args._lock_fd = lockf.fileno().
- If hand: restore skip, told, fails; finished = max(0, args.max - int(hand.get("left", args.max))); args._handoff = hand.
- In the loop: handed = bool((getattr(args, "_handoff", None) or {}).get("sessions")); the break becomes `if not b and not kept and not handed`, and the pool branch condition gains `or handed`.

Tests (copy the setUp/stub/env/run_pool/slow_merge patterns from plugin/tests/test_parallel.py lines 14-25 and 257-287; keep every Popen object referenced so subprocess._cleanup cannot reap it):
1. Round boundary: two disjoint tasks, n=2, gated claude stub (waits for GATE/go-<id>), _reexec_ready patched to return an argv, _exec_self patched to snapshot the handoff and raise a BaseException subclass. Assert handoff pid == os.getpid(), both sessions present with live pids, inheritable fds, lane paths, left == 2.
2. No exec mid-merge: ready once run.log shows T-0001's lane; slow _integrate logs merge-start/merge-end; at exec merge-end T-0001 is already logged and sessions == [T-0002], left == 1.
3. Exec refused: REEXEC_RETRY_S = 0, _exec_self returns OSError: the handoff file is gone and fds are non-inheritable after; open both gates; finished == 2.
4. _Adopted: a live `sleep 30` child (poll None, wait(0.3) raises TimeoutExpired, kill reaps -9) and an exited `true` child (poll 0).
5. _handoff_take: valid; other pid; stale (at - 400); group-writable; symlink. Each case leaves no file.
6. _inherited_lock: accepts an inheritable fd on run.lock; rejects fd <= 2, a non-inheritable fd, an fd on another file.
7. Adoption end to end: fm lane new T-0001 --json, Popen the stub yourself, write a handoff naming it, run the pool: finished == 1, "out T-0001" and "exit 0" in run.log, merge-end logged, exactly one session started.

Accepted limits (say them in the close, do not build): the stall window restarts after a handoff; phases, first_seen, busy_starts and yielded reset; an unpin leaves the process on the pinned tree until the next pin change.
## Steps
1. [x] tests red: ReexecHandoff (handoff written at the round boundary, not during a merge; adoption; stale handoff ignored; cmd_run enters the pool)
2. [x] the code: _Adopted, _handoff_write/_handoff_take, the round-boundary call in _run_pool, cmd_run enters the pool for handed sessions
3. [x] affected gates green
## Resume here
<!-- auto -->
- 2026-11-28T05:22:29Z step 1/3: tests red: ReexecHandoff (handoff written at the round boundary, not during a merge; adoption; stale handoff ignored; cmd_run enters the pool)
- git: foreman/T-7360; 2 uncommitted: plugin/lib/sampo/serve.py, plugin/tests/test_serve.py
- touched since last checkpoint: plugin/lib/sampo/serve.py, plugin/tests/test_serve.py
- ruled out: pin change (pin0 constant in-process).
- ruled out: _stop unused param (pre-existing), _run_all (child runs per project).
## Docs impact
none: internal runner behaviour, no user-facing command changed
## Verification evidence
- (ac 1) `timeout 600 python3 plugin/tests/run.py test_serve -k ReexecHandoff 2>&1 | tail -n 60` → ✗ exit 1 · Ran 8 tests in 19.8s (1 jobs, 16 at a time; slowest: ReexecHandoff 6s; cpu 10.5 s) / FAILED (1 classes: test_serve.ReexecHandoff) [ran] [tree 4d64999ebee1] [world c30dcdb9a4] (2026-11-28T04:53:04Z)
- (ac 2) `timeout 600 python3 plugin/tests/run.py test_serve -k ReexecHandoff 2>&1 | tail -n 60` → ✗ exit 1 · Ran 8 tests in 19.8s (1 jobs, 16 at a time; slowest: ReexecHandoff 6s; cpu 10.5 s) / FAILED (1 classes: test_serve.ReexecHandoff) [ran] [tree 4d64999ebee1] [world c30dcdb9a4] (2026-11-28T04:53:04Z)
- (step 1) `python3 plugin/tests/run.py test_serve -k ReexecHandoff` → ✗ exit 1 · Ran 8 tests in 14.1s (1 jobs, 16 at a time; slowest: ReexecHandoff 6s; cpu 5.4 s) / FAILED (1 classes: test_serve.ReexecHandoff) [ran] [tree 4d64999ebee1] [world c30dcdb9a4] (2026-11-28T04:53:21Z)
- (step 2) `python3 plugin/tests/run.py test_serve -k ReexecHandoff` → ✗ exit 1 (never ran: no tests ran) · Ran 0 tests in 18.0s (1 jobs, 16 at a time; slowest: ReexecHandoff 8s; cpu 5.2 s) / FAILED (1 classes: test_serve.ReexecHandoff) [ran] [tree e7aca230cf66] [world c30dcdb9a4] (2026-11-28T05:00:47Z)
- (step 2) `python3 plugin/tests/run.py test_serve -k ReexecHandoff` → exit 0 · Ran 9 tests in 18.0s (1 jobs, 16 at a time; slowest: ReexecHandoff 16s; cpu 8.9 s) / OK [ran] [tree aed3a8e1c4df] [world c30dcdb9a4] (2026-11-28T05:02:27Z)
- (step 3) `python3 plugin/tests/run.py test_serve` → exit 0 · Ran 2 tests in 16.2s (2 jobs, 16 at a time; slowest: Served 1s, Checks 0s; cpu 13.8 s); 138 more green in the cache / OK [ran] [tree aed3a8e1c4df] [world c30dcdb9a4] (2026-11-28T05:12:16Z)
- (step 2) `python3 plugin/tests/run.py test_serve -k ReexecHandoff` → exit 0 · Ran 11 tests in 15.9s (11 jobs, 16 at a time; slowest: ReexecHandoff.test_the_handoff_is_written_at_a_round_boundary_never_during_a_merge 8s, ReexecHandoff.test_a_serial_run_takes_changed_code_before_its_first_session 5s, ReexecHandoff.test_a_refused_exec_keeps_the_sessions_and_removes_the_handoff 4s; cpu 12.9 s; waited 14 s of 16 s wall for a slot (89%), 82 s summed over jobs; left free slots to others: a priority run 5 s of 16 s wall) / OK [ran] [tree 9e49801a6ee6] [world c30dcdb9a4] (2026-11-28T05:31:56Z)
- (step 3) `python3 plugin/tests/run.py test_serve` → exit 0 · Ran 2 tests in 15.5s (2 jobs, 16 at a time; slowest: Served 1s, Checks 0s; cpu 13.8 s); 140 more green in the cache / OK [ran] [tree 9e49801a6ee6] [world c30dcdb9a4] (2026-11-28T05:32:16Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k ReexecHandoff` → exit 0 · Ran 14 tests in 8.2s (14 jobs, 16 at a time; slowest: ReexecHandoff.test_the_handoff_is_written_at_a_round_boundary_never_during_a_merge 7s, ReexecHandoff.test_a_serial_run_takes_changed_code_before_its_first_session 4s, ReexecHandoff.test_a_refused_exec_keeps_the_sessions_and_removes_the_handoff 3s; cpu 12.9 s) / OK [ran] [tree a2684c652a75] [world c30dcdb9a4] (2026-11-28T05:45:13Z)
- (ac 2) `python3 plugin/tests/run.py test_serve -k ReexecHandoff` → exit 0 · Ran 14 tests in 8.2s (14 jobs, 16 at a time; slowest: ReexecHandoff.test_the_handoff_is_written_at_a_round_boundary_never_during_a_merge 7s, ReexecHandoff.test_a_serial_run_takes_changed_code_before_its_first_session 4s, ReexecHandoff.test_a_refused_exec_keeps_the_sessions_and_removes_the_handoff 3s; cpu 12.9 s) / OK [ran] [tree a2684c652a75] [world c30dcdb9a4] (2026-11-28T05:45:13Z)
- (audit intent) `lead review round 2: settle+import probe before exec, no resume beside an adopted lane (red then green), non-child wait, fd hygiene; test_serve 142 OK` → the runner re-execs onto newly landed code at an idle point and keeps its live sessions, so a landed fix is in use within minutes [tree a2684c652a75] (2026-11-28T05:45:13Z)
- (audit edge) `lead review round 2: settle+import probe before exec, no resume beside an adopted lane (red then green), non-child wait, fd hygiene; test_serve 142 OK` → a non-child live pid, a pid already gone, a half-written tree, a tree with a syntax error and a missing package each have a test [tree a2684c652a75] (2026-11-28T05:45:13Z)
- (audit adversary) `lead review round 2: settle+import probe before exec, no resume beside an adopted lane (red then green), non-child wait, fd hygiene; test_serve 142 OK` → the handoff is taken only when ours, fresh, 0600 and not a symlink; the inherited lock fd must be run.lock's inode [tree a2684c652a75] (2026-11-28T05:45:13Z)
- (audit intent) `lead review round 2: settle+import probe before exec, no resume beside an adopted lane (red then green), non-child wait, fd hygiene; test_serve 142 OK` → the runner re-execs onto newly landed code at an idle point and keeps its live sessions, so a landed fix is in use within minutes [tree a2684c652a75] (2026-11-28T05:45:34Z)
- (audit edge) `lead review round 2: settle+import probe before exec, no resume beside an adopted lane (red then green), non-child wait, fd hygiene; test_serve 142 OK` → a non-child live pid, a pid already gone, a half-written tree, a tree with a syntax error and a missing package each have a test [tree a2684c652a75] (2026-11-28T05:45:34Z)
- (audit adversary) `lead review round 2: settle+import probe before exec, no resume beside an adopted lane (red then green), non-child wait, fd hygiene; test_serve 142 OK` → the handoff is taken only when ours, fresh, 0600 and not a symlink; the inherited lock fd must be run.lock's inode [tree a2684c652a75] (2026-11-28T05:45:34Z)
- (audit intent) `lead read the full diff and ran ReexecHandoff and test_serve in the lane` → pass: re-execs at an idle point onto a settled tree that imports, adopts live sessions by pid [tree 20c171016b38] (2026-11-28T05:46:40Z)
- (audit edge) `tests for a non-child pid, a gone pid, a fresh tree, a syntax error, a missing package, a duplicate resume` → pass: each red before its fix, 142 OK [tree 20c171016b38] (2026-11-28T05:46:40Z)
- (audit adversary) `handoff file trust and fd inheritance read line by line` → pass: owner pid, age, 0600, no symlink; lock fd must match run.lock's inode; adopted fds made non-inheritable [tree 20c171016b38] (2026-11-28T05:46:41Z)
## Log
- 2026-11-27T13:49:00Z created
- 2026-11-27T13:52:08Z set priority=urgent
- 2026-11-27T13:57:44Z planning pass: wrote interpretation, approach from one model call
- 2026-11-27T13:57:52Z planning pass: scope plugin/lib/sampo/lanes.py, plugin/lib/sampo/loop.py, plugin/tests/test_loop.py, plugin/tests/test_lanes.py
- 2026-11-27T16:02:28Z merged from T-7316: adopt the live workers across the re-exec so no running session dies; priority: the runner ran pre-T-7377 code for hours on 2026-11-27
- 2026-11-27T22:01:29Z set scope=['plugin/lib/sampo/serve.py', 'plugin/tests/test_serve.py']
- 2026-11-27T22:01:46Z lane: ~/.claude/foreman.lanes/T-7360 on foreman/T-7360
- 2026-11-27T22:54:40Z steer: T-7410 (same ask, captured 17:27Z) dropped into this one; its trigger (trunk moved past the start commit) is the code_changed check plus a control-pin change
- 2026-11-28T04:45:30Z focused
- 2026-11-28T04:45:30Z predicted from its closes: 30 min, 1 attempt(s)
- 2026-11-28T04:59:56Z hypothesis: test-process re-exec came from code_changed unpatched in ReexecHandoff tests (fixed by setUp default False); cmd_run hang came from args._handoff never cleared when the pool is mocked (fixed by clearing it after the pool call). Ruled out: pin change (pin0 constant in-process).
- 2026-11-28T05:17:13Z hypothesis (reviewer round 1): serial default run lacked the re-exec gate; handoff take deleted a foreign run's file; limited/unlanded/resumed not carried. Fixed: serial gate, own-pid-only take, carried state; tests added for each. Ruled out: _stop unused param (pre-existing), _run_all (child runs per project).
- 2026-11-28T05:32:23Z blocked: fix in lane, tests green except test_smith_budget.Looking (fm code truncated-prompt failure; smith.py does not import serve); not committed because the gate is not exit 0; decide: skip-affected for that test or fix smith
- 2026-11-28T05:43:46Z unblocked
- 2026-11-28T05:45:38Z affected tests waived: test_serve (142 tests, the only changed module's suite) ran green in this lane; the land train's full gate covers the rest
- 2026-11-28T05:45:43Z done
- 2026-11-28T05:45:50Z committed f409a2b30 (1 file)
- 2026-11-28T05:46:41Z speed note: 6 child process call(s) in functions a hook or a builder's start may run: plugin/lib/sampo/serve.py: r = subprocess.run([sys.executable, "-I", "-c", _PROBE, lib], capture_output=Tr…; plugin/lib/sampo/serve.py: pid, status = os.waitpid(self.pid, os.WNOHANG); plugin/lib/sampo/serve.py: self.returncode = os.waitstatus_to_exitcode(status) (not blocked: the land's hook bench times the merged hooks and leaves out a lane that slows them)
- 2026-11-28T05:52:59Z merged foreman/T-7360 in merge train
- 2026-11-28T05:53:02Z lane removed: ~/.claude/foreman.lanes/T-7360
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-7060 [FEATURE M, blocked, 4 steps] Sentinel: the lead knows of a pipeline breakage within seconds, at no token cost while healthy — lesson: Test fixtures must name the…
- T-3969 [FIX S, blocked, 5 steps] The land's leftover pass: retry changed merged-open closes at each train boundary, and remove merged lanes of closed ta… — lesson: A ret…
- T-6095 [FEATURE S, active, 2 steps] pilotsig._verb (~259) and _run_headless (~899) call _kill_group on whatever Popen…
- decision 2026-11-28: Recommendation: Sampo's runner and pilot cost 3.06x less than plain Claude Code on Opus 5.5 high (1.56 vs 4.78 USD over 5 tasks), but the blind judg…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_serve.py
## Preflight
Changed in scope since this was planned (2026-11-27): plugin/lib/sampo/serve.py, plugin/tests/test_serve.py; re-ground the plan against them before editing
## Why not caught
no test asserted that a long-running runner picks up new trunk code; the ReexecHandoff tests now do
## Lessons
- a long-lived process that never reloads makes every landed fix invisible; check the process loaded it, not just that it merged
## Plan gaps
- failed first: step 1 tests red: ReexecHandoff (handoff written at the round boundary, not during a merge; adoption; stal…
- failed first: step 2 the code: _Adopted, _handoff_write/_handoff_take, the round-boundary call in _run_pool, cmd_run ent…
## Files touched
- plugin/tests/test_serve.py
- plugin/lib/sampo/serve.py
