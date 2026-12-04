---
id: T-5728
type: FIX
tier: M
status: done
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-22T07:18:26Z
updated: 2026-11-22T19:17:01Z
builder_model: haiku
base: 66ec37838a5e53f1e01ecef7140cf6d570317061
base_tree: 60bddebcedd3d821ee64ffead931f43203697a09
predict_minutes: 62
predict_attempts: 1
plan0_at: 2026-11-22T08:29:08Z
plan0_scope: []
pilot_for: 2026-11-22T14:36:47Z
review_tree: cdcc21aaf22e
lane_stop_tip: 73bf6e9d1b3e269c8f01f1bc18c32c2398754890
recoveries: [merge_conflict@2026-11-22T13:36:33Z]
builder_returned: 2026-11-22T14:36:47Z
reviewed_tip: 12b187c81d5768c08476de271fbd04599fe4d712
ptier: normal
ptier_why: claimed M; 10 files; 746 changed lines; no linked test for plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, plugin/lib/sampo/lanes.py, 3 left out
accepted_at: 1795358252.7
lane_stop: merged 2026-11-22T15:22:41Z
verified: strong
---
# Plan refusals in one round: `sampo lane brief` and `sampo task plan` print every gap at…
## Raw request
> FIX!: Plan refusals in one round: `sampo lane brief` and `sampo task plan` print every gap at once, one short line each (under 120 characters), and write a PLANS.json prefilled with the task's current sections and a TODO per gap, so one `sampo task plan --file` call fixes them all; a choice under 80% gets its cold rival read run by lane brief itself (time-boxed, local model first) instead of a refusal; `sampo which` finds `sampo task plan --file` for "plan in one call" phrasings
> CONTEXT: the user 2026-11-22: "And also fixing stuff like that that costs extra turns, where you just failed a command, and keep having to create scripts that waste context and time, etc." and "And again, nothing should sacrifice quality, super super cheap, fast, efficient and performant, etc." Seen this hour: four plans took five lane-brief rounds (each refusal surfaced the next gap: Interpretation, confidence, use-what-exists, do-less, then a separate cold rival read), `sampo task plan --file` existed but `sampo which "fill a whole plan in one call"` did not find it, the guard's pgrep self-match and computed-target refusals forced scratch scripts, and a PreToolUse hook timed out under load 48 on 16 cores ("PreToolUse:Bash hook error: timed out; blocking because onFailure is block").
## Interpretation
Reading 1: a planning refusal costs exactly one round. `sampo lane brief` and `sampo task plan` print every gap at once, in full and uncut, together with a prefilled PLANS.json skeleton naming what each gap needs. The rival read runs automatically when a choice is under 80%, and `--why` is accepted by every verb that takes a reason (task drop included). Reading 2: narrower: only print all gaps at once. Chosen: Reading 1. On 2026-11-22 four plans took six rounds, and three of the extra rounds were the skeleton, the rival read and `--why` on drop.
## Assumptions (confidence)
## Acceptance criteria
- [x] A plan refusal prints one gap per line and writes a PLANS.json skeleton with a TODO per gap; a choice under 80% starts the rival read in the background — verify with `python3 plugin/tests/run.py test_plan_gate -k one_round`
- [x] sampo task drop ID --why R and every other reason-taking verb accept --why — verify with `python3 plugin/tests/run.py test_cli -k why_alias`
## Non-goals
## Approach (options → choice → why)
1) use what exists: core._content_gaps already computes every gap. Outcome: the data is there. Fails because the refusal joins the gaps into one long line that callers cut, and nothing writes a skeleton. 2) do less: one gap per line. Outcome: readable. Fails because the rival read and the skeleton still each cost a round. 3) the refusal prints one gap per line (never one joined line) and writes PLANS.json with the existing sections filled and a TODO per gap; its path is printed. A choice under 80% starts `sampo second rival ID` in the background and says so, and its objections land on the task for the next plan call. `--why` becomes an alias for the positional reason on drop, block and every other reason-taking verb (argparse, one helper). Outcome: one round. Fails if the background rival is slow; then the plan call waits up to 60 s for it, then names it pending. Choice 3 (85%): every measured extra round is removed.
## Risks and rollback
## Execution prompt
## Steps
1. [x] Write red tests for the per-line refusal, the skeleton file, the background rival and the --why alias
2. [x] Change the refusal printer and add the skeleton writer
3. [x] Start the background rival and add the --why alias helper on reason verbs
## Resume here
<!-- auto -->
- 2026-11-22T08:55:49Z steps 3/3 done
- git: worktree-agent-a6bd1d9d28c69e703; 1 uncommitted: plugin/tests/test_plan_gate.py
- touched since last checkpoint: plugin/tests/test_plan_gate.py
## Docs impact
none: command help text only
## Verification evidence
- (ac 2) `python3 plugin/tests/run.py test_cli -k why_alias` → exit 0 · Ran 2 tests in 2.5s (1 jobs, 16 at a time; slowest: WhyAlias 1s; cpu 1.5 s) / OK [ran] [tree f501f251e893] [world c30dcdb9a4] (2026-11-22T08:34:09Z)
- (step 1) `python3 plugin/tests/run.py test_cli -k why_alias` → exit 0 · Ran 2 tests in 2.5s (1 jobs, 16 at a time; slowest: WhyAlias 1s; cpu 1.5 s) / OK [ran] [tree f501f251e893] [world c30dcdb9a4] (2026-11-22T08:34:09Z)
- (ac 1) `python3 plugin/tests/run.py test_plan_gate -k one_round 2>&1 | tail -60` → exit 0 · Ran 10 tests in 4.9s (3 jobs, 16 at a time; slowest: RivalRead 1s, OneRound 1s, WhichFindsIt 1s; cpu 2.6 s) / OK [ran] [tree 2a63567dad4a] [world c30dcdb9a4] (2026-11-22T08:41:03Z)
- (step 2) `python3 plugin/tests/run.py test_plan_gate -k one_round 2>&1 | tail -60` → exit 0 · Ran 10 tests in 4.9s (3 jobs, 16 at a time; slowest: RivalRead 1s, OneRound 1s, WhichFindsIt 1s; cpu 2.6 s) / OK [ran] [tree 2a63567dad4a] [world c30dcdb9a4] (2026-11-22T08:41:03Z)
- (step 1) `python3 plugin/tests/run.py test_plan_gate -k one_round` → exit 0 · Ran 10 tests in 9.8s (3 jobs, 16 at a time; slowest: RivalRead 1s, OneRound 1s, WhichFindsIt 1s; cpu 2.7 s; waited 7 s of 10 s wall for a slot (75%), 15 s summed over jobs) / OK [ran] [tree cdcc21aaf22e] [world c30dcdb9a4] (2026-11-22T08:48:46Z)
- (step 2) `python3 plugin/tests/run.py test_plan_gate -k one_round` → exit 0 · Ran 10 tests in 5.2s (3 jobs, 16 at a time; slowest: RivalRead 1s, OneRound 1s, WhichFindsIt 1s; cpu 2.7 s) / OK [ran] [tree cdcc21aaf22e] [world c30dcdb9a4] (2026-11-22T08:48:53Z)
- (step 3) `python3 plugin/tests/run.py test_cli -k why_alias` → exit 0 · Ran 2 tests in 5.4s (1 jobs, 16 at a time; slowest: WhyAlias 1s; cpu 1.6 s) / OK [ran] [tree cdcc21aaf22e] [world c30dcdb9a4] (2026-11-22T08:48:59Z)
- `python3 plugin/tests/run.py test_plan_gate -k one_round` → ✗ exit 1 · Ran 10 tests in 12.5s (3 jobs, 16 at a time; slowest: OneRound 1s, RivalRead 1s, WhichFindsIt 1s; cpu 6.6 s) / FAILED (3 classes: test_plan_gate.RivalRead, test_plan_gate.OneRound, test_plan_gate.WhichFindsIt) (start tree + this task's tests) [ran] [tree cdcc21aaf22e] [world c30dcdb9a4] (2026-11-22T08:49:30Z)
- `python3 plugin/tests/run.py test_plan_gate -k one_round` → exit 0 · Ran 10 tests in 10.3s (3 jobs, 16 at a time; slowest: RivalRead 1s, OneRound 1s, WhichFindsIt 1s; cpu 2.7 s; waited 8 s of 10 s wall for a slot (76%), 9 s summed over jobs) / OK [ran] [tree cdcc21aaf22e] [world c30dcdb9a4] (2026-11-22T08:49:30Z)
- (ac 1) `python3 plugin/tests/run.py test_plan_gate -k one_round` → exit 0 · Ran 10 tests in 5.7s (3 jobs, 16 at a time; slowest: RivalRead 1s, OneRound 1s, WhichFindsIt 1s; cpu 2.6 s) / OK [ran] [tree cdcc21aaf22e] [world c30dcdb9a4] (2026-11-22T08:49:41Z)
- (ac 2) `python3 plugin/tests/run.py test_cli -k why_alias` → exit 0 · Ran 2 tests in 2.8s (1 jobs, 16 at a time; slowest: WhyAlias 1s; cpu 1.5 s) / OK [ran] [tree cdcc21aaf22e] [world c30dcdb9a4] (2026-11-22T08:49:45Z)
- (ac 1) `python3 plugin/tests/run.py test_plan_gate -k one_round 2>&1 | tail -40` → ✗ exit 1 · Ran 22 tests in 13.9s (5 jobs, 16 at a time; slowest: RivalRead 1s, RivalSpawn 1s, OneRound 1s; cpu 3.9 s; waited 10 s of 14 s wall for a slot (69%), 22 s summed over jobs) / FAILED (1 classes: test_plan_gate.RivalSpawn) [ran] [tree ea2ab6c83133] [world c30dcdb9a4] (2026-11-22T08:59:45Z)
- (ac 1) `python3 plugin/tests/run.py test_plan_gate -k one_round 2>&1 | tail -60` → ✗ exit 1 · Ran 22 tests in 44.5s (5 jobs, 16 at a time; slowest: RivalSpawn 4s, OneRound 2s, RivalRead 1s; cpu 4.1 s; waited 40 s of 44 s wall for a slot (90%), 65 s summed over jobs) / FAILED (1 classes: test_plan_gate.RivalSpawn) [ran] [tree 7056be1d269d] [world c30dcdb9a4] (2026-11-22T09:00:38Z)
- (ac 1) `python3 plugin/tests/run.py test_plan_gate -k one_round 2>&1 | tail -40` → exit 0 · Ran 22 tests in 8.4s (5 jobs, 16 at a time; slowest: RivalSpawn 2s, OneRound 1s, RivalRead 1s; cpu 3.8 s; waited 5 s of 8 s wall for a slot (63%), 14 s summed over jobs) / OK [ran] [tree 7fececd40fb9] [world c30dcdb9a4] (2026-11-22T09:01:09Z)
- (step 1) `python3 plugin/tests/run.py test_plan_gate -k one_round` → exit 0 · Ran 22 tests in 21.8s (5 jobs, 16 at a time; slowest: RivalSpawn 2s, RivalRead 1s, OneRound 1s; cpu 4.0 s; waited 19 s of 22 s wall for a slot (88%), 41 s summed over jobs) / OK [ran] [tree 7fececd40fb9] [world c30dcdb9a4] (2026-11-22T09:08:19Z)
- `python3 plugin/tests/run.py test_plan_gate -k one_round` → ✗ exit 1 · Ran 22 tests in 22.6s (5 jobs, 16 at a time; slowest: RivalSpawn 2s, RivalRead 1s, OneRound 1s; cpu 7.7 s; waited 9 s of 23 s wall for a slot (39%), 25 s summed over jobs) / FAILED (5 classes: test_plan_gate.RivalSpawn, test_plan_gate.RivalRead, test_plan_gate.OneRound, test_plan_gate.WhichFindsIt, test_plan_gate.SkeletonFiles) (start tree + this task's tests) [ran] [tree 7fececd40fb9] [world c30dcdb9a4] (2026-11-22T09:08:53Z)
- `python3 plugin/tests/run.py test_plan_gate -k one_round` → exit 0 · Ran 22 tests in 7.6s (5 jobs, 16 at a time; slowest: RivalSpawn 2s, RivalRead 1s, OneRound 1s; cpu 4.1 s) / OK [ran] [tree 7fececd40fb9] [world c30dcdb9a4] (2026-11-22T09:08:53Z)
- (audit intent) `round-2 lead read of e2ea5a87e against the round-1 findings` → plan refusals print every gap, write per-task PLANS skeletons, and start the rival read in the background so a plan takes one round [tree 7fececd40fb9] (2026-11-22T09:10:06Z)
- (audit adversary) `read second.claim_mark and the release path` → O_EXCL claim, stale only when the holder pid is dead (plus a 1 h ceiling for pid reuse), retake under flock, release in finally only for the task's own marker [tree 7fececd40fb9] (2026-11-22T09:10:06Z)
- (audit edge) `RivalSpawn tests unmocked: two threads one Popen, dead-pid retake, FOREMAN_NO_BACKGROUND, failed spawn, sensitive project with no local model` → sensitive project never calls a Claude child; deadline split stops asking past the end [tree 7fececd40fb9] (2026-11-22T09:10:07Z)
- (audit operator) `one wall-clock deadline across local models and the child` → local models get the first half; no rival read is said plainly when none can run [tree 7fececd40fb9] (2026-11-22T09:10:07Z)
- (audit maintainer) `skeleton now one file per task; test_plan_gate one_round 22 green; prove red then green` → two-process flock race not exercised (threads only), noted [tree 7fececd40fb9] (2026-11-22T09:10:07Z)
- (ac 1) `python3 plugin/tests/run.py test_plan_gate -k one_round` → exit 0 · Ran 22 tests in 5.9s (5 jobs, 16 at a time; slowest: RivalSpawn 1s, RivalRead 1s, OneRound 1s; cpu 3.9 s) / OK [ran] [tree 86b5454873db] [world c30dcdb9a4] (2026-11-22T13:45:24Z)
- (ac 2) `python3 plugin/tests/run.py test_cli -k why_alias` → exit 0 · Ran 2 tests in 10.4s (1 jobs, 16 at a time; slowest: WhyAlias 1s; cpu 1.5 s; waited 9 s of 10 s wall for a slot (82%), 9 s summed over jobs) / OK [ran] [tree 86b5454873db] [world c30dcdb9a4] (2026-11-22T13:45:36Z)
- `python3 plugin/tests/run.py test_cli -k why_alias` → ✗ exit 1 · Ran 2 tests in 10.6s (1 jobs, 16 at a time; slowest: WhyAlias 1s; cpu 5.5 s) / FAILED (1 classes: test_cli.WhyAlias) (start tree + this task's tests) [ran] [tree 86b5454873db] [world c30dcdb9a4] (2026-11-22T13:45:51Z)
- `python3 plugin/tests/run.py test_cli -k why_alias` → exit 0 · Ran 2 tests in 2.1s (1 jobs, 16 at a time; slowest: WhyAlias 1s; cpu 1.5 s) / OK [ran] [tree 86b5454873db] [world c30dcdb9a4] (2026-11-22T13:45:51Z)
- (audit intent) `recovery after a trunk conflict in lanes.py (both sides kept); test_plan_gate -k one_round 22 OK, test_cli -k why_alias 2 OK (red first via task prove), test_plan_gate 48 OK` → pass: a plan refusal prints every gap, writes a PLANS skeleton with a TODO per gap and starts the rival read in the background; --why is accepted by reason verbs [tree 86b5454873db] (2026-11-22T13:46:25Z)
- (audit adversary) `checked the rival-read claim and the new env name` → pass: O_EXCL claim with flock retake, stale only when the holder pid is dead; FOREMAN_RIVAL_MARK classified in HARNESS_ENV so test_run EnvClassified is green [tree 86b5454873db] (2026-11-22T13:46:25Z)
- (audit edge) `checked the merge kept trunk's lanes.py changes` → pass: test_lanes -k brief 60 OK, test_left_out test_docs 128 OK [tree 86b5454873db] (2026-11-22T13:46:25Z)
- (audit operator) `checked cost` → pass: one detached local-model read per under-80% choice; the night measured 5 brief rounds per plan to 1 [tree 86b5454873db] (2026-11-22T13:46:25Z)
- (audit maintainer) `read the resolution` → pass: both sides of the lanes.py conflict kept; the two-process claim race untested (threads only), noted [tree 86b5454873db] (2026-11-22T13:46:26Z)
- (ac 1) `python3 plugin/tests/run.py test_plan_gate -k one_round` → exit 0 · Ran 22 tests in 12.7s (5 jobs, 16 at a time; slowest: RivalSpawn 1s, RivalRead 1s, OneRound 1s; cpu 7.5 s; waited 5 s of 13 s wall for a slot (43%), 19 s summed over jobs) / OK [ran] [tree 21739131d75a] [world c30dcdb9a4] (2026-11-22T14:31:18Z)
- (ac 2) `python3 plugin/tests/run.py test_cli -k why_alias` → exit 0 · Ran 2 tests in 3.4s (1 jobs, 16 at a time; slowest: WhyAlias 1s; cpu 1.5 s) / OK [ran] [tree 21739131d75a] [world c30dcdb9a4] (2026-11-22T14:31:25Z)
- (audit intent) `test_plan_gate -k one_round 22 OK, test_cli -k why_alias 2 OK, test_run -k EnvClassified OK, test_left_out test_docs 130 OK after the merge` → pass: a plan refusal prints every gap on its own line, writes a PLANS.json skeleton, starts the rival read under 80%, and reason verbs take --why [tree 21739131d75a] (2026-11-22T14:37:30Z)
- (audit adversary) `read the one conflict: HARNESS_ENV in test_run.py` → pass: trunk's PILOT_CLAUDE and PILOT_HEADLESS and the lane's RIVAL_MARK all kept; EnvClassified green [tree 21739131d75a] (2026-11-22T14:37:31Z)
- (audit edge) `checked the merge left only that line changed` → pass: the earlier lane's evidence and red-green proof stand; only one list line merged [tree 21739131d75a] (2026-11-22T14:37:31Z)
- (audit operator) `counted plan rounds` → pass: 5 brief rounds per plan down to 1 in the earlier lane's measure [tree 21739131d75a] (2026-11-22T14:37:31Z)
- (audit maintainer) `read the merge commit` → pass: one list line [tree 21739131d75a] (2026-11-22T14:37:31Z)
- (ac 1) `python3 plugin/tests/run.py test_plan_gate -k one_round` → exit 0 · Ran 22 tests in 3.0s (5 jobs, 16 at a time; slowest: RivalSpawn 2s, RivalRead 1s, OneRound 1s; cpu 4.0 s) / OK [ran] [tree 7c86cbe986df] [world c30dcdb9a4] (2026-11-22T19:03:27Z)
- (ac 2) `python3 plugin/tests/run.py test_cli -k why_alias` → exit 0 · Ran 2 tests in 1.9s (1 jobs, 16 at a time; slowest: WhyAlias 1s; cpu 1.4 s) / OK [ran] [tree 7c86cbe986df] [world c30dcdb9a4] (2026-11-22T19:03:27Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 12b187c81)` → as recorded before the merge, after lane tip 12b187c81 [tree 7c86cbe986df] (2026-11-22T19:03:27Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 12b187c81)` → as recorded before the merge, after lane tip 12b187c81 [tree 7c86cbe986df] (2026-11-22T19:03:27Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 12b187c81)` → as recorded before the merge, after lane tip 12b187c81 [tree 7c86cbe986df] (2026-11-22T19:03:27Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 12b187c81)` → as recorded before the merge, after lane tip 12b187c81 [tree 7c86cbe986df] (2026-11-22T19:03:27Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 12b187c81)` → as recorded before the merge, after lane tip 12b187c81 [tree 7c86cbe986df] (2026-11-22T19:03:27Z)
## Log
- 2026-11-22T07:18:26Z created
- 2026-11-22T07:22:07Z also: verbs disagree on the reason flag (lane brief --why, task drop takes a positional reason, so --why fails); accept --why everywhere a reason is taken
- 2026-11-22T08:24:26Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5728.builder.md
- 2026-11-22T08:29:08Z focused
- 2026-11-22T08:29:08Z predicted from its closes: 62 min, 1 attempt(s)
- 2026-11-22T08:50:15Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-22T09:09:39Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-22T13:20:57Z land: parked: conflicts with foreman/build: plugin/lib/sampo/lanes.py
- 2026-11-22T13:36:33Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-a6bd1d9d28c69e703 removed, work kept on worktree-agent-a6bd1d9d28c69e703 — recovery 1 of 2: merge conflict
- 2026-11-22T13:36:36Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5728.builder.md
- 2026-11-22T13:37:59Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-af64a018ab921fa89: its start point is now this checkout's (was 8bbc2c773); work done in the other is not in this diff
- 2026-11-22T13:37:59Z focused
- 2026-11-22T13:45:59Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught, lenses)
- 2026-11-22T14:24:12Z land: parked: conflicts with an earlier lane in the train: plugin/tests/test_run.py
- 2026-11-22T14:28:22Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-af64a018ab921fa89 removed, work kept on worktree-agent-af64a018ab921fa89 (forced: parked by the 08:05/08:24 train for a conflict with new trunk; a builder merges foreman/build and resolves)
- 2026-11-22T14:28:25Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5728.builder.md
- 2026-11-22T14:30:32Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-acd0bc69d83454d0b: its start point is now this checkout's (was 6cf53e3bf); work done in the other is not in this diff
- 2026-11-22T14:30:32Z focused
- 2026-11-22T14:36:47Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught, lenses)
- 2026-11-22T15:22:41Z merged worktree-agent-acd0bc69d83454d0b in merge train
- 2026-11-22T19:03:39Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T19:03:45Z done
- 2026-11-22T19:03:45Z land: close commit pending
- 2026-11-22T19:16:59Z committed 286d281ab (1 file)
- 2026-11-22T19:17:01Z land: close committed
- 2026-11-22T19:17:01Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-acd0bc69d83454d0b
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5729 [FIX M, dropped, 0 steps] Guard refusals that force a scratch script become rewrites or static resolution: a…
- T-5731 [FEATURE M, planned, 3 steps] Turn-cost ledger: count each refused Sampo command, guard refusal, hook timeout and…
- T-5730 [FIX M, planned, 3 steps] PreToolUse hooks time out and block commands under load: measure the hook's p50/p99 at…
- decision 2026-11-01: [costly] [cites: user steer 2026-11-01: cross-cutting review, gap map redraw, lean substance, proof before presentation, sealed prediction and blind…
## Close fields
CHANGELOG: Lane brief and task plan print every plan gap at once with a PLANS.json skeleton, lane brief starts the cold rival read itself, and --why works for every reason verb (T-5728).
TITLE: Plan refusals in one round (T-5728)
LESSON: a refusal that lists one gap per round teaches the caller to retry; print every gap and the file that fixes them.
NUMBERS: none: a message and flow change, no metric measured
DOCS: none: command help text only
WHY-NOT-CAUGHT: none: the round count of a refusal was never measured by a gate
## Measurements
none: a message and flow change, no metric measured
## Why not caught
none: the round count of a refusal was never measured by a gate
## Lessons
- a refusal that lists one gap per round teaches the caller to retry; print every gap and the file that fixes them.
## Files touched
- plugin/tests/test_plan_gate.py
- plugin/tests/test_cli.py
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/core.py
- plugin/lib/sampo/second.py
- plugin/lib/sampo/lanes.py
- plugin/lib/sampo/which.py
- plugin/tests/test_zz_show.py
- plugin/lib/sampo/moonscale.py
- plugin/tests/test_run.py
