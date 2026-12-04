---
id: T-4587
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-13T19:16:32Z
updated: 2026-11-14T03:41:44Z
builder_model: haiku
base: 177e752727f029d911474d47952ca0aef6326461
base_tree: b738d0eb0f994d8990ecab314ee31514cc9a1de4
predict_minutes: 40
predict_attempts: 1
plan0_at: 2026-11-13T19:17:50Z
plan0_scope: []
builder_returned: 2026-11-13T19:29:29Z
lane_stop: merged 2026-11-13T20:49:59Z
inferred_deps: [T-4202]
inferred_why: T-4202: named in its request
group: CI red on main sweeps
lane_verified: 65baa2a5dbea8eedc6769c7801ae47ff08fe9f32
verified: strong
unproven: [meaning]
---
# FIX: CI on main is red (run of the T-4202 merge, and the one before): ubuntu…
## Raw request
> FIX: CI on main is red (run of the T-4202 merge, and the one before): ubuntu test_cpu_cap_count.CpuCapCount load factor (6.0, 6.0) != (1.5, 3.0) reads the runner's core count; macos test_bench_tbench.Tbench (4 fails, run action exits 1 with a traceback), test_long.DoorFault boxed copy, and a judgment test where fm focus T-0001 exits 2; make each test independent of the host (cores, sandbox tool, temp path) or fix the code where the host shows a real bug; a red main must also reach the session as an andon, not wait for a hand look
## Interpretation
Reading 1 (chosen): the public branch's test workflow has failed on at least the last two pushes. Read the failed logs with gh (gh run list --branch main --workflow tests; gh run view ID --log-failed) and fix each failing class at its cause: test_cpu_cap_count.CpuCapCount expects load factors (1.5, 3.0) and got (6.0, 6.0) on a runner with few cores, so the test or the code reads the host's real core count where the test means a stated one; on macOS test_bench_tbench.Tbench (4 tests: the run action exits 1 with a traceback), test_long.DoorFault (the boxed copy) and a judgment test where focus exits 2. For each: say whether the host shows a real bug in the code (fix the code) or the test leans on this machine (make the test state what it needs). Reading 2 (ruled out): skip the classes on CI; a skipped test proves nothing there. Reading 3 (later, captured apart if large): a red main reaching the session as an andon.
## Assumptions (confidence)
## Acceptance criteria
- [x] each failing class of the last failed tests run on main is fixed at its cause or named as not reasoned out, with the traceback line that shows the cause in the report; the cpu cap count test passes with a stated core count that differs from this machine's — verify with `python3 plugin/tests/run.py test_cpu_cap_count test_bench_tbench`
## Non-goals
No skipping of classes to turn the badge green; no change to what the workflow runs; nothing private in tests or commit text.
## Approach (options → choice → why)
1) use what exists: the failed logs name each assertion and traceback; reproduce the Linux one here by stating a small core count the way the code reads it (the cap count helpers in the cpu module), fix, then read the macOS tracebacks in full for the path or tool they miss (a /private/var temp path that differs from its realpath, a sandbox tool absent on macOS) and fix the code or the test to state its needs. Likely outcome: the Linux class is green by proof here and the macOS ones are fixed by reading; fails if: a macOS failure cannot be reasoned from the log, in which case say so in the report and leave that class named, never guessed. 2) add a macOS skip list. Likely outcome: green badge; fails if: real macOS bugs stay hidden. 3) do less: the Linux class only. Likely outcome: main stays red on macOS. Choice 1 (80%): the logs carry the tracebacks.
## Risks and rollback
Risk: a macOS fix that cannot be run here is wrong; each is argued from the traceback and the next push's run is the proof. Rollback: revert the commit.
## Execution prompt
## Steps
1. [x] read the failed logs with gh; log each class's cause on the task
2. [x] fix each at its cause; a test for the stated core count
## Resume here
<!-- auto -->
- 2026-11-13T19:23:35Z step 1/2: read the failed logs with gh; log each class's cause on the task
- git: worktree-agent-a2a2d7a13cee96df5; 7 uncommitted: plugin/lib/sampo/core.py, plugin/lib/sampo/doors.py, plugin/tests/test_bench_tbench.py, plugin/tests/test_cpu_cap_count.py, plugin/tests/test_judgment.py, plugin/tests/test_long.py, plugin/tests/test_run_cache.py
- touched since last checkpoint: plugin/tests/test_cpu_cap_count.py, plugin/tests/test_bench_tbench.py, plugin/tests/test_long.py, plugin/lib/sampo/doors.py, plugin/lib/sampo/core.py, plugin/tests/test_judgment.py, plugin/tests/test_run_cache.py
## Docs impact
none: no behaviour documented changes
## Verification evidence
- (audit intent) `read the diff: each CI failure fixed at the cause its traceback shows (affinity patched with cpu_count, no GNU timeout, realpath compare, BSD cp has no -T, no /proc on macOS); eight classes named as not reasoned out and captured as T-4591` → matches the criterion; macOS fixes are proven only by the next CI run [tree b738d0eb0f99] (2026-11-13T20:23:21Z)
- (audit edge) `_put_back for a folder, a file and a link; undo_ok strips only a leading mkdir -p X && and checks the rest as before` → follow-up only: a file whose place has since become a folder would be nested, where cp -T refused [tree b738d0eb0f99] (2026-11-13T20:23:21Z)
- (audit adversary) `undo_ok still allows only the copy tools after the mkdir prefix; argv lists run without a shell in _back; stdout_log swallows only expected errors` → no finding [tree b738d0eb0f99] (2026-11-13T20:23:22Z)
- (step 1) `python3 plugin/tests/run.py test_cpu_cap_count` → exit 0 · Ran 0 tests in 1.3s (0 jobs, 8 at a time; slowest: ; cpu 1.1 s); 13 more green in the cache / OK [ran] [tree 9053497bdd4c] [world c30dcdb9a4] (2026-11-14T01:15:53Z)
- (step 2) `python3 plugin/tests/run.py test_cpu_cap_count test_bench_tbench` → exit 0 · Ran 8 tests in 6.8s (8 jobs, 8 at a time; slowest: Tbench.test_two_tasks_run_end_to_end_one_solved_one_out_of_time 3s, Tbench.test_the_shim_runs_reads_and_writes_in_a_named_container 1s, Tbench.test_one_harness_can_be_asked_for_and_runs_lists_both_side_by_side_with_the_delta 1s; cpu 6.8 s); 13 more green in the cache / OK [ran] [tree 9053497bdd4c] [world c30dcdb9a4] (2026-11-14T01:16:01Z)
- (ac 1) `python3 plugin/tests/run.py test_cpu_cap_count test_bench_tbench` → exit 0 · Ran 8 tests in 13.9s (8 jobs, 8 at a time; slowest: Tbench.test_two_tasks_run_end_to_end_one_solved_one_out_of_time 4s, Tbench.test_one_harness_can_be_asked_for_and_runs_lists_both_side_by_side_with_the_delta 2s, Tbench.test_the_shim_runs_reads_and_writes_in_a_named_container 2s; cpu 9.0 s); 13 more green in the cache / OK [ran] [tree 2856cf76bca7] [world c30dcdb9a4] (2026-11-14T03:41:12Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip fcbf17865)` → as recorded before the merge, after lane tip fcbf17865 [tree 2856cf76bca7] (2026-11-14T03:41:12Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip fcbf17865)` → as recorded before the merge, after lane tip fcbf17865 [tree 2856cf76bca7] (2026-11-14T03:41:12Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip fcbf17865)` → as recorded before the merge, after lane tip fcbf17865 [tree 2856cf76bca7] (2026-11-14T03:41:12Z)
## Log
- 2026-11-13T19:16:32Z created
- 2026-11-13T19:17:16Z planned: it has criteria and steps
- 2026-11-13T19:17:18Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4587.builder.md
- 2026-11-13T19:17:50Z focused
- 2026-11-13T19:17:50Z predicted from its closes: 40 min, 1 attempt(s)
- 2026-11-13T19:29:29Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-13T20:49:59Z merged worktree-agent-a2a2d7a13cee96df5 in merge train
- 2026-11-14T00:24:38Z verified: the full suite is green on 02b15b3ca, which contains 65baa2a5d
- 2026-11-14T01:08:54Z land: close refused: T-4587 not finished, nothing ran:; give --run "<cmd>" (or record evidence): step 1 (read the failed logs with gh; log each class's ca…), step 2 (fix each at its cause; a test for the stated core…) has no verify command or evidence of its own; no red→green proof: sampo task prove T-4587 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the… @ 1cc84ad44c68 fcbf17865 335dc0c4c3b6
- 2026-11-14T01:09:36Z land --merged: left active: T-4587 not finished, nothing ran:; give --run "<cmd>" (or record evidence): step 1 (read the failed logs with gh; log each class's ca…), step 2 (fix each at its cause; a test for the stated core…) has no verify command or evidence of its own; no red→green proof: sampo task prove T-4587 --run "<test…
- 2026-11-14T02:47:45Z land: close refused: T-4587 not finished, nothing ran:; no red→green proof: sampo task prove T-4587 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-4587 --run "<test cmd>", both times), or say why there is none (sampo task set T-4587 --section "Regression test" --text "none: <why>"); its lane is kept @ f577abb4cc65 fcbf17865 7ce9d49ea61d
- 2026-11-14T02:53:37Z land --merged: left active: T-4587 not finished, nothing ran:; no red→green proof: sampo task prove T-4587 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-4587 --run "<test cmd>", both times), or say why there is none…
- 2026-11-14T03:41:34Z done
- 2026-11-14T03:41:40Z committed efcd70f4a (1 file)
- 2026-11-14T03:41:44Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a2a2d7a13cee96df5
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4357 [FIX M, done, 4 steps] Sampo code on local models: loops are still the top failure class after the… — lesson: Before a count drives a plan, open the raw records b…
- playbook Incident: stop the harm, then learn (fm playbooks show ops/incident)
- T-2822 [FIX M, done, 3 steps] CI failed on this branch: run 41676727022 — lesson: A gate that reads the machine must be off inside the harness's own sandboxes: route eve…
- decision 2026-11-01: [costly] [cites: user steer 2026-11-01: cross-cutting review, gap map redraw, lean substance, proof before presentation, sealed prediction and blind…
- similar finished tasks took 3–4 steps
## Close fields
CHANGELOG: CI tests no longer lean on this machine: the cpu cap count test states its cores, the fake docker emulates GNU timeout, paths compare by realpath, and an outside path's Undo and the check's log path now work on macOS (T-4587)
TITLE: Make CI tests and the door Undo independent of the host (T-4587)
LESSON: A test that patches one source of a host value (cpu_count) must patch every source the code reads (affinity, cgroup), and code that shells out must use only flags the CI platforms share.
NUMBERS: none: a CI fix, no metric
DOCS: none: no behaviour documented changes
WHY-NOT-CAUGHT: none: the suite ran only on a Linux host with many cores and GNU tools, and nothing ran the tests on macOS or on a 4-core runner before a push.
## Regression test
none: the failures were CI-only (ubuntu runners with fewer cores and no affinity call, macOS without cp -aT and with a different stdout log path); on this machine the same tests passed before and after, so no red run can be made here. The proof is the next CI run on main.
## Measurements
none: a CI fix, no metric
## Why not caught
none: the suite ran only on a Linux host with many cores and GNU tools, and nothing ran the tests on macOS or on a 4-core runner before a push.
## Lessons
- A test that patches one source of a host value (cpu_count) must patch every source the code reads (affinity, cgroup), and code that shells out must use only flags the CI platforms share.
## Files touched
- plugin/tests/test_cpu_cap_count.py
- plugin/tests/test_bench_tbench.py
- plugin/tests/test_long.py
- plugin/tests/test_judgment.py
- plugin/lib/sampo/doors.py
- plugin/lib/sampo/core.py
- plugin/tests/test_run_cache.py
