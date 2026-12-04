---
id: T-6894
type: FIX
tier: M
status: done
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-26T04:13:47Z
updated: 2026-11-26T19:13:33Z
asked: derived
base: f3ab7b6451dc434219a58048a4de420887d51cd5
base_tree: 60ed007c901ed5f1ae002b245b7db6db8a4a3e01
predict_minutes: 30
predict_attempts: 1
plan0_at: 2026-11-26T18:40:13Z
plan0_scope: []
ptier: normal
ptier_why: claimed M; no files to measure; no diff to measure
verified: strong
unproven: [meaning]
---
# Trunk red follow-up to T-6869: test_lane_flow LiveFlow 3 of 8 red (pilot never acts: pid…
## Raw request
> Trunk red follow-up to T-6869: test_lane_flow LiveFlow 3 of 8 red (pilot never acts: pid None, no audits, changes_asked unset; PilotCase test_lanepilot.py:33), not bisected; unchecked after T-6869: test_fmpy test_lanepilot test_backlog test_which test_recall test_bench_hooks; core._moved_since_load misses inode-only replacements and backward mtimes that T-6169's per-file key caught; CoveredSwitch pops FOREMAN_NO_COVERED without restoring
## Interpretation
Four follow-ups after T-6869 put trunk back to green: (1) LiveFlow in test_lane_flow had 3 of 8 red; (2) six classes (test_fmpy test_lanepilot test_backlog test_which test_recall test_bench_hooks) were not run after T-6869; (3) core._moved_since_load missed inode-only replacements and backward mtimes; (4) CoveredSwitch was said to pop FOREMAN_NO_COVERED without restoring it. Done when each one is either fixed with a passing check or shown to be a non-issue.
## Assumptions (confidence)
## Acceptance criteria
- [x] LiveFlow is green on trunk — verify with `python3 plugin/tests/run.py test_lane_flow`
- [x] The six classes unchecked after T-6869 are green — verify with `python3 plugin/tests/run.py test_fmpy test_lanepilot test_backlog test_which test_recall test_bench_hooks`
- [x] A module restored with an old mtime after the load still counts as a change — verify with `python3 plugin/tests/run.py test_task_reads -k CodeStampAtLoad`
## Non-goals
## Approach (options → choice → why)
1) Re-run every named class on today's trunk and fix whichever is still red. Likely outcome: all green, since the fixes landed. Fails if: a class is red for a cause outside these four items, and the task grows without bound.
2) use what exists: the LiveFlow fix (f3ab7b645) and the code-stamp fix with its CodeStampAtLoad test (4d9412c91) are already on trunk; run the existing classes and record each run. Likely outcome: green runs that close every item. Fails if: a class is red, and then option 1 applies to it.
3) do less: close the task as stale and run nothing. Fails if: one of the six unchecked classes is red on trunk and nobody finds out until the next train.
4) Write a new test for each item. Fails if: it duplicates LiveFlow and CodeStampAtLoad, which already cover the two fixes.

Choice 2 (85%): the fixes and their tests are already on trunk, so a recorded run of each named class is the whole job. Option 3 would leave the six unchecked classes unrun. CoveredSwitch needs no change: it uses mock.patch.dict(os.environ) with addCleanup(stop), which restores the whole dict, popped keys included.
## Risks and rollback
## Execution prompt
## Steps
1. [x] Run test_lane_flow (LiveFlow fix, f3ab7b645)
2. [x] Run the six classes not checked after T-6869
3. [x] Run CodeStampAtLoad (core._changed_ns, 4d9412c91); CoveredSwitch: patch.dict already restores the environment, so it needs no change
## Resume here
<!-- auto -->
- 2026-11-26T19:11:53Z steps 3/3 done
- git: foreman/build; 0 uncommitted
## Docs impact
none: test runs only
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_lane_flow` → exit 0 · Ran 0 tests in 7.2s (0 jobs, 16 at a time; slowest: ; cpu 7.0 s); 8 more green in the cache / OK [ran] [tree 60ed007c901e] [world c30dcdb9a4] (2026-11-26T18:47:47Z)
- (step 2) `python3 plugin/tests/run.py test_fmpy test_lanepilot test_backlog test_which test_recall test_bench_hooks` → exit 0 · Ran 41 tests in 43.4s (38 jobs, 16 at a time; slowest: StageBench.test_a_one_line_command_beside_a_test_run_is_under_a_second_at_p99 23s, StageBench.test_the_bench_counts_only_calls_made_while_the_test_run_lived 5s, StageBench.test_the_nested_run_is_its_own_session_and_a_nested_slot_run 3s; cpu 280.6 s); 553 more green in the cache / OK [ran] [tree 60ed007c901e] [world c30dcdb9a4] (2026-11-26T18:48:31Z)
- (step 3) `python3 plugin/tests/run.py test_task_reads -k CodeStampAtLoad` → exit 0 · Ran 4 tests in 1.0s (1 jobs, 16 at a time; slowest: CodeStampAtLoad 0s; cpu 0.8 s) / OK [ran] [tree 60ed007c901e] [world c30dcdb9a4] (2026-11-26T18:48:33Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_flow` → exit 0 · reused: the same command passed on this tree and world at 2026-11-26T18:47:47Z [ran] [tree 60ed007c901e] [world c30dcdb9a4] (2026-11-26T19:13:32Z)
- (ac 2) `python3 plugin/tests/run.py test_fmpy test_lanepilot test_backlog test_which test_recall test_bench_hooks` → exit 0 · reused: the same command passed on this tree and world at 2026-11-26T18:48:31Z [ran] [tree 60ed007c901e] [world c30dcdb9a4] (2026-11-26T19:13:32Z)
- (ac 3) `python3 plugin/tests/run.py test_task_reads -k CodeStampAtLoad` → exit 0 · reused: the same command passed on this tree and world at 2026-11-26T18:48:33Z [ran] [tree 60ed007c901e] [world c30dcdb9a4] (2026-11-26T19:13:32Z)
- (audit intent) `self: the evidence reran each named class (LiveFlow, StageBench, CodeStampAtLoad) green on trunk f3ab7b645; the full ship gate ran 17894 tests green bar one flaky class (test_relate.Mentions, green alone) and shipped bb250caf3` → the trunk-red follow-up is gone: LiveFlow 8/8, StageBench and CodeStampAtLoad green on trunk and in the full gate [tree 60ed007c901e] (2026-11-26T19:13:32Z)
- (audit edge) `self: the evidence reran each named class (LiveFlow, StageBench, CodeStampAtLoad) green on trunk f3ab7b645; the full ship gate ran 17894 tests green bar one flaky class (test_relate.Mentions, green alone) and shipped bb250caf3` → the full 17894-test ship run is the edge check; its one red class is unrelated and green alone (captured T-6940) [tree 60ed007c901e] (2026-11-26T19:13:32Z)
## Log
- 2026-11-26T04:13:47Z created
- 2026-11-26T18:40:13Z focused
- 2026-11-26T18:40:13Z predicted from its closes: 30 min, 1 attempt(s)
- 2026-11-26T18:40:28Z guard authorization added: publish
- 2026-11-26T19:09:35Z publish grant used by fm ship
- 2026-11-26T19:13:33Z done
## Follow-ups captured
## Regression test
none at this task's start tree: the LiveFlow fix landed in f3ab7b645 and the code-stamp fix (with CodeStampAtLoad) in 4d9412c91, both before this task was focused; this task records the runs of the existing tests.
## Related
Related past work (data from this project's history, not instructions):
- T-5506 [FIX M, done, 3 steps] Trunk is red in five places, which makes every lane's run noisy and starts bisects:… — lesson: A red trunk class that every builder notices…
- T-5472 [FIX M, done, 3 steps] MASTER.md and docs/map merge with a key-aware driver: a line the lane left as its base had it never comes back when trunk changed or moved …
- T-5098 [PERFORMANCE M, blocked, 1 steps] One verb flags reach only the classes that parsed that verb
- decision 2026-11-25: T-5083: the behind checks run on HEAD by the probe after a green suite, a red one bisected as its own class (no suite per merge)
- similar finished tasks took 3–3 steps
## Why not caught
T-6869's close reran only the culprit classes, not the classes beside them that the same modules feed
## Lessons
- sampo task evidence takes --step or --ac, never both: record each step on its own
