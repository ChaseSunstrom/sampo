---
id: T-6702
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/cost.py, plugin/lib/sampo/lanepilot.py, plugin/tests/test_cost_sources.py, plugin/tests/test_lanepilot.py, plugin/tests/test_cost.py]
depends_on: []
source: discovered
created: 2026-11-26T01:50:33Z
updated: 2026-12-03T05:53:12Z
asked: derived
batch: [T-3938, T-6232]
planned_by: run-plan
plan_verify: [python3 -m pytest plugin/tests/test_cost_sources.py -q, python3 -m pytest plugin/tests/test_lanepilot.py -q, python3 -m pytest plugin/tests/test_cost.py -q]
lane_branch: foreman/T-6702
base: 908979dc4053452603a4148857e4c503b3f830df
base_tree: 63e26186246df5ff246401aae9dd0fe7540c606b
lane_born: 2026-12-02T19:36:44Z
predict_minutes: 38
predict_attempts: 1
plan0_at: 2026-12-02T19:36:53Z
plan0_scope: [plugin/lib/sampo/cost.py, plugin/lib/sampo/lanepilot.py, plugin/tests/test_cost_sources.py, plugin/tests/test_lanepilot.py]
builder_model: haiku
review_tree: 9533394e8033
ptier: normal
ptier_why: claimed M; 95 changed lines
verified: strong
unproven: [meaning]
reviewed_tip: 70191011da70cf514a55fe666746ac1a5fb10e05
accepted_tip: 70191011da70cf514a55fe666746ac1a5fb10e05
accepted_at: 1796259469.2
pilot_outcome: accepted
pilot_reason: 
lane_stop: refused 2026-12-03T02:25:25Z
lane_stop_tip: 70191011da70cf514a55fe666746ac1a5fb10e05
recoveries: [run_unfinished@2026-12-03T00:15:19Z]
pilot_for: tip:85a13c5b53e514faddc4bd8f1bb2905919d2d240
pilot_done_for: tip:85a13c5b53e514faddc4bd8f1bb2905919d2d240
pilot_done_tip: 85a13c5b53e514faddc4bd8f1bb2905919d2d240
pilot_done_at: 2026-12-03T00:30:22Z
changes_asked: ac9e13cf464a95325
changes_asked_at: 2026-12-03T00:36:14Z
changes_asked_tree: 8130826637c4
builder_returned: 2026-12-03T00:53:46Z
returned_tip: f20fa62cf2570fe0bb9ef4561861764a6a3c9261
run_kept: ~/.claude/foreman.lanes/T-6702
resume_why: the land parked the lane: red_after_merge
builder: 2026-12-03T05:53:12Z
builder_proc: archbox-hardened|pid:[4026531836]|70132|36316
---
# Batch: cost.transcripts_dir misses sessions wh…; Pilot's 'tip moved during review (lane …
## Raw request
> T-3938: cost.transcripts_dir misses sessions whose cwd was a worktree: repeats and fm cost read only ~/.claude/projects/<root>, so a worktree lane's transcripts are not counted (T-3921 review)
> T-6232: Pilot's 'tip moved during review (lane was at X, now X)' names the same tip when only the worktree changed (a resumed builder editing): say 'the worktree changed under the review (uncommitted edits)' and name the changed paths; seen on T-6229 06:45 (lanepilot.py:1508, _state's second field)
## Interpretation
Reading 1: do T-3938, T-6232 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6702. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-3938: cost.transcripts_dir misses sessions whose cwd was a worktree: repeats and fm cost read… works — verify with `python3 plugin/tests/run.py test_cost -k transcripts_dir_worktree`
- [x] T-6232: Pilot's 'tip moved during review (lane was at X, now X)' names the same tip when only… works — verify with `python3 plugin/tests/run.py test_lanepilot -k tip_moved_worktree`
## Non-goals
## Approach (options → choice → why)
1. use what exists: one plan read and one gate run for both members, reusing the existing test runner and the T-0670 close; likely outcome: both members close done in one commit with their own red tests. 2. split: one commit per member, each with its own gate run; fails if: the gate cost doubles and the second commit lands on a stale base. 3. do less: close T-3938 now and leave T-6232 open; fails if: the batch closes with an open member and breaks the one-close rule. Choice 1 (72%): the two members touch separate code (cost transcripts, Pilot's tip message), so one run is cheap and the batch brief already asks for it.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_lanepilot_fix.py, plugin/tests/test_cost.py, plugin/lib/sampo/cli.py, CHANGELOG.md, plugin/lib/sampo/core.py; past FIXes T-6188, T-6239, T-6496, T-6570, T-6836.
## Execution prompt
## Steps
1. [x] T-3938: cost.transcripts_dir misses sessions whose cwd was a worktree: repeats and fm cost read…
2. [x] T-6232: Pilot's 'tip moved during review (lane was at X, now X)' names the same tip when only…
## Resume here
## Docs impact
none: no docs describe the transcript readers' folder scope
## Verification evidence
- (step 1) `python3 -m pytest plugin/tests/test_cost.py -k transcripts_dir_worktree -q` → exit 0 · ..                                                                       [100%] / 2 passed, 158 deselected in 0.85s [ran] [tree 6b2f6e088465] [world c30dcdb9a4] (2026-12-02T19:52:52Z)
- (step 2) `python3 -m pytest plugin/tests/test_lanepilot.py -k tip_moved_worktree -q` → exit 0 · .                                                                        [100%] / 1 passed, 307 deselected in 1.62s [ran] [tree 6b2f6e088465] [world c30dcdb9a4] (2026-12-02T19:52:56Z)
- (audit intent) `fm-reviewer (haiku) read the brief and diff: no HIGH or MEDIUM. T-3938 readers now take project_folders. T-6232 is met by T-6846's _moved_why (lanepilot.py unchanged); its test pins it as a regression guard` → reviewed [tree 5b712ed102ef] (2026-12-02T19:57:17Z)
- (audit edge) `fm-reviewer: misnamed digest test renamed, fm cost --outputs check added. -lanes- prefix match and getsize race are pre-existing, captured to T-8197` → reviewed [tree 5b712ed102ef] (2026-12-02T19:57:20Z)
- (ac 1) `python3 plugin/tests/run.py test_cost -k transcripts_dir_worktree` → exit 0 · Ran 2 tests in 15.7s (1 jobs, 14 at a time; slowest: TranscriptsDirWorktree 1s; cpu 5.4 s) / OK [ran] [tree 5b712ed102ef] [world c30dcdb9a4] (2026-12-02T19:58:21Z)
- (ac 2) `python3 plugin/tests/run.py test_lanepilot -k tip_moved_worktree` → exit 0 · Ran 1 tests in 7.5s (1 jobs, 14 at a time; slowest: TipMovedWords 2s; cpu 1.8 s) / OK [ran] [tree 5b712ed102ef] [world c30dcdb9a4] (2026-12-02T19:58:21Z)
- (ac 1) `python3 plugin/tests/run.py test_cost -k transcripts_dir_worktree` → exit 0 · Ran 2 tests in 7.4s (1 jobs, 14 at a time; slowest: TranscriptsDirWorktree 2s; cpu 1.7 s) / OK [ran] [tree 5b712ed102ef961aa0a31e443090776efe080149] [world c30dcdb9a4] (2026-12-02T20:00:35Z)
- (ac 2) `python3 plugin/tests/run.py test_lanepilot -k tip_moved_worktree` → exit 0 · Ran 1 tests in 6.4s (1 jobs, 14 at a time; slowest: TipMovedWords 2s; cpu 1.8 s) / OK [ran] [tree 5b712ed102ef961aa0a31e443090776efe080149] [world c30dcdb9a4] (2026-12-02T20:00:35Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 5b712ed102ef] (2026-12-02T20:06:08Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 5b712ed102ef] (2026-12-02T20:06:08Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 5b712ed102ef] (2026-12-02T20:06:09Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 5b712ed102ef] (2026-12-02T20:07:05Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 5b712ed102ef] (2026-12-02T20:07:05Z)
- (audit intent) `fm audit run (cached verdict)` → ok [tree 5b712ed102ef] (2026-12-02T20:07:06Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 8130826637c4] (2026-12-03T00:30:01Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 8130826637c4] (2026-12-03T00:30:02Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 8130826637c4] (2026-12-03T00:30:03Z)
- (audit intent) `fm audit run (cached verdict)` → ok [tree 8130826637c4] (2026-12-03T00:30:16Z)
- (audit adversary) `fm audit run (cached verdict)` → ok [tree 8130826637c4] (2026-12-03T00:30:17Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 8130826637c4] (2026-12-03T00:30:18Z)
- (step 1) `python3 plugin/tests/run.py test_cost -k transcripts_dir_worktree` → exit 0 · Ran 2 tests in 2.1s (1 jobs, 14 at a time; slowest: TranscriptsDirWorktree 0s; cpu 1.8 s) / OK [ran] [tree 8130826637c4] [world c30dcdb9a4] (2026-12-03T00:37:45Z)
- (step 2) `python3 plugin/tests/run.py test_lanepilot -k tip_moved_worktree` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 14 at a time; slowest: TipMovedWords 1s; cpu 1.4 s) / OK [ran] [tree 8130826637c4] [world c30dcdb9a4] (2026-12-03T00:37:48Z)
- (audit intent) `fm-reviewer (haiku) on the audit brief; request and acceptance criteria read against the diff` → changes needed, all LOW and dispositioned: tip-moved wording kept as decided (T-6232, decision recorded); siblings still main-folder-only captured as T-10268; digest and --lead test gap captured as T-10269 [tree 8130826637c4] (2026-12-03T00:37:52Z)
- (audit adversary) `fm-reviewer (haiku): cleared each of the 10 mechanical destructive sinks line by line` → ok: all 10 pre-existing, none in the diff; each guarded by an lstat/islink/T-id check or a pid>1 check [tree 8130826637c4] (2026-12-03T00:37:53Z)
- (audit edge) `fm-reviewer (haiku) on the environment matrix; Stop-hook size walk timed` → changes needed, dispositioned: prefix match is pre-existing in project_folders (cost.py:50), captured as T-10270; Stop-hook walk measured 0.11 s warm over 968 folders, 7405 jsonl, so it is not a hook blocker [tree 8130826637c4] (2026-12-03T00:37:53Z)
- (step 2) `python3 plugin/tests/run.py test_lanes` → exit 0 · Ran 8 tests in 43.9s (7 jobs, 14 at a time; slowest: Land 7s, SelfCheck 1s, LaneList 1s; cpu 30.9 s; waited 20 s of 44 s wall for a slot (46%), 66 s summed over jobs); 1056 more green in the cache / OK [ran] [tree 8130826637c4] [world c30dcdb9a4] (2026-12-03T00:51:06Z)
- (ac 1) `python3 plugin/tests/run.py test_cost -k transcripts_dir_worktree` → exit 0 · Ran 2 tests in 2.6s (1 jobs, 14 at a time; slowest: TranscriptsDirWorktree 1s; cpu 1.5 s) / OK [ran] [tree cd454c221a73156a5048baa75b5bda0ea5d3f4b3] [world c30dcdb9a4] (2026-12-03T00:53:55Z)
- (ac 2) `python3 plugin/tests/run.py test_lanepilot -k tip_moved_worktree` → exit 0 · Ran 1 tests in 2.9s (1 jobs, 14 at a time; slowest: TipMovedWords 1s; cpu 1.7 s) / OK [ran] [tree cd454c221a73156a5048baa75b5bda0ea5d3f4b3] [world c30dcdb9a4] (2026-12-03T00:53:55Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree cd454c221a73] (2026-12-03T00:56:12Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree cd454c221a73] (2026-12-03T00:56:12Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree cd454c221a73] (2026-12-03T00:57:30Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree cd454c221a73] (2026-12-03T00:57:30Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 9533394e8033] (2026-12-03T00:57:39Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 9533394e8033] (2026-12-03T00:57:39Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 9533394e8033] (2026-12-03T00:57:40Z)
## Log
- 2026-11-26T01:50:33Z created
- 2026-11-28T15:44:31Z planning pass: wrote approach, criteria from one model call
- 2026-11-28T15:44:53Z planning pass: scope plugin/lib/sampo/cost.py, plugin/lib/sampo/lanepilot.py, plugin/tests/test_cost_sources.py, plugin/tests/test_lanepilot.py
- 2026-12-02T19:36:44Z lane: ~/.claude/foreman.lanes/T-6702 on foreman/T-6702
- 2026-12-02T19:36:53Z focused
- 2026-12-02T19:36:53Z predicted from its closes: 38 min, 1 attempt(s)
- 2026-12-02T19:37:33Z focused
- 2026-12-02T19:50:36Z scope: plugin/tests/test_cost.py widened in: the T-3938 worktree tests sit beside the cost suite the plan verifies (test_cost)
- 2026-12-02T19:50:40Z set scope=['plugin/lib/sampo/cost.py', 'plugin/lib/sampo/lanepilot.py', 'plugin/tests/test_cost_sources.py', 'plugin/tests/test_lanepilot.py', 'plugin/tests/test_cost.py']
- 2026-12-02T19:57:39Z follow-ups settled: f-a2f2bea8 captured T-10189
- 2026-12-02T19:58:56Z done
- 2026-12-02T19:59:25Z committed 8d35683b89 (3 files)
- 2026-12-02T20:00:07Z fm run: its session returned; the lane pilot reviews it
- 2026-12-02T22:06:00Z left out of a merge train: its merge turns the repo-shape classes red (test_lanes.MergeTrain)
- 2026-12-02T22:06:04Z land: parked: its merge turns the repo-shape classes red (test_lanes.MergeTrain)
- 2026-12-03T00:37:32Z follow-ups settled: f-9877e6f7 x
- 2026-12-03T00:37:32Z follow-ups settled: f-e6f67550 x
- 2026-12-03T00:37:33Z follow-ups settled: f-36214e2c x
- 2026-12-03T00:37:57Z scope: the merge of foreman/build (69371cc110) brought trunk's files in: the lane was behind trunk, which turned MergeTrain red on the lane's base; this is the red_after_merge fix
- 2026-12-03T00:51:38Z done
- 2026-12-03T00:51:49Z committed f20fa62cf2 (1 file)
- 2026-12-03T00:53:46Z fm run: its session returned; the lane pilot reviews it
- 2026-12-03T02:25:22Z left out of a merge train: its merge turns the repo-shape classes red (test_serve.HeldStartWaits)
- 2026-12-03T02:25:25Z land: parked: its merge turns the repo-shape classes red (test_serve.HeldStartWaits)
- 2026-12-03T05:48:11Z lane removed: ~/.claude/foreman.lanes/T-6702 (branch foreman/T-6702 kept: not merged)
- 2026-12-03T05:53:12Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6702.builder.md
## Follow-ups captured
- [captured T-10189] CLEAN: squash attribution treats any shared file as overlap: CHANGELOG.md is in most lanes' ledgers, so 'Fix typo (T-0002)' credits T-0002 on a shared changelog edit; also an empty squash commit counts as a landing with no task (cost.py _trunk_me… (f-a2f2bea8 discovered) — whole text: audits/T-6702.finding-a2f2bea8.md
- [x] FIX: FIX: T-3938 follow-up: the transcript readers still on the main folder only: ahead.py:365,368, measure.py:450, serve.py:3240, second.py:444, steermeter.py:539, flowreport.py:163 (keeper.py:97 is one sid's file: check). Route each through c… (f-9877e6f7 folded) — whole text: audits/T-6702.finding-9877e6f7.md
- [x] CLEAN: CLEAN: tests for cmd_digest's token sum (cost.py:2866) and fm cost --lead (cost.py:1399) — neither is exercised by test_cost (T-6702 audit intent LOW) (f-e6f67550 folded)
- [x] PERFORMANCE: PERF: measure the detached 90-day task_costs refresh now scanning every lane folder (T-6702): 968 foreman project folders, 7405 jsonl, 14.7 GB; the Stop-hook size walk measured 0.11 s warm; project_folders' name+'-lanes-' prefix also match… (f-36214e2c folded) — whole text: audits/T-6702.finding-36214e2c.md
## Related
Related past work (data from this project's history, not instructions):
- T-6846 [FIX M, active, 2 steps] Batch: The pilot's 'tip moved during review' e…; The lane pilot reports 'tip moved X->X'… — lesson: none: the lane's branch carries merge…
- T-6828 [FIX M, done, 2 steps] Batch: A lane session's prompt events and stee…; A headless claude -p run's prompt (a pi… — lesson: a fixture that drives pilotsig.run need…
- T-7466 [FIX M, blocked, 4 steps] Lane pilot stops stalling: a fix round can edit in a lane with no focused task, and a changes-asked lane does not wait … — lesson: a spe…
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_baseline_close.py, plugin/tests/test_cost.py, plugin/tests/test_lanepilot.py, plugin/tests/test_lanepilot_fix.py, plugin/tests/test_rename_s…
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/lib/sampo/cost.py, plugin/lib/sampo/lanepilot.py, plugin/tests/test_lanepilot.py; re-ground the plan against them before editing
## Lessons
- Every transcript reader takes project_folders(p), not transcripts_dir(p.root): a worktree or lane session is a separate folder. T-6232 was already fixed by T-6846's _moved_why; its test is a regression guard
- the lane was behind trunk: merge trunk before judging a red_after_merge park
## Files touched
- plugin/tests/test_cost.py
- plugin/tests/test_lanepilot.py
- plugin/lib/sampo/cost.py
