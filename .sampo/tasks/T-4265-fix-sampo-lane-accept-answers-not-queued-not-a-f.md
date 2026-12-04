---
id: T-4265
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-11T12:23:08Z
updated: 2026-11-22T04:08:23Z
base: f626ca1240cdcb1a281d26d94e68c515ddeabd48
base_tree: b1920c5772915f191dc090020ec9d48ba4603704
predict_minutes: 14
predict_attempts: 1
plan0_at: 2026-11-11T12:28:00Z
plan0_scope: []
lane_stop: merged 2026-11-11T15:49:06Z
lane_stop_tip: 54e8702658f01129f572850bb4d104edbc8f2cd3
lane_verified: 3057e6b09e5aaab399089a78c2525884073e5a4a
inferred_deps: [T-4221]
inferred_why: T-4221: named in its request
group: finished-lane detection
verified: strong
review_tree: c536fea483cc
---
# FIX: sampo lane accept answers 'not queued: not a finished lane' for up to 60 s after a…
## Raw request
> FIX: sampo lane accept answers 'not queued: not a finished lane' for up to 60 s after a fix is committed in the lane, because awaiting_merge reads finished_lanes' 60 s cache (seen 3 times on 2026-11-11: T-4221, T-4141, T-4206); accept just reviewed the lane, so it reads the lane's facts fresh (ttl 0 for its own call) and queues at once
## Interpretation
Reading 1 (taken): accept reads the lane facts fresh (no 60 s cache return) so a lane with a new commit and a clean tree is queued by the first accept. Reading 2 (ruled out): shorten the cache for every caller; ruled out because the pane asks every 2 s (T-3585).
## Assumptions (confidence)
## Acceptance criteria
- [x] an accept right after a commit in the lane queues it although the cache was written seconds before — verify with `python3 plugin/tests/run.py test_finished_lanes_batch -k fresh`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] red test for a fresh read; fresh= through finished_lanes and awaiting_merge; accept and the land's --first ask fresh
## Resume here
## Docs impact
none: the cache has no page in docs/map or MASTER.md beyond its docstring.
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_finished_lanes_batch -k fresh` → exit 0 · Ran 4 tests in 1.4s (1 jobs, 16 at a time; slowest: FinishedLanesBatch 1s; cpu 1.1 s) / OK [ran] [tree 6484e5969e6e] [world c30dcdb9a4] (2026-11-11T12:29:34Z)
- (audit edge) `a commit inside the cache window; the pane's cached asks` → fresh=True sees it, the default call still answers from the cache, the fresh read refreshes the cache (test_finished_lanes_batch -k fresh); land, stall and cache suites green (46 tests) [tree 6484e5969e6e] (2026-11-11T12:29:42Z)
- (audit maintainer) `one keyword through two functions, two call sites` → no new setting; the docstrings say why [tree 6484e5969e6e] (2026-11-11T12:29:42Z)
- `python3 plugin/tests/run.py test_finished_lanes_batch -k fresh` → ✗ exit 1 · Ran 4 tests in 5.3s (1 jobs, 16 at a time; slowest: FinishedLanesBatch 1s; cpu 3.8 s) / FAILED (1 classes: test_finished_lanes_batch.FinishedLanesBatch) (start tree + this task's tests) [ran] [tree 3e34d63ed8c2] [world c30dcdb9a4] (2026-11-11T13:03:24Z)
- `python3 plugin/tests/run.py test_finished_lanes_batch -k fresh` → exit 0 · Ran 4 tests in 2.2s (1 jobs, 16 at a time; slowest: FinishedLanesBatch 1s; cpu 1.2 s) / OK [ran] [tree 3e34d63ed8c2] [world c30dcdb9a4] (2026-11-11T13:03:24Z)
- (ac 1) `python3 plugin/tests/run.py test_finished_lanes_batch -k fresh` → exit 0 · Ran 4 tests in 1.4s (1 jobs, 16 at a time; slowest: FinishedLanesBatch 1s; cpu 1.1 s) / OK [ran] [tree a9c0930ac426] [world c30dcdb9a4] (2026-11-12T07:06:18Z)
- (audit intent) `one fm-reviewer pass on the merged diff (3057e6b09), read against the current tree` → accept and a land's --first skip only the 60 s answer shortcut; per-lane facts stay keyed on tip and main, so a new commit is seen: held [tree a9c0930ac426] (2026-11-12T07:06:18Z)
- (audit edge) `one fm-reviewer pass on the merged diff (3057e6b09), read against the current tree` → stale-cache and clean-flag paths read, no finding; an uncommitted edit still reads as not finished, as documented [tree a9c0930ac426] (2026-11-12T07:06:18Z)
- (audit self) `one fm-reviewer pass on the merged diff (3057e6b09), read against the current tree` → no findings [tree a9c0930ac426] (2026-11-12T07:06:18Z)
- (audit self) `sampo:fm-reviewer a790314cf66369240` → approve with nits, 2 findings [tree c536fea483cc] (2026-11-22T04:07:30Z)
- (audit adversary) `sampo:fm-reviewer a790314cf66369240` → approve with nits, 1 finding [tree c536fea483cc] (2026-11-22T04:07:30Z)
- (audit design) `sampo:fm-reviewer a790314cf66369240` → approve with nits, 0 findings [tree c536fea483cc] (2026-11-22T04:07:30Z)
- (audit self) `fm-reviewer (Sonnet) read the task's own hunks of the merged diff on 2026-11-21, read-only; findings spot-read by the lead` → approve with nits: fresh=True reaches accept, the land's --first and readmit; LOW readmit's flag uncommented and the caller test greps source [tree c536fea483cc] (2026-11-22T04:08:22Z)
- (audit adversary) `fm-reviewer (Sonnet) read the task's own hunks of the merged diff on 2026-11-21, read-only; findings spot-read by the lead` → approve: no untrusted input reaches the change; the unstaged-edit gap after a clean cached answer is documented, not a regression [tree c536fea483cc] (2026-11-22T04:08:23Z)
- (audit design) `fm-reviewer (Sonnet) read the task's own hunks of the merged diff on 2026-11-21, read-only; findings spot-read by the lead` → approve: no UI file is touched by this task; UI files in the diff come from the stale base [tree c536fea483cc] (2026-11-22T04:08:23Z)
## Log
- 2026-11-11T12:23:08Z created
- 2026-11-11T12:27:32Z lane: ~/.claude/foreman.lanes/T-4265 on foreman/T-4265
- 2026-11-11T12:27:57Z planned: it has criteria and steps
- 2026-11-11T12:28:00Z focused
- 2026-11-11T12:28:00Z predicted from its closes: 14 min, 1 attempt(s)
- 2026-11-11T12:29:32Z criterion 1 verify: `python3 plugin/tests/run.py test_lane_accept -k fresh` → `python3 plugin/tests/run.py test_finished_lanes_batch -k fresh`
- 2026-11-11T12:48:29Z left out of a merge train: its merge turns the gates red: python3 plugin/tests/run.py on 273 affected test module(s), failing test_lanes.MergeTrain; blamed: its diff touches what test_lanes tests
      File "/tmp/sampo-train-7sm0rgqx/plugin/tests/test_lanes.py", line 3450, in test_each_lanes_check_runs_in_its_own_process_and_two_checks_overlap
        self.assertLess(spent, 2.0, "two 1 s CPU burns cost less than their sum")
        ~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: 2.0727061069919728 not less than 2.0 : two 1 s CPU burns cost less than their sum
    
    ----------------------------------------------------------------------
    Ran 7 tests in 14.595s
    
    FAILED (failures=1)
    
      failed class: test_lanes.MergeTrain
    
    Ran 6601 tests in 531.1s (1657 jobs, 16 at a time; slowest: Rendered 110s, Ship 84s, JudgmentKinds 74s; cpu 3432.0 s; waited 1358 s for a slot); 49 more green in the cache
    
    FAILED (1 classes: test_lanes.MergeTrain)
- 2026-11-11T13:39:19Z land: parked: its merge turns the gates red: python3 plugin/tests/run.py on 273 affected test module(s), failing test_lanes.MergeTrain; blamed: its diff touches what test_lanes tests
      File "/tmp/sampo-train-7sm0rgqx/plugin/tests/test_lanes.py", line 3450, in test_each_lanes_check_runs_in_its_own_process_and…
- 2026-11-11T14:31:12Z left out of a merge train: its merge turns the gates red: python3 plugin/tests/run.py on 271 affected test module(s), failing test_lane_stall.LaneStall; blamed: bisection, 1 probe(s) of only test_lane_stall.LaneStall
        ~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: {'T-0001': 0.016947213808695474} != {}
    - {'T-0001': 0.016947213808695474}
    + {} : cached: the 60 s old answer stands
    
    ----------------------------------------------------------------------
    Ran 1 test in 1.194s
    
    FAILED (failures=1)
    
      failed class: test_lane_stall.LaneStall.test_the_result_is_cached_and_a_bad_threshold_means_the_default
    
    Ran 4599 tests in 322.9s (2514 jobs, 16 at a time; slowest: Rendered 80s, ExamGen.test_exists_parts_and_trigger_scenarios_render_check_and_grade 33s, LeanKindGateHookDelay 32s; cpu 3150.9 s; waited 1112 s for a slot); 2145 more green in the cache
    
    FAILED (1 classes: test_lane_stall.LaneStall.test_the_result_is_cached_and_a_bad_threshold_means_the_default)
- 2026-11-11T15:49:06Z merged foreman/T-4265 in merge train
- 2026-11-11T16:05:32Z verified: the full suite is green on 60c077fb3, which contains 3057e6b09
- 2026-11-12T07:08:37Z done
- 2026-11-12T07:08:53Z lane removed: ~/.claude/foreman.lanes/T-4265
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4151 [FIX M, active, 3 steps] FIX: the session ran --help 605 times in 8,950 sampo calls (task ac 120, task finish 56,…
- T-3585 [PERFORMANCE M, done, 3 steps] finished_lanes (core.py) re-runs 3 git calls per lane (~250 git processes at 83 lanes,… — lesson: A poller that asks git per item s…
- T-4177 [FIX M, done, 4 steps] A local model explores until its turns run out and never edits (T-4132 on qwen3.8-27b:… — lesson: Gate a behaviour on the property that def…
- decision 2026-11-08: [costly] Parked T-3926 at a one-way, ambiguous step: implement sampo safe / safe off (cli verb reusing serve.panic_stop and c.set_panic; land/train …
- similar past tasks were M: consider --tier M
## Close fields
CHANGELOG: sampo lane accept and a land's --first read the lane fresh, so a fix committed seconds ago is queued at once, not refused for up to a minute (T-4265)
TITLE: accept and a land's --first read the lane fresh (T-4265)
LESSON: A cache shared by a 2 s poller and a caller that has just changed the thing needs a fresh path for that caller; the caller knows more than the cache.
NUMBERS: accepts refused by a stale answer: 3 in one night → 0 (test_finished_lanes_batch -k fresh).
DOCS: none: the cache has no page in docs/map or MASTER.md beyond its docstring.
## Why not caught
Every lane test sets FM_STALL_CACHE_S=0, so the 60 s answer was never in play in a test of accept or land; the cache's own tests only asked as the pane does. test_finished_lanes_batch -k fresh now holds the cache at 60 and asks fresh.
## Measurements
accepts refused by a stale answer: 3 in one night → 0 (test_finished_lanes_batch -k fresh).
## Lessons
- A cache shared by a 2 s poller and a caller that has just changed the thing needs a fresh path for that caller; the caller knows more than the cache.
## Files touched
- plugin/tests/test_finished_lanes_batch.py
