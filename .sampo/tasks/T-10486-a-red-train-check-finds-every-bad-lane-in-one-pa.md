---
id: T-10486
type: PERFORMANCE
tier: M
status: active
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-12-03T18:53:26Z
updated: 2026-12-03T19:29:02Z
asked: derived
builder_model: haiku
lane_branch: worktree-wf_f95b21f3-5fb-8
base: edfdf46c8314fb0fd09d10b4fb57d0263822e213
base_tree: e7c9c1531afd618580bcf1a82cb45749b7ac1752
predict_minutes: 35
predict_attempts: 1
plan0_at: 2026-12-03T18:56:35Z
plan0_scope: []
builder: 2026-12-03T19:28:32Z
builder_proc: archbox-hardened|pid:[4026531836]|4374|1448734
lane: ~/.claude/foreman/.claude/worktrees/wf_f95b21f3-5fb-8
lane_started: 2026-12-03T19:29:02Z
---
# A red train check finds every bad lane in one parallel round: each lane is probed alone (trunk plus that lane) for the red classes at once, instead of halving the train one culprit at a time
## Raw request
> A red train check finds every bad lane in one parallel round: each lane is probed alone (trunk plus that lane) for the red classes at once, instead of halving the train one culprit at a time
## Interpretation
Reading 1 (chosen): when the repo-shape check of a merged train is red, _shape_cull and bisect (train.py:1818, :3054) find culprits by prefix halving, one culprit per round of about 7 rebuilds (10-15 min each culprit on 2026-12-03; three culprits cost about 50 min on a 72-lane train). Probe every lane alone (trunk plus that lane) for just the red classes, all at once in parallel scratch trees bounded by free CPUs, park exactly the lanes red alone, and rebuild once; only a red that no single lane shows (a combined-only red, such as a budget) falls back to the existing halving. Reading 2 (ruled out): speed up each halving step; still log2(N) serial rounds per culprit.
## Assumptions (confidence)
## Acceptance criteria
- [ ] With the combined check red on classes K, the train probes trunk+lane for K for every lane in parallel (bounded by free CPUs), drops exactly the lanes whose probe is red, and merges the rest in one rebuild; a red that no single lane shows falls back to halving — verify with `python3 plugin/tests/run.py test_lane_train -k ParallelBlame`
## Non-goals
## Approach (options → choice → why)
Option 1: a parallel alone-probe pass at the top of _shape_cull, before the suspects and prefix bisect. likely outcome: one round finds all lane-alone culprits. Option 2: use-what-exists: blame_confirmed already keeps one alone-row probe per name-blamed lane (decision 2026-11-30); widen it from the named suspects to every lane and run the probes in parallel. likely outcome: the smallest change. Option 3: do-less: probe only the lanes whose diff touches the red classes' files. fails if: a lane breaks a class through a shared helper it touched. Option 4: speculative prefix builds in parallel. fails if: it needs many full trees at once. Choice 2 widened to every lane, parallel, bounded by free CPUs (70%).
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Test-first in test_lane_train (class ParallelBlame): 6 lanes, 2 red alone: one round parks both, one rebuild; a combined-only red falls back to halving
2. [ ] In train.py _shape_cull: probe each lane alone for the red classes in parallel scratch trees (bounded by free CPUs), park the red ones, rebuild once  <- CURRENT
3. [ ] Run test_lane_train -k ParallelBlame and test_lane_train -k Shape
## Resume here
<!-- auto -->
- 2026-12-03T19:12:21Z step 2/3: In train.py _shape_cull: probe each lane alone for the red classes in parallel scratch trees (bounded by free CPUs), park the red ones, rebuild once
- git: worktree-wf_f95b21f3-5fb-2; 2 uncommitted: plugin/lib/sampo/train.py, plugin/tests/test_lane_train.py
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_lane_train -k ParallelBlame` → ✗ exit 1 · run.py: no test matches test_lane_train with -k ParallelBlame [ran] [world c30dcdb9a4] (2026-12-03T18:55:35Z)
- (ac 1) `nice -n 15 python3 plugin/tests/run.py test_lane_train -k ParallelBlame 2>&1 | tail -40` → ✗ exit 1 · Ran 9 tests in 14.6s (1 jobs, 16 at a time; slowest: ParallelBlame 8s; cpu 9.7 s) / FAILED (1 classes: test_lane_train.ParallelBlame) [ran] [tree ebbbbbd5250a] [world c30dcdb9a4] (2026-12-03T18:59:16Z)
- (ac 1) `cd ~/.claude/foreman/.claude/worktrees/wf_f95b21f3-5fb-2 && nice -n 15 python3 plugin/tests/run.py test_lane_train -k ParallelBlame 2>&1 | tail -40` → ✗ exit 1 · Ran 9 tests in 26.9s (1 jobs, 16 at a time; slowest: ParallelBlame 10s; cpu 5.4 s) / FAILED (1 classes: test_lane_train.ParallelBlame) [ran] [tree c5f4ec67b68d] [world c30dcdb9a4] (2026-12-03T19:27:46Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_train -k ParallelBlame` → ✗ exit 1 · run.py: no test matches test_lane_train with -k ParallelBlame [ran] [world c30dcdb9a4] (2026-12-03T19:28:22Z)
## Log
- 2026-12-03T18:53:26Z created
- 2026-12-03T18:54:17Z set priority=urgent
- 2026-12-03T18:55:44Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-10486.builder.md
- 2026-12-03T18:56:35Z focused
- 2026-12-03T18:56:35Z predicted from its closes: 35 min, 1 attempt(s)
- 2026-12-03T18:56:49Z focused
- 2026-12-03T19:28:09Z lane removed: ~/.claude/foreman/.claude/worktrees/wf_f95b21f3-5fb-2 (branch worktree-wf_f95b21f3-5fb-2 kept: not merged)
- 2026-12-03T19:28:32Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-10486.builder.md
- 2026-12-03T19:28:48Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/wf_f95b21f3-5fb-8: its start point is now this checkout's (was edfdf46c8); work done in the other is not in this diff
- 2026-12-03T19:28:48Z focused
- 2026-12-03T19:28:58Z focused
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-7666 [FIX M, blocked, 4 steps] Live land moves trunk on a compile and 6 shape modules: run the whole-tree scan classes and the batch's affected classes, base reds forg…
- T-9302 [FIX M, done, 5 steps] Trunk red: environment and load dependent tests (site_build.ModelBench, lane_cargo_target, speed_promises.SharedRunner) — lesson: a test's …
- T-8292 [PERFORMANCE M, planned, 8 steps] Batch: Merge train drops one culprit per round…; Warm lane pool (Coder prebuilds): sampo…; PERF: the hook smoke runs tw…
- decision 2026-11-18: [confidence: 85%] [revisit: after 2026-11-19] Land the backlog in hand trains of about 20 lanes, each after one repo-shape run on a merge of all its…
- the similar finished task took 5 steps
