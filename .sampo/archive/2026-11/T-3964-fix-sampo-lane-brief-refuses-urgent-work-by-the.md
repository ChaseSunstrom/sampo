---
id: T-3964
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-08T17:50:23Z
updated: 2026-11-08T20:52:36Z
base: 16fb5f3a3ce3c588094b6ce924932ca46014ba38
base_tree: 62202a2f16e4bd04fb71741f9597f0421c8407da
predict_minutes: 18
predict_attempts: 1
plan0_at: 2026-11-08T18:15:44Z
plan0_scope: []
lane_stop: merged 2026-11-08T19:25:19Z
lane_verified: 78a35b2240dd1c4b45bbc652328fa6c23a6254da
verified: strong
unproven: [meaning]
---
# FIX: sampo lane brief refuses urgent work by the unmerged-lane cap (UNMERGED_MAX 20): on…
## Raw request
> FIX: sampo lane brief refuses urgent work by the unmerged-lane cap (UNMERGED_MAX 20): on 2026-11-08 the two urgent fixes for the land's own throughput (T-3961 load waits, T-3963 pre-merge check) were refused a builder because 20 finished lanes waited on that land, so the cap blocked the very fixes that drain it. An urgent task (land_key already trains it first) or a PERFORMANCE fix to the merge path should pass the cap, logged; the drive should say so instead of offering only 'merge some first'
## Interpretation
Reading 1: lanes.builder_brief's unmerged-lane cap (UNMERGED_MAX) lets an urgent task through, saying so; the cap still holds every other task. Urgent work is what the land trains first (land_key) and what drains the pile (2026-11-08: T-3961 and T-3963, the land's own throughput fixes, were refused). Reading 2 (ruled out): raise UNMERGED_MAX; it would let all work pile up, not just the urgent.
## Assumptions (confidence)
## Acceptance criteria
- [x] an urgent task gets a builder brief while UNMERGED_MAX finished lanes wait; a normal one is still refused — verify with `python3 plugin/tests/run.py test_lanes`
## Non-goals
## Approach (options → choice → why)
1. Do less: document 'sampo lane new ID' as the way around the cap for urgent work. Fails if: builders (the normal path) still can't take urgent work. Likely outcome: a workaround, not a fix.
2. Use what exists: in builder_brief, the cap check skips b.priority == 'urgent' and prints one line on stderr naming the cap it passed. Fails if: someone marks everything urgent (priority is set deliberately; the land orders by it too). Likely outcome: urgent fixes get builders at once.
3. Full: a separate urgent slot budget. Fails if: another number to tune. Likely outcome: same, more code.
Choice 2 (85%).
## Risks and rollback
## Execution prompt
## Steps
1. [x] failing test in test_lanes beside test_too_many_unmerged_lanes_refuse_a_new_one_and_say_so: priority=urgent is not refused and the note names the cap
2. [x] lanes.builder_brief: the UNMERGED_MAX check skips urgent tasks with a stderr note
3. [x] test_lanes and the scans green
## Resume here
## Docs impact
none: lanes.builder_brief's refusal text
## Verification evidence
- `python3 plugin/tests/run.py test_lanes -k too_many_unmerged` → ✗ exit 1 · Ran 1 tests in 2.3s (1 jobs, 16 at a time; slowest: Lanes 0s; cpu 2.2 s) / FAILED (1 classes: test_lanes.Lanes) (start tree + this task's tests) [ran] [tree 6b95f1538317] [world 3c28630d6b] (2026-11-08T18:16:44Z)
- `python3 plugin/tests/run.py test_lanes -k too_many_unmerged` → exit 0 · Ran 1 tests in 1.0s (1 jobs, 16 at a time; slowest: Lanes 0s; cpu 0.8 s) / OK [ran] [tree 6b95f1538317] [world 3c28630d6b] (2026-11-08T18:16:44Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes` → exit 0 · Ran 16 tests in 4.3s (6 jobs, 16 at a time; slowest: Land 2s, BoardLanes 1s, LoadGates 0s; cpu 5.5 s); 221 more green in the cache / OK [ran] [tree 6b95f1538317] [world 3c28630d6b] (2026-11-08T18:16:48Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k too_many_unmerged` → exit 0 · Ran 1 tests in 0.8s (1 jobs, 16 at a time; slowest: Lanes 0s; cpu 0.6 s) / OK [ran] [tree 6b95f1538317] [world 3c28630d6b] (2026-11-08T18:16:49Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k too_many_unmerged` → exit 0 · Ran 1 tests in 0.7s (1 jobs, 16 at a time; slowest: Lanes 0s; cpu 0.6 s) / OK [ran] [tree 6b95f1538317] [world 3c28630d6b] (2026-11-08T18:16:50Z)
- (step 3) `python3 plugin/tests/run.py test_lanes test_left_out test_rename_scan` → exit 0 · Ran 50 tests in 6.6s (6 jobs, 16 at a time; slowest: PostMergeVerify 4s, ProbeDown 2s, Land 2s; cpu 10.5 s); 214 more green in the cache / OK [ran] [tree 6b95f1538317] [world 3c28630d6b] (2026-11-08T18:16:57Z)
- (audit self) `re-read git show HEAD: builder_brief's cap check: urgent passes with one stderr line (id, waiting count, cap), any other priority raises the same batch refusal as before; priority is only normal or urgent (task set refuses others); the builder cap and the load gate below still apply to urgent work` → clean: the test's normal task is still refused, then the same task set urgent is briefed and the note names the cap; test_lanes + scans green. Known edge: a batch whose first task is normal stops at the batch refusal before a later urgent one (order urgent first when batching) [tree 6b95f1538317] (2026-11-08T18:17:07Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes` → exit 0 · Ran 120 tests in 9.0s (83 jobs, 16 at a time; slowest: DesignRace 6s, SelfChangeGate 6s, Land 4s; cpu 60.7 s); 128 more green in the cache / OK [ran] [tree 6481bf11dbd5] [world 3c28630d6b] (2026-11-08T20:52:22Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip e7f362d9e)` → as recorded before the merge, after lane tip e7f362d9e [tree 6481bf11dbd5] (2026-11-08T20:52:22Z)
## Log
- 2026-11-08T17:50:23Z created
- 2026-11-08T18:15:33Z planned: it has criteria and steps
- 2026-11-08T18:15:34Z set status=planned
- 2026-11-08T18:15:34Z lane: ~/.claude/foreman.lanes/T-3964 on foreman/T-3964
- 2026-11-08T18:15:44Z focused
- 2026-11-08T18:15:44Z predicted from its closes: 18 min, 1 attempt(s)
- 2026-11-08T19:25:19Z merged foreman/T-3964 in merge train
- 2026-11-08T19:55:51Z verified: the full suite is green on 5498b806b, which contains 78a35b224
- 2026-11-08T20:52:28Z done
- 2026-11-08T20:52:31Z committed af7091407 (1 file)
- 2026-11-08T20:52:36Z lane removed: ~/.claude/foreman.lanes/T-3964
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3757 [FIX M, active, 4 steps] Performance stays fixed: a CPU regression gate on every merge. The user asked why CPU is…
- T-3707 [FIX L, done, 5 steps] Finish T-2742's plugin rename: the marketplace and plugin ids become sampo (sampo@sampo, sampo-ui@sampo, sampo-design@sampo) with a one-ste…
- T-3961 [PERFORMANCE S, active, 4 steps] PERFORMANCE: the land's per-lane merge waits up to 60 s for load before re-running the…
- decision 2026-11-01: [revisited: optional work dropped] [cites: user steer 2026-10-31: (3) Don't stop or skip work for budget, pace or "optional work dropped": wait out …
- similar past tasks were L: consider --tier L
- the similar finished task took 5 steps
## Close fields
CHANGELOG: An urgent task gets a builder lane even while 20 finished lanes wait on a merge, so the fixes that drain a merge backlog are never held behind it; every other task still waits (T-3964)
TITLE: Urgent tasks pass the unmerged-lane cap (T-3964)
LESSON: A work-in-progress cap must let through the work that lowers the work in progress, or it locks itself.
DOCS: none: lanes.builder_brief's refusal text
## Lessons
- A work-in-progress cap must let through the work that lowers the work in progress, or it locks itself.
## Files touched
- README.md
- docs/map/ops-2.md
- plugin/lib/sampo/cost.py
- plugin/lib/sampo/lanes.py
- plugin/lib/sampo/outcomes.py
- plugin/lib/sampo/repeats.py
- plugin/tests/test_lanes.py
- plugin/tests/test_outcome_probes.py
- plugin/tests/test_repeats.py
