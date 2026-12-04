---
id: T-3807
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-08T02:17:25Z
updated: 2026-11-08T04:07:56Z
base: b69c1086fb634d0982f0ebb6a20c4364356188b2
base_tree: 2c45c4b1edf5f53976f6e37cf18bb92c89057481
predict_minutes: 4
predict_attempts: 1
plan0_at: 2026-11-08T03:21:02Z
plan0_scope: []
lane_stop: merged 2026-11-08T03:52:25Z
lane_verified: 6fc7fdc1351c9b034470609eb30552b4cb68f1f8
verified: strong
unproven: [meaning]
---
# Ward pipe-shell data exception: a curl -s … | python3 -c 'json.load(sys.stdin)' read is…
## Raw request
> Ward pipe-shell data exception: a curl -s … | python3 -c 'json.load(sys.stdin)' read is refused when the same line also runs K=$(docker port c 8686 | head -1) or K=$(sed -n 's:x:y:p' f): _writes_nothing's allow-list lacks sed without -i/w/e and docker's read-only subcommands (port, ps, inspect, logs, images, version), though neither writes a host file python could import (live session 2026-11-08, a docker+curl+python spike line; the message's workaround costs a retry each time). docker exec stays out unless its inner command is itself a data tool (a bind mount can reach the host)
## Interpretation
Reading 1 (taken): a line that reads a download into python3 -c as data passes when the other commands on it are sed printing (sed -n '…p', s/// with only g/p/I flags, no -i, no w or e) or docker's read-only verbs (port, ps, inspect, logs, images, version, info, top), or docker exec running such a data tool; sed -i, s///w, e, docker cp, run, compose and exec of anything else still make it refuse.
Reading 2 (ruled out): trust every docker command because it runs in a container: a bind mount reaches the host's folders, so docker run and exec can plant json.py where python imports it.
## Assumptions (confidence)
## Acceptance criteria
- [x] sed that only prints and docker's read verbs (and docker exec of a data tool) beside a curl | python3 -c data read pass; sed -i, s///w, s///e, w, e, -f, docker cp/run/compose and docker exec of a writer still refuse — verify with `nice -n 10 python3 plugin/tests/run.py test_guard -k sed_that_prints`
- [x] The guard suites stay green — verify with `nice -n 10 python3 plugin/tests/run.py test_guard test_guard_pipes test_guard_evasions test_guard_hardening`
## Non-goals
- sed scripts beyond the short grammar (branches, hold space, multi-line commands): they still refuse.
## Approach (options → choice → why)
1) Add sed and docker to _DATA_TOOLS with their own checks (_sed_prints: print-only flags and every script command from a short safe grammar; _docker_reads: a read verb, or exec of an inner command judged by _writes_nothing). Likely outcome: the live session's spike line passes, every writing form still refuses. Fails if: the sed grammar misses a writing form (w, e, s///w): each gets a refusing test.
2) Use what exists: the refusal already says to run the pipeline as its own command. Likely outcome: no change, a retry per such line (the session hit it twice in an hour). Fails if: the session keeps mixing them, as docker+curl spike lines do.
3) Do less: docker's read verbs only, no sed. Likely outcome: P=$(docker port …) passes, K=$(docker exec c sed -n …) still refuses. Fails if: the line reads a container's config with sed, which this one did.

Choice 1 (85%): both tools the live line used, each with the narrowest safe reading.
## Risks and rollback
## Execution prompt
## Steps
1. [x] sed printing and docker read verbs as data tools; tests both ways
## Resume here
## Docs impact
none: a guard rule
## Verification evidence
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_guard -k sed_that_prints` → ✗ exit 1 · Ran 1 tests in 1.9s (1 jobs, 16 at a time; slowest: DataTools 0s) / FAILED (1 classes: test_guard.DataTools) [ran] [tree 2c387f07d2a9] [world 3c28630d6b] (2026-11-08T03:21:16Z)
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_guard -k sed_that_prints` → exit 0 · Ran 1 tests in 0.6s (1 jobs, 16 at a time; slowest: DataTools 0s) / OK [ran] [tree ffae29101f36] [world 3c28630d6b] (2026-11-08T03:23:03Z)
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_guard -k sed_that_prints` → exit 0 · Ran 1 tests in 0.6s (1 jobs, 16 at a time; slowest: DataTools 0s) / OK [ran] [tree ffae29101f36] [world 3c28630d6b] (2026-11-08T03:23:04Z)
- (ac 2) `nice -n 10 python3 plugin/tests/run.py test_guard test_guard_pipes test_guard_evasions test_guard_hardening` → exit 0 · Ran 40 tests in 5.9s (13 jobs, 16 at a time; slowest: SameAsFm 2s, Hook 1s, MigrationGuard 1s); 349 more green in the cache / OK [ran] [tree ffae29101f36] [world 3c28630d6b] (2026-11-08T03:23:10Z)
- `python3 plugin/tests/run.py test_guard -k sed_that_prints` → ✗ exit 1 · Ran 1 tests in 2.3s (1 jobs, 16 at a time; slowest: DataTools 0s) / FAILED (1 classes: test_guard.DataTools) (start tree + this task's tests) [ran] [tree ffae29101f36] [world 3c28630d6b] (2026-11-08T03:23:22Z)
- `python3 plugin/tests/run.py test_guard -k sed_that_prints` → exit 0 · Ran 1 tests in 0.6s (1 jobs, 16 at a time; slowest: DataTools 0s) / OK [ran] [tree ffae29101f36] [world 3c28630d6b] (2026-11-08T03:23:22Z)
- (audit adversary) `sed grammar checked against w, W, e, s///w, s///e, -i, -f, a newline-joined second command and a ; inside a regex (refused: the part fails to match); docker refuses cp, run, compose, global flags before the verb, exec with --privileged or of a writer; inner exec commands judged by _writes_nothing as if run here (a bind mount)` → no issues [tree ffae29101f36] (2026-11-08T03:23:40Z)
- (audit intent) `the docker port and docker exec sed -n parts of the live line now pass; its $K/$P reads inside the pipeline still refuse (logged as the known limit)` → no issues [tree ffae29101f36] (2026-11-08T03:23:41Z)
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_guard -k sed_that_prints` → exit 0 · Ran 1 tests in 0.7s (1 jobs, 16 at a time; slowest: DataTools 0s) / OK [ran] [tree 49f6bba94bda] [world 3c28630d6b] (2026-11-08T04:07:36Z)
- (ac 2) `nice -n 10 python3 plugin/tests/run.py test_guard test_guard_pipes test_guard_evasions test_guard_hardening` → exit 0 · Ran 77 tests in 16.6s (22 jobs, 16 at a time; slowest: Mutation 13s, GuardAgainstBash.test_fuzzed_forms_never_run_a_dangerous_call_unblocked 5s, GuardAgainstBash.test_every_form_that_runs_a_dangerous_ [ran] [tree 49f6bba94bda] [world 3c28630d6b] (2026-11-08T04:07:36Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip bca4e0733)` → as recorded before the merge, after lane tip bca4e0733 [tree 49f6bba94bda] (2026-11-08T04:07:36Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip bca4e0733)` → as recorded before the merge, after lane tip bca4e0733 [tree 49f6bba94bda] (2026-11-08T04:07:36Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip bca4e0733)` → as recorded before the merge, after lane tip bca4e0733 [tree 49f6bba94bda] (2026-11-08T04:07:36Z)
## Log
- 2026-11-08T02:17:25Z created
- 2026-11-08T03:20:56Z lane: ~/.claude/foreman.lanes/T-3807 on foreman/T-3807
- 2026-11-08T03:21:00Z planned: it has criteria and steps
- 2026-11-08T03:21:02Z focused
- 2026-11-08T03:21:02Z predicted from its closes: 4 min, 1 attempt(s)
- 2026-11-08T03:23:10Z known limit, kept: the live line also read $K and $P (set by $(…) on the line) inside the curl pipeline; a name whose value isn't a plain word may split into flags when unquoted, and the guard's argv has lost the quotes, so that part still refuses; its workaround stays (the curl | python3 pipeline as its own command)
- 2026-11-08T03:52:25Z merged foreman/T-3807 in merge train
- 2026-11-08T04:02:48Z verified: the full suite is green on a676c0028, which contains 6fc7fdc13
- 2026-11-08T04:07:46Z done
- 2026-11-08T04:07:49Z committed 35d5c0635 (1 file)
- 2026-11-08T04:07:56Z lane removed: ~/.claude/foreman.lanes/T-3807
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3683 [FIX S, active, 3 steps] Ward: curl … | python3 -I -c CODE is refused as pipe-shell though -I (isolated: no…
- T-0369 [FIX M, done, 2 steps] Guard: pin the pipe proof's strictness (premise of a self-improvement finding was false) — lesson: Before widening a guard from a friction …
- research T-0344-review: Verdict: changes needed.** I had no shell, so these are traced by reading `plugin/lib/fmguard.py` and the tests. I did not run any command. [stal…
- decision 2026-11-02: [costly] T-2663's credential-name exemption reverted; the bare-name refusal stays fail-closed
- similar past tasks were M: consider --tier M
- the similar finished task took 2 steps
## Close fields
CHANGELOG: The Ward's downloaded-data exception (curl … | python3 -c reading json from stdin) now allows sed that only prints (sed -n '…p', s/// with only g, p, I flags; no -i, -f, w or e) and docker's read-only verbs (port, ps, inspect, logs, images, version, info, top), or docker exec running such a tool, elsewhere on the line; docker cp, run, compose and exec of anything else still make it refuse (T-3807)
TITLE: Ward: printing sed and docker's read verbs are data tools (T-3807)
LESSON: An allow-list of safe tools grows by the narrowest safe reading of each new tool's grammar, with a refusing test for every writing form it knows.
NUMBERS: none: no metric moves
DOCS: none: a guard rule
## Measurements
none: no metric moves
## Lessons
- An allow-list of safe tools grows by the narrowest safe reading of each new tool's grammar, with a refusing test for every writing form it knows.
## Plan gaps
- failed first: step 1 sed printing and docker read verbs as data tools; tests both ways
## Files touched
- CHANGELOG.md
- plugin/lib/fmguard.py
- plugin/tests/test_guard.py
