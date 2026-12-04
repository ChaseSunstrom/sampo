---
id: T-6442
type: FEATURE
tier: M
status: done
priority: urgent
scope: [plugin/lib/sampo/serve.py, plugin/tests/test_parallel.py]
depends_on: []
source: discovered
created: 2026-11-25T16:22:25Z
updated: 2026-11-25T16:34:34Z
asked: derived
base: a7556a15b69916037485d86a961746354258fd76
base_tree: b4716d55d50153783b2ee33993ea9d5b3625b189
predict_minutes: 40
predict_attempts: 1
plan0_at: 2026-11-25T16:28:29Z
plan0_scope: [plugin/lib/sampo/serve.py, plugin/tests/test_parallel.py]
ptier: normal
ptier_why: claimed M; 131 changed lines; no linked test for plugin/lib/sampo/serve.py
verified: strong
---
# Sampo run resumes a lane it kept with work (worker timeout or stall) once in the same…
## Raw request
> sampo run resumes a lane it kept with work (worker timeout or stall) once in the same worktree, headless, instead of leaving it for a hand lane recover; 5 lanes kept at 16:19 UTC 2026-11-25 (see T-6406 steer)
## Interpretation
Reading 1 (chosen): the pool itself resumes a lane it kept with work (timeout, stall, crash) once per run in the same worktree with a resume prompt, counting a recovery on the brief; a lane kept by an earlier run (meta run_kept) is resumed at the next run's start. Reading 2: hand the kept lane to sampo lane recover (a Claude Agent builder) - ruled out: recover needs a lead turn per lane, the cost this removes.
## Assumptions (confidence)
## Acceptance criteria
- [x] a sampo run lane that ends unfinished with work is resumed once in the same worktree (recoveries counted, capped at lanes.RECOVERIES_MAX), and a later run resumes a lane an earlier run kept — verify with `python3 plugin/tests/run.py test_parallel -k resum`
## Non-goals
## Approach (options → choice → why)
1) Resume inside _run_pool: ended() marks run_kept + a recovery and queues the lane; the loop starts queued resumes before new tasks, reusing the launch code with the existing path. Likely outcome: zero hand recovers for runner lanes.
2) Do less: only mark run_kept and let sweep-lanes recover them. Fails if: the sweep still prints Agent launch lines for the lead.
3) A separate daemon that watches kept lanes. Fails if: it races the pool for slots and duplicates launch code.
4) Use what exists: lanes._recoveries / RECOVERIES_MAX for the cap, _prompt for the prompt, _lane_has_work for the kept test. Likely outcome: no new cap or prompt machinery.
Choice 1 built on 4 (85%): one place, reuses the launch path and the existing recovery cap.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/lanes.py, plugin/lib/sampo/big.py, plugin/tests/test_lane_train.py, plugin/tests/test_lanes.py, plugin/tests/test_big_close.py.
## Execution prompt
## Steps
1. [x] test first in test_parallel, then _run_pool resumes kept lanes (run_kept on the brief) before new tasks
## Resume here
<!-- auto -->
- 2026-11-25T16:29:19Z step 1/1: test first in test_parallel, then _run_pool resumes kept lanes (run_kept on the brief) before new tasks
- git: foreman/build; 1 uncommitted: plugin/tests/test_parallel.py
- touched since last checkpoint: plugin/tests/test_parallel.py
- failures met: failed class: test_parallel.parallel.test_a_lane_that_never_finishes_is_resumed_up_to_the…
## Docs impact
none: runner internals, the CLI is unchanged
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_parallel -k resum` → ✗ exit 1 · FAILED (2 classes: test_parallel.Parallel.test_a_lane_kept_with_work_is_resumed_in_the_same_worktree, test_parallel.Parallel.test_a_lane_that_never_finishes_is_resumed_up_to_the_cap_across_runs) / ✗ exit 1 (3.5 s; last 34 of 34 lines) [ran] [tree f25c8cca7738] [world c30dcdb9a4] (2026-11-25T16:28:48Z)
- (ac 1) `timeout 900 python3 plugin/tests/run.py test_parallel -k resum 2>&1 | tail -15` → ✗ exit 1 · Ran 2 tests in 4.1s (2 jobs, 16 at a time; slowest: Parallel.test_a_lane_that_never_finishes_is_resumed_up_to_the_cap_across_runs 1s, Parallel.test_a_lane_kept_with_work_is_resumed_in_the_same_worktree 1s; cpu 2.6 s) / FAILED (2 classes: test_parallel.Parallel.test_a_lane_that_never_finishes_is_resumed_up_to_the_cap_across_runs, test_parallel.Parallel.test_a_lane_kept_with_work_is_resumed_in_the_same_worktree) [ran] [tree 45bd4edb0db0] [world c30dcdb9a4] (2026-11-25T16:31:25Z)
- (step 1) `python3 plugin/tests/run.py test_parallel -k resum` → exit 0 · Ran 2 tests in 3.2s (2 jobs, 16 at a time; slowest: Parallel.test_a_lane_kept_with_work_is_resumed_in_the_same_worktree 2s, Parallel.test_a_lane_that_never_finishes_is_resumed_up_to_the_cap_across_runs 1s; cpu 3.7 s) / OK [ran] [tree 7c757c6000a7] [world c30dcdb9a4] (2026-11-25T16:33:47Z)
- (ac 1) `python3 plugin/tests/run.py test_parallel -k resum` → exit 0 · reused: the same command passed on this tree and world at 2026-11-25T16:33:47Z [ran] [tree 7c757c6000a7] [world c30dcdb9a4] (2026-11-25T16:34:04Z)
- (audit edge) `self: resume path, cap across runs, fails not counted for a resume, prompt note; test_parallel+test_serve 77 green` → a lane past RECOVERIES_MAX stays kept with run_kept, never resumed again; a done task drops run_kept [tree 7c757c6000a7] (2026-11-25T16:34:04Z)
- (audit intent) `self: resume path, cap across runs, fails not counted for a resume, prompt note; test_parallel+test_serve 77 green` → a timed-out lane's work is resumed by the runner instead of waiting for a hand lane recover [tree 7c757c6000a7] (2026-11-25T16:34:04Z)
- (audit edge) `self: resume path, cap across runs, fails not counted for a resume, prompt note; test_parallel+test_serve 77 green` → a lane past RECOVERIES_MAX stays kept with run_kept, never resumed again; a done task drops run_kept [tree 7c757c6000a7] (2026-11-25T16:34:20Z)
- (audit intent) `self: resume path, cap across runs, fails not counted for a resume, prompt note; test_parallel+test_serve 77 green` → a timed-out lane's work is resumed by the runner instead of waiting for a hand lane recover [tree 7c757c6000a7] (2026-11-25T16:34:20Z)
## Log
- 2026-11-25T16:22:25Z created
- 2026-11-25T16:27:59Z set tier=M
- 2026-11-25T16:28:07Z planned: it has criteria and steps
- 2026-11-25T16:28:07Z set scope=['plugin/lib/sampo/serve.py', 'plugin/tests/test_parallel.py'], status=planned
- 2026-11-25T16:28:29Z focused
- 2026-11-25T16:28:29Z predicted from its closes: 40 min, 1 attempt(s)
- 2026-11-25T16:34:24Z affected tests waived: serve.py is a hub; test_parallel+test_serve (the run pool's own suites) 77 green; the next train's full gate covers the rest
- 2026-11-25T16:34:27Z done
- 2026-11-25T16:34:34Z committed 10d928352 (2 files)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5960 [PERFORMANCE M, active, 3 steps] Lanes run end to end without the lead: headless builders, the pilot runs review, fix rounds and accept, the lead gets one digest
- T-5707 [FEATURE M, done, 4 steps] Lane pilot: headless fix round in the lane, at most 2 — lesson: A fix commit makes every earlier lens audit stale, so a re-review must …
- T-3294 [FEATURE M, done, 2 steps] Batch spawn, headless: sampo run --parallel N is a rolling pool up to lane max, not batches of 3 with fully disjoint scopes — lesson: A…
- decision 2026-11-25: [costly] Lead compaction window back to Sampo's own 200k at 70% (was the user's 400k at 75%, set on purpose 2026-10-30 as 1M): the lead re-read 193k…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_serve.py
## Lessons
- a kept lane must carry its path on the brief (run_kept) or no later run can find it
## Files touched
- plugin/tests/test_parallel.py
- plugin/lib/sampo/serve.py
