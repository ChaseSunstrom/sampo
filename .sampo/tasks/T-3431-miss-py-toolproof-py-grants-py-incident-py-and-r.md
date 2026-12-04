---
id: T-3431
type: CLEAN
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/miss.py, plugin/lib/sampo/toolproof.py, plugin/lib/sampo/grants.py, plugin/lib/sampo/incident.py, plugin/lib/sampo/rollback.py, plugin/tests/test_hooks.py, plugin/lib/sampo/hooks.py]
depends_on: []
source: discovered
created: 2026-11-06T11:17:37Z
updated: 2026-11-22T01:37:17Z
base: a929a82e53dd7d70c8b7aa807c8df48117f3f8e0
base_tree: 595525860cea1fe974e97d130b9dc6a72712151a
predict_minutes: 3
predict_attempts: 1
plan0_at: 2026-11-06T11:19:05Z
plan0_scope: [plugin/lib/sampo/miss.py, plugin/lib/sampo/toolproof.py, plugin/lib/sampo/grants.py, plugin/lib/sampo/incident.py, plugin/lib/sampo/rollback.py, plugin/tests/test_hooks.py]
builder_returned: 2026-11-06T11:37:33Z
lane_stop: merged 2026-11-18T17:20:07Z
lane_verified: 63c57dc2f14001c0b643e0d7686365c2d8258cd8
verified: strong
unproven: [meaning]
---
# miss.py, toolproof.py, grants.py, incident.py and rollback.py append to hooks.log…
## Raw request
> CLEAN: miss.py, toolproof.py, grants.py, incident.py and rollback.py append to hooks.log directly, bypassing hooks.log_error's 1 MB rotation and repeat collapse (T-3423); route them through log_error
## Interpretation
Reading 1: route the five direct appends through hooks.log_error, same line content. Reading 2 (ruled out): a new log API with a changed format; readers (doctor, friction) parse the current one.
## Assumptions (confidence)
## Acceptance criteria
- [x] each caller writes '<ts> <event> <text>' once and collapses a repeat — verify with `python3 plugin/tests/run.py test_hooks.LogErrorCallers`
- [x] log_error rotation/collapse unchanged — verify with `python3 plugin/tests/run.py test_hooks.LogErrorCap`
## Non-goals
## Approach (options → choice → why)
1) Use what exists: hooks.log_error, imported lazily in each failure path; likely outcome: five small diffs, fails if a cycle at call time (none: hooks imports these lazily). 2) Move log_error body to core.log_line and delegate; fails if tests patching hooks.HOOKS_LOG_MAX/time break. 3) Leave as is and rotate only in tidy; fails to collapse repeats. Choice 1 (80%): failure paths only, so no hook-path import cost.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/fmhooks.py, CHANGELOG.md, plugin/lib/sampo/hooks.py, MASTER.md, plugin/lib/fmcli.py; past FIXes T-1715, T-1759, T-1768, T-1839, T-1889.
## Execution prompt
## Steps
1. [x] Lock formats in LogErrorCallers, then route the five callers
## Resume here
## Docs impact
none: only code and tests changed
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_hooks.LogErrorCallers 2>&1 | tail -8` → ✗ exit 1 · Ran 1 tests in 0.5s (1 jobs, 16 at a time; slowest: LogErrorCallers 0s) / FAILED (1 classes: test_hooks.LogErrorCallers) [ran] [tree 72da482cc850] [world 2f1906870a] (2026-11-06T11:19:14Z)
- (step 1) `python3 plugin/tests/run.py test_hooks.LogErrorCallers test_hooks.LogErrorCap` → ✗ exit 1 · Ran 3 tests in 5.4s (2 jobs, 16 at a time; slowest: LogErrorCap 0s, LogErrorCallers 0s) / FAILED (1 classes: test_hooks.LogErrorCallers) [ran] [tree 9acfb45f0153] [world 2f1906870a] (2026-11-06T11:19:33Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks.LogErrorCallers 2>&1 | head -30` → ✗ exit 1 · Ran 1 tests in 0.5s (1 jobs, 16 at a time; slowest: LogErrorCallers 0s) / FAILED (1 classes: test_hooks.LogErrorCallers) [ran] [tree 9acfb45f0153] [world 2f1906870a] (2026-11-06T11:19:36Z)
- (step 1) `python3 plugin/tests/run.py test_hooks.LogErrorCallers test_hooks.LogErrorCap` → ✗ exit 1 · Ran 3 tests in 0.5s (2 jobs, 16 at a time; slowest: LogErrorCap 0s, LogErrorCallers 0s) / FAILED (1 classes: test_hooks.LogErrorCallers) [ran] [tree 142686d6041c] [world 2f1906870a] (2026-11-06T11:19:48Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks.LogErrorCallers 2>&1 | head -60` → ✗ exit 1 · Ran 1 tests in 2.7s (1 jobs, 16 at a time; slowest: LogErrorCallers 0s) / FAILED (1 classes: test_hooks.LogErrorCallers) [ran] [tree f5616d8c7fb2] [world 2f1906870a] (2026-11-06T11:20:07Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks.LogErrorCallers 2>&1 | head -20` → exit 0 · Ran 1 tests in 0.4s (1 jobs, 16 at a time; slowest: LogErrorCallers 0s) / OK [ran] [tree 4aa3b7c6d6b4] [world 2f1906870a] (2026-11-06T11:20:11Z)
- (step 1) `python3 plugin/tests/run.py test_hooks.LogErrorCallers test_hooks.LogErrorCap` → exit 0 · Ran 3 tests in 0.4s (2 jobs, 16 at a time; slowest: LogErrorCap 0s, LogErrorCallers 0s) / OK [ran] [tree 4aa3b7c6d6b4] [world 2f1906870a] (2026-11-06T11:20:17Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_compact test_doctor test_hooks test_incident test_left_out test_models test_proof test_rename_scan && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → exit 0 · 0 fail / Ran 174 tests across 6 files. [16.44s] [ran] [tree 4aa3b7c6d6b4] [world 2f1906870a] (2026-11-06T11:21:00Z)
- (step 1) `python3 plugin/tests/run.py test_hooks.LogErrorCallers test_hooks.LogErrorCap` → exit 0 · Ran 4 tests in 13.6s (2 jobs, 16 at a time; slowest: LogErrorCap 0s, LogErrorCallers 0s) / OK [ran] [tree 61d047f80bcd] [world 2f1906870a] (2026-11-06T11:37:20Z)
- (audit intent) `read the rework merge: five callers through hooks.log_error, the 8-line repeat window, doctor reading hooks.log.1` → each caller writes one ts-event-text line through the shared logger, repeats collapse, the log rotates; a failed import still fails open; LogErrorCallers and LogErrorCap 4 OK [tree 21b52b2073ae] (2026-11-18T06:37:42Z)
- (audit edge) `alternating errors, a rotated log, the logger unimportable, the sampo-fast mirror` → two alternating errors collapse within the 8-line window; doctor reads both halves; callers keep their fail-open path; test_fast_equiv green in the 923-test run [tree 21b52b2073ae] (2026-11-18T06:37:42Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks.LogErrorCallers` → exit 0 · Ran 0 tests in 2.7s (0 jobs, 4 at a time; slowest: ; cpu 2.0 s); 2 more green in the cache / OK [ran] [tree 3167f9cb1025] [world c30dcdb9a4] (2026-11-21T00:52:36Z)
- (ac 2) `python3 plugin/tests/run.py test_hooks.LogErrorCap` → exit 0 · Ran 0 tests in 2.6s (0 jobs, 4 at a time; slowest: ; cpu 2.0 s); 2 more green in the cache / OK [ran] [tree 3167f9cb1025] [world c30dcdb9a4] (2026-11-21T00:52:36Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree 3167f9cb1025] [world c30dcdb9a4] (2026-11-21T00:52:36Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 32b68e71d)` → as recorded before the merge, after lane tip 32b68e71d [tree 3167f9cb1025] (2026-11-21T00:52:36Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 32b68e71d)` → as recorded before the merge, after lane tip 32b68e71d [tree 3167f9cb1025] (2026-11-21T00:52:36Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree 06bffca56ea3] [world c30dcdb9a4] (2026-11-21T02:39:27Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 32b68e71d)` → as recorded before the merge, after lane tip 32b68e71d [tree 06bffca56ea3] (2026-11-21T02:39:27Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 32b68e71d)` → as recorded before the merge, after lane tip 32b68e71d [tree 06bffca56ea3] (2026-11-21T02:39:27Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree 0b70e804d684] [world c30dcdb9a4] (2026-11-21T08:56:24Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 32b68e71d)` → as recorded before the merge, after lane tip 32b68e71d [tree 0b70e804d684] (2026-11-21T08:56:24Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 32b68e71d)` → as recorded before the merge, after lane tip 32b68e71d [tree 0b70e804d684] (2026-11-21T08:56:24Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree a469b0f3d3f6] [world c30dcdb9a4] (2026-11-21T12:41:40Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 32b68e71d)` → as recorded before the merge, after lane tip 32b68e71d [tree a469b0f3d3f6] (2026-11-21T12:41:40Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 32b68e71d)` → as recorded before the merge, after lane tip 32b68e71d [tree a469b0f3d3f6] (2026-11-21T12:41:40Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree 0dacfaf039ec] [world c30dcdb9a4] (2026-11-21T14:41:18Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 32b68e71d)` → as recorded before the merge, after lane tip 32b68e71d [tree 0dacfaf039ec] (2026-11-21T14:41:18Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 32b68e71d)` → as recorded before the merge, after lane tip 32b68e71d [tree 0dacfaf039ec] (2026-11-21T14:41:18Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree 86d96e6a889d] [world c30dcdb9a4] (2026-11-22T01:36:34Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 32b68e71d)` → as recorded before the merge, after lane tip 32b68e71d [tree 86d96e6a889d] (2026-11-22T01:36:34Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 32b68e71d)` → as recorded before the merge, after lane tip 32b68e71d [tree 86d96e6a889d] (2026-11-22T01:36:34Z)
## Log
- 2026-11-06T11:17:37Z created
- 2026-11-06T11:18:52Z set scope=['plugin/lib/sampo/miss.py', 'plugin/lib/sampo/toolproof.py', 'plugin/lib/sampo/grants.py', 'plugin/lib/sampo/incident.py', 'plugin/lib/sampo/rollback.py', 'plugin/tests/test_hooks.py']
- 2026-11-06T11:18:52Z planned: it has criteria and steps
- 2026-11-06T11:19:04Z focused
- 2026-11-06T11:19:05Z predicted from its closes: 3 min, 1 attempt(s)
- 2026-11-06T11:36:29Z set scope=['plugin/lib/sampo/miss.py', 'plugin/lib/sampo/toolproof.py', 'plugin/lib/sampo/grants.py', 'plugin/lib/sampo/incident.py', 'plugin/lib/sampo/rollback.py', 'plugin/tests/test_hooks.py', 'plugin/lib/sampo/hooks.py']
- 2026-11-07T14:31:39Z left out of a merge train: its merge turns the gates red: python3 plugin/tests/run.py, failing test_breaker.Breaker, test_builder_mark.BuilderMark, test_drill.Drill, test_drill.StateErrors, test_foresight.Foresight, test_guard.CredentialReadHook, test_hooks.LogErrorCallers, test_hooks.LogErrorCap, 8 left out; blamed: it changed plugin/tests/test_hooks.py, the failing test
    NameError: name 'hashlib' is not defined. Did you forget to import 'hashlib'?
    
    ======================================================================
    FAIL: test_each_fail_open_logger_writes_one_event_line_and_collapses_a_repeat (test_hooks.LogErrorCallers.test_each_fail_open_logger_writes_one_event_line_and_collapses_a_repeat)
    ----------------------------------------------------------------------
    Traceback (most recent call last):
      File "/tmp/sampo-train-j1gqgm5s/plugin/tests/test_hooks.py", line 141, in test_each_fail_open_logger_writes_one_event_line_and_collapses_a_repeat
        self.assertEqual(len(new), 1, "\n".join(self._lines()[before:]))
        ~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: 0 != 1 : 
    
    ----------------------------------------------------------------------
    Ran 2 tests in 0.027s
    
    FAILED (failures=1, errors=1)
- 2026-11-08T23:35:17Z land: parked: conflicts with an earlier lane in the train: plugin/lib/sampo/hooks.py
- 2026-11-18T06:37:33Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-18T17:20:07Z merged worktree-agent-ad4bf2732edb4db99 in merge train
- 2026-11-18T17:46:25Z verified: the full suite is green on 63e4ad8b3, which contains 63c57dc2f
- 2026-11-18T18:18:20Z land: close refused: T-3431 not finished, nothing ran: 1 thing missing; 1 follow-up(s) captured on T-3431 are unsettled (f-b07f5a42 CLEAN: Wrapper sets outside the guard drift from fmguard._W…): sampo task follow T-3431 KEY --done | --capture | --drop --why "…" settles each (no key lists them); its lane is kept @ 8062181441b1 32b68e71d ad5ea1920248
- 2026-11-18T18:27:43Z land --merged: left active: T-3431 not finished, nothing ran: 1 thing missing; 1 follow-up(s) captured on T-3431 are unsettled (f-b07f5a42 CLEAN: Wrapper sets outside the guard drift from fmguard._W…): sampo task follow T-3431 KEY --done | --capture | --drop --why "…" settles each (no key lists them); its lane is kept
- 2026-11-19T06:39:59Z land --merged: left active: the trunk's gates are red, so no close rides on them: the full sampo check is already running on this tree (pid 489976, started 2026-11-19T06:31:58Z); its output is in /tmp/claude-1000/-home-~--claude-foreman/e43fecc5-2e6f-4d14-965a-f698ee9bb28c/scratchpad/check5339.out: wait for it rather than…
- 2026-11-19T12:30:58Z land: close refused: T-3431 not finished, nothing ran: 1 thing missing; 1 follow-up(s) captured on T-3431 are unsettled (f-b07f5a42 CLEAN: Wrapper sets outside the guard drift from fmguard._W…): sampo task follow T-3431 KEY --done | --capture | --drop --why "…" settles each (no key lists them); its lane is kept @ 8062181441b1 32b68e71d 23d9d1270dda
- 2026-11-19T14:37:38Z land --merged: left active: T-3431 not finished, nothing ran: 1 thing missing; 1 follow-up(s) captured on T-3431 are unsettled (f-b07f5a42 CLEAN: Wrapper sets outside the guard drift from fmguard._W…): sampo task follow T-3431 KEY --done | --capture | --drop --why "…" settles each (no key lists them); its lane is kept
- 2026-11-19T16:38:08Z land: close refused: T-3431 not finished, nothing ran: 1 thing missing; 1 follow-up(s) captured on T-3431 are unsettled (f-b07f5a42 CLEAN: Wrapper sets outside the guard drift from fmguard._W…): sampo task follow T-3431 KEY --done | --capture | --drop --why "…" settles each (no key lists them); its lane is kept @ 8062181441b1 32b68e71d 74b9c0b6ba61
- 2026-11-19T17:41:03Z land --merged: left active: T-3431 not finished, nothing ran: 1 thing missing; 1 follow-up(s) captured on T-3431 are unsettled (f-b07f5a42 CLEAN: Wrapper sets outside the guard drift from fmguard._W…): sampo task follow T-3431 KEY --done | --capture | --drop --why "…" settles each (no key lists them); its lane is kept
- 2026-11-19T18:00:13Z land --merged: left active: T-3431 not finished, nothing ran: 1 thing missing; 1 follow-up(s) captured on T-3431 are unsettled (f-b07f5a42 CLEAN: Wrapper sets outside the guard drift from fmguard._W…): sampo task follow T-3431 KEY --done | --capture | --drop --why "…" settles each (no key lists them); its lane is kept (unchan…
- 2026-11-19T18:08:50Z follow-ups settled: f-b07f5a42 captured T-5383
- 2026-11-20T19:57:16Z land --merged: left active: the trunk's gates are red, so no close rides on them: ✓ fm doctor → exit 0 · WARN core integrity protected core differs from the last commit: plugin/lib/sampo/louhi.py, plugin/lib/sampo/models.py — commit it through a task, or git checkout it back / fm doctor: OK (67 pass, 19 warn, 0 fail) (32.7 s)…
- 2026-11-20T20:18:51Z land: close refused: T-3431 not finished, nothing ran: 1 thing missing; T-3431: the newest full sampo check on this tree failed (python3 plugin/tests/run.py: test_run.EnvClassified.test_every_env_name_sampo_reads_is_an_operator_switch_or_a_named_harness_name): fix it and run sampo check again before closing; its lane is kept @ 6e3ce8cfa9b9 32b68e71d 4b96c957ba4d
- 2026-11-21T00:52:52Z land: close refused: T-3431 not finished: the linked tests are too many to run in a close (affected set is 268 of 614 test files (4725 of 7511 recorded s, 63%): the full check covers it); the next full gate (a train or sampo check) covers this tree: finish again after it, or waive on the record: --skip-affected "<why>"; its lane is kept @ 7eca7f00b377 32b68e71d ca937f17fdc3
- 2026-11-21T02:39:43Z land: close refused: T-3431 not finished: the linked tests are too many to run in a close (affected set is 267 of 618 test files (4288 of 7188 recorded s, 60%): the full check covers it); the next full gate (a train or sampo check) covers this tree: finish again after it, or waive on the record: --skip-affected "<why>"; its lane is kept @ 4072ae8e043f 32b68e71d a7e6000aa72a
- 2026-11-21T08:56:46Z land: close refused: T-3431 not finished: the linked tests are too many to run in a close (affected set is 267 of 619 test files (4174 of 7075 recorded s, 59%): the full check covers it); the next full gate (a train or sampo check) covers this tree: finish again after it, or waive on the record: --skip-affected "<why>"; its lane is kept @ b5ae34558379 32b68e71d 56ca7d691116
- 2026-11-21T12:41:59Z land: close refused: T-3431 not finished: the linked tests are too many to run in a close (affected set is 271 of 622 test files (4448 of 7337 recorded s, 61%): the full check covers it); the next full gate (a train or sampo check) covers this tree: finish again after it, or waive on the record: --skip-affected "<why>"; its lane is kept @ d3158ec23eaf 32b68e71d acaf1c110d3d
- 2026-11-21T14:41:37Z land: close refused: T-3431 not finished: the linked tests are too many to run in a close (affected set is 273 of 622 test files (4403 of 7073 recorded s, 62%): the full check covers it); the next full gate (a train or sampo check) covers this tree: finish again after it, or waive on the record: --skip-affected "<why>"; its lane is kept @ b7df6e606f4b 32b68e71d 1eef0fbf88b2
- 2026-11-22T00:36:59Z land --merged: left active: the trunk's gates are red, so no close rides on them: gate lock held by sampo check (pid 19982); waiting; sampo check: the load is sustained (39.2 over 5 minutes, 16 CPUs); going ahead, with a longer timeout
- 2026-11-22T01:36:51Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T01:37:01Z done
- 2026-11-22T01:37:11Z committed e5d5a5518 (1 file)
- 2026-11-22T01:37:17Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-ad4bf2732edb4db99 (branch foreman/T-3431 kept: not merged)
## Follow-ups captured
- [captured T-5383] CLEAN: Wrapper sets outside the guard drift from fmguard._WRAPPER_SPEC: hooks.py _CMD_WRAPPERS, cost.py, core.py and smith.py each keep their own; read the one table (T-4859 follow-up) (f-b07f5a42 followup)
## Related
Related past work (data from this project's history, not instructions):
- T-3423 [FIX S, active, 1 steps] hooks.log_error appends to state/logs/hooks.log with no size cap or rotation (repeated…
- T-2763 [CLEAN S, done, 2 steps] fm friction's slow-gates line names machine load instead of reporting it as a regression: check_run records the load per core, a gate slo…
- T-2915 [FEATURE M, done, 4 steps] MASTER.md opens whole in one Read: each over-long section moves to docs/map shards, MASTER.md keeps a one-line-per-entry index with lin…
- decision 2026-11-01: [cites: user steer 2026-11-01: decision on the cold-read rule: keep it, make it reliable (Haiku first, Sonnet decides on FAIL; a FAIL quotes the lin…
- similar finished tasks took 2–4 steps
- likely tests for the scope: mods/foreman-ui/tests/foreman-ui.test.tsx, plugin/tests/test_incident.py, plugin/tests/test_proof.py
## Close fields
CHANGELOG: The miss, toolproof, grants, incident and rollback modules now write to hooks.log through the shared logger, so each error is written once, repeats collapse and the log rotates; they still fail open if the logger cannot be imported (T-3431).
TITLE: Fail-open hooks.log writers use hooks.log_error (T-3431)
LESSON: A shared logger's failure path needs its own test, and its repeat window must remember several recent lines, not one.
NUMBERS: none: a refactor that changes no measured quantity
DOCS: none: only code and tests changed
## Measurements
none: a refactor that changes no measured quantity
## Lessons
- A shared logger's failure path needs its own test, and its repeat window must remember several recent lines, not one.
## Files touched
- plugin/lib/sampo/hooks.py
- plugin/lib/sampo/grants.py
- plugin/lib/sampo/incident.py
- plugin/lib/sampo/miss.py
- plugin/lib/sampo/rollback.py
- plugin/lib/sampo/toolproof.py
- plugin/tests/test_hooks.py
