---
id: T-8428
type: FIX
tier: M
status: active
priority: urgent
scope: [plugin/lib/sampo/pilotsig.py, plugin/tests/test_pilotsig.py, plugin/lib/sampo/board.py, plugin/lib/sampo/core.py, plugin/tests/test_lane_train.py]
depends_on: []
source: discovered
created: 2026-11-29T23:28:03Z
updated: 2026-12-04T00:36:27Z
asked: derived
batch: [T-7575, T-7576]
planned_by: run-plan
plan_verify: [python3 plugin/tests/run.py test_pilotsig, python3 plugin/tests/run.py test_lane_train -k shape_run]
builder_model: haiku
lane_branch: worktree-wf_c55aabdf-f07-106
base: 2b73589b7ccded85c4ea91da2528b7c7fd872afa
base_tree: 07c8d01cc3c5d2ca76849f8987e1eecd9c4ed7c3
predict_minutes: 36
predict_attempts: 1
plan0_at: 2026-12-02T08:01:17Z
plan0_scope: [plugin/lib/sampo/pilotsig.py, plugin/tests/test_pilotsig.py, plugin/lib/sampo/board.py]
base_note: Calibration: this plan states Choice 60% where FIX M closes (506) held on the first finish 91% of the time: 31 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
verify_gaps: []
pilot_for: 2026-12-02T08:16:56Z
review_tree: 7e750e7a5f96
deferred_to: T-9953
deferred_tree: 7e750e7a5f96
pilot_tip: d963d6880dc6b3b251f86fa6a2d55d3443160748
pilot_inputs: feeb30ffb60b12691479ba363df588da1247e92ecbd023d268deff8ef623f1c7
pilot_code: c761333e145a
pilot_ok: [intent:d963d6880dc6b3b251f86fa6a2d55d3443160748, adversary:d963d6880dc6b3b251f86fa6a2d55d3443160748, edge:d963d6880dc6b3b251f86fa6a2d55d3443160748]
changes_asked: lane-pilot
changes_asked_at: 2026-12-02T08:20:45Z
changes_asked_tree: 7e750e7a5f96
pilot_outcome: exception
pilot_reason: changes needed: intent, adversary, edge after 1 fix round (sampo: refused: T-8428 not accepted, nothing recorded: the close would refuse this lane: edited outside scope [plugin/lib/sampo/pilotsig.py, plugin/tests/test_pilotsig.py, plugin/lib/sampo/board.py]: plugin/lib/sampo/core.py; widen it (sampo
pilot_done_for: 2026-12-02T08:16:56Z
pilot_done_tip: 286749848e757427578a21ffb181aa700a9f430d
pilot_done_at: 2026-12-02T08:21:27Z
pilot_exc_tip: 286749848e757427578a21ffb181aa700a9f430d
pilot_exc_tries: 1
pilot_exc_code: c761333e145a
pilot_exc_at: 2026-12-02T08:21:27Z
run_kept: ~/.claude/foreman/.claude/worktrees/agent-a79d8d6443a531570
resume_model: sonnet
builder: 2026-12-03T05:58:35Z
builder_proc: archbox-hardened|pid:[4026531836]|70132|36316
lane: ~/.claude/foreman/.claude/worktrees/wf_c55aabdf-f07-106
lane_started: 2026-12-03T07:53:52Z
dead_ask_said: e4fa6fc1d20241709223a43e2d3ae7b53facf42e
reviewed_tip: dfd12a71abc1b510ad91a2ed1db0aa3e34080285
ptier: normal
ptier_why: claimed M; 126 changed lines; no linked test for plugin/lib/sampo/core.py
accepted_tip: dfd12a71abc1b510ad91a2ed1db0aa3e34080285
accepted_at: 1796344587.5
hold_started: dfd12a71abc1b510ad91a2ed1db0aa3e34080285:52d370569bfbd8255ba6fb6153b03fd5a2ef6b4e
---
# Batch: FIX: urgent no longer ranks anything, s…; FIX: the pilot's failure alarm misses f…
## Raw request
> T-7575: Attached: /tmp/claude-1000/-home-~--claude-foreman/e43fecc5-2e6f-4d14-965a-f698ee9bb28c/scratchpad/cap-rank.txt
> FIX: urgent no longer ranks anything, so fixes for the pipeline's own defects wait days behind it. On 2026-11-28 there are 171 open urgent tasks: 70 of them were never planned (median age 58 h, 49 older than 24 h), and the runner takes only planned, scoped tasks. Among urgents core._key orders by u…
> T-7576: Attached: /tmp/claude-1000/-home-~--claude-foreman/e43fecc5-2e6f-4d14-965a-f698ee9bb28c/scratchpad/cap-alarm.txt
> FIX: the pilot's failure alarm misses failures that are spread out. core.repeat_check (T-6180) fires only on 3 outcomes in a row whose reason matches up to its first colon. The pilot's reasons embed shas and lens lists ('tip moved during review (lane was at X, now Y)', 'changes needed: intent, adve…
## Interpretation
Reading 1: do T-7575, T-7576 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-8428. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-7575: FIX: urgent no longer ranks anything, so fixes for the pipeline's own defects wait days… works — verify with `python3 plugin/tests/run.py test_lane_train -k urgent_rank`
- [ ] T-7576: FIX: the pilot's failure alarm misses failures that are spread out. core.repeat_check… works — verify with `python3 plugin/tests/run.py test_lane_train -k repeat_check`
## Non-goals
## Approach (options → choice → why)
1. Batch as one: one plan read, one gate run, one review, one commit. Fails if: the two members' new tests interfere in the same test module, so one red blocks both. Likely outcome: one review covers both at the lowest cost. 2. Each alone: likely outcome: two plan reads, two gate runs and two commits. Costlier, but a failure stays in its own commit. 3. Use what exists: the listed runner `python3 plugin/tests/run.py test_lane_train -k <keyword>`, with keywords taken from the brief. Fails if: the module or keyword is not in the repository, so the run exits nonzero and the gate stays red until the test is placed. 4. Do less: fix urgent ranking and leave the alarm. Likely outcome: criterion 2 stays red and the task stays open. Choice 1 (60%): one review and one commit serve both members, and each keeps its own criterion, so a coupled failure is visible per criterion.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_lanepilot_trigger.py, plugin/tests/test_board.py, plugin/tests/test_lanepilot.py, plugin/lib/sampo/lanepilot.py, CHANGELOG.md; past FIXes T-5512, T-5899, T-6689, T-6846, T-6966.
## Execution prompt
## Steps
1. [x] T-7575: FIX: urgent no longer ranks anything, so fixes for the pipeline's own defects wait days…
2. [x] T-7576: FIX: the pilot's failure alarm misses failures that are spread out. core.repeat_check…
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_lane_train -k urgent_rank` → ✗ exit 1 · Ran 2 tests in 15.5s (1 jobs, 14 at a time; slowest: UrgentRank 2s; cpu 6.4 s) / FAILED (1 classes: test_lane_train.UrgentRank) [ran] [tree 78f1e0d551dc] [world c30dcdb9a4] (2026-12-02T08:05:26Z)
- (ac 2) `python3 plugin/tests/run.py test_lane_train -k repeat_check` → ✗ exit 1 · Ran 3 tests in 5.7s (1 jobs, 14 at a time; slowest: RepeatCheckSpread 1s; cpu 1.5 s) / FAILED (1 classes: test_lane_train.RepeatCheckSpread) [ran] [tree 78f1e0d551dc] [world c30dcdb9a4] (2026-12-02T08:05:42Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_train -k urgent_rank` → exit 0 · Ran 2 tests in 4.9s (1 jobs, 14 at a time; slowest: UrgentRank 2s; cpu 1.8 s) / OK [ran] [tree 6f86cd72909b] [world c30dcdb9a4] (2026-12-02T08:06:20Z)
- (step 1) `python3 plugin/tests/run.py test_lane_train -k urgent_rank` → exit 0 · Ran 2 tests in 4.9s (1 jobs, 14 at a time; slowest: UrgentRank 2s; cpu 1.8 s) / OK [ran] [tree 6f86cd72909b] [world c30dcdb9a4] (2026-12-02T08:06:20Z)
- (ac 2) `python3 plugin/tests/run.py test_lane_train -k repeat_check` → exit 0 · Ran 3 tests in 4.9s (1 jobs, 14 at a time; slowest: RepeatCheckSpread 1s; cpu 1.7 s) / OK [ran] [tree a5522e35566d] [world c30dcdb9a4] (2026-12-02T08:06:43Z)
- (step 2) `python3 plugin/tests/run.py test_lane_train -k repeat_check` → exit 0 · Ran 3 tests in 4.9s (1 jobs, 14 at a time; slowest: RepeatCheckSpread 1s; cpu 1.7 s) / OK [ran] [tree a5522e35566d] [world c30dcdb9a4] (2026-12-02T08:06:43Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_train -k urgent_rank` → exit 0 · Ran 2 tests in 3.4s (1 jobs, 14 at a time; slowest: UrgentRank 1s; cpu 1.8 s) / OK [ran] [tree db1185f7ca24221f0b22d50ea035cdbaf3b5a49d] [world c30dcdb9a4] (2026-12-02T08:17:07Z)
- (ac 2) `python3 plugin/tests/run.py test_lane_train -k repeat_check` → exit 0 · Ran 3 tests in 2.7s (1 jobs, 14 at a time; slowest: RepeatCheckSpread 0s; cpu 1.5 s) / OK [ran] [tree db1185f7ca24221f0b22d50ea035cdbaf3b5a49d] [world c30dcdb9a4] (2026-12-02T08:17:07Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree db1185f7ca24] (2026-12-02T08:20:08Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree db1185f7ca24] (2026-12-02T08:20:08Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 7e750e7a5f96] (2026-12-02T08:21:17Z)
- (audit adversary) `fm audit run (findings deferred to T-9953)` → ok [tree 7e750e7a5f96] (2026-12-02T08:21:18Z)
- (audit edge) `fm audit run (findings deferred to T-9953)` → ok [tree 7e750e7a5f96] (2026-12-02T08:21:20Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 7e750e7a5f96] (2026-12-02T08:21:50Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 7e750e7a5f96] (2026-12-02T08:21:53Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 7e750e7a5f96] (2026-12-02T08:21:54Z)
- (step 1) `python3 plugin/tests/run.py test_lane_train -k urgent_rank` → exit 0 · Ran 3 tests in 4.9s (1 jobs, 14 at a time; slowest: UrgentRank 1s; cpu 1.9 s) / OK [ran] [tree 814f83d11941] [world c30dcdb9a4] (2026-12-02T08:36:36Z)
- (step 2) `python3 plugin/tests/run.py test_lane_train -k repeat_check` → exit 0 · Ran 5 tests in 6.2s (1 jobs, 14 at a time; slowest: RepeatCheckSpread 1s; cpu 1.6 s) / OK [ran] [tree 814f83d11941] [world c30dcdb9a4] (2026-12-02T08:36:44Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_train -k urgent_rank` → ✗ exit 124 · run.py: rerun with --deadline 200 to let the classes it stopped finish (T-4262) / run.py: stopped at its deadline [ran] [tree 318772573dba] [world c30dcdb9a4] (2026-12-03T07:59:45Z)
- (ac 2) `python3 plugin/tests/run.py test_lane_train -k repeat_check` → exit 0 · Ran 5 tests in 16.7s (1 jobs, 14 at a time; slowest: RepeatCheckSpread 3s; cpu 1.8 s) / OK [ran] [tree 318772573dba] [world c30dcdb9a4] (2026-12-03T08:01:57Z)
- (ac 1) `cd ~/.claude/foreman/.claude/worktrees/wf_c55aabdf-f07-106 && nice -n 15 python3 plugin/tests/run.py test_lane_train -k urgent_rank 2>&1 | tail -15` → exit 0 · Ran 3 tests in 5.1s (1 jobs, 16 at a time; slowest: UrgentRank 1s; cpu 2.2 s) / OK [ran] [tree 5d82f56269b9] [world c30dcdb9a4] (2026-12-03T14:19:34Z)
- (ac 2) `cd ~/.claude/foreman/.claude/worktrees/wf_c55aabdf-f07-106 && nice -n 15 python3 plugin/tests/run.py test_lane_train -k repeat_check 2>&1 | tail -15` → exit 0 · Ran 5 tests in 3.2s (1 jobs, 16 at a time; slowest: RepeatCheckSpread 1s; cpu 1.6 s) / OK [ran] [tree 5d82f56269b9] [world c30dcdb9a4] (2026-12-03T14:19:39Z)
- (audit intent) `builder self-review at tip dfd12a71ab; lead check: trunk merged, criteria re-run in the lane` → urgent_rank 3 tests OK, repeat_check 5 tests OK; core.py _next_for ranks unplanned urgent, repeat_reason strips shas and lists [tree 5d82f56269b9] (2026-12-03T14:20:20Z)
- (audit adversary) `builder self-review at tip dfd12a71ab; lead check: trunk merged, criteria re-run in the lane` → adversary: read core.py diff; regex input bounded to 1000 chars, no exec/secret/guard code touched, no secfindings for T-8428 [tree 5d82f56269b9] (2026-12-03T14:20:21Z)
- (audit edge) `builder self-review at tip dfd12a71ab; lead check: trunk merged, criteria re-run in the lane` → edge: empty/only-list/sha-only why falls back to raw first clause; nested lists looped; tests pass 3/3 and 5/5 [tree 5d82f56269b9] (2026-12-03T14:20:21Z)
- (audit intent) `builder self-review at tip dfd12a71ab; lead check: trunk merged, criteria and repo-shape re-run in the lane` → test_lane_train -k urgent_rank 3 OK, -k repeat_check 5 OK; test_docs test_left_out test_fast_equiv 234 OK; core.py _next_for ranks unplanned urgent, repeat_reason strips shas and lists [tree 5d82f56269b9] (2026-12-04T00:36:18Z)
- (audit adversary) `builder self-review at tip dfd12a71ab; lead check: trunk merged, criteria and repo-shape re-run in the lane` → adversary: read core.py diff; regex input bounded to 1000 chars, no exec/secret/guard code touched, no secfindings for T-8428 [tree 5d82f56269b9] (2026-12-04T00:36:18Z)
- (audit edge) `builder self-review at tip dfd12a71ab; lead check: trunk merged, criteria and repo-shape re-run in the lane` → edge: empty/only-list/sha-only why falls back to raw first clause; nested lists looped; tests pass 3/3 and 5/5 [tree 5d82f56269b9] (2026-12-04T00:36:19Z)
## Log
- 2026-11-29T23:28:03Z created
- 2026-11-30T02:47:11Z planning pass: wrote approach, criteria from one model call
- 2026-11-30T02:47:32Z planning pass: scope plugin/lib/sampo/pilotsig.py, plugin/tests/test_pilotsig.py, plugin/lib/sampo/board.py
- 2026-12-02T07:59:45Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-8428.builder.md
- 2026-12-02T08:01:17Z focused
- 2026-12-02T08:01:17Z predicted from its closes: 36 min, 1 attempt(s)
- 2026-12-02T08:02:06Z focused
- 2026-12-02T08:21:27Z lane pilot: changes needed: intent, adversary, edge after 1 fix round (sampo: refused: T-8428 not accepted, nothing recorded: the close would refuse this lane: edited outside scope [plugin/lib/sampo/pilotsig.py, plugin/tests/test_pilotsig.py, plugin/lib/sampo/board.py]: plugin/lib/sampo/core.py; widen it (sampo
- 2026-12-02T08:31:35Z set scope=['plugin/lib/sampo/pilotsig.py', 'plugin/tests/test_pilotsig.py', 'plugin/lib/sampo/board.py', 'plugin/lib/sampo/core.py', 'plugin/tests/test_lane_train.py']
- 2026-12-02T08:31:37Z scope widened: core.py and test_lane_train.py carry the T-7575 urgent rank and the T-7576 repeat reason; the pilot's changes-needed round edits them
- 2026-12-03T04:39:43Z blocked: T-8428 stopped a third time (stalled 15+ min) after 2 recoveries: attempt 1 at 2026-12-02T08:30:14Z (?); attempt 2 at 2026-12-02T17:15:17Z (?)
- 2026-12-03T05:54:18Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a79d8d6443a531570 (branch worktree-agent-a79d8d6443a531570 kept: not merged)
- 2026-12-03T05:56:10Z unblocked
- 2026-12-03T05:58:35Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-8428.builder.md
- 2026-12-03T07:52:14Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/wf_c55aabdf-f07-106: its start point is now this checkout's (was fe0e0cbcd); work done in the other is not in this diff
- 2026-12-03T07:52:14Z focused
- 2026-12-03T07:53:08Z focused
- 2026-12-03T14:19:58Z follow-ups settled: f-799dc118 captured T-10395
## Follow-ups captured
- [captured T-10395] FIX: A second fm-builder was dispatched on T-8428 while lane agent-a79d8d6443a531570 held it (active, criteria green, pilot asked for changes): lane brief or its launch line did not refuse a task a live lane holds. The duplicate made no edits (… (f-799dc118 folded) — whole text: audits/T-8428.finding-799dc118.md
## Related
Related past work (data from this project's history, not instructions):
- T-6846 [FIX M, active, 2 steps] Batch: The pilot's 'tip moved during review' e…; The lane pilot reports 'tip moved X->X'… — lesson: none: the lane's branch carries merge…
- T-8419 [FIX M, done, 3 steps] Batch: Lanes past RECOVERIES_MAX or blocked ge…; train.EXCEPTION_TRIES dead-ends a lane …; A verify command that matche… — lesson: Full tes…
- T-8403 [FIX M, active, 8 steps] Batch: Repeated failure: another land running; A parked pipeline fix (it changes the p…; Sampo lane recover leaves meta… — lesson: a lock…
- decision 2026-12-01: [costly] Parked T-6719 at a one-way, ambiguous step: T-6315: in plugin/lib/sampo/lanes.py, set per-lane CARGO_HOME, npm_config_cache, GOMODCACHE, PI…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_board.py, plugin/tests/test_pilotsig.py
## Preflight
Changed in scope since this was planned (2026-11-29): plugin/lib/sampo/board.py, plugin/lib/sampo/core.py, plugin/lib/sampo/pilotsig.py, plugin/tests/test_lane_train.py, plugin/tests/test_pilotsig.py; re-ground the plan against them before editing
