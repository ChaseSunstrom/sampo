---
id: T-10336
type: PERFORMANCE
tier: M
status: active
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-12-03T12:42:06Z
updated: 2026-12-04T00:31:48Z
asked: derived
builder_model: haiku
lane_branch: worktree-wf_10ea20be-d35-3
base: edfdf46c8314fb0fd09d10b4fb57d0263822e213
base_tree: e7c9c1531afd618580bcf1a82cb45749b7ac1752
predict_minutes: 35
predict_attempts: 1
plan0_at: 2026-12-03T12:55:07Z
plan0_scope: []
reviewed_tip: 7bbd69bec4411d67a3946ca8760ffd02b55abf62
ptier: normal
ptier_why: claimed M; 150 changed lines; no linked test for plugin/lib/sampo/lanes.py
accepted_tip: 7bbd69bec4411d67a3946ca8760ffd02b55abf62
accepted_at: 1796339461.0
builder: 2026-12-03T22:29:16Z
builder_proc: archbox-hardened|pid:[4026531836]|4374|1448734
lane: ~/.claude/foreman/.claude/worktrees/wf_10ea20be-d35-3
lane_started: 2026-12-03T22:29:48Z
lane_stop: merged 2026-12-04T00:31:33Z
---
# Brief caps refuse every new lane while built lanes wait to land: make UNMERGED_MAX and the land backlog bar tunable and count only lanes the land can train now
## Raw request
> Brief caps refuse every new lane while built lanes wait to land: make UNMERGED_MAX and the land backlog bar tunable and count only lanes the land can train now
## Interpretation
Reading 1 (chosen): builder_brief (plugin/lib/sampo/lanes.py ~8270-8330) refuses every non-urgent brief while 16+ finished lanes wait (land_backlog_cap) and every brief while 20+ wait (UNMERGED_MAX, no --why bypass). 'Waiting' counts every lane whose builder returned, including lanes held for review, parked on conflicts already excluded, and lanes the land cannot train yet, so on 2026-12-03 every brief of a night pass was refused (26 waiting, bar 16, cap 20) while builder slots sat idle; session mining found 98% of idle slot-hours blocked by gates, not capacity. Make both caps tunable by env (SAMPO_UNMERGED_MAX, SAMPO_LAND_BACKLOG, current defaults kept) and count only lanes the land can train now (accepted, not parked, not held). Reading 2 (ruled out): remove the caps; they exist so starting never outruns finishing (T-4938, T-3135), and a tunable cap keeps that protection.
## Assumptions (confidence)
## Acceptance criteria
- [ ] SAMPO_UNMERGED_MAX and SAMPO_LAND_BACKLOG override the caps, and lanes parked or held for review do not count toward them — verify with `python3 plugin/tests/run.py test_lanes -k BriefBacklogCaps`
## Non-goals
## Approach (options → choice → why)
Option 1: env overrides plus a narrower waiting count. likely outcome: briefs flow while unreviewed lanes pile up only as far as the operator allows. Option 2: use-what-exists: c.env_int or the existing env-int helper used for SAMPO_SHAPE_BATCH_WALL_S and SAMPO_LANE_CHECKS; reuse it for both caps. likely outcome: a few lines. Option 3: do-less: env overrides only. fails if: review-held lanes still count, so the default still blocks a night pass. Option 4: drop the caps. fails if: starting outruns landing again (the T-4938 pile). Choice 2 plus the narrower count (80%): reuse the env helper, count only trainable lanes, keep defaults and the urgent pass.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_lanes.py, plugin/lib/sampo/train.py, plugin/lib/sampo/cli.py, CHANGELOG.md, plugin/lib/sampo/core.py; past FIXes T-10000, T-10254, T-5906, T-5907, T-6332.
## Execution prompt
## Steps
1. [x] Test-first in test_lanes (class BriefBacklogCaps): the env overrides raise both caps; a parked, conflicted or review-held lane does not count as waiting; urgent still passes
2. [x] Change builder_brief's waiting count and the two caps in lanes.py (UNMERGED_MAX, land_backlog_cap) to read the env with the current defaults
3. [x] Run test_lanes -k BriefBacklogCaps and test_lanes -k Brief
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_lanes -k BriefBacklogCaps` → ✗ exit 1 · run.py: no test matches test_lanes with -k BriefBacklogCaps [ran] [world c30dcdb9a4] (2026-12-03T12:43:12Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k BriefBacklogCaps` → ✗ exit 1 · run.py: no test matches test_lanes with -k BriefBacklogCaps [ran] [world c30dcdb9a4] (2026-12-03T12:54:42Z)
- (ac 1) `cd ~/.claude/foreman/.claude/worktrees/wf_fcafd32e-0e8-33 && nice -n 15 python3 plugin/tests/run.py test_lanes -k BriefBacklogCaps 2>&1 | tail -15` → exit 0 · Ran 7 tests in 5.2s (1 jobs, 16 at a time; slowest: BriefBacklogCaps 3s; cpu 3.0 s) / OK [ran] [tree 8f8606f51641] [world c30dcdb9a4] (2026-12-03T12:59:39Z)
- (step 2) `cd ~/.claude/foreman/.claude/worktrees/wf_fcafd32e-0e8-33 && nice -n 15 python3 plugin/tests/run.py test_lanes -k BriefBacklogCaps 2>&1 | tail -15` → exit 0 · Ran 7 tests in 5.2s (1 jobs, 16 at a time; slowest: BriefBacklogCaps 3s; cpu 3.0 s) / OK [ran] [tree 8f8606f51641] [world c30dcdb9a4] (2026-12-03T12:59:39Z)
- (audit intent) `builder self-review at tip 0864363627; lead check: trunk merged (already up to date), criteria re-run in the lane` → BriefBacklogCaps: 7 tests OK; env overrides SAMPO_UNMERGED_MAX/SAMPO_LAND_BACKLOG match criterion, review-held and parked lanes excluded from waiting, urgent pass kept [tree 8f8606f51641] (2026-12-03T13:00:06Z)
- (audit adversary) `builder self-review at tip 0864363627; lead check: trunk merged, criteria re-run` → read lanes.py diff: env ints must be >=1 else default, so a bad value never lifts a cap; not guard code; no secrets, exec or input paths; no secfindings for T-10336 [tree 8f8606f51641] (2026-12-03T13:00:06Z)
- (audit edge) `builder self-review at tip 0864363627; lead check: trunk merged, criteria re-run` → edge: blank/non-number/zero/negative env falls to default; lane with no dir or unreadable tip still counts as waiting; BriefBacklogCaps 7 OK [tree 8f8606f51641] (2026-12-03T13:00:07Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k BriefBacklogCaps` → ✗ exit 1 · run.py: no test matches test_lanes with -k BriefBacklogCaps [ran] [world c30dcdb9a4] (2026-12-03T16:15:05Z)
- (ac 1) `cd ~/.claude/foreman/.claude/worktrees/wf_afbce2dc-c93-4 && nice -n 15 python3 plugin/tests/run.py test_lanes -k BriefBacklogCaps 2>&1 | tail -15` → exit 0 · Ran 8 tests in 11.8s (1 jobs, 16 at a time; slowest: BriefBacklogCaps 7s; cpu 3.4 s) / OK [ran] [tree 1b1917b5a646] [world c30dcdb9a4] (2026-12-03T16:24:04Z)
- (step 3) `cd ~/.claude/foreman/.claude/worktrees/wf_afbce2dc-c93-4 && nice -n 15 python3 plugin/tests/run.py test_lanes -k BriefBacklogCaps 2>&1 | tail -15` → exit 0 · Ran 8 tests in 11.8s (1 jobs, 16 at a time; slowest: BriefBacklogCaps 7s; cpu 3.4 s) / OK [ran] [tree 1b1917b5a646] [world c30dcdb9a4] (2026-12-03T16:24:04Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k BriefBacklogCaps` → ✗ exit 1 · run.py: no test matches test_lanes with -k BriefBacklogCaps [ran] [world c30dcdb9a4] (2026-12-03T16:26:36Z)
- (ac 1) `cd ~/.claude/foreman/.claude/worktrees/wf_afbce2dc-c93-13 && nice -n 15 python3 plugin/tests/run.py test_lanes -k BriefBacklogCaps 2>&1 | tail -8` → exit 0 · Ran 8 tests in 5.8s (1 jobs, 16 at a time; slowest: BriefBacklogCaps 4s; cpu 3.2 s) / OK [ran] [tree 1b1917b5a646] [world c30dcdb9a4] (2026-12-03T16:39:19Z)
- (step 1) `cd ~/.claude/foreman/.claude/worktrees/wf_afbce2dc-c93-13 && nice -n 15 python3 plugin/tests/run.py test_lanes -k BriefBacklogCaps 2>&1 | tail -8` → exit 0 · Ran 8 tests in 5.8s (1 jobs, 16 at a time; slowest: BriefBacklogCaps 4s; cpu 3.2 s) / OK [ran] [tree 1b1917b5a646] [world c30dcdb9a4] (2026-12-03T16:39:19Z)
- (audit intent) `builder self-review at tip 2d25a80e0c; lead check: trunk merged (already up to date), criteria and repo-shape re-run in the lane` → test_lanes -k BriefBacklogCaps 8 OK; -k Lanes 217 OK; EveryPathToTrunkIsReviewed 4 OK; env overrides SAMPO_UNMERGED_MAX/SAMPO_LAND_BACKLOG and review-held exclusion match the criterion; ExcuseSitesKnownRed one red (_pm_semantic) identical on trunk, not in this diff [tree 1b1917b5a646] (2026-12-03T16:42:18Z)
- (audit adversary) `builder self-review at tip 2d25a80e0c; lead check: trunk merged, criteria re-run in the lane` → adversary: read hooks.py/big.py/serve.py diffs (each swaps UNMERGED_MAX for unmerged_max(), one line); not guard code; env ints under 1 or non-numeric fall to default so a bad value never lifts a cap; no exec, secrets or input paths [tree 1b1917b5a646] (2026-12-03T16:42:18Z)
- (audit edge) `builder self-review at tip 2d25a80e0c; lead check: trunk merged, criteria re-run in the lane` → edge: blank, non-number, zero and negative env fall to default; lane with no dir or unreadable tip still counts as waiting; BriefBacklogCaps 8 OK [tree 1b1917b5a646] (2026-12-03T16:42:18Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k BriefBacklogCaps` → ✗ exit 1 · run.py: no test matches test_lanes with -k BriefBacklogCaps [ran] [world c30dcdb9a4] (2026-12-03T22:29:06Z)
- (ac 1) `nice -n 15 python3 plugin/tests/run.py test_lanes -k BriefBacklogCaps` → exit 0 · Ran 8 tests in 5.9s (1 jobs, 16 at a time; slowest: BriefBacklogCaps 4s; cpu 3.3 s) / OK [ran] [tree a5c6d12ea10e] [world c30dcdb9a4] (2026-12-03T22:30:50Z)
- (audit intent) `builder self-review at tip 7bbd69bec4; lead check: trunk merged (already up to date), criteria and repo-shape re-run in the lane` → test_lanes -k BriefBacklogCaps 8 OK; test_core -k SampoEnvNames 2 OK; test_docs test_left_out test_fast_equiv 159 ran OK; env overrides SAMPO_UNMERGED_MAX and SAMPO_LAND_BACKLOG, review-held and parked lanes not counted [tree a5c6d12ea10e] (2026-12-03T23:10:51Z)
- (audit adversary) `builder self-review at tip 7bbd69bec4; lead check: trunk merged, criteria and repo-shape re-run in the lane` → read the hooks.py, big.py, serve.py, lanes.py diffs: hooks.py change only swaps UNMERGED_MAX for unmerged_max(); env value must be int >=1 else default, so a bad value never lifts a cap; no guard/secret/exec paths; no secfindings for T-10336 [tree a5c6d12ea10e] (2026-12-03T23:10:52Z)
- (audit edge) `builder self-review at tip 7bbd69bec4; lead check: trunk merged, criteria and repo-shape re-run in the lane` → edge: blank/non-number/zero/negative env falls to default; lane with no dir or unreadable tip still counts as waiting; urgent still passes; BriefBacklogCaps 8 OK [tree a5c6d12ea10e] (2026-12-03T23:10:52Z)
## Log
- 2026-12-03T12:42:06Z created
- 2026-12-03T12:42:33Z set priority=urgent
- 2026-12-03T12:54:52Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-10336.builder.md
- 2026-12-03T12:55:07Z focused
- 2026-12-03T12:55:07Z predicted from its closes: 35 min, 1 attempt(s)
- 2026-12-03T12:55:18Z focused
- 2026-12-03T16:13:04Z left out of a merge train: its merge turns the repo-shape classes red (test_lanes.Lanes, test_train.EveryPathToTrunkIsReviewed, test_train.ExcuseSitesKnownRed)
- 2026-12-03T16:14:53Z lane removed: ~/.claude/foreman/.claude/worktrees/wf_fcafd32e-0e8-33 (branch worktree-wf_fcafd32e-0e8-33 kept: not merged)
- 2026-12-03T16:15:16Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-10336.builder.md
- 2026-12-03T16:15:30Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/wf_afbce2dc-c93-4: its start point is now this checkout's (was 2b73589b7); work done in the other is not in this diff
- 2026-12-03T16:15:30Z focused
- 2026-12-03T16:15:40Z focused
- 2026-12-03T16:26:24Z lane removed: ~/.claude/foreman/.claude/worktrees/wf_afbce2dc-c93-4 (branch worktree-wf_afbce2dc-c93-4 kept: not merged)
- 2026-12-03T16:26:46Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-10336.builder.md
- 2026-12-03T16:27:01Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/wf_afbce2dc-c93-13: its start point is now this checkout's (was edfdf46c8); work done in the other is not in this diff
- 2026-12-03T16:27:01Z focused
- 2026-12-03T16:27:11Z focused
- 2026-12-03T22:21:27Z left out of a merge train: its merge turns the repo-shape classes red (test_core.SampoEnvNames, test_selfgate.BaseCache)
- 2026-12-03T22:28:53Z lane removed: ~/.claude/foreman/.claude/worktrees/wf_afbce2dc-c93-13 (branch worktree-wf_afbce2dc-c93-13 kept: not merged)
- 2026-12-03T22:29:16Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-10336.builder.md
- 2026-12-03T22:29:32Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/wf_10ea20be-d35-3: its start point is now this checkout's (was edfdf46c8); work done in the other is not in this diff
- 2026-12-03T22:29:32Z focused
- 2026-12-03T22:29:43Z focused
- 2026-12-04T00:31:33Z merged worktree-wf_10ea20be-d35-3 in merge train
- 2026-12-04T00:31:48Z land: close refused: T-10336 is a builder's task: the main thread reviews, merges and closes it (sampo lane rm T-10336, then sampo task finish from the main checkout); report back instead. Nothing was written: `sampo task finish` from inside a lane never records on a builder's task; e.g.: sampo task finish T-1 --run "python3 -m pytest -q test_x.py" --audit "self-review: edge and adversary lenses on the diff"; its lan… @ ccf7a4301da6 7bbd69bec4 1f72843d51c8
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-9049 [FIX M, blocked, 9 steps] Bottlenecks round 2: union-file leases, merged-not-done closes, L briefs, andon brief check, trunk-red auto-fixer, ando… — lesson: A rat…
- T-8697 [FIX L, blocked, 3 steps] Returned-and-stuck lanes: record why builders stop, measure the backlog honestly — lesson: A read cap that ends the start search must no…
- T-8276 [FIX M, done, 8 steps] Batch: Sampo task step ID list adds a step nam…; Sampo lane rm ignores --dry: 'sampo lan…; T-6925 is status done while … — lesson: a cherry…
- decision 2026-12-01: [cites: T-9085 brief step 2] T-9085: memory floor default 6144 MB (MemAvailable) and PSI memory full avg10 bar 10.0, both 0 to disable
- the similar finished task took 8 steps
## Measurements
none: caps and counting logic change; no runtime metric measured here
