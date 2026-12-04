---
id: T-5047
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-18T21:01:52Z
updated: 2026-11-22T02:10:42Z
rival_at: 2026-11-18T21:03:56Z
rival_split: true
builder_model: haiku
base: fdf50b3b0d21fdb1db6d19c8e42cf4a5f22654ba
base_tree: 5594a56bf9146ca87688e933fa36dfbf583832d4
predict_minutes: 63
predict_attempts: 1
plan0_at: 2026-11-19T04:58:11Z
plan0_scope: []
builder_returned: 2026-11-19T05:56:45Z
lane_stop: merged 2026-11-19T12:23:28Z
lane_verified: 28200557a5c803fba4e014a4d66305aba26aee5c
verified: strong
unproven: [docs]
---
# Train probe names the failing test and exception from the first run's record (slice of T-4309)
## Raw request
> Train probe names the failing test and exception from the first run's record (slice of T-4309)
## Interpretation
Reading 1 (chosen): a red first run already leaves a record (run.py --last, core.run_record, T-4268); the place that reruns to decide flake must also name the failing test and exception from that first record, so nobody reruns to learn them. Reading 2 (ruled out): drop the flake rerun; because the rerun is what tells a flake from a real red.
## Assumptions (confidence)
## Acceptance criteria
- [x] the train's affected-tests probe (_base_red run) is stamped with a run id and its blame and flaky notes name each failing test with its first exception line from that run's record — verify with `python3 plugin/tests/run.py test_train_first_failure`
- [x] no record: the notes read as today — verify with `python3 plugin/tests/run.py test_train_first_failure`
## Non-goals
## Approach (options → choice → why)
1) use what exists: stamp the train probe run() in _base_red with c.new_run_id and read c.run_record for failed[{class,test,first}] into the flaky and blame notes; likely outcome: notes name test plus exception. 2) do less: classes only (today); fails if: the blamed lane owner reruns to see the exception. 3) parse from output; fails if: output is cut. Choice 1 (90%): the record is redacted, bounded and exists.
## Risks and rollback
## Execution prompt
## Steps
1. [x] red tests in plugin/tests/test_train_first_failure.py
2. [x] train probe run() stamps run id and the notes carry record lines
3. [x] docs/map line and doctor clean
## Resume here
## Docs impact
docs/map/files-lib-6.md (the train entry's T-5047 line)
## Verification evidence
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_train_first_failure 2>&1 | tail -40` → ✗ exit 1 · Ran 4 tests in 27.1s (2 jobs, 8 at a time; slowest: LaneProbe 5s, BaseProbe 4s; cpu 10.0 s; waited 5 s of 27 s wall for a slot (19%), 5 s summed over jobs) / FAILED (1 classes: test_train_first_failure.BaseProbe) [ran] [tree e12d13404c89] [world c30dcdb9a4] (2026-11-19T05:01:30Z)
- (ac 2) `nice -n 10 python3 plugin/tests/run.py test_train_first_failure 2>&1 | tail -40` → ✗ exit 1 · Ran 4 tests in 27.1s (2 jobs, 8 at a time; slowest: LaneProbe 5s, BaseProbe 4s; cpu 10.0 s; waited 5 s of 27 s wall for a slot (19%), 5 s summed over jobs) / FAILED (1 classes: test_train_first_failure.BaseProbe) [ran] [tree e12d13404c89] [world c30dcdb9a4] (2026-11-19T05:01:30Z)
- (step 2) `nice -n 10 python3 plugin/tests/run.py test_train_first_failure` → exit 0 · Ran 3 tests in 12.3s (1 jobs, 8 at a time; slowest: BaseProbe 2s; cpu 6.6 s); 3 more green in the cache / OK [ran] [tree 87a1a7e87985] [world c30dcdb9a4] (2026-11-19T05:01:50Z)
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_docs test_left_out test_rename_aliases test_rename_scan test_run test_fast_equiv test_train_first_failure` → exit 0 · run.py: skipped 54 classes green at the same code; FOREMAN_NO_TEST_CACHE=1 runs them / run.py: waiting for a CPU slot, 5 s [ran] [tree fe132af746f4] [world c30dcdb9a4] (2026-11-19T05:42:41Z)
- (ac 2) `nice -n 10 python3 plugin/tests/run.py test_docs test_left_out test_rename_aliases test_rename_scan test_run test_fast_equiv test_train_first_failure` → exit 0 · run.py: skipped 54 classes green at the same code; FOREMAN_NO_TEST_CACHE=1 runs them / run.py: waiting for a CPU slot, 5 s [ran] [tree fe132af746f4] [world c30dcdb9a4] (2026-11-19T05:42:41Z)
- (step 3) `nice -n 10 python3 plugin/tests/run.py test_docs test_left_out test_rename_aliases test_rename_scan test_run test_fast_equiv test_train_first_failure` → exit 0 · run.py: skipped 54 classes green at the same code; FOREMAN_NO_TEST_CACHE=1 runs them / run.py: waiting for a CPU slot, 5 s [ran] [tree fe132af746f4] [world c30dcdb9a4] (2026-11-19T05:42:41Z)
- (audit intent) `fm-reviewer pass against both criteria` → met: stamped runs, blame and flaky notes name test and first exception; no record reads as before [tree fe132af746f4] (2026-11-19T06:05:34Z)
- (audit adversary) `fm-reviewer: record lookup on a timeout, a missing record, another run's record` → no findings: lookups only after a red run, bounded 30 s, matched by a random run id; the rerun is not stamped, so it cannot overwrite the first run's text [tree fe132af746f4] (2026-11-19T06:05:34Z)
- (audit edge) `fm-reviewer: redaction and bounds` → no findings: redacted again, 160 chars a line, 2 tests a class, a few KB at most [tree fe132af746f4] (2026-11-19T06:05:35Z)
- (audit operator) `fm-reviewer: where the record is looked up` → the scratch tree's run.py reads the shared git common dir's runs, matched by id, never by path [tree fe132af746f4] (2026-11-19T06:05:35Z)
- (audit maintainer) `fm-reviewer` → no findings; the blame and flaky decisions are untouched; follow-up: no test drives the real run.py through the train (test_run_record covers the shape) [tree fe132af746f4] (2026-11-19T06:05:35Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_docs.PluginFiles test_left_out.LeftOut test_rename_aliases.RenameAliases test_run.EnvClassified` → self docs: MASTER.md lacks fm headroom · ✗ exit 1 · Ran 25 tests in 20.7s (13 jobs, 8 at a time; slowest: RenameAliases.test_nothing_but_the_shims_names_an_old_module 6s, RenameAliases.test_completion_and_help_teach_the_sampo_names 1s, RenameAliases.test_sampo_prints_its_own_name_not_fm 0s; cpu 16.8 s; waited 9 s of 21 s wall for a slot (44%), 43 s summed over jobs) / OK [ran] [tree fe132af746f4] [world c30dcdb9a4] (2026-11-19T16:30:02Z)
- (step 1) `python3 plugin/tests/run.py test_train_first_failure` → exit 0 · Ran 3 tests in 22.2s (1 jobs, 8 at a time; slowest: LaneProbe 8s; cpu 10.2 s); 3 more green in the cache / OK [ran] [tree 42a7d98b26f3] [world c30dcdb9a4] (2026-11-19T17:59:26Z)
- (ac 1) `python3 plugin/tests/run.py test_train_first_failure` → exit 0 · reused: the same command passed on this tree and world at 2026-11-19T17:59:26Z [ran] [tree 42a7d98b26f3] [world c30dcdb9a4] (2026-11-19T17:59:44Z)
- (ac 2) `python3 plugin/tests/run.py test_train_first_failure` → exit 0 · reused: the same command passed on this tree and world at 2026-11-19T17:59:26Z [ran] [tree 42a7d98b26f3] [world c30dcdb9a4] (2026-11-19T17:59:44Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 5141f2eaa)` → as recorded before the merge, after lane tip 5141f2eaa [tree 42a7d98b26f3] (2026-11-19T17:59:44Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 5141f2eaa)` → as recorded before the merge, after lane tip 5141f2eaa [tree 42a7d98b26f3] (2026-11-19T17:59:44Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 5141f2eaa)` → as recorded before the merge, after lane tip 5141f2eaa [tree 42a7d98b26f3] (2026-11-19T17:59:44Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 5141f2eaa)` → as recorded before the merge, after lane tip 5141f2eaa [tree 42a7d98b26f3] (2026-11-19T17:59:44Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 5141f2eaa)` → as recorded before the merge, after lane tip 5141f2eaa [tree 42a7d98b26f3] (2026-11-19T17:59:44Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree 0f2bdfb56c4b] [world c30dcdb9a4] (2026-11-22T02:09:59Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 5141f2eaa)` → as recorded before the merge, after lane tip 5141f2eaa [tree 0f2bdfb56c4b] (2026-11-22T02:09:59Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 5141f2eaa)` → as recorded before the merge, after lane tip 5141f2eaa [tree 0f2bdfb56c4b] (2026-11-22T02:09:59Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 5141f2eaa)` → as recorded before the merge, after lane tip 5141f2eaa [tree 0f2bdfb56c4b] (2026-11-22T02:09:59Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 5141f2eaa)` → as recorded before the merge, after lane tip 5141f2eaa [tree 0f2bdfb56c4b] (2026-11-22T02:09:59Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 5141f2eaa)` → as recorded before the merge, after lane tip 5141f2eaa [tree 0f2bdfb56c4b] (2026-11-22T02:09:59Z)
## Log
- 2026-11-18T21:01:52Z created
- 2026-11-18T21:02:44Z criterion 1 verify: `placeholder` → `python3 plugin/tests/run.py test_train_first_failure`
- 2026-11-18T21:02:56Z criterion 2 verify: `placeholder` → `python3 plugin/tests/run.py test_train_first_failure`
- 2026-11-19T04:57:47Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5047.builder.md
- 2026-11-19T04:58:11Z focused
- 2026-11-19T04:58:11Z predicted from its closes: 63 min, 1 attempt(s)
- 2026-11-19T05:56:46Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-19T06:05:36Z check started on 5141f2eaa (pid 3518024, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-5047.log)
- 2026-11-19T06:16:06Z repo-shape modules green on 5141f2eaa: the check runs the rest without the classes
- 2026-11-19T06:16:06Z check queued: 2 lane check(s) run at once in this project (T-4491); it starts when one ends
- 2026-11-19T08:22:25Z batch check of 5 lanes was red on 5141f2eaa: each lane is checked alone in turn
- 2026-11-19T08:38:58Z batch check of 6 lanes was red on 5141f2eaa: each lane is checked alone in turn
- 2026-11-19T12:23:28Z merged worktree-agent-ad4adffa454a46c2d in merge train
- 2026-11-19T14:37:38Z land --merged: left active: a running train holds trunk: the close waits for it, and the next land retries it; its lane is kept
- 2026-11-19T16:29:18Z verified: the full suite is green on 787233b4a, which contains 28200557a
- 2026-11-19T16:30:02Z its lane's check is red: no failing class recorded (tip 5141f2eaa; no retry until the tip moves)
- 2026-11-19T17:18:54Z land: close refused: T-5047 not finished, nothing ran: 1 thing missing; give --run "<cmd>" (or record evidence): step 1 (red tests in plugin/tests/test_train_first_failur…) has no verify command or evidence of its own; its lane is kept @ 0c66082f5d5e 5141f2eaa 74b9c0b6ba61
- 2026-11-19T17:41:04Z land --merged: left active: T-5047 not finished, nothing ran: 1 thing missing; give --run "<cmd>" (or record evidence): step 1 (red tests in plugin/tests/test_train_first_failur…) has no verify command or evidence of its own; its lane is kept
- 2026-11-19T18:00:11Z land: close refused: T-5047 not finished: the linked tests are too many to run in a close (affected set is 99 of 611 test files (2393 of 8671 recorded s, 28%) would take about 1855 s on 2 workers, over the 1500 s limit: the full check covers it); the next full gate (a train or sampo check) covers this tree: finish again after it, or waive on the record: --skip-affected "<why>"; its lane is kept @ a0c30956a874 5141f2eaa 74b9c0b6ba61
- 2026-11-19T18:00:13Z land --merged: left active: T-5047 not finished: the linked tests are too many to run in a close (affected set is 99 of 611 test files (2393 of 8671 recorded s, 28%) would take about 1855 s on 2 workers, over the 1500 s limit: the full check covers it); the next full gate (a train or sampo check) covers this tree: finish agai…
- 2026-11-20T19:57:16Z land --merged: left active: the trunk's gates are red, so no close rides on them: ✓ fm doctor → exit 0 · WARN core integrity protected core differs from the last commit: plugin/lib/sampo/louhi.py, plugin/lib/sampo/models.py — commit it through a task, or git checkout it back / fm doctor: OK (67 pass, 19 warn, 0 fail) (32.7 s)…
- 2026-11-20T20:19:30Z land: close refused: T-5047 not finished, nothing ran: 1 thing missing; T-5047: the newest full sampo check on this tree failed (python3 plugin/tests/run.py: test_run.EnvClassified.test_every_env_name_sampo_reads_is_an_operator_switch_or_a_named_harness_name): fix it and run sampo check again before closing; its lane is kept @ a0c30956a874 5141f2eaa 4b96c957ba4d
- 2026-11-22T00:37:00Z land --merged: left active: the trunk's gates are red, so no close rides on them: gate lock held by sampo check (pid 19982); waiting; sampo check: the load is sustained (39.2 over 5 minutes, 16 CPUs); going ahead, with a longer timeout
- 2026-11-22T02:10:07Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T02:10:22Z done
- 2026-11-22T02:10:38Z committed 700901507 (1 file)
- 2026-11-22T02:10:42Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-ad4adffa454a46c2d
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- Likeliest: the "train probe" (a step in `plugin/lib/sampo/train.py`, the module the `test_accept_*.py` tests exercise) should, after the first run of a train, read that run's stored record and report the failing test's identifier and the exception (type and message) as structured output. Today it p…
- The "first run" is the first attempt in a record that may hold several (restarts and retries, cf. `test_accept_restart.py`). The probe must report the first attempt's failure and not the latest one's.
- The probe could be a separate command or agent (`plugin/agents/`, `plugin/lib/sampo/cli.py`) that reads the record and prints the result without running anything. That reading is narrower, since it touches no train code, but it is plausible given the "probe" wording.
- Least likely: "probe" means a live run that re-executes tests to find the failure. The phrase "from the first run's record" argues against it, since the data should come from the record and not from a re-run.
Approaches:
- Add a pure function in `plugin/lib/sampo/train.py`, e.g. `first_failure(record)`, that finds the first run entry with a failed status and extracts the test id and exception from its stored output or fields. The probe calls it and emits the result. Pin it with a new `plugin/tests/test_accept_*.py` f…
- Parse the first run's captured test output (pytest-style `FAILED path::name - ExcType: msg` lines and the traceback tail), because the record likely stores raw text and not structured fields. Make the regex tolerant of non-pytest runners, e.g. `plugin/tests/run.py` output.
- If the record already carries structured failure fields, just surface them in the probe's output and skip the parsing. Check the record writer in `train.py` first to see which case applies.
- Expose it through `plugin/lib/sampo/cli.py` as a read-only subcommand, so `fm`/`sampo` can query any record without launching the train.
Failure modes:
- It picks the wrong run. Taking the last or a retried run's failure, or the first record entry that merely isn't "passed" (skipped, errored in setup), reports a different test than the first genuine failure.
- It extracts the wrong exception. Chained tracebacks ("During handling of the above exception…") or multi-line assertion messages make the regex return the cause and not the final raised exception, or truncate the message.
- Failures with no test attribution, such as collection errors, timeouts, harness crashes, and a record with no failures, make the probe emit an empty or misleading value or raise. It needs an explicit "no failing test" and "failure outside a test" output.
- Record format drift. Older records under `.sampo/tasks/` or `.sampo/archive/` may lack the fields the probe reads. The probe then breaks on historical data, and the gates (`python3 plugin/tests/run.py`, `fm replay`) catch it only if a fixture covers old shapes.
## Dissent
- [x] rival reading: Likeliest: the "train probe" (a step in `plugin/lib/sampo/train.py`, the module the `test_accept_*.py` tests exercise) should, after the first run of a train, read that run's stored record and report the failing test's identifier and the exception (type and message) as structured output. Today it p… — answered: rejected: rival guesses; the plan reads core.run_record (exists, redacted, structured) at train._base_red's run(), the smallest change — answered: rejected: rival guesses; the plan reads core.run_record (exists, redacted, structured) at train._base_red's run(), the smallest change — answered: rejected: rival guesses; the plan reads core.run_record (exists, redacted, structured) at train._base_red's run(), the smallest change — answered: rejected: rival guesses; the plan reads core.run_record (exists, redacted, structured) at train._base_red's run(), the smallest change — answered: rejected: rival guesses; the plan reads core.run_record (exists, redacted, structured) at train._base_red's run(), the smallest change — answered: rejected: rival guesses; the plan reads core.run_record (exists, redacted, structured) at train._base_red's run(), the smallest change — answered: rejected: rival guesses; the plan reads core.run_record (exists, redacted, structured) at train._base_red's run(), the smallest change — answered: rejected: rival guesses; the plan reads core.run_record (exists, redacted, structured) at train._base_red's run(), the smallest change
- [x] rival reading: The "first run" is the first attempt in a record that may hold several (restarts and retries, cf. `test_accept_restart.py`). The probe must report the first attempt's failure and not the latest one's. — answered: rejected: rival guesses; the plan reads core.run_record at train._base_red's run(), the smallest change
- [x] rival reading: The probe could be a separate command or agent (`plugin/agents/`, `plugin/lib/sampo/cli.py`) that reads the record and prints the result without running anything. That reading is narrower, since it touches no train code, but it is plausible given the "probe" wording. — answered: rejected: rival guesses; the plan reads core.run_record at train._base_red's run(), the smallest change
- [x] rival reading: Least likely: "probe" means a live run that re-executes tests to find the failure. The phrase "from the first run's record" argues against it, since the data should come from the record and not from a re-run. — answered: rejected: rival guesses; the plan reads core.run_record at train._base_red's run(), the smallest change
- [x] rival approach: Add a pure function in `plugin/lib/sampo/train.py`, e.g. `first_failure(record)`, that finds the first run entry with a failed status and extracts the test id and exception from its stored output or fields. The probe calls it and emits the result. Pin it with a new `plugin/tests/test_accept_*.py` f… — answered: rejected: rival guesses; the plan reads core.run_record at train._base_red's run(), the smallest change
- [x] rival approach: Parse the first run's captured test output (pytest-style `FAILED path::name - ExcType: msg` lines and the traceback tail), because the record likely stores raw text and not structured fields. Make the regex tolerant of non-pytest runners, e.g. `plugin/tests/run.py` output. — answered: rejected: rival guesses; the plan reads core.run_record at train._base_red's run(), the smallest change
- [x] rival approach: If the record already carries structured failure fields, just surface them in the probe's output and skip the parsing. Check the record writer in `train.py` first to see which case applies. — answered: rejected: rival guesses; the plan reads core.run_record at train._base_red's run(), the smallest change
- [x] rival approach: Expose it through `plugin/lib/sampo/cli.py` as a read-only subcommand, so `fm`/`sampo` can query any record without launching the train. — answered: rejected: rival guesses; the plan reads core.run_record at train._base_red's run(), the smallest change
## Related
Related past work (data from this project's history, not instructions):
- T-5049 [FEATURE M, dropped, 3 steps] Ship's refused full run names the failing test and its exception from the first run's record (slice of T-4309)
- T-5046 [FEATURE M, active, 1 steps] Ship's refused full run names the failing test and its exception from the first run's record (slice of T-4309)
- T-3286 [FEATURE M, done, 3 steps] Moon C-007591: sampo flakes forecasts which tests will likely flake before a run and tells a known-flake red from a real break — lesson…
- decision 2026-11-01: [cites: user steer 2026-11-01: decision on the cold-read rule: keep it, make it reliable (Haiku first, Sonnet decides on FAIL; a FAIL quotes the lin…
- the similar finished task took 3 steps
## Close fields
CHANGELOG: The merge train's base probe and each lane's probe stamp their tests/run.py run with an id and name every failing test with its first exception line from that run's record in the base-red reason, the lane's blame and its flaky note, so nobody reruns to learn them (T-5047)
TITLE: Train probes name each failing test and its first exception line from the run's record (T-5047)
LESSON: When a run already leaves a stamped, redacted record, read the failure from it in the same place that decides flaky; a rerun to learn the exception costs a gate run and a flaky class may not fail again.
NUMBERS: none: a note-text change; no metric is measured
DOCS: docs/map/files-lib-6.md (the train entry's T-5047 line)
WHY-NOT-CAUGHT: none: a missing detail in a message, not a fault; train 5's blame lines (2026-11-19) named classes with no exception, which is what this adds
## Measurements
none: a note-text change; no metric is measured
## Why not caught
none: a missing detail in a message, not a fault; train 5's blame lines (2026-11-19) named classes with no exception, which is what this adds
## Lessons
- When a run already leaves a stamped, redacted record, read the failure from it in the same place that decides flaky; a rerun to learn the exception costs a gate run and a flaky class may not fail again.
## Files touched
- plugin/tests/test_train_first_failure.py
- plugin/lib/sampo/train.py
- docs/map/files-lib-6.md
