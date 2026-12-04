---
id: T-3936
type: FIX
tier: S
status: done
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-08T16:01:05Z
updated: 2026-11-09T10:02:45Z
builder_model: haiku
base: ba0d43dec7c686cf1743798c39f288a174b24a56
base_tree: 5c36e2e359fd83ebd66b4be2fa170da15b142de4
predict_minutes: 18
predict_attempts: 1
plan0_at: 2026-11-08T16:36:36Z
plan0_scope: []
builder_returned: 2026-11-08T17:04:48Z
lane_stop: merged 2026-11-08T18:11:06Z
lane_verified: d10ad8270a3acf7d8f4fafc55db9495f28124a2b
verified: strong
---
# run.py's deadline turns load into false failures: under load the affected gate stops at…
## Raw request
> run.py's deadline turns load into false failures: under load the affected gate stops at its deadline and reports hundreds of unrelated classes as failed (T-3920's builder: 613 classes failed, each passes alone); a class cut off by the deadline must read 'not run' (and the gate say incomplete), never 'failed'
## Interpretation
Reading A (chosen): the affected gate's summary lumps deadline cuts and load kills in with regressions, so builders read 613 failures and rerun everything, adding load (a feedback loop). Fix the reporting and give load kills one solo retry. Reading B: shorten or remove the deadline. Rejected: the deadline protects lanes from a stuck gate.
## Assumptions (confidence)
## Acceptance criteria
- [x] a run with one real failure plus classes cut off by its deadline prints FAILED counting only the real failure, lists the cut classes apart as 'not run (deadline): N', and exits 1; a run whose only non-green classes were cut exits 124 and says incomplete — verify with `python3 plugin/tests/run.py test_run`
- [x] a class killed at the per-class cap (T-1808) while the host load was over 1.5 per CPU is retried once alone after the pool drains; passing alone, it reads 'passed alone (load X)', not failed — verify with `python3 plugin/tests/run.py test_run`
## Non-goals
## Approach (options → choice → why)
1. Do less: only split the FAILED line into failed / not run (deadline). Fails if: load kills at the 480 s cap still read failed. Likely outcome: half the false failures stay. 2. Chosen: split the summary, plus one solo retry for a cap-kill under high load (core host_load). Fails if: a genuine hang costs one extra cap. Likely outcome: false failures drop to none, at most one extra run per killed class. 3. Lengthen the cap under load. Fails if: a real hang blocks the gate longer. Likely outcome: slower gates.
## Risks and rollback
## Execution prompt
## Steps
1. [x] red: tests in test_run.py for the split summary (1 real + N cut → FAILED 1, exit 1; only cut → exit 124 'incomplete') and the solo retry of a load cap-kill
2. [x] fix in plugin/tests/run.py: summary and exit split; collect cap-killed classes, retry each alone once when host load > 1.5/CPU
3. [x] nice -n 10 python3 plugin/tests/run.py test_run test_run_cache test_ci_annotations test_slots, then commit
## Resume here
## Docs impact
none: runner-internal reporting; no doc names the summary line.
## Verification evidence
- (audit self) `read run.py summary/retry diff and its readers (cli._timed_out endswith, train._red/_LISTED/_CUT, core failing classes)` → clean after fix: last line byte-identical, cut classes listed as 'not run class:' which the train still runs, core reads only failed class lines; cap-kill retried once alone only when load per CPU > 1.5 [tree cb2ac1283a5c] (2026-11-08T17:05:46Z)
- `python3 plugin/tests/run.py test_lane_train test_run` → ✗ exit 1 · Ran 244 tests in 90.6s (72 jobs, 16 at a time; slowest: Train 23s, AffectedGate 17s, PerTestJobs 16s; cpu 99.0 s) / FAILED (4 classes: test_lane_train.Train, test_lane_train.RedNames, test_run.Deadlin (start tree + this task's tests) [ran] [tree 58cbf3648344] [world 3c28630d6b] (2026-11-09T09:54:33Z)
- `python3 plugin/tests/run.py test_lane_train test_run` → exit 0 · Ran 130 tests in 56.8s (98 jobs, 16 at a time; slowest: Train.test_probes_run_three_at_once_and_leave_out_what_a_serial_run_does 8s, PerTestJobs.test_a_killed_class_is_timed_and_split_next_run 6s, Rec [ran] [tree 58cbf3648344] [world 3c28630d6b] (2026-11-09T09:54:33Z)
- (ac 1) `python3 plugin/tests/run.py test_run` → exit 0 · Ran 105 tests in 9.2s (61 jobs, 16 at a time; slowest: Recorder 5s, PerTestJobs.test_a_killed_class_is_timed_and_split_next_run 5s, Ship 4s; cpu 56.2 s); 136 more green in the cache / OK [ran] [tree 72f9c4920c61] [world 3c28630d6b] (2026-11-09T10:02:30Z)
- (ac 2) `python3 plugin/tests/run.py test_run` → exit 0 · Ran 105 tests in 9.2s (61 jobs, 16 at a time; slowest: Recorder 5s, PerTestJobs.test_a_killed_class_is_timed_and_split_next_run 5s, Ship 4s; cpu 56.2 s); 136 more green in the cache / OK [ran] [tree 72f9c4920c61] [world 3c28630d6b] (2026-11-09T10:02:30Z)
- (step 1) `python3 plugin/tests/run.py test_run` → exit 0 · Ran 105 tests in 9.2s (61 jobs, 16 at a time; slowest: Recorder 5s, PerTestJobs.test_a_killed_class_is_timed_and_split_next_run 5s, Ship 4s; cpu 56.2 s); 136 more green in the cache / OK [ran] [tree 72f9c4920c61] [world 3c28630d6b] (2026-11-09T10:02:30Z)
- (step 2) `python3 plugin/tests/run.py test_run` → exit 0 · Ran 105 tests in 9.2s (61 jobs, 16 at a time; slowest: Recorder 5s, PerTestJobs.test_a_killed_class_is_timed_and_split_next_run 5s, Ship 4s; cpu 56.2 s); 136 more green in the cache / OK [ran] [tree 72f9c4920c61] [world 3c28630d6b] (2026-11-09T10:02:30Z)
- (step 3) `python3 plugin/tests/run.py test_run` → exit 0 · Ran 105 tests in 9.2s (61 jobs, 16 at a time; slowest: Recorder 5s, PerTestJobs.test_a_killed_class_is_timed_and_split_next_run 5s, Ship 4s; cpu 56.2 s); 136 more green in the cache / OK [ran] [tree 72f9c4920c61] [world 3c28630d6b] (2026-11-09T10:02:30Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 797279a9f)` → as recorded before the merge, after lane tip 797279a9f [tree 72f9c4920c61] (2026-11-09T10:02:30Z)
## Log
- 2026-11-08T16:01:05Z created
- 2026-11-08T16:06:32Z set priority=urgent
- 2026-11-08T16:06:33Z 2026-11-08 16:2x: hit 3 builders in an hour (T-3920 613 classes, T-3922 413, T-3280 silent exit): each reruns, adding load that causes more deadline cut-offs, a feedback loop; the train's gate stays the authority meanwhile
- 2026-11-08T16:27:29Z planned: it has criteria and steps
- 2026-11-08T16:36:21Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-3936.builder.md
- 2026-11-08T16:36:36Z focused
- 2026-11-08T16:36:36Z predicted from its closes: 18 min, 1 attempt(s)
- 2026-11-08T17:01:34Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-08T17:04:48Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-08T18:11:06Z merged worktree-agent-ad57b9c50a4326dd1 in merge train
- 2026-11-08T18:12:23Z verified: the full suite is green on 525e41615, which contains d10ad8270
- 2026-11-08T20:52:04Z land: close refused: T-3936 not finished, nothing ran:; no red→green proof: sampo task prove T-3936 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-3936 --run "<test cmd>", both times), or say why there is none (sampo task set T-3936 --section "Regression test" --text "none: <why>"); its lane is kept @ 00f9f56823af 797279a9f
- 2026-11-09T02:57:39Z land: close refused: T-3936 not finished, nothing ran:; no red→green proof: sampo task prove T-3936 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-3936 --run "<test cmd>", both times), or say why there is none (sampo task set T-3936 --section "Regression test" --text "none: <why>"); its lane is kept @ 00f9f56823af 797279a9f
- 2026-11-09T09:30:53Z land: close refused: T-3936 not finished, nothing ran:; no red→green proof: sampo task prove T-3936 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-3936 --run "<test cmd>", both times), or say why there is none (sampo task set T-3936 --section "Regression test" --text "none: <why>"); its lane is kept @ 00f9f56823af 797279a9f
- 2026-11-09T10:02:39Z done
- 2026-11-09T10:02:42Z committed bf24176e9 (1 file)
- 2026-11-09T10:02:45Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-ad57b9c50a4326dd1
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3757 [FIX M, active, 4 steps] Performance stays fixed: a CPU regression gate on every merge. The user asked why CPU is…
- T-3765 [RESEARCH M, done, 4 steps] How come you never did that either? also, what about in addition to the classifier model… — lesson: A grounding agent that runs out of…
- T-3602 [FEATURE M, done, 4 steps] PERFORMANCE merge blame without reruns (user 2026-11-06: why rerun tests to find which… — lesson: Narrow a rerun to the failing tests o…
- decision 2026-11-06: Post-merge suite paused for the serial landing run: its auto-revert reverted T-3410 (0cad059e5, a MASTER.md bullet) on load-only failures (CheckSkip…
- similar past tasks were M: consider --tier M
## Close fields
CHANGELOG: run.py's summary now counts only real failures under FAILED and lists classes the deadline cut as "not run (deadline): N" (exit 124 when nothing else failed), and a class killed at the per-class cap on a loaded host is retried once alone and reads "passed alone" instead of failed (T-3936).
TITLE: run.py: deadline cuts read "not run", load cap-kills retry once alone (T-3936)
LESSON: A gate's summary must separate "didn't run" from "failed", or builders read load as regressions and rerun everything, adding load.
NUMBERS: none: no before/after measurement was taken; this changes how the runner reports and retries, not how fast it runs.
DOCS: none: runner-internal reporting; no doc names the summary line.
## Measurements
none: no before/after measurement was taken; this changes how the runner reports and retries, not how fast it runs.
## Lessons
- A gate's summary must separate "didn't run" from "failed", or builders read load as regressions and rerun everything, adding load.
## Files touched
- .fm-scratch/edit.json
- plugin/tests/test_run.py
- .fm-scratch/edit2.json
- plugin/tests/run.py
- .fm-scratch/e3.json
- plugin/lib/sampo/train.py
- plugin/tests/test_lane_train.py
