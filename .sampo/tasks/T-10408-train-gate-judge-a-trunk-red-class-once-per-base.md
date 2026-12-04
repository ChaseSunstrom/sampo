---
id: T-10408
type: PERFORMANCE
tier: M
status: active
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-12-03T15:17:30Z
updated: 2026-12-04T00:31:45Z
asked: derived
builder_model: haiku
lane_branch: worktree-wf_afbce2dc-c93-6
base: edfdf46c8314fb0fd09d10b4fb57d0263822e213
base_tree: e7c9c1531afd618580bcf1a82cb45749b7ac1752
predict_minutes: 35
predict_attempts: 1
plan0_at: 2026-12-03T15:19:32Z
plan0_scope: []
reviewed_tip: 4ad8ef296c8b545f5a6b01be1ba03571f7f503c2
ptier: normal
ptier_why: claimed M; 282 changed lines
accepted_tip: 4ad8ef296c8b545f5a6b01be1ba03571f7f503c2
accepted_at: 1796314735.8
builder: 2026-12-03T16:15:41Z
builder_proc: archbox-hardened|pid:[4026531836]|4374|1448734
lane: ~/.claude/foreman/.claude/worktrees/wf_afbce2dc-c93-6
lane_started: 2026-12-03T16:16:25Z
lane_stop: merged 2026-12-04T00:31:32Z
---
# Train gate: judge a trunk-red class once per base sha, run the base judgment beside the extras, order extras by risk, and never park a lane for a red the base already has
## Raw request
> Train gate: judge a trunk-red class once per base sha, run the base judgment beside the extras, order extras by risk, and never park a lane for a red the base already has
## Interpretation
Reading 1 (chosen): session mining (2026-12-03) found 83 zero-lane trains (18 h) caused by the fail-closed base judgment wall, 8 more on Dec 2, 116 batch extras cut at 900 s and 2,816 module-runs deferred to a verify that never answers; this morning a 24-lane train ran 90+ min bisecting because its base run had no time left ('its red is not forgiven (fails closed)'). Judge each trunk-red class once per base sha and cache the verdict across trains, run the base judgment alongside the extras instead of after them, order extras by risk (recent reds first, then touched files), and log land_train for zero-lane trains. Reading 2 (ruled out): raise the walls; the machine load decides the time, so a longer wall still fails closed under load.
## Assumptions (confidence)
## Acceptance criteria
- [ ] A trunk-red class is judged once per base sha and its red is forgiven on every lane of that base, and extras run in risk order — verify with `python3 plugin/tests/run.py test_train -k BaseVerdictPerSha`
## Non-goals
## Approach (options → choice → why)
Option 1: a per-(base sha, class) verdict cache in train.py consulted before blaming a lane, filled by the base judgment run in parallel with the extras. likely outcome: base reds stop parking lanes and bisects. Option 2: use-what-exists: the base shape cache from T-5806 already keys verdicts; extend its key to (base sha, class) and read it in the extras path. likely outcome: smallest change. Option 3: do-less: only reorder extras by risk. fails if: base reds still fail closed and park whole trains. Option 4: drop extras from the gate. fails if: real reds ride into trunk. Choice 2 plus parallel base judgment and risk order (75%).
## Risks and rollback
## Execution prompt
## Steps
1. [x] Test-first in test_train (class BaseVerdictPerSha): a class red on the base is judged once per base sha, cached across trains, and parks no lane; a timed-out base run defers to the cached verdict instead of failing closed; extras run recent reds first, then touched files
2. [x] Change train.py's base judgment and extras ordering; log land_train for zero-lane trains
3. [x] Run test_train -k BaseVerdictPerSha and test_train -k Base
## Resume here
## Docs impact
none: internal train gate behavior; no user-facing docs name it
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_train -k BaseVerdictPerSha` → ✗ exit 1 · run.py: no test matches test_train with -k BaseVerdictPerSha [ran] [world c30dcdb9a4] (2026-12-03T15:19:08Z)
- (ac 1) `nice -n 15 python3 plugin/tests/run.py test_train -k BaseVerdictPerSha` → ✗ exit 1 · Ran 12 tests in 7.2s (1 jobs, 16 at a time; slowest: BaseVerdictPerSha 1s; cpu 6.3 s) / FAILED (1 classes: test_train.BaseVerdictPerSha) [ran] [tree 0856c14d6301] [world c30dcdb9a4] (2026-12-03T15:22:23Z)
- (ac 1) `nice -n 15 python3 plugin/tests/run.py test_train -k BaseVerdictPerSha` → exit 0 · Ran 12 tests in 2.3s (1 jobs, 16 at a time; slowest: BaseVerdictPerSha 1s; cpu 1.9 s) / OK [ran] [tree 0815693fb631] [world c30dcdb9a4] (2026-12-03T15:23:32Z)
- (step 2) `nice -n 15 python3 plugin/tests/run.py test_train -k BaseVerdictPerSha` → exit 0 · Ran 12 tests in 2.3s (1 jobs, 16 at a time; slowest: BaseVerdictPerSha 1s; cpu 1.9 s) / OK [ran] [tree 0815693fb631] [world c30dcdb9a4] (2026-12-03T15:23:32Z)
- (ac 1) `cd ~/.claude/foreman/.claude/worktrees/wf_3b344b6a-e89-5 && nice -n 15 python3 plugin/tests/run.py test_train -k BaseVerdictPerSha 2>&1 | tail -8` → exit 0 · Ran 12 tests in 3.0s (1 jobs, 16 at a time; slowest: BaseVerdictPerSha 1s; cpu 1.9 s) / OK [ran] [tree 0815693fb631] [world c30dcdb9a4] (2026-12-03T15:28:13Z)
- (step 3) `cd ~/.claude/foreman/.claude/worktrees/wf_3b344b6a-e89-5 && nice -n 15 python3 plugin/tests/run.py test_train -k BaseVerdictPerSha 2>&1 | tail -8` → exit 0 · Ran 12 tests in 3.0s (1 jobs, 16 at a time; slowest: BaseVerdictPerSha 1s; cpu 1.9 s) / OK [ran] [tree 0815693fb631] [world c30dcdb9a4] (2026-12-03T15:28:13Z)
- (audit intent) `builder self-review at tip 84634af240; lead check: trunk merged (already up to date), criterion re-run in the lane` → nice -n 15 test_train -k BaseVerdictPerSha: 12 tests OK; diff matches the task: per-base-sha verdict cache, base judgment beside extras, risk order, zero-lane land_train record [tree 0815693fb631] (2026-12-03T15:28:44Z)
- (audit adversary) `builder self-review at tip 84634af240; lead check: trunk merged, criterion re-run` → read train.py diff: forgiveness only from a verdict kept for the same base sha, a cut or unreadable cache forgives nothing (fails closed); no guard/auth/exec code touched; no secfindings for T-10408 [tree 0815693fb631] (2026-12-03T15:28:45Z)
- (audit edge) `builder self-review at tip 84634af240; lead check: trunk merged, criterion re-run` → edge: a module cut by the wall is not kept as a verdict (partial red), a base with no tree is unrun, an unreadable cache is asked again; BaseVerdictPerSha 12 OK [tree 0815693fb631] (2026-12-03T15:28:45Z)
- (ac 1) `python3 plugin/tests/run.py test_train -k BaseVerdictPerSha` → ✗ exit 1 · run.py: no test matches test_train with -k BaseVerdictPerSha [ran] [world c30dcdb9a4] (2026-12-03T16:15:30Z)
- (ac 1) `nice -n 15 python3 plugin/tests/run.py test_train -k BaseVerdictPerSha` → exit 0 · Ran 13 tests in 3.3s (1 jobs, 16 at a time; slowest: BaseVerdictPerSha 1s; cpu 1.7 s) / OK [ran] [tree d848680bdeff] [world c30dcdb9a4] (2026-12-03T16:17:13Z)
- (step 1) `nice -n 15 python3 plugin/tests/run.py test_train -k BaseVerdictPerSha` → exit 0 · Ran 13 tests in 3.3s (1 jobs, 16 at a time; slowest: BaseVerdictPerSha 1s; cpu 1.7 s) / OK [ran] [tree d848680bdeff] [world c30dcdb9a4] (2026-12-03T16:17:13Z)
- (audit intent) `builder self-review at tip 4ad8ef296c; lead check: trunk merged (already up to date), criteria re-run in the lane` → nice -n 15 test_train -k BaseVerdictPerSha: 13 OK; -k ExcuseSitesKnownRed: 5 OK; diff matches the task: per-base-sha verdict cache, base judgment beside extras, risk order, zero-lane land_train record [tree d848680bdeff] (2026-12-03T16:18:50Z)
- (audit adversary) `builder self-review at tip 4ad8ef296c; lead check: trunk merged, criteria re-run` → read train.py diff: forgiveness only from a verdict kept for the same base sha; unreadable/cut cache forgives nothing (fails closed); thread bounded by wall; no guard/auth/exec code touched; no secfindings for T-10408 [tree d848680bdeff] (2026-12-03T16:18:51Z)
- (audit edge) `builder self-review at tip 4ad8ef296c; lead check: criteria re-run` → cut-run reds not kept, unreadable cache re-asks, zero-lane trains excluded from overdue and speed history; ExcuseSitesKnownRed 5 OK [tree d848680bdeff] (2026-12-03T16:18:51Z)
## Log
- 2026-12-03T15:17:30Z created
- 2026-12-03T15:17:53Z set priority=urgent
- 2026-12-03T15:19:18Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-10408.builder.md
- 2026-12-03T15:19:32Z focused
- 2026-12-03T15:19:32Z predicted from its closes: 35 min, 1 attempt(s)
- 2026-12-03T15:19:44Z focused
- 2026-12-03T16:13:03Z left out of a merge train: its merge turns the repo-shape classes red (test_train.ExcuseSitesKnownRed)
- 2026-12-03T16:15:15Z lane removed: ~/.claude/foreman/.claude/worktrees/wf_3b344b6a-e89-5 (branch worktree-wf_3b344b6a-e89-5 kept: not merged)
- 2026-12-03T16:15:41Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-10408.builder.md
- 2026-12-03T16:16:00Z night pass: builder must start from kept branch worktree-wf_3b344b6a-e89-5 (merge it, then foreman/build) and also fix trunk red test_train.ExcuseSitesKnownRed: lanes.py _pm_semantic must consult the lane's own tests or carry the why-not marker; new excuse functions in train.py must comply; class green on merged tree
- 2026-12-03T16:16:09Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/wf_afbce2dc-c93-6: its start point is now this checkout's (was edfdf46c8); work done in the other is not in this diff
- 2026-12-03T16:16:09Z focused
- 2026-12-03T16:16:20Z focused
- 2026-12-03T22:21:26Z left out of a merge train: its merge turns the repo-shape classes red (test_selfgate.BaseCache)
- 2026-12-04T00:31:32Z merged worktree-wf_afbce2dc-c93-6 in merge train
- 2026-12-04T00:31:45Z land: close refused: T-10408 is a builder's task: the main thread reviews, merges and closes it (sampo lane rm T-10408, then sampo task finish from the main checkout); report back instead. Nothing was written: `sampo task finish` from inside a lane never records on a builder's task; e.g.: sampo task finish T-1 --run "python3 -m pytest -q test_x.py" --audit "self-review: edge and adversary lenses on the diff"; its lan… @ 9f68f36dd26d 4ad8ef296c 1f72843d51c8
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6681 [FIX M, blocked, 9 steps] Batch: Train smart blame (T-3602) blamed T-365…; FIX: merge train 4 left T-3931 out on a…; test_left_out prints a Resou… — lesson: Mod t…
- T-7666 [FIX M, blocked, 4 steps] Live land moves trunk on a compile and 6 shape modules: run the whole-tree scan classes and the batch's affected classes, base reds forg…
- T-6764 [FIX M, active, 8 steps] Batch: A land that parks a lane records only l…; Lane checks end 'cut off twice' under s…; Sampo check --affected ends … — lesson: A park…
- decision 2026-11-29: T-5413: the base-red LeanKindGate* and Versions reds are bench timing under machine load, not a date
## Measurements
none: train gate scheduling change; its effect shows in land_train records after landing, not measurable in the lane
