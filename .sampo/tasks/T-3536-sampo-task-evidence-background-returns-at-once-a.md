---
id: T-3536
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: self
created: 2026-11-06T21:55:01Z
updated: 2026-11-18T11:39:46Z
base: b3a6f450dbaf518f159e30396e09f61330310d82
base_tree: 0200ff70c8ef605015f89f1ee5e4dece548ea0ba
predict_minutes: 4
predict_attempts: 1
plan0_at: 2026-11-07T00:37:42Z
plan0_scope: []
lane_stop: merged 2026-11-18T10:02:07Z
lane_verified: 41398d294b8d94426f24e55be0ab4e5397e96ff8
verified: strong
unproven: [docs]
---
# Sampo task evidence --background returns at once and sampo task wait ID prints the…
## Raw request
> FEATURE: sampo task evidence --background returns at once and sampo task wait ID prints the recorded result: 36 builder calls ended in a timed-out tail (exit 124) waiting on foreground evidence runs past the 120 s tool limit (cli.py:823-826)
## Interpretation
Reading 1: --background starts the same foreground evidence run detached (it records its own evidence when it ends), prints where and how to wait, and returns at once; sampo task wait ID [--timeout S] blocks until that task's pending background runs end and prints their results (0 all passed, 1 any failed, 124 still running at the timeout). Reading 2 (ruled out): only a shorter default timeout on the foreground run; it would cut long test runs short instead of letting them finish.
## Assumptions (confidence)
## Acceptance criteria
- [x] --background returns at once and the detached run records the evidence; sampo task wait prints its result with exit 0 on pass, 1 on fail, 124 on timeout — verify with `nice -n 10 python3 plugin/tests/run.py test_evidence_background`
## Non-goals
## Approach (options → choice → why)
1) Re-exec the same sampo task evidence argv minus --background, detached (start_new_session), under a sh wrapper that writes its exit code beside a marker JSON in the project state dir; wait polls the markers. Likely outcome: one recording path, no daemon; fails if: the child is killed (wait reports it lost). 2) use what exists: Claude Code's run_in_background on the foreground call; fails if: the builder forgets it (36 timed-out calls show it does) and there is no sampo verb to read the result. 3) do less: a help line telling builders to background long runs; fails if: the same 36 misses keep happening. 4) a daemon job queue; fails if: one more long-lived process to keep alive. Choice 1 (85%): reuses the foreground path unchanged, survives the caller's exit, plain files wait reads and clears.
## Risks and rollback
## Execution prompt
## Steps
1. [x] Failing tests for --background and task wait
2. [x] Implement --background (detached re-exec + marker) and sampo task wait
3. [x] Builder-facing docs/help line for background evidence
## Resume here
## Docs impact
the verb's help text, MASTER.md and the docs map
## Verification evidence
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_evidence_background` → red as expected (exit 1) · Ran 4 tests in 2.9s (1 jobs, 16 at a time; slowest: Background 1s) / FAILED (1 classes: test_evidence_background.Background) [ran] [tree a36d540d6404] [world 2f1906870a] (2026-11-07T00:37:52Z)
- (step 2) `nice -n 10 python3 plugin/tests/run.py test_evidence_background` → ✗ exit 1 · Ran 4 tests in 22.2s (1 jobs, 16 at a time; slowest: Background 5s) / FAILED (1 classes: test_evidence_background.Background) [ran] [tree 548d77834ece] [world 2f1906870a] (2026-11-07T00:38:51Z)
- (step 2) `nice -n 10 python3 plugin/tests/run.py test_evidence_background` → exit 0 · Ran 4 tests in 65.2s (4 jobs, 16 at a time; slowest: Background.test_wait_gives_124_while_it_runs_then_the_result 2s, Background.test_it_returns_before_the_run_ends_and_wait_prints_the_recorded_pass 2 [ran] [tree fc29ea54b53f] [world 2f1906870a] (2026-11-07T00:41:56Z)
- (step 3) `nice -n 10 python3 plugin/tests/run.py test_docs test_which test_map test_audit test_cli_ergonomics` → ✗ exit 1 · Ran 208 tests in 31.9s (52 jobs, 16 at a time; slowest: Fences 17s, DesignLens 17s, AuditRun 9s) / FAILED (1 classes: test_docs.PluginFiles) [ran] [tree 8f1e9f30d214] [world 2f1906870a] (2026-11-07T00:42:49Z)
- (step 3) `nice -n 10 python3 plugin/tests/run.py test_docs test_which test_map test_audit test_cli_ergonomics test_doctor` → exit 0 · Ran 327 tests in 78.6s (160 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 9s, ViewsRepair 9s, LockProbe 5s) / OK [ran] [tree 40773ff9a269] [world 2f1906870a] (2026-11-07T00:44:18Z)
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_evidence_background` → exit 0 · Ran 4 tests in 3.6s (1 jobs, 16 at a time; slowest: Background 3s) / OK [ran] [tree 40773ff9a269] [world 2f1906870a] (2026-11-07T00:44:27Z)
- (step 2) `nice -n 10 python3 plugin/tests/run.py test_evidence_background` → exit 0 · Ran 6 tests in 15.9s (1 jobs, 16 at a time; slowest: Background 8s) / OK [ran] [tree e73d5558d80b] [world 2f1906870a] (2026-11-07T00:51:04Z)
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_evidence_background test_evidence_quality test_finish_reuse` → exit 0 · Ran 28 tests in 62.0s (11 jobs, 16 at a time; slowest: Bench 12s, FinishReuse 6s, Assume 3s) / OK [ran] [tree e73d5558d80b] [world 2f1906870a] (2026-11-07T00:52:13Z)
- (audit intent) `reviewer read the diff against the criteria` → --background reruns argv detached; wait exits 0, 1 or 124; six tests [tree 9800700d165d] (2026-11-18T04:05:12Z)
- (audit adversary) `reviewer traced child argv, abbreviations, timeout, orphans, env` → no recursive spawn (allow_abbrev off), 300 s child timeout, 24 h prune, a killed child is a failure [tree 9800700d165d] (2026-11-18T04:05:12Z)
- (audit maintainer) `reviewer read the cli, MASTER, docs map and fm-builder hunks` → both sides kept [tree 9800700d165d] (2026-11-18T04:05:12Z)
- (audit intent) `re-read the lane tip 8bd5d857d against the criteria` → met: the background rerun and wait are unchanged; the tip only classifies FOREMAN_EVIDENCE_TREE [tree 65a653555d19] (2026-11-18T10:17:39Z)
- (audit adversary) `could a test now see an outer evidence run's tree?` → held: as an operator switch run.py strips it from every test's env, which is the point of the line [tree 65a653555d19] (2026-11-18T10:17:39Z)
- (audit maintainer) `read 8bd5d857d (run.py, one line)` → held: test_run.EnvClassified green on trunk after train 2 [tree 65a653555d19] (2026-11-18T10:17:39Z)
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_evidence_background` → exit 0 · Ran 0 tests in 2.2s (0 jobs, 8 at a time; slowest: ; cpu 2.0 s); 6 more green in the cache / OK [ran] [tree 39cfade3de78] [world c30dcdb9a4] (2026-11-18T11:37:58Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 8bd5d857d)` → as recorded before the merge, after lane tip 8bd5d857d [tree 39cfade3de78] (2026-11-18T11:37:58Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 8bd5d857d)` → as recorded before the merge, after lane tip 8bd5d857d [tree 39cfade3de78] (2026-11-18T11:37:58Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 8bd5d857d)` → as recorded before the merge, after lane tip 8bd5d857d [tree 39cfade3de78] (2026-11-18T11:37:58Z)
- (audit intent) `a reviewer pass per lens on the lane diff before train 2, re-read at the lane tip at 04:17 (recorded on the task); landed through train 2's gate` → met; --background reruns the argv detached and wait exits 0, 1 or 124; the tip only classifies FOREMAN_EVIDENCE_TREE [tree 595525860cea] (2026-11-18T11:39:32Z)
- (audit adversary) `a reviewer pass per lens on the lane diff before train 2, re-read at the lane tip at 04:17 (recorded on the task); landed through train 2's gate` → no recursive spawn (allow_abbrev off), a 300 s child timeout, a 24 h prune, a killed child counts as a failure (held) [tree 595525860cea] (2026-11-18T11:39:32Z)
## Log
- 2026-11-06T21:55:01Z created
- 2026-11-07T00:31:15Z planned: it has criteria and steps
- 2026-11-07T00:37:22Z lane: ~/.claude/foreman.lanes/T-3536 on foreman/T-3536
- 2026-11-07T00:37:40Z focused
- 2026-11-07T00:37:42Z predicted from its closes: 4 min, 1 attempt(s)
- 2026-11-08T06:09:32Z land: parked: conflicts with foreman/build: docs/map/ops-1.md
- 2026-11-18T03:25:18Z focused
- 2026-11-18T04:05:13Z check started on 071bbaf4e (pid 1206935, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-3536.log)
- 2026-11-18T04:19:59Z check queued: 2 lane check(s) run at once in this project (T-4491); it starts when one ends
- 2026-11-18T10:02:07Z merged foreman/T-3536 in merge train
- 2026-11-18T10:07:40Z verified: the full suite is green on 598919ed6, which contains 41398d294
- 2026-11-18T10:12:51Z land --merged: left active: its audits predate the lane tip 8bd5d857d: review it again
- 2026-11-18T11:38:12Z done
- 2026-11-18T11:38:15Z committed a929a82e5 (1 file)
- 2026-11-18T11:38:23Z lane removed: ~/.claude/foreman.lanes/T-3536
- 2026-11-18T11:39:46Z done
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- playbook Docs: task-first pages, examples that run (fm playbooks show context/docs)
- research T-2878-taxonomy: Louhi's smith arm, `sampo exam run RUN --agent smith --model PROFILE --split all --limit 44`, on seeded exam runs of the
- T-3297 [PERFORMANCE L, done, 4 steps] PERF part 1: one slot pool for every test run on the machine, a fork server for the tests' fm calls, a perf bench, and a builder ce…
- decision 2026-10-30: [revisited: long-horizon tier is the deciding end-of-run score] [cites: the user's steer 2026-10-30: standing rules for the rest of the genesis run]…
- similar past tasks were L: consider --tier L
- the similar finished task took 4 steps
## Close fields
CHANGELOG: sampo task evidence --background returns at once and records the run when it ends; sampo task evidence wait ID exits 0 (passed), 1 (failed) or 124 (still running) (T-3536).
TITLE: Evidence runs in the background and is waited on (T-3536)
LESSON: A detached rerun of a verb needs its own child timeout, a prune of old records, and a killed child counted as a failure, or a background run reads as green forever.
DOCS: the verb's help text, MASTER.md and the docs map
## Lessons
- A detached rerun of a verb needs its own child timeout, a prune of old records, and a killed child counted as a failure, or a background run reads as green forever.
- A detached rerun of a verb needs its own child timeout, a prune of old records, and a killed child counted as a failure, or a background run reads as green forever.
## Files touched
- CHANGELOG.md
- docs/map/guide-1.md
- plugin/agents/fm-builder.md
- plugin/tests/run.py
- plugin/tests/test_evidence_background.py
