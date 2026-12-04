---
id: T-10590
type: FEATURE
tier: M
status: active
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-12-03T22:52:12Z
updated: 2026-12-04T00:41:22Z
asked: verbatim
builder: 2026-12-03T22:53:06Z
builder_model: haiku
builder_proc: archbox-hardened|pid:[4026531836]|4374|1448734
lane: ~/.claude/foreman/.claude/worktrees/wf_adf2f6d2-cc3-1
lane_branch: worktree-wf_adf2f6d2-cc3-1
base: edfdf46c8314fb0fd09d10b4fb57d0263822e213
base_tree: e7c9c1531afd618580bcf1a82cb45749b7ac1752
predict_minutes: 43
predict_attempts: 1
plan0_at: 2026-12-03T22:53:26Z
plan0_scope: []
base_note: Calibration: this plan states Choice 70% where FEATURE M closes (968) held on the first finish 96% of the time: 26 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
lane_started: 2026-12-03T22:53:45Z
reviewed_tip: 8fb197ba8ea7e81e4f263a18093837e089d5baa4
ptier: normal
ptier_why: claimed M; 7 files; 543 changed lines; no linked test for plugin/lib/fmfastmerge.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/fastmerge.py, 1 left out
accepted_tip: 8fb197ba8ea7e81e4f263a18093837e089d5baa4
hold_started: 8fb197ba8ea7e81e4f263a18093837e089d5baa4:52d370569bfbd8255ba6fb6153b03fd5a2ef6b4e
accepted_at: 1796344882.7
---
# Fast merge for a stuck pipeline: `sampo lane merge --now IDS --why REASON` lands chosen…
## Raw request
> FEATURE!: Fast merge for a stuck pipeline: `sampo lane merge --now IDS --why REASON` lands chosen accepted lanes in minutes. It keeps the safety checks (the guard replay: the guard blocks no less; private terms; conflicts; a compile smoke) and drops the slow ones (hook bench, the extras wall, prefix bisection): it runs only the classes the batch touches, on trunk and on the merge side by side in parallel, forgives a class red on both, and refuses only a class the merge newly turns red, naming the lane by a parallel alone-probe. Each use is a ledger event with the reason; it needs the user's force-merge grant (the standing permission counts); the full post-merge verify runs behind and a new red there opens an urgent fix lane, and reverts the lane's merge if no fix lands within a set time. Target: 10 lanes in under 10 minutes on this machine.
> CONTEXT: the user, 2026-12-03 16:50: "Maybe we need a feature that allows you to force merge very quickly in case of situations like this, if it isn't being made already, top of the list too". Situation: all day, trains landed nothing: three classes red on trunk alone (test_code.TaskRun, test_task_verbs_in_lane.BuilderTaskInLane, test_selfgate.BaseCache) made the old train's base judgment run out of time and fail closed, so it blamed and culled every lane; a 72-lane train ran 3 h and gave up, a 7-lane and a 9-lane train landed nothing. Related, not the same: T-4308 (live at once, proved behind), T-10408 (base verdict per sha), T-10486 (parallel blame), T-10585 (trunk red gets a fix lane at once).
## Interpretation
Reading 1 (chosen): the user wants a break-glass merge for days like 2026-12-03, when classes red on trunk alone made every train blame and cull its lanes and nothing landed for 8 hours. `sampo lane merge --now IDS --why REASON` lands chosen accepted lanes in minutes: it keeps the checks that guard safety (the self-change gate's guard replay: the guard blocks no less, its cases kept; private terms; merge conflicts; a compile smoke) and drops the slow ones (the hook bench, the extras wall, prefix bisection). It runs only the classes the batch touches, on trunk and on the merged tree side by side, in parallel; a class red on both is forgiven; a class the merge newly turns red is refused with the lane named by a parallel alone-probe, and the other lanes land. Each use writes a fast_merge ledger event with the reason and needs the force-merge grant (sampo ask ID force-merge; the user's standing permission counts); the post-merge verify runs behind and a new red there captures an urgent fix task. Reading 2 (ruled out): a plain git merge with no checks; it lands guard-weakening or secret-leaking code, and Sampo's guard refuses a raw merge over its own code.
## Assumptions (confidence)
## Acceptance criteria
- [ ] sampo lane merge --now lands a batch whose classes red on trunk too are forgiven, refuses a lane that newly turns a touched class red (named by its alone-probe) while the others land, refuses a lane the guard replay holds, refuses without the force-merge grant, and logs a fast_merge event with the reason — verify with `python3 plugin/tests/run.py test_fastmerge`
- [ ] Speed: merge_now on 10 toy lanes runs no hook bench, no extras wall and no bisection, runs each touched class once on trunk and once on the merge (in parallel), and finishes in under 60 s in the test, the stand-in for 10 real lanes in under 10 minutes — verify with `python3 plugin/tests/run.py test_fastmerge -k Speed`
- [ ] The repo-shape classes stay green — verify with `python3 plugin/tests/run.py test_docs test_left_out test_fast_equiv`
## Non-goals
## Approach (options → choice → why)
Option 1: a new module plugin/lib/sampo/fastmerge.py with merge_now(p, ids, why), wired as `sampo lane merge --now` in lanes.py; it reuses lanes.land_holds (guard, private, self-change guard replay without the bench), train._merge_in on a scratch tree, cli.affected for the touched classes, and runs base and merged class runs in parallel. likely outcome: 10 lanes in under 10 minutes. Option 2: use-what-exists: `sampo lane mode live` already skips the full gate; add a mode flag that also skips the bench and extras. fails if: the extras wall and the base-judgment fail-closed stay in the path (today's failure). Option 3: do-less: only a --skip-base-reds flag on the train. fails if: the hook bench and bisection still take an hour. Option 4: revert-on-red only, no pre-check. fails if: a lane that breaks the guard lands for minutes. Choice 1 (70%): a separate module, so it does not touch train._run (T-10474 and T-10486 hold it).
## Risks and rollback
## Execution prompt
## Steps
1. [x] Test-first in a new plugin/tests/test_fastmerge.py (class FastMerge): toy repo with trunk red on one class; lanes A (clean), B (turns a new class red), C (weakens the guard): A lands, B refused naming B, C refused by the guard replay; no grant: refused; ledger event recorded; a post-merge red captures an urgent fix task
2. [x] Write plugin/lib/sampo/fastmerge.py merge_now and wire `sampo lane merge --now IDS --why REASON` in lanes.py; the force-merge grant category goes where the other grant categories are listed; map and MASTER bullets for the new module
3. [x] Run test_fastmerge, test_lanes -k Merge, and test_docs test_left_out test_fast_equiv
## Resume here
<!-- auto -->
- 2026-12-03T23:33:56Z step 1/3: Test-first in a new plugin/tests/test_fastmerge.py (class FastMerge): toy repo with trunk red on one class; lanes A (clean), B (turns a new class red), C (weakens the guard): A lands, B refused naming B, C refused by the guard replay; no grant: refused; ledger event recorded; a post-merge red captures an urgent fix task
- git: worktree-wf_adf2f6d2-cc3-1; 4 uncommitted: plugin/lib/sampo/cli.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/fastmerge.py, plugin/tests/test_fastmerge.py
- touched since last checkpoint: plugin/lib/sampo/fastmerge.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/lanes.py, plugin/tests/test_fastmerge.py
## Docs impact
## Verification evidence
- (ac 1) `nice -n 15 python3 plugin/tests/run.py test_fastmerge` → ✗ exit 1 (never ran: no tests ran) · Ran 0 tests in 12.2s (1 jobs, 16 at a time; slowest: loader._FailedTest 0s; cpu 7.0 s) / FAILED (1 classes: unittest.loader._FailedTest) [ran] [tree 0a3b5186ac65] [world c30dcdb9a4] (2026-12-03T23:00:07Z)
- (ac 1) `nice -n 15 python3 plugin/tests/run.py test_fastmerge` → exit 0 · Ran 8 tests in 76.4s (2 jobs, 16 at a time; slowest: FastMerge 23s, Speed 10s; cpu 28.1 s; waited 13 s of 76 s wall for a slot (17%), 13 s summed over jobs) / OK [ran] [tree 81d25bb69f75] [world c30dcdb9a4] (2026-12-03T23:13:49Z)
- (step 2) `nice -n 15 python3 plugin/tests/run.py test_fastmerge` → exit 0 · Ran 8 tests in 76.4s (2 jobs, 16 at a time; slowest: FastMerge 23s, Speed 10s; cpu 28.1 s; waited 13 s of 76 s wall for a slot (17%), 13 s summed over jobs) / OK [ran] [tree 81d25bb69f75] [world c30dcdb9a4] (2026-12-03T23:13:49Z)
- (ac 3) `nice -n 15 python3 plugin/tests/run.py test_docs test_left_out test_fast_equiv` → exit 0 · run.py: reused from a green run at the same code (builder): test_claude_gate.DocsSay, test_docs.Agents, test_docs.LiteRules, test_docs.Logo, test_docs.MapNearCopies, test_docs.MapShards, test_docs.OutputStyle, test_docs.PluginConflicts, +3 more / run.py: waiting for a CPU slot, 5 s [ran] [tree 81d25bb69f75] [world c30dcdb9a4] (2026-12-03T23:23:53Z)
- (step 3) `nice -n 15 python3 plugin/tests/run.py test_docs test_left_out test_fast_equiv` → exit 0 · run.py: reused from a green run at the same code (builder): test_claude_gate.DocsSay, test_docs.Agents, test_docs.LiteRules, test_docs.Logo, test_docs.MapNearCopies, test_docs.MapShards, test_docs.OutputStyle, test_docs.PluginConflicts, +3 more / run.py: waiting for a CPU slot, 5 s [ran] [tree 81d25bb69f75] [world c30dcdb9a4] (2026-12-03T23:23:53Z)
- (ac 1) `nice -n 15 python3 plugin/tests/run.py test_left_out test_docs test_fast_equiv test_fastmerge` → exit 0 · run.py: reused from a green run at the same code (builder): test_docs.CardDates, test_docs.ChangelogClaims, test_docs.CodeExamples, test_docs.HelpAnswers, test_docs.MapLineSplit, test_docs.PluginParity, test_docs.SampoFrontDoor, test_docs.Skills / run.py: waiting for a CPU slot, 5 s [ran] [tree a3b4c6ba45ac] [world c30dcdb9a4] (2026-12-03T23:47:36Z)
- (ac 3) `nice -n 15 python3 plugin/tests/run.py test_left_out test_docs test_fast_equiv test_fastmerge` → exit 0 · run.py: reused from a green run at the same code (builder): test_docs.CardDates, test_docs.ChangelogClaims, test_docs.CodeExamples, test_docs.HelpAnswers, test_docs.MapLineSplit, test_docs.PluginParity, test_docs.SampoFrontDoor, test_docs.Skills / run.py: waiting for a CPU slot, 5 s [ran] [tree a3b4c6ba45ac] [world c30dcdb9a4] (2026-12-03T23:47:36Z)
- (step 1) `nice -n 15 python3 plugin/tests/run.py test_left_out test_docs test_fast_equiv test_fastmerge` → exit 0 · run.py: reused from a green run at the same code (builder): test_docs.CardDates, test_docs.ChangelogClaims, test_docs.CodeExamples, test_docs.HelpAnswers, test_docs.MapLineSplit, test_docs.PluginParity, test_docs.SampoFrontDoor, test_docs.Skills / run.py: waiting for a CPU slot, 5 s [ran] [tree a3b4c6ba45ac] [world c30dcdb9a4] (2026-12-03T23:47:36Z)
- (ac 1) `cd ~/.claude/foreman/.claude/worktrees/wf_adf2f6d2-cc3-1 && nice -n 15 python3 plugin/tests/run.py test_fastmerge 2>&1 | tail -8` → exit 0 · Ran 8 tests in 40.4s (8 jobs, 16 at a time; slowest: Speed 8s, FastMerge.test_a_clean_lane_lands_a_new_red_is_named_and_a_weakened_guard_is_refused_while_trunk_red_is_forgiven 3s, FastMerge.test_no_lane_blamed_alone_refuses_them_all_naming_the_interaction 2s; cpu 24.4 s; waited 20 s of 40 s wall for a slot (50%), 100 s summed over jobs) / OK [ran] [tree a3b4c6ba45ac] [world c30dcdb9a4] (2026-12-04T00:15:57Z)
- (audit intent) `builder self-review at tip 8fb197ba8e; lead check: trunk merged (already up to date), criteria and repo-shape re-run in the lane` → test_fastmerge 8 OK, -k Speed 1 OK (6.6 s), test_docs test_left_out test_fast_equiv 220 OK; the diff delivers sampo lane merge --now IDS --why REASON as the user asked [tree a3b4c6ba45ac] (2026-12-04T00:41:04Z)
- (audit adversary) `builder self-review at tip 8fb197ba8e; lead check: trunk merged, criteria and repo-shape re-run in the lane` → read fastmerge.py, lanes.py and cli.py hunks as an adversary: grant gated on standing core or force-merge allow, holds (land_holds incl. guard replay, private terms) kept, why redacted, tests shlex-quoted into the configured affected template, fail closed on timeout/unnamed red, ledger event written before fast-forward; no hole found [tree a3b4c6ba45ac] (2026-12-04T00:41:07Z)
- (audit edge) `builder self-review at tip 8fb197ba8e; lead check: trunk merged, criteria and repo-shape re-run in the lane` → edge cases covered in test_fastmerge: no grant, no why, trunk-red forgiven, new red named by alone-probe, weakened guard refused, interaction red refuses all; fast-forward failure undoes lane marks; no secfindings section present [tree a3b4c6ba45ac] (2026-12-04T00:41:07Z)
## Log
- 2026-12-03T22:52:12Z created
- 2026-12-03T22:52:36Z set priority=urgent
- 2026-12-03T22:53:06Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-10590.builder.md
- 2026-12-03T22:53:26Z focused
- 2026-12-03T22:53:26Z predicted from its closes: 43 min, 1 attempt(s)
- 2026-12-03T22:53:39Z focused
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-7666 [FIX M, blocked, 4 steps] Live land moves trunk on a compile and 6 shape modules: run the whole-tree scan classes and the batch's affected classes, base reds forg…
- T-6681 [FIX M, blocked, 9 steps] Batch: Train smart blame (T-3602) blamed T-365…; FIX: merge train 4 left T-3931 out on a…; test_left_out prints a Resou… — lesson: Mod t…
- T-6659 [FIX L, blocked, 9 steps] Batch: An active task's focus dropped without …; Merge train probes run each lane on the…; T-4487 follow-ups: a securit… — lesson: a fix…
- decision 2026-11-29: [reverses: _fresh_shape forgives a class the base kept no test ids for: never (fail closed)] T-6681: _fresh_shape: a class the base kept no test ids…
