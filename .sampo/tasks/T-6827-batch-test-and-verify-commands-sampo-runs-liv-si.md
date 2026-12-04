---
id: T-6827
type: FIX
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/claims.py, plugin/lib/sampo/killsafe.py, plugin/lib/sampo/lanes.py, plugin/tests/run.py, plugin/tests/test_run_isolation.py, plugin/lib/sampo/core.py, plugin/tests/test_killguard.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/lib.py, plugin/lib/sampo/doctor.py, plugin/lib/sampo/bus.py, plugin/lib/sampo/cpu.py, plugin/lib/sampo/ambient.py, plugin/tests/test_ship_waits_for_ship.py]
depends_on: [T-5900]
source: discovered
created: 2026-11-26T01:51:40Z
updated: 2026-11-30T03:59:50Z
asked: derived
batch: [T-5901, T-5914]
planned_by: run-plan
plan_verify: [python3 plugin/tests/run.py test_ship_waits_for_ship -k Liveness, python3 plugin/tests/run.py test_lane_stale_lock]
lane_branch: foreman/T-6827
base: 6f55c5dc8d03391ed7d3937f493c0e0f3f4c31e9
base_tree: 40241e8bdea4b167c66d385514260ba4efbcd962
predict_minutes: 25
predict_attempts: 1
plan0_at: 2026-11-30T01:32:12Z
plan0_scope: [plugin/lib/sampo/claims.py, plugin/lib/sampo/killsafe.py, plugin/lib/sampo/lanes.py]
builder_model: haiku
review_tree: f6ede16de6f9
changes_asked: lane-pilot
changes_asked_at: 2026-11-30T03:45:10Z
changes_asked_tree: f6ede16de6f9
recoveries: [run_unfinished@2026-11-30T02:32:21Z]
ptier: risky
ptier_why: sensitive: plugin/tests/test_killguard.py; hook, guard, schema or migration path: plugin/tests/test_killguard.py
verified: strong
unproven: [docs]
builder_returned: 2026-11-30T03:01:24Z
returned_tip: 3c636d423d279c21017416295edfd015653f75b5
pilot_tip: bb4ff3340ad67783b0e80032a1a074876c897e36
pilot_inputs: 39dcc2ccfd910bcab5aa0fc8befdd8d640a69d20a1d3f42fb446dbdc0497d5e0
pilot_code: c192014a5c17
pilot_ok: []
pilot_outcome: exception
pilot_reason: changes needed: intent, adversary, edge, operator, maintainer after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
pilot_for: 2026-11-30T03:01:24Z
pilot_done_for: 2026-11-30T03:01:24Z
pilot_done_tip: bb4ff3340ad67783b0e80032a1a074876c897e36
pilot_done_at: 2026-11-30T03:45:21Z
pilot_exc_tip: bb4ff3340ad67783b0e80032a1a074876c897e36
pilot_exc_tries: 1
pilot_exc_code: c192014a5c17
pilot_exc_at: 2026-11-30T03:45:21Z
pilot_kind: resolve
pilot_started: 1796010666
resolves: [changes_asked@2026-11-30T03:51:07Z, changes_asked@2026-11-30T03:52:00Z]
resolve_causes: [no-commit, no-commit]
resolve_reported: cap
---
# Batch: Test and verify commands Sampo runs liv…; Signal-0 liveness checks never read pid…
## Raw request
> T-5901: Test and verify commands Sampo runs live in their own user+pid namespace, so no test, stub or bug can signal the user's session (kill -1, pkill, killpg)
> T-5914: Signal-0 liveness checks never read pid 0 or -1 as alive (int(x or 0) -> kill(0,0) succeeds): ten sites judge a missing pid a live holder
## Interpretation
Reading 1: do T-5901, T-5914 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6827. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-5901: run.py test workers run inside unshare --user --pid --fork --map-current-user --mount-proc when the kernel allows it; a test that calls os.kill(-1, 0) inside sees ESRCH, and a sentinel process outside survives a kill(-1, SIGKILL) from a test — verify with `python3 plugin/tests/run.py test_run_isolation`
- [x] T-5901: verify commands Sampo runs for any repo (sampo check gates, task evidence --run, train gate runs) get the same namespace, with a one-line note and the old behaviour where namespaces are unavailable — verify with `python3 plugin/tests/run.py test_run_isolation`
- [x] T-5901: Sampo verbs that read live pids of the real state (leases, the land, locks) never run inside the namespace, so a pid outside is never judged dead; a test proves a lease holder outside is still seen alive — verify with `python3 plugin/tests/run.py test_run_isolation`
- [x] T-5914: killsafe.alive(pid) is False for a non-int, 0, 1 or negative pid and True only for a live plain pid; lanes.py:6212, core.py:3244, hooks.py:7362/7981, cli.py:12725, lib.py:829, doctor.py:3139, bus.py:189, cpu.py:415 and ambient.py:55 use it — verify with `python3 plugin/tests/run.py test_killguard -k Alive`
## Non-goals
## Approach (options → choice → why)
1. use what exists: the run.py worker launch and the existing killsafe module; fails if: unprivileged user namespaces are disabled on this hardened kernel, so the wrap falls back and the sentinel test cannot prove isolation. 2. do less: wrap only the run.py test workers and leave the verify runners and the ten signal-0 sites alone; likely outcome: criteria 2 and 4 stay red. 3. full: probe once per boot, wrap test workers and verify runners with the same fallback, keep the real-state verbs outside the namespace, and route the ten signal-0 sites through killsafe.alive; likely outcome: the widest change, but each criterion is met. Choice 3 (60%): the batch reading holds and each piece is separately testable, and the probe-and-fallback keeps hosts without namespaces working.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_lanes.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/train.py, plugin/lib/sampo/core.py, plugin/tests/test_recover.py; past FIXes T-5471, T-5472, T-5475, T-5906, T-6332.
## Execution prompt
## Steps
1. [x] T-5901: Probe once per boot (cached) whether unshare --user --pid works; wrap run.py's worker launch in it; test with an outside sentinel process
2. [x] T-5901: Wrap the verify-command runner(s) for gates, evidence and train runs the same way; keep exit codes, output and timeouts unchanged; note the fallback
3. [x] T-5901: Audit which wrapped commands call sampo verbs on real state and keep those outside (or pass through); test a lease holder outside stays alive
4. [x] T-5914: Add killsafe.alive; route the ten signal-0 sites through it; extend the shape test to signal-0 calls
## Resume here
<!-- auto -->
- 2026-11-30T02:26:49Z steps 4/4 done
- git: foreman/T-6827; 15 uncommitted: plugin/lib/sampo/bus.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, plugin/lib/sampo/cpu.py, plugin/lib/sampo/doctor.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/ideas.py, plugin/lib/sampo/killsafe.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/lib.py
## Docs impact
MASTER.md fmkillsafe entry (T-5901, T-5914: alive, exited, pidns_argv; verify commands namespaced)
## Verification evidence
- (ac 1) `timeout 300 python3 plugin/tests/run.py test_run_isolation 2>&1 | tail -30` → ✗ exit 1 · Ran 5 tests in 18.9s (2 jobs, 7 at a time; slowest: TheNamespace 0s, TheProbe 0s; cpu 12.4 s) / FAILED (1 classes: test_run_isolation.TheNamespace) [ran] [tree 160594e7b8f4] [world c30dcdb9a4] (2026-11-30T01:34:13Z)
- (ac 2) `timeout 300 python3 plugin/tests/run.py test_run_isolation 2>&1 | tail -30` → ✗ exit 1 · Ran 5 tests in 18.9s (2 jobs, 7 at a time; slowest: TheNamespace 0s, TheProbe 0s; cpu 12.4 s) / FAILED (1 classes: test_run_isolation.TheNamespace) [ran] [tree 160594e7b8f4] [world c30dcdb9a4] (2026-11-30T01:34:13Z)
- (ac 3) `timeout 300 python3 plugin/tests/run.py test_run_isolation 2>&1 | tail -30` → ✗ exit 1 · Ran 5 tests in 18.9s (2 jobs, 7 at a time; slowest: TheNamespace 0s, TheProbe 0s; cpu 12.4 s) / FAILED (1 classes: test_run_isolation.TheNamespace) [ran] [tree 160594e7b8f4] [world c30dcdb9a4] (2026-11-30T01:34:13Z)
- (ac 1) `timeout 300 python3 plugin/tests/run.py test_run_isolation 2>&1 | grep -B3 -A12 "^FAIL\|^ERROR" | head -40` → ✗ exit 1 · Ran 2 tests in 3.3s (1 jobs, 7 at a time; slowest: TheNamespace 0s; cpu 2.4 s); 3 more green in the cache / FAILED (1 classes: test_run_isolation.TheNamespace) [ran] [tree 5d2bd4c4d344] [world c30dcdb9a4] (2026-11-30T01:34:59Z)
- (ac 2) `timeout 300 python3 plugin/tests/run.py test_run_isolation 2>&1 | grep -B3 -A12 "^FAIL\|^ERROR" | head -40` → ✗ exit 1 · Ran 2 tests in 3.3s (1 jobs, 7 at a time; slowest: TheNamespace 0s; cpu 2.4 s); 3 more green in the cache / FAILED (1 classes: test_run_isolation.TheNamespace) [ran] [tree 5d2bd4c4d344] [world c30dcdb9a4] (2026-11-30T01:34:59Z)
- (ac 3) `timeout 300 python3 plugin/tests/run.py test_run_isolation 2>&1 | grep -B3 -A12 "^FAIL\|^ERROR" | head -40` → ✗ exit 1 · Ran 2 tests in 3.3s (1 jobs, 7 at a time; slowest: TheNamespace 0s; cpu 2.4 s); 3 more green in the cache / FAILED (1 classes: test_run_isolation.TheNamespace) [ran] [tree 5d2bd4c4d344] [world c30dcdb9a4] (2026-11-30T01:34:59Z)
- (step 1) `python3 plugin/tests/run.py test_run_isolation` → exit 0 · Ran 0 tests in 2.4s (0 jobs, 7 at a time; slowest: ; cpu 1.9 s); 6 more green in the cache / OK [ran] [tree 340631d7498c] [world c30dcdb9a4] (2026-11-30T01:36:45Z)
- (ac 1) `python3 plugin/tests/run.py test_run_isolation 2>&1 | tail -40` → ✗ exit 1 · Ran 10 tests in 11.4s (3 jobs, 7 at a time; slowest: TheNamespace 0s, TheExclusions 0s, TheProbe 0s; cpu 8.5 s) / FAILED (1 classes: test_run_isolation.TheExclusions) [ran] [tree 4608adb8fc24] [world c30dcdb9a4] (2026-11-30T01:39:07Z)
- (ac 2) `python3 plugin/tests/run.py test_run_isolation 2>&1 | tail -40` → ✗ exit 1 · Ran 10 tests in 11.4s (3 jobs, 7 at a time; slowest: TheNamespace 0s, TheExclusions 0s, TheProbe 0s; cpu 8.5 s) / FAILED (1 classes: test_run_isolation.TheExclusions) [ran] [tree 4608adb8fc24] [world c30dcdb9a4] (2026-11-30T01:39:07Z)
- (ac 3) `python3 plugin/tests/run.py test_run_isolation 2>&1 | tail -40` → ✗ exit 1 · Ran 10 tests in 11.4s (3 jobs, 7 at a time; slowest: TheNamespace 0s, TheExclusions 0s, TheProbe 0s; cpu 8.5 s) / FAILED (1 classes: test_run_isolation.TheExclusions) [ran] [tree 4608adb8fc24] [world c30dcdb9a4] (2026-11-30T01:39:07Z)
- (ac 1) `python3 plugin/tests/run.py test_run_isolation 2>&1 | tail -15` → exit 0 · Ran 10 tests in 11.1s (3 jobs, 7 at a time; slowest: TheNamespace 0s, TheProbe 0s, TheExclusions 0s; cpu 8.3 s) / OK [ran] [tree 4acb556726c0] [world c30dcdb9a4] (2026-11-30T01:39:29Z)
- (ac 2) `python3 plugin/tests/run.py test_run_isolation 2>&1 | tail -15` → exit 0 · Ran 10 tests in 11.1s (3 jobs, 7 at a time; slowest: TheNamespace 0s, TheProbe 0s, TheExclusions 0s; cpu 8.3 s) / OK [ran] [tree 4acb556726c0] [world c30dcdb9a4] (2026-11-30T01:39:29Z)
- (ac 3) `python3 plugin/tests/run.py test_run_isolation 2>&1 | tail -15` → exit 0 · Ran 10 tests in 11.1s (3 jobs, 7 at a time; slowest: TheNamespace 0s, TheProbe 0s, TheExclusions 0s; cpu 8.3 s) / OK [ran] [tree 4acb556726c0] [world c30dcdb9a4] (2026-11-30T01:39:29Z)
- (step 2) `python3 plugin/tests/run.py test_run_isolation 2>&1 | tail -15` → exit 0 · Ran 10 tests in 11.1s (3 jobs, 7 at a time; slowest: TheNamespace 0s, TheProbe 0s, TheExclusions 0s; cpu 8.3 s) / OK [ran] [tree 4acb556726c0] [world c30dcdb9a4] (2026-11-30T01:39:29Z)
- (ac 1) `python3 plugin/tests/run.py test_run_isolation 2>&1 | tail -30` → ✗ exit 1 · Ran 14 tests in 13.7s (4 jobs, 7 at a time; slowest: TheVerifyRunner 2s, TheNamespace 0s, TheProbe 0s; cpu 8.6 s) / FAILED (1 classes: test_run_isolation.TheNamespace) [ran] [tree 0e4138379ae3] [world c30dcdb9a4] (2026-11-30T01:39:54Z)
- (ac 2) `python3 plugin/tests/run.py test_run_isolation 2>&1 | tail -30` → ✗ exit 1 · Ran 14 tests in 13.7s (4 jobs, 7 at a time; slowest: TheVerifyRunner 2s, TheNamespace 0s, TheProbe 0s; cpu 8.6 s) / FAILED (1 classes: test_run_isolation.TheNamespace) [ran] [tree 0e4138379ae3] [world c30dcdb9a4] (2026-11-30T01:39:54Z)
- (ac 3) `python3 plugin/tests/run.py test_run_isolation 2>&1 | tail -30` → ✗ exit 1 · Ran 14 tests in 13.7s (4 jobs, 7 at a time; slowest: TheVerifyRunner 2s, TheNamespace 0s, TheProbe 0s; cpu 8.6 s) / FAILED (1 classes: test_run_isolation.TheNamespace) [ran] [tree 0e4138379ae3] [world c30dcdb9a4] (2026-11-30T01:39:54Z)
- (ac 1) `python3 plugin/tests/run.py test_run_isolation 2>&1 | tail -30` → exit 0 · Ran 14 tests in 17.8s (4 jobs, 7 at a time; slowest: TheVerifyRunner 2s, TheNamespace 0s, TheExclusions 0s; cpu 8.9 s) / OK [ran] [tree 3426bab9bcad] [world c30dcdb9a4] (2026-11-30T01:40:19Z)
- (ac 2) `python3 plugin/tests/run.py test_run_isolation 2>&1 | tail -30` → exit 0 · Ran 14 tests in 17.8s (4 jobs, 7 at a time; slowest: TheVerifyRunner 2s, TheNamespace 0s, TheExclusions 0s; cpu 8.9 s) / OK [ran] [tree 3426bab9bcad] [world c30dcdb9a4] (2026-11-30T01:40:19Z)
- (ac 3) `python3 plugin/tests/run.py test_run_isolation 2>&1 | tail -30` → exit 0 · Ran 14 tests in 17.8s (4 jobs, 7 at a time; slowest: TheVerifyRunner 2s, TheNamespace 0s, TheExclusions 0s; cpu 8.9 s) / OK [ran] [tree 3426bab9bcad] [world c30dcdb9a4] (2026-11-30T01:40:19Z)
- (step 3) `python3 plugin/tests/run.py test_run_isolation 2>&1 | tail -30` → exit 0 · Ran 14 tests in 17.8s (4 jobs, 7 at a time; slowest: TheVerifyRunner 2s, TheNamespace 0s, TheExclusions 0s; cpu 8.9 s) / OK [ran] [tree 3426bab9bcad] [world c30dcdb9a4] (2026-11-30T01:40:19Z)
- (step 2) `python3 plugin/tests/run.py test_run_isolation` → exit 0 · Ran 14 tests in 18.6s (4 jobs, 7 at a time; slowest: TheVerifyRunner 2s, TheNamespace 0s, TheProbe 0s; cpu 9.2 s) / OK [ran] [tree 1ccf69b728b5] [world c30dcdb9a4] (2026-11-30T01:40:44Z)
- (ac 1) `python3 plugin/tests/run.py test_run_isolation 2>&1 | tail -6` → exit 0 · Ran 15 tests in 14.0s (4 jobs, 7 at a time; slowest: TheVerifyRunner 2s, TheNamespace 0s, TheProbe 0s; cpu 8.8 s) / OK [ran] [tree 63df8b912f89] [world c30dcdb9a4] (2026-11-30T01:41:09Z)
- (ac 2) `python3 plugin/tests/run.py test_run_isolation 2>&1 | tail -6` → exit 0 · Ran 15 tests in 14.0s (4 jobs, 7 at a time; slowest: TheVerifyRunner 2s, TheNamespace 0s, TheProbe 0s; cpu 8.8 s) / OK [ran] [tree 63df8b912f89] [world c30dcdb9a4] (2026-11-30T01:41:09Z)
- (ac 3) `python3 plugin/tests/run.py test_run_isolation 2>&1 | tail -6` → exit 0 · Ran 15 tests in 14.0s (4 jobs, 7 at a time; slowest: TheVerifyRunner 2s, TheNamespace 0s, TheProbe 0s; cpu 8.8 s) / OK [ran] [tree 63df8b912f89] [world c30dcdb9a4] (2026-11-30T01:41:09Z)
- (step 4) `python3 plugin/tests/run.py test_run_isolation 2>&1 | tail -6` → exit 0 · Ran 15 tests in 14.0s (4 jobs, 7 at a time; slowest: TheVerifyRunner 2s, TheNamespace 0s, TheProbe 0s; cpu 8.8 s) / OK [ran] [tree 63df8b912f89] [world c30dcdb9a4] (2026-11-30T01:41:09Z)
- (step 3) `python3 plugin/tests/run.py test_run_isolation` → exit 0 · Ran 0 tests in 3.8s (0 jobs, 7 at a time; slowest: ; cpu 2.5 s); 15 more green in the cache / OK [ran] [tree 63df8b912f89] [world c30dcdb9a4] (2026-11-30T01:41:15Z)
- (ac 4) `python3 plugin/tests/run.py test_killguard -k Alive 2>&1 | tail -15` → exit 0 · Ran 4 tests in 1.8s (1 jobs, 7 at a time; slowest: TheAlive 0s; cpu 1.2 s) / OK [ran] [tree 206828b5ed98] [world c30dcdb9a4] (2026-11-30T01:42:07Z)
- (step 4) `python3 plugin/tests/run.py test_killguard -k Alive` → exit 0 · Ran 4 tests in 2.1s (1 jobs, 7 at a time; slowest: TheAlive 0s; cpu 1.2 s) / OK [ran] [tree ef0c282d5a4d] [world c30dcdb9a4] (2026-11-30T01:46:41Z)
- (step 1) `python3 plugin/tests/run.py test_run_isolation` → exit 0 · Ran 15 tests in 12.0s (4 jobs, 16 at a time; slowest: TheVerifyRunner 2s, TheNamespace 0s, TheExclusions 0s; cpu 9.3 s) / OK [ran] [tree df7a9024590c] [world c30dcdb9a4] (2026-11-30T02:13:25Z)
- (step 2) `python3 plugin/tests/run.py test_run_isolation` → exit 0 · Ran 0 tests in 3.1s (0 jobs, 16 at a time; slowest: ; cpu 2.7 s); 15 more green in the cache / OK [ran] [tree df7a9024590c] [world c30dcdb9a4] (2026-11-30T02:13:32Z)
- (step 3) `python3 plugin/tests/run.py test_run_isolation` → exit 0 · Ran 0 tests in 3.3s (0 jobs, 16 at a time; slowest: ; cpu 2.8 s); 15 more green in the cache / OK [ran] [tree df7a9024590c] [world c30dcdb9a4] (2026-11-30T02:13:36Z)
- (step 4) `python3 plugin/tests/run.py test_killguard -k Alive` → exit 0 · Ran 4 tests in 1.4s (1 jobs, 16 at a time; slowest: TheAlive 0s; cpu 1.2 s) / OK [ran] [tree df7a9024590c] [world c30dcdb9a4] (2026-11-30T02:13:38Z)
- (ac 1) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_run_isolation 2>&1 | grep -E "^(OK|FAILED|Ran |FAIL:|ERROR:)|AssertionError" | head -12` → exit 0 · Ran 18 tests in 3.9s (5 jobs, 16 at a time; slowest: TheVerifyRunner 2s, TheNamespace 0s, TheVerbNames 0s; cpu 1.9 s) / OK [ran] [tree 6b6824596c1c] [world c30dcdb9a4] (2026-11-30T02:18:47Z)
- (ac 2) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_run_isolation 2>&1 | grep -E "^(OK|FAILED|Ran |FAIL:|ERROR:)|AssertionError" | head -12` → exit 0 · Ran 18 tests in 3.9s (5 jobs, 16 at a time; slowest: TheVerifyRunner 2s, TheNamespace 0s, TheVerbNames 0s; cpu 1.9 s) / OK [ran] [tree 6b6824596c1c] [world c30dcdb9a4] (2026-11-30T02:18:47Z)
- (ac 3) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_run_isolation 2>&1 | grep -E "^(OK|FAILED|Ran |FAIL:|ERROR:)|AssertionError" | head -12` → exit 0 · Ran 18 tests in 3.9s (5 jobs, 16 at a time; slowest: TheVerifyRunner 2s, TheNamespace 0s, TheVerbNames 0s; cpu 1.9 s) / OK [ran] [tree 6b6824596c1c] [world c30dcdb9a4] (2026-11-30T02:18:47Z)
- (step 1) `python3 plugin/tests/run.py test_run_isolation` → exit 0 · Ran 18 tests in 13.4s (5 jobs, 16 at a time; slowest: TheVerifyRunner 2s, TheNamespace 0s, TheExclusions 0s; cpu 9.6 s) / OK [ran] [tree 6b6824596c1c] [world c30dcdb9a4] (2026-11-30T02:22:07Z)
- (step 2) `python3 plugin/tests/run.py test_run_isolation` → exit 0 · Ran 0 tests in 3.5s (0 jobs, 16 at a time; slowest: ; cpu 2.9 s); 18 more green in the cache / OK [ran] [tree 6b6824596c1c] [world c30dcdb9a4] (2026-11-30T02:22:12Z)
- (step 3) `python3 plugin/tests/run.py test_run_isolation` → exit 0 · Ran 0 tests in 3.5s (0 jobs, 16 at a time; slowest: ; cpu 2.9 s); 18 more green in the cache / OK [ran] [tree 6b6824596c1c] [world c30dcdb9a4] (2026-11-30T02:22:16Z)
- (step 4) `python3 plugin/tests/run.py test_killguard -k Alive` → exit 0 · Ran 4 tests in 1.6s (1 jobs, 16 at a time; slowest: TheAlive 0s; cpu 1.3 s) / OK [ran] [tree 6b6824596c1c] [world c30dcdb9a4] (2026-11-30T02:22:19Z)
- (ac 1) `FOREMAN_NO_TEST_CACHE=1 timeout 300 python3 plugin/tests/run.py test_run_isolation 2>&1 | tail -n 60` → ✗ exit 1 · Ran 21 tests in 22.5s (5 jobs, 16 at a time; slowest: TheProbe 20s, TheVerifyRunner 2s, TheNamespace 0s; cpu 1.8 s) / FAILED (1 classes: test_run_isolation.TheVerbNames) [ran] [tree d9b537e600a2] [world c30dcdb9a4] (2026-11-30T02:29:32Z)
- (ac 2) `FOREMAN_NO_TEST_CACHE=1 timeout 300 python3 plugin/tests/run.py test_run_isolation 2>&1 | tail -n 60` → ✗ exit 1 · Ran 21 tests in 22.5s (5 jobs, 16 at a time; slowest: TheProbe 20s, TheVerifyRunner 2s, TheNamespace 0s; cpu 1.8 s) / FAILED (1 classes: test_run_isolation.TheVerbNames) [ran] [tree d9b537e600a2] [world c30dcdb9a4] (2026-11-30T02:29:32Z)
- (ac 3) `FOREMAN_NO_TEST_CACHE=1 timeout 300 python3 plugin/tests/run.py test_run_isolation 2>&1 | tail -n 60` → ✗ exit 1 · Ran 21 tests in 22.5s (5 jobs, 16 at a time; slowest: TheProbe 20s, TheVerifyRunner 2s, TheNamespace 0s; cpu 1.8 s) / FAILED (1 classes: test_run_isolation.TheVerbNames) [ran] [tree d9b537e600a2] [world c30dcdb9a4] (2026-11-30T02:29:32Z)
- (ac 1) `FOREMAN_NO_TEST_CACHE=1 timeout 300 python3 plugin/tests/run.py test_run_isolation 2>&1 | tail -n 80` → exit 0 · Ran 21 tests in 16.9s (5 jobs, 16 at a time; slowest: TheVerifyRunner 2s, TheNamespace 0s, TheExclusions 0s; cpu 2.0 s; waited 15 s of 17 s wall for a slot (87%), 37 s summed over jobs) / OK [ran] [tree d0a82dc5b5d9] [world c30dcdb9a4] (2026-11-30T02:32:54Z)
- (ac 2) `FOREMAN_NO_TEST_CACHE=1 timeout 300 python3 plugin/tests/run.py test_run_isolation 2>&1 | tail -n 80` → exit 0 · Ran 21 tests in 16.9s (5 jobs, 16 at a time; slowest: TheVerifyRunner 2s, TheNamespace 0s, TheExclusions 0s; cpu 2.0 s; waited 15 s of 17 s wall for a slot (87%), 37 s summed over jobs) / OK [ran] [tree d0a82dc5b5d9] [world c30dcdb9a4] (2026-11-30T02:32:54Z)
- (ac 3) `FOREMAN_NO_TEST_CACHE=1 timeout 300 python3 plugin/tests/run.py test_run_isolation 2>&1 | tail -n 80` → exit 0 · Ran 21 tests in 16.9s (5 jobs, 16 at a time; slowest: TheVerifyRunner 2s, TheNamespace 0s, TheExclusions 0s; cpu 2.0 s; waited 15 s of 17 s wall for a slot (87%), 37 s summed over jobs) / OK [ran] [tree d0a82dc5b5d9] [world c30dcdb9a4] (2026-11-30T02:32:54Z)
- (ac 1) `python3 plugin/tests/run.py test_run_isolation` → exit 0 · Ran 21 tests in 11.6s (5 jobs, 16 at a time; slowest: TheVerifyRunner 2s, TheNamespace 0s, TheExclusions 0s; cpu 9.4 s) / OK [ran] [tree d0a82dc5b5d9] [world c30dcdb9a4] (2026-11-30T02:37:54Z)
- (ac 2) `python3 plugin/tests/run.py test_run_isolation` → exit 0 · Ran 0 tests in 3.3s (0 jobs, 16 at a time; slowest: ; cpu 2.8 s); 21 more green in the cache / OK [ran] [tree d0a82dc5b5d9] [world c30dcdb9a4] (2026-11-30T02:37:58Z)
- (ac 3) `python3 plugin/tests/run.py test_run_isolation` → exit 0 · Ran 0 tests in 3.3s (0 jobs, 16 at a time; slowest: ; cpu 2.8 s); 21 more green in the cache / OK [ran] [tree d0a82dc5b5d9] [world c30dcdb9a4] (2026-11-30T02:38:03Z)
- (ac 4) `python3 plugin/tests/run.py test_killguard -k Alive` → exit 0 · Ran 5 tests in 1.6s (1 jobs, 16 at a time; slowest: TheAlive 0s; cpu 1.2 s) / OK [ran] [tree d0a82dc5b5d9] [world c30dcdb9a4] (2026-11-30T02:38:05Z)
- (ac 1) `python3 plugin/tests/run.py test_run_isolation` → ✗ exit 1 · Ran 0 tests in 8.7s (1 jobs, 16 at a time; slowest: loader._FailedTest 0s; cpu 7.6 s) / FAILED (1 classes: unittest.loader._FailedTest) (start tree + this task's tests) [ran] [tree d0a82dc5b5d9] [world c30dcdb9a4] (2026-11-30T02:38:43Z)
- (ac 1) `python3 plugin/tests/run.py test_run_isolation` → exit 0 · Ran 0 tests in 3.3s (0 jobs, 16 at a time; slowest: ; cpu 2.7 s); 21 more green in the cache / OK [ran] [tree d0a82dc5b5d9] [world c30dcdb9a4] (2026-11-30T02:38:43Z)
- (ac 4) `python3 plugin/tests/run.py test_killguard -k Alive` → ✗ exit 1 · Ran 5 tests in 7.1s (1 jobs, 16 at a time; slowest: TheAlive 0s; cpu 6.5 s) / FAILED (1 classes: test_killguard.TheAlive) (start tree + this task's tests) [ran] [tree d0a82dc5b5d9] [world c30dcdb9a4] (2026-11-30T02:38:57Z)
- (ac 4) `python3 plugin/tests/run.py test_killguard -k Alive` → exit 0 · Ran 5 tests in 1.6s (1 jobs, 16 at a time; slowest: TheAlive 0s; cpu 1.2 s) / OK [ran] [tree d0a82dc5b5d9] [world c30dcdb9a4] (2026-11-30T02:38:57Z)
- (ac 1) `FOREMAN_NO_TEST_CACHE=1 timeout 300 python3 plugin/tests/run.py test_run_isolation 2>&1 | tail -n 25` → exit 0 · Ran 23 tests in 5.2s (7 jobs, 16 at a time; slowest: TheVerifyRunner 2s, TheDeathSignal 0s, TheNamespace 0s; cpu 2.3 s) / OK [ran] [tree f9d6730a9f1d] [world c30dcdb9a4] (2026-11-30T02:42:05Z)
- (ac 2) `FOREMAN_NO_TEST_CACHE=1 timeout 300 python3 plugin/tests/run.py test_run_isolation 2>&1 | tail -n 25` → exit 0 · Ran 23 tests in 5.2s (7 jobs, 16 at a time; slowest: TheVerifyRunner 2s, TheDeathSignal 0s, TheNamespace 0s; cpu 2.3 s) / OK [ran] [tree f9d6730a9f1d] [world c30dcdb9a4] (2026-11-30T02:42:05Z)
- (ac 3) `FOREMAN_NO_TEST_CACHE=1 timeout 300 python3 plugin/tests/run.py test_run_isolation 2>&1 | tail -n 25` → exit 0 · Ran 23 tests in 5.2s (7 jobs, 16 at a time; slowest: TheVerifyRunner 2s, TheDeathSignal 0s, TheNamespace 0s; cpu 2.3 s) / OK [ran] [tree f9d6730a9f1d] [world c30dcdb9a4] (2026-11-30T02:42:05Z)
- (ac 1) `python3 plugin/tests/run.py test_run_isolation` → exit 0 · Ran 23 tests in 19.2s (7 jobs, 16 at a time; slowest: TheVerifyRunner 2s, TheDeathSignal 0s, TheNamespace 0s; cpu 10.3 s; waited 9 s of 19 s wall for a slot (46%), 39 s summed over jobs; left free slots to others: a priority run 1 s of 19 s wall) / OK [ran] [tree f9d6730a9f1d] [world c30dcdb9a4] (2026-11-30T02:46:02Z)
- (ac 2) `python3 plugin/tests/run.py test_run_isolation` → exit 0 · Ran 0 tests in 3.3s (0 jobs, 16 at a time; slowest: ; cpu 2.8 s); 23 more green in the cache / OK [ran] [tree f9d6730a9f1d] [world c30dcdb9a4] (2026-11-30T02:46:06Z)
- (ac 3) `python3 plugin/tests/run.py test_run_isolation` → exit 0 · Ran 0 tests in 3.4s (0 jobs, 16 at a time; slowest: ; cpu 2.8 s); 23 more green in the cache / OK [ran] [tree f9d6730a9f1d] [world c30dcdb9a4] (2026-11-30T02:46:11Z)
- (ac 4) `python3 plugin/tests/run.py test_killguard -k Alive` → exit 0 · Ran 5 tests in 1.6s (1 jobs, 16 at a time; slowest: TheAlive 0s; cpu 1.3 s) / OK [ran] [tree f9d6730a9f1d] [world c30dcdb9a4] (2026-11-30T02:46:14Z)
- (ac 1) `python3 plugin/tests/run.py test_run_isolation` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T02:46:11Z [ran] [tree f9d6730a9f1d] [world c30dcdb9a4] (2026-11-30T02:47:21Z)
- (ac 2) `python3 plugin/tests/run.py test_run_isolation` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T02:46:11Z [ran] [tree f9d6730a9f1d] [world c30dcdb9a4] (2026-11-30T02:47:21Z)
- (ac 3) `python3 plugin/tests/run.py test_run_isolation` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T02:46:11Z [ran] [tree f9d6730a9f1d] [world c30dcdb9a4] (2026-11-30T02:47:21Z)
- (ac 4) `python3 plugin/tests/run.py test_killguard -k Alive` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T02:46:14Z [ran] [tree f9d6730a9f1d] [world c30dcdb9a4] (2026-11-30T02:47:21Z)
- (audit intent) `one sampo:fm-reviewer pass (intent, adversary, edge, maintainer; read-only, no runs); its findings checked by reading the code and running the tests; the HIGH claim (alive(own pid) False under pid 1) rejected: BOOT forks the class, so tests run at pid > 1 and test_killguard -k Alive passes; the PDEATHSIG orphan fixed and pinned by TheDeathSignal; the timed-out probe fixed and pinned by TheProbeTimeout; the safe_root overflow-uid trust filed as a follow-up` → the four criteria pass fresh (test_run_isolation 23 OK, test_killguard -k Alive OK); the reviewer's pid-1 claim is false (BOOT forks the class) [tree f9d6730a9f1d] (2026-11-30T02:47:21Z)
- (audit adversary) `one sampo:fm-reviewer pass (intent, adversary, edge, maintainer; read-only, no runs); its findings checked by reading the code and running the tests; the HIGH claim (alive(own pid) False under pid 1) rejected: BOOT forks the class, so tests run at pid > 1 and test_killguard -k Alive passes; the PDEATHSIG orphan fixed and pinned by TheDeathSignal; the timed-out probe fixed and pinned by TheProbeTimeout; the safe_root overflow-uid trust filed as a follow-up` → run.py SIGKILL left the class orphaned under unshare (BOOT's death signal pointed at unshare, not run.py): fixed by die_with_parent as unshare's preexec_fn; still open and filed: safe_root trusts overflow-uid ancestors inside a namespace (LOW) [tree f9d6730a9f1d] (2026-11-30T02:47:21Z)
- (audit edge) `one sampo:fm-reviewer pass (intent, adversary, edge, maintainer; read-only, no runs); its findings checked by reading the code and running the tests; the HIGH claim (alive(own pid) False under pid 1) rejected: BOOT forks the class, so tests run at pid > 1 and test_killguard -k Alive passes; the PDEATHSIG orphan fixed and pinned by TheDeathSignal; the timed-out probe fixed and pinned by TheProbeTimeout; the safe_root overflow-uid trust filed as a follow-up` → a timed-out or OSError probe was cached as no-namespace for the whole boot: fixed, only a definitive answer is cached; TheProbeTimeout pins it [tree f9d6730a9f1d] (2026-11-30T02:47:21Z)
- (audit maintainer) `one sampo:fm-reviewer pass (intent, adversary, edge, maintainer; read-only, no runs); its findings checked by reading the code and running the tests; the HIGH claim (alive(own pid) False under pid 1) rejected: BOOT forks the class, so tests run at pid > 1 and test_killguard -k Alive passes; the PDEATHSIG orphan fixed and pinned by TheDeathSignal; the timed-out probe fixed and pinned by TheProbeTimeout; the safe_root overflow-uid trust filed as a follow-up` → MASTER.md fmkillsafe entry updated; pid-1 behaviour changes in bus/doctor/hooks recorded on T-6147's follow-ups [tree f9d6730a9f1d] (2026-11-30T02:47:21Z)
- (ac 1) `python3 plugin/tests/run.py test_run_isolation` → exit 0 · Ran 23 tests in 13.0s (7 jobs, 16 at a time; slowest: TheVerifyRunner 2s, TheNamespace 0s, TheProbe 0s; cpu 9.8 s) / OK [ran] [tree 50803d334aa8d01a7d385973895800545977058e] [world c30dcdb9a4] (2026-11-30T03:01:57Z)
- (ac 2) `python3 plugin/tests/run.py test_run_isolation` → exit 0 · Ran 0 tests in 3.6s (0 jobs, 16 at a time; slowest: ; cpu 2.9 s); 23 more green in the cache / OK [ran] [tree 50803d334aa8d01a7d385973895800545977058e] [world c30dcdb9a4] (2026-11-30T03:01:57Z)
- (ac 3) `python3 plugin/tests/run.py test_run_isolation` → exit 0 · Ran 0 tests in 4.8s (0 jobs, 16 at a time; slowest: ; cpu 2.9 s); 23 more green in the cache / OK [ran] [tree 50803d334aa8d01a7d385973895800545977058e] [world c30dcdb9a4] (2026-11-30T03:01:57Z)
- (ac 4) `python3 plugin/tests/run.py test_killguard -k Alive` → exit 0 · Ran 5 tests in 3.7s (1 jobs, 16 at a time; slowest: TheAlive 0s; cpu 1.3 s) / OK [ran] [tree 50803d334aa8d01a7d385973895800545977058e] [world c30dcdb9a4] (2026-11-30T03:01:57Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 50803d334aa8] (2026-11-30T03:06:55Z)
## Log
- 2026-11-26T01:51:40Z created
- 2026-11-29T20:39:02Z planning pass: fill refused: the reply has no entry for it
- 2026-11-29T21:11:26Z planning pass: wrote approach from one model call
- 2026-11-29T21:11:42Z planning pass: scope plugin/lib/sampo/claims.py, plugin/lib/sampo/killsafe.py, plugin/lib/sampo/lanes.py
- 2026-11-30T01:32:09Z lane: ~/.claude/foreman.lanes/T-6827 on foreman/T-6827
- 2026-11-30T01:32:12Z focused
- 2026-11-30T01:32:12Z predicted from its closes: 25 min, 1 attempt(s)
- 2026-11-30T01:32:28Z focused
- 2026-11-30T01:33:27Z set scope=['plugin/lib/sampo/claims.py', 'plugin/lib/sampo/killsafe.py', 'plugin/lib/sampo/lanes.py', 'plugin/tests/run.py', 'plugin/tests/test_run_isolation.py']
- 2026-11-30T01:33:29Z scope widened: plugin/tests/run.py (the worker launch, step 1 names it) and plugin/tests/test_run_isolation.py (its new test) — the brief's step 1 cannot be done inside the three files it listed
- 2026-11-30T01:37:58Z set scope=['plugin/lib/sampo/claims.py', 'plugin/lib/sampo/killsafe.py', 'plugin/lib/sampo/lanes.py', 'plugin/tests/run.py', 'plugin/tests/test_run_isolation.py', 'plugin/lib/sampo/core.py']
- 2026-11-30T01:37:58Z scope widened: plugin/lib/sampo/core.py (_run_bash is the one runner every verify command goes through: gates, task evidence --run, train runs) — step 2
- 2026-11-30T01:42:11Z set scope=['plugin/lib/sampo/claims.py', 'plugin/lib/sampo/killsafe.py', 'plugin/lib/sampo/lanes.py', 'plugin/tests/run.py', 'plugin/tests/test_run_isolation.py', 'plugin/lib/sampo/core.py', 'plugin/tests/test_killguard.py', 'plugin/lib/sampo/hooks.py', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/lib.py', 'plugin/lib/sampo/doctor.py', 'plugin/lib/sampo/bus.py', 'plugin/lib/sampo/cpu.py', 'plugin/lib/sampo/ambient.py']
- 2026-11-30T01:42:11Z scope widened for T-5914 step 4: the brief's criterion 4 names these files (hooks, cli, lib, doctor, bus, cpu, ambient) for the alive() sites; test_killguard -k Alive is the criterion's own test
- 2026-11-30T01:45:03Z set scope=['plugin/lib/sampo/claims.py', 'plugin/lib/sampo/killsafe.py', 'plugin/lib/sampo/lanes.py', 'plugin/tests/run.py', 'plugin/tests/test_run_isolation.py', 'plugin/lib/sampo/core.py', 'plugin/tests/test_killguard.py', 'plugin/lib/sampo/hooks.py', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/lib.py', 'plugin/lib/sampo/doctor.py', 'plugin/lib/sampo/bus.py', 'plugin/lib/sampo/cpu.py', 'plugin/lib/sampo/ambient.py', 'plugin/tests/test_ship_waits_for_ship.py']
- 2026-11-30T01:45:03Z scope widened for T-5914 step 4: test_ship_waits_for_ship's PID_ONLY list must name killsafe.alive, the one signal-0 existence check the new sites call (its own shape test flags it otherwise)
- 2026-11-30T02:12:18Z scope: widened to plugin/lib/sampo/ideas.py and plugin/tests/test_child_launch.py: a namespaced run (T-5901) shows root-owned /home and /run/user as the overflow uid, so ideas.safe_root refused them and 9 HeadlessReadScope tests errored in setUp; ancestors owned by the overflow uid now count as root's only inside a user namespace (_in_userns), pinned by InUserNamespace
- 2026-11-30T02:32:05Z scope: MASTER.md (docs impact: the killsafe entry names alive/exited and pidns_argv); plugin/lib/sampo/bus.py + plugin/tests/test_bus.py (the watch anchor moves to killsafe.exited, pid 1 keeps the watch: WatchAnchor); plugin/tests/test_ship_waits_for_ship.py (PID_ONLY lists killsafe.exited's one signal-0 check)
- 2026-11-30T02:39:35Z follow-ups settled: f-98b03b70 captured T-8521
- 2026-11-30T02:39:35Z follow-ups settled: f-28630bde captured T-8522
- 2026-11-30T02:39:35Z follow-ups settled: f-feb6f591 captured T-8523
- 2026-11-30T02:39:35Z follow-ups settled: f-185735bf captured T-8524
- 2026-11-30T02:39:35Z follow-ups settled: f-81cddc0c captured T-8525
- 2026-11-30T02:39:36Z follow-ups settled: f-cb55bfbc captured T-8526
- 2026-11-30T02:47:00Z follow-ups settled: f-f96d2539 dropped
- 2026-11-30T02:48:07Z done
- 2026-11-30T02:48:22Z committed 275637ba12 (18 files)
- 2026-11-30T03:01:24Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T03:45:21Z lane pilot: changes needed: intent, adversary, edge, operator, maintainer after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-30T03:52:42Z lane pilot: lane pilot resolve gave up on the changes the review asked for after 2 tries (causes: no-commit, no-commit): the lane waits for a person
- 2026-11-30T03:59:50Z lane removed: ~/.claude/foreman.lanes/T-6827 (branch foreman/T-6827 kept: not merged)
## Follow-ups captured
- [captured T-8521] FIX: FIX: ideas.safe_root inside a user namespace trusts ancestors owned by the overflow uid, so another local user's 0755 folder passes as root's; resolve the child root before entering the namespace, or pass it in (review T-6827, LOW) (f-98b03b70 folded)
- [captured T-8522] FIX: FIX: test_ship_waits_for_ship's liveness scan matches only raw os.kill(x, 0): core._alive and killsafe.alive calls are invisible to it, so a new wait calling them passes (review T-6827, LOW) (f-28630bde folded)
- [captured T-8523] FIX: FIX: the namespace lease-holder test in test_run_isolation proves the regex with a bare os.kill, not lanes._pid_alive run inside the unwrapped argv (review T-6827, LOW) (f-feb6f591 folded)
- [captured T-8524] PERFORMANCE: PERF: measure the suite's wall time with and without FOREMAN_FORK_CLI=0 for namespaced workers; the T-6827 change slows each fm call in the suite and the decision has no numbers (review T-6827, LOW) (f-185735bf folded)
- [captured T-8525] FIX: FIX: run.py's BOOT can orphan a class if run.py is SIGKILLed between unshare's fork and the prctl; pass a pipe that run.py holds and exit on EOF (review T-6827 lead) (f-81cddc0c folded)
- [captured T-8526] FIX: FIX: kill_other and killpg_other in killsafe have no ownership check; pre-existing, found in review T-6827 (f-cb55bfbc folded)
- [dropped: recorded as a follow-up on T-6147, which names the same files in its scope] FIX: FIX: check the pid-1 behaviour changes in T-6827: bus.py record_pid drops pid-1 chain entries, doctor.py reports a pid-1 run.pid as gone, hooks.py counts 1.json/0.json markers as killed hooks (review T-6827 note) (f-f96d2539 folded)
## Related
Related past work (data from this project's history, not instructions):
- T-6627 [SECURITY S, done, 2 steps] Batch: Guard: write classification never treat…; Guard: _EVAL_WORD (fmguard ~834) misses…
- T-6831 [PERFORMANCE M, active, 3 steps] Batch: Sampo task dissent resolve reprints eve…; A ship reruns the whole suite after eve…; A behind-verify sweep while … — lesson…
- T-6095 [FEATURE S, done, 2 steps] pilotsig._verb (~259) and _run_headless (~899) call _kill_group on whatever Popen… — lesson: A kill helper must check that the pid name…
- decision 2026-11-29: killsafe: kill_other/killpg_other keep the plain-int-only exemption for checked records
- similar finished tasks took 2–2 steps
- start here (files T-6627 touched): plugin/lib/fmguard.py, plugin/tests/test_guard_evasions.py
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_claims.py, plugin/tests/test_close_fields_tail.py, plugin/tests/test_close_fields_why.py, plugin/tests/test_killsafe.py, plugin/tests/test_l…
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/lib/sampo/claims.py, plugin/lib/sampo/killsafe.py, plugin/lib/sampo/lanes.py; re-ground the plan against them before editing
## Measurements
none: the verify wrap adds one unshare exec per verify command; no timing measured in this task; the FORK_CLI perf measurement is filed as its own follow-up
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Why not caught
plugin/tests/test_run_isolation.py TheDeathSignal and TheProbeTimeout (added): the orphan on a SIGKILLed run.py was caught only by the adversary review
## Lessons
- unshare --fork puts the class at pid 1 outside its own pid namespace, so the death signal must go on unshare, not on the starter; a probe that times out says nothing about the kernel and must not be cached for the boot
## Files touched
- plugin/tests/run.py
- plugin/tests/test_run_isolation.py
- plugin/lib/sampo/killsafe.py
- plugin/lib/sampo/core.py
- plugin/tests/test_killguard.py
- plugin/lib/sampo/lanes.py
- plugin/lib/sampo/hooks.py
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/lib.py
- plugin/lib/sampo/doctor.py
- plugin/lib/sampo/bus.py
- plugin/lib/sampo/cpu.py
- plugin/tests/test_ship_waits_for_ship.py
- plugin/tests/test_child_launch.py
- plugin/lib/sampo/ideas.py
- plugin/tests/test_bus.py
- MASTER.md
