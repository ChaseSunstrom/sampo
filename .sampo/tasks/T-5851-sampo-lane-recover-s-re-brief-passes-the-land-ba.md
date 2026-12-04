---
id: T-5851
type: FIX
tier: S
status: active
priority: urgent
scope: [plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py]
depends_on: []
source: user
created: 2026-11-22T13:39:16Z
updated: 2026-12-04T00:39:49Z
asked: derived
builder_model: local
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-22T13:40:05Z
plan0_scope: [plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py]
pilot_for: tip:9c4876dff98c416d2944519ac1d52951da01eaac
ptier: small
ptier_why: claimed S
resolves: [merge_conflict@2026-11-22T18:11:57Z, merge_conflict@2026-11-22T18:12:54Z]
resolve_reported: cap
run_kept: ~/.claude/foreman/.claude/worktrees/wf_26d65610-899-105
pilot_done_at: 2026-11-29T17:07:36Z
pilot_exc_tip: 8d16d33265775a8989ba7410a84f96aea397aaff
pilot_exc_tries: 3
pilot_reason: 
resume_why: the lane pilot gave up resolving its park
pilot_exc_code: f763ae50c11c
pilot_exc_at: 2026-11-29T16:45:04Z
pilot_outcome: accepted
pilot_done_for: 2026-11-29T17:01:33Z
pilot_done_tip: 183c8955507959608118edebdc3a1a0c1f674890
lane_branch: worktree-wf_26d65610-899-105
base: 2b73589b7ccded85c4ea91da2528b7c7fd872afa
base_tree: 07c8d01cc3c5d2ca76849f8987e1eecd9c4ed7c3
review_tree: da963dc98a6f
deferred_to: T-8102
deferred_tree: da963dc98a6f
reviewed_tip: c0cd4b9c0b9d6f58a81b37b7abed7e876681e2a1
accepted_tip: c0cd4b9c0b9d6f58a81b37b7abed7e876681e2a1
accepted_at: 1796330241.4
parked_tip: 2b6d73d98de3c71eac99759b87ef4e87952af070
parked_for: T-9723
builder: 2026-12-03T05:52:51Z
builder_local: jarvis
lane: ~/.claude/foreman/.claude/worktrees/wf_26d65610-899-105
lane_started: 2026-12-03T07:48:46Z
pilot_pid: 55803
lane_stop: conflict 2026-12-04T00:39:49Z
lane_stop_tip: c0cd4b9c0b9d6f58a81b37b7abed7e876681e2a1
---
# sampo lane recover's re-brief passes the land backlog gates: a recovered lane is already counted, and today recover removes the worktree, then the gate refuses the brief, leaving the work on an orphan branch
## Raw request
> sampo lane recover's re-brief passes the land backlog gates: a recovered lane is already counted, and today recover removes the worktree, then the gate refuses the brief, leaving the work on an orphan branch
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] lane recover of a lane that was finished or accepted re-briefs it past the unmerged cap and the land backlog bar (it adds no lane), and the brief's Resume section names the old branch; a fresh lane brief stays gated as today; if the brief is refused anyway, recover refuses before it removes the worktree — verify with `python3 plugin/tests/run.py test_lanes -k recover_backlog`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] Red first in plugin/tests/test_lanes.py: with the backlog over the bar, recover of an accepted lane writes its builder brief with a Resume section; a plain brief of a new task is still refused; a recover whose brief would be refused for another reason leaves the worktree in place
2. [x] In lanes.recover / resume: pass the recovery through the gates (a recover flag the gate reads) and run the gate checks before the worktree removal; docstring names this task (the 2026-11-22 night: T-5600's recover removed its lane, then the backlog gate refused the brief)
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_lanes -k recover_backlog 2>&1 | tail -30` → ✗ exit 1 · Ran 3 tests in 8.8s (3 jobs, 16 at a time; slowest: LaneRecovery.test_recover_backlog_a_brief_refused_for_another_reason_leaves_the_worktree_and_the_task 1s, LaneRecovery.test_recover_backlog_a_recovered_lane_passes_the_land_backlog_and_the_unmerged_cap 0s, LaneRecovery.test_recover_backlog_a_new_task_is_still_held_by_the_backlog 0s; cpu 5.5 s) / FAILED (2 classes: test_lanes.LaneRecovery.test_recover_backlog_a_brief_refused_for_another_reason_leaves_the_worktree_and_the_task, test_lanes.LaneRecovery.test_recover_backlog_a_recovered_lane_passes_the_land_backlog_and_the_unmerged_cap) [ran] [tree bbb7aca66574] [world c30dcdb9a4] (2026-11-22T13:41:35Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k recover_backlog` → ✗ exit 1 · Ran 3 tests in 4.1s (3 jobs, 16 at a time; slowest: LaneRecovery.test_recover_backlog_a_brief_refused_for_another_reason_leaves_the_worktree_and_the_task 1s, LaneRecovery.test_recover_backlog_a_recovered_lane_passes_the_land_backlog_and_the_unmerged_cap 0s, LaneRecovery.test_recover_backlog_a_new_task_is_still_held_by_the_backlog 0s; cpu 2.0 s) / FAILED (2 classes: test_lanes.LaneRecovery.test_recover_backlog_a_brief_refused_for_another_reason_leaves_the_worktree_and_the_task, test_lanes.LaneRecovery.test_recover_backlog_a_recovered_lane_passes_the_land_backlog_and_the_unmerged_cap) [ran] [tree bbb7aca66574] [world c30dcdb9a4] (2026-11-22T13:41:42Z)
- `python3 plugin/tests/run.py test_lanes -k recover_backlog` → ✗ exit 1 · Ran 3 tests in 9.4s (3 jobs, 16 at a time; slowest: LaneRecovery.test_recover_backlog_a_recovered_lane_passes_the_land_backlog_and_the_unmerged_cap 1s, LaneRecovery.test_recover_backlog_a_brief_refused_for_another_reason_leaves_the_worktree_and_the_task 1s, LaneRecovery.test_recover_backlog_a_new_task_is_still_held_by_the_backlog 0s; cpu 6.1 s) / FAILED (2 classes: test_lanes.LaneRecovery.test_recover_backlog_a_recovered_lane_passes_the_land_backlog_and_the_unmerged_cap, test_lanes.LaneRecovery.test_recover_backlog_a_brief_refused_for_another_reason_leaves_the_worktree_and_the_task) (start tree + this task's tests) [ran] [tree 5178cbe94ea9] [world c30dcdb9a4] (2026-11-22T13:43:05Z)
- `python3 plugin/tests/run.py test_lanes -k recover_backlog` → exit 0 · Ran 3 tests in 3.1s (3 jobs, 16 at a time; slowest: LaneRecovery.test_recover_backlog_a_recovered_lane_passes_the_land_backlog_and_the_unmerged_cap 1s, LaneRecovery.test_recover_backlog_a_brief_refused_for_another_reason_leaves_the_worktree_and_the_task 0s, LaneRecovery.test_recover_backlog_a_new_task_is_still_held_by_the_backlog 0s; cpu 2.0 s) / OK [ran] [tree 5178cbe94ea9] [world c30dcdb9a4] (2026-11-22T13:43:05Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k recover_backlog` → exit 0 · Ran 3 tests in 6.5s (3 jobs, 16 at a time; slowest: LaneRecovery.test_recover_backlog_a_recovered_lane_passes_the_land_backlog_and_the_unmerged_cap 0s, LaneRecovery.test_recover_backlog_a_brief_refused_for_another_reason_leaves_the_worktree_and_the_task 0s, LaneRecovery.test_recover_backlog_a_new_task_is_still_held_by_the_backlog 0s; cpu 2.0 s) / OK [ran] [tree 5178cbe94ea9] [world c30dcdb9a4] (2026-11-22T13:49:22Z)
- (audit intent) `read _brief_gates and resume; test_lanes -k recover_backlog 3 OK (two red first via task prove), LaneRecovery 28 OK, Lanes 152 OK` → pass: recover re-briefs a recovered lane past the backlog bar and unmerged cap and runs the gates before removing the worktree; a fresh brief stays gated [tree 5178cbe94ea9] (2026-11-22T13:50:50Z)
- (audit adversary) `checked which gates a recovery skips` → pass: only the backlog bar and unmerged cap (it adds no lane); builder cap, host strain and budget still refuse, before removal [tree 5178cbe94ea9] (2026-11-22T13:50:50Z)
- (audit edge) `checked a refused recover and plain lane resume` → pass: a refused recover leaves the worktree, meta and recovery count; plain resume runs the gates first but stays backlog-gated [tree 5178cbe94ea9] (2026-11-22T13:50:50Z)
- (audit operator) `checked cost` → pass: one extra load_briefs per resume/recover [tree 5178cbe94ea9] (2026-11-22T13:50:50Z)
- (audit maintainer) `read the gate extraction` → pass: one _brief_gates function shared by brief and resume; cited_missing and big/stack waits still after removal (noted as a follow-up) [tree 5178cbe94ea9] (2026-11-22T13:50:51Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k recover_backlog 2>&1 | tail -8` → exit 0 · Ran 3 tests in 7.4s (3 jobs, 16 at a time; slowest: LaneRecovery.test_recover_backlog_a_recovered_lane_passes_the_land_backlog_and_the_unmerged_cap 1s, LaneRecovery.test_recover_backlog_a_new_task_is_still_held_by_the_backlog 1s, LaneRecovery.test_recover_backlog_a_brief_refused_for_another_reason_leaves_the_worktree_and_the_task 0s; cpu 5.4 s) / OK [ran] [tree 1358dd4c7f0c] [world c30dcdb9a4] (2026-11-22T14:09:45Z)
- (audit intent) `recovery merge kept _brief_gates and trunk's T-5562 subagent_pause; test_lanes -k recover_backlog 3 OK, LaneRecovery 28 OK, Lanes 156 OK; shape trio green` → pass: recover re-briefs past the backlog bar and unmerged cap and runs the brief's gates before it removes the worktree [tree 1358dd4c7f0c] (2026-11-22T14:13:52Z)
- (audit adversary) `checked a brief refused for another reason` → pass: worktree and task stay (tested) [tree 1358dd4c7f0c] (2026-11-22T14:13:52Z)
- (audit edge) `checked a new task under a full backlog` → pass: still held [tree 1358dd4c7f0c] (2026-11-22T14:13:52Z)
- (audit operator) `checked cost` → pass: one extra load_briefs per recover [tree 1358dd4c7f0c] (2026-11-22T14:13:52Z)
- (audit maintainer) `read _brief_gates, builder_brief, resume, recover` → pass: one gate helper; builder cap and host strain still apply to a recovery [tree 1358dd4c7f0c] (2026-11-22T14:13:52Z)
- (audit intent) `test_lanes -k recover_backlog 3 OK, -k LaneRecovery 30 OK, test_left_out test_docs OK after merging the earlier branch onto trunk with T-5850` → pass: lane recover re-briefs a finished or accepted lane past the unmerged cap and the land backlog bar, and checks the gates before removing the worktree [tree 3ed6f8fbead6] (2026-11-22T14:38:58Z)
- (audit adversary) `checked a brief refused for another reason` → pass: recover stops before the worktree goes, so the work is never stranded on an orphan branch [tree 3ed6f8fbead6] (2026-11-22T14:38:58Z)
- (audit edge) `checked a new task under the cap and T-5850's quiet-rule change beside it` → pass: a new task is still held; both recover changes present [tree 3ed6f8fbead6] (2026-11-22T14:38:58Z)
- (audit operator) `checked cost` → pass: one extra load_briefs per recover, rare [tree 3ed6f8fbead6] (2026-11-22T14:38:59Z)
- (audit maintainer) `read _brief_gates, recover and resume` → pass: the gates run once before the destructive step [tree 3ed6f8fbead6] (2026-11-22T14:38:59Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k recover_backlog` → exit 0 · Ran 3 tests in 19.1s (3 jobs, 16 at a time; slowest: LaneRecovery.test_recover_backlog_a_recovered_lane_passes_the_land_backlog_and_the_unmerged_cap 3s, LaneRecovery.test_recover_backlog_a_brief_refused_for_another_reason_leaves_the_worktree_and_the_task 2s, LaneRecovery.test_recover_backlog_a_new_task_is_still_held_by_the_backlog 1s; cpu 2.8 s) / OK [ran] [tree 7a9fdd46fc6c9879b6a8ab0eb7de9cdd8f69d2b6] [world c30dcdb9a4] (2026-11-29T17:01:55Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree da963dc98a6f] (2026-11-29T17:07:29Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree da963dc98a6f] (2026-11-29T17:07:29Z)
- (audit intent) `fm audit run (findings deferred to T-8102)` → ok [tree da963dc98a6f] (2026-11-29T17:07:30Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k recover_backlog` → exit 0 · Ran 4 tests in 2.9s (1 jobs, 16 at a time; slowest: LaneRecovery 1s; cpu 2.0 s) / OK [ran] [tree e66627a4a42f] [world c30dcdb9a4] (2026-11-29T18:35:48Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k recover_backlog` → ✗ exit 1 · run.py: no test matches test_lanes with -k recover_backlog [ran] [world c30dcdb9a4] (2026-12-03T05:52:09Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k recover_backlog` → ✗ exit 1 · Ran 7 tests in 79.4s (7 jobs, 14 at a time; slowest: LaneRecovery.test_recover_backlog_a_pass_past_the_bar_is_said_once 5s, LaneRecovery.test_recover_backlog_a_recovered_lane_passes_the_land_backlog_and_the_unmerged_cap 3s, LaneRecovery.test_recover_backlog_a_brief_refused_for_another_reason_leaves_the_worktree_and_the_task 3s; cpu 10.5 s; waited 40 s of 79 s wall for a slot (51%), 160 s summed over jobs) / FAILED (1 classes: test_lanes.LaneRecovery.test_recover_backlog_a_task_with_no_verify_command_is_refused_before_the_worktree_goes) [ran] [tree 6dce56635cbe] [world c30dcdb9a4] (2026-12-03T08:01:55Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k recover_backlog` → exit 0 · Ran 7 tests in 33.8s (7 jobs, 14 at a time; slowest: LaneRecovery.test_recover_backlog_a_recovered_lane_passes_the_land_backlog_and_the_unmerged_cap 4s, LaneRecovery.test_recover_backlog_a_pass_past_the_bar_is_said_once 3s, LaneRecovery.test_recover_backlog_a_task_with_no_verify_command_is_refused_before_the_worktree_goes 3s; cpu 5.2 s; waited 20 s of 34 s wall for a slot (60%), 77 s summed over jobs) / OK [ran] [tree 7e4881e6232a] [world c30dcdb9a4] (2026-12-03T08:15:24Z)
- (ac 1) `cd ~/.claude/foreman/.claude/worktrees/wf_26d65610-899-105 && nice -n 15 python3 plugin/tests/run.py test_lanes -k recover_backlog 2>&1 | tail -15` → exit 0 · Ran 7 tests in 23.7s (7 jobs, 16 at a time; slowest: LaneRecovery.test_recover_backlog_a_pass_past_the_bar_is_said_once 1s, LaneRecovery.test_recover_backlog_a_recovered_lane_passes_the_land_backlog_and_the_unmerged_cap 1s, LaneRecovery.test_recover_backlog_a_merged_lane_over_the_backlog_bar_is_refused_before_the_worktree_goes 1s; cpu 4.8 s; waited 20 s of 24 s wall for a slot (84%), 66 s summed over jobs) / OK [ran] [tree ee10056999d2] [world c30dcdb9a4] (2026-12-03T13:12:43Z)
- (audit intent) `builder self-review at tip c85042b207; lead check: trunk merged, criteria re-run in the lane` → test_lanes -k recover_backlog: 7 tests OK; diff matches the criterion (recover/resume run the brief's backlog and cap gates before the worktree goes, fresh brief still gated) [tree ee10056999d2] (2026-12-03T13:12:55Z)
- (audit adversary) `builder self-review at tip c85042b207; lead check: trunk merged, criteria re-run in the lane` → read lanes.py diff: no guard/auth/secret/exec code touched; refusals still raise before worktree removal; no secfindings section for T-5851 [tree ee10056999d2] (2026-12-03T13:12:56Z)
- (audit edge) `builder self-review at tip c85042b207; lead check: trunk merged, criteria re-run in the lane` → test_lanes -k recover_backlog: 7 OK incl. merged lane over bar refused before worktree goes, urgent/--why pass, pass said once [tree ee10056999d2] (2026-12-03T13:12:56Z)
- (ac 1) `cd ~/.claude/foreman/.claude/worktrees/wf_26d65610-899-105 && nice -n 15 python3 plugin/tests/run.py test_lanes -k recover_backlog 2>&1 | tail -15` → exit 0 · Ran 7 tests in 23.5s (7 jobs, 16 at a time; slowest: LaneRecovery.test_recover_backlog_a_pass_past_the_bar_is_said_once 1s, LaneRecovery.test_recover_backlog_a_recovered_lane_passes_the_land_backlog_and_the_unmerged_cap 1s, LaneRecovery.test_recover_backlog_a_new_task_is_still_held_by_the_backlog 1s; cpu 4.6 s; waited 20 s of 24 s wall for a slot (85%), 76 s summed over jobs; left free slots to others: a priority run 2 s of 24 s wall) / OK [ran] [tree dde4a1bff67c] [world c30dcdb9a4] (2026-12-03T20:13:18Z)
- (audit intent) `builder self-review at tip c0cd4b9c0b; lead check: trunk merged, criteria and repo-shape re-run in the lane` → test_lanes -k recover_backlog: 7 tests OK; recover and resume read the same backlog bar before the worktree goes [tree dde4a1bff67c] (2026-12-03T20:37:11Z)
- (audit adversary) `builder self-review at tip c0cd4b9c0b; lead check: trunk merged, criteria and repo-shape re-run in the lane` → test_docs test_left_out test_fast_equiv: 207 tests OK; adversary: read lanes.py diff (lane lifecycle gates only, no guard/ward/consent code, no secrets, no new exec or input paths); no T-5851 secfindings [tree dde4a1bff67c] (2026-12-03T20:37:12Z)
- (audit edge) `builder self-review at tip c0cd4b9c0b; lead check: trunk merged, criteria and repo-shape re-run in the lane` → edge: urgent lane, fresh lane still held by backlog, refusal before the worktree is removed: covered by the 7 recover_backlog tests [tree dde4a1bff67c] (2026-12-03T20:37:12Z)
## Log
- 2026-11-22T13:39:16Z created
- 2026-11-22T13:39:27Z set priority=urgent, scope=['plugin/lib/sampo/lanes.py', 'plugin/tests/test_lanes.py']
- 2026-11-22T13:39:32Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5851.builder.md
- 2026-11-22T13:40:05Z focused
- 2026-11-22T13:40:05Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-22T13:49:34Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught, lenses
- 2026-11-22T14:07:03Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-a13b8d379cabeeb65 removed, work kept on worktree-agent-a13b8d379cabeeb65 (forced: accepted lane parked by the running land at 08:05 (trunk conflict or a repo-shape red on the merged tree); its builder returned long ago; recover cannot see the park until the land ends (T-5852 not landed yet))
- 2026-11-22T14:07:06Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5851.builder.md
- 2026-11-22T14:07:57Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-a91cadf1a5db97e9f: its start point is now this checkout's (was 6cf53e3bf); work done in the other is not in this diff
- 2026-11-22T14:07:57Z focused
- 2026-11-22T14:13:05Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught, lenses)
- 2026-11-22T14:24:11Z land: parked: conflicts with foreman/build: plugin/lib/sampo/lanes.py
- 2026-11-22T14:28:55Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-a91cadf1a5db97e9f removed, work kept on worktree-agent-a91cadf1a5db97e9f (forced: parked by the 08:05/08:24 train for a conflict with new trunk; a builder merges foreman/build and resolves)
- 2026-11-22T14:28:59Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5851.builder.md
- 2026-11-22T14:38:26Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-ad56d028439ea5ae8: its start point is now this checkout's (was e43bde786); work done in the other is not in this diff
- 2026-11-22T14:38:26Z focused
- 2026-11-22T15:23:33Z land: parked: conflicts with an earlier lane in the train: plugin/lib/sampo/lanes.py
- 2026-11-22T18:14:09Z lane pilot: lane pilot resolve gave up on the merge conflict after 2 tries: the lane waits for a person
- 2026-11-22T18:58:56Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-ad56d028439ea5ae8 removed, work kept on worktree-agent-ad56d028439ea5ae8 — recovery 1 of 2: merge conflict
- 2026-11-22T18:58:58Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5851.builder.md
- 2026-11-25T18:26:15Z lane: ~/.claude/foreman.lanes/T-5851 on foreman/T-5851
- 2026-11-25T18:26:23Z focused
- 2026-11-25T23:28:17Z builder stopped: lane ~/.claude/foreman.lanes/T-5851 removed, work kept on foreman/T-5851 — recovery 2 of 2: process ended with work uncommitted
- 2026-11-25T23:28:19Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5851.builder.md
- 2026-11-25T23:49:45Z lane: ~/.claude/foreman.lanes/T-5851 on foreman/T-5851
- 2026-11-26T07:01:03Z lane pilot: its builder has not returned
- 2026-11-26T08:01:03Z lane pilot: its builder has not returned
- 2026-11-26T09:00:09Z lane pilot: its builder has not returned
- 2026-11-26T19:00:04Z lane pilot: its builder has not returned
- 2026-11-26T19:30:33Z lane pilot: its builder has not returned
- 2026-11-26T20:00:05Z lane pilot: its builder has not returned
- 2026-11-26T20:37:57Z lane pilot: its builder has not returned
- 2026-11-26T21:00:06Z lane pilot: its builder has not returned
- 2026-11-26T22:10:02Z lane pilot: its builder has not returned
- 2026-11-26T22:47:43Z lane pilot: its builder has not returned
- 2026-11-26T23:14:57Z lane pilot: its builder has not returned
- 2026-11-26T23:20:52Z lane pilot: its builder has not returned
- 2026-11-26T23:38:47Z lane pilot: its builder has not returned
- 2026-11-26T23:51:56Z lane pilot: T-5851 has no start commit on record (focused before sampo kept one): sampo audit prep T-5851 --base <rev>
- 2026-11-27T00:43:38Z lane pilot: T-5851 has no start commit on record (focused before sampo kept one): sampo audit prep T-5851 --base <rev>
- 2026-11-27T01:30:46Z lane pilot: T-5851 has no start commit on record (focused before sampo kept one): sampo audit prep T-5851 --base <rev>
- 2026-11-27T05:46:50Z blocked: the lane pilot gave up resolving its park; the pilot's findings: T-5851 has no start commit on record (focused before sampo kept one): sampo audit prep T-5851 --base <rev> (resumed 2 times by the queue runner: no more resumes)
- 2026-11-28T22:08:35Z lane pilot: T-5851 has no start commit on record (focused before sampo kept one): sampo audit prep T-5851 --base <rev>
- 2026-11-28T22:54:07Z lane pilot: T-5851 has no start commit on record (focused before sampo kept one): sampo audit prep T-5851 --base <rev>
- 2026-11-29T03:21:46Z lane pilot: T-5851 has no start commit on record (focused before sampo kept one): sampo audit prep T-5851 --base <rev>
- 2026-11-29T04:19:55Z lane pilot: T-5851 has no start commit on record (focused before sampo kept one): sampo audit prep T-5851 --base <rev>
- 2026-11-29T05:05:20Z lane pilot: T-5851 has no start commit on record (focused before sampo kept one): sampo audit prep T-5851 --base <rev>
- 2026-11-29T05:56:07Z lane pilot: T-5851 has no start commit on record (focused before sampo kept one): sampo audit prep T-5851 --base <rev>
- 2026-11-29T06:57:39Z lane pilot: T-5851 has no start commit on record (focused before sampo kept one): sampo audit prep T-5851 --base <rev>
- 2026-11-29T07:50:35Z lane pilot: T-5851 has no start commit on record (focused before sampo kept one): sampo audit prep T-5851 --base <rev>
- 2026-11-29T08:59:49Z lane pilot: T-5851 has no start commit on record (focused before sampo kept one): sampo audit prep T-5851 --base <rev>
- 2026-11-29T10:31:24Z lane pilot: T-5851 has no start commit on record (focused before sampo kept one): sampo audit prep T-5851 --base <rev>
- 2026-11-29T12:17:12Z lane pilot: T-5851 has no start commit on record (focused before sampo kept one): sampo audit prep T-5851 --base <rev>
- 2026-11-29T13:41:49Z lane pilot: T-5851 has no start commit on record (focused before sampo kept one): sampo audit prep T-5851 --base <rev>
- 2026-11-29T14:44:01Z lane pilot: T-5851 has no start commit on record (focused before sampo kept one): sampo audit prep T-5851 --base <rev>
- 2026-11-29T15:47:32Z lane pilot: T-5851 has no start commit on record (focused before sampo kept one): sampo audit prep T-5851 --base <rev>
- 2026-11-29T16:45:04Z lane pilot: T-5851 has no start commit on record (focused before sampo kept one): sampo audit prep T-5851 --base <rev>
- 2026-11-29T16:48:48Z builder stopped: lane ~/.claude/foreman.lanes/T-5851 removed, work kept on foreman/T-5851
- 2026-11-29T16:48:52Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5851.builder.md
- 2026-11-29T16:59:49Z focused
- 2026-11-29T16:59:58Z focused
- 2026-11-29T17:17:50Z land: parked: conflicts with foreman/build: plugin/lib/sampo/lanes.py (not a pure insertion on both sides that compiles with no repeated name)
- 2026-12-01T22:34:58Z blocked: T-5851 stopped a third time (stalled 15+ min) after 3 recoveries: attempt 1 at 2026-11-22T18:58:56Z (merge conflict); attempt 2 at 2026-11-25T23:28:17Z (process ended with work uncommitted); attempt 3 at 2026-11-29T18:34:37Z (?)
- 2026-12-03T05:48:17Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-aa4c321a5526f367d (branch foreman/T-5851, worktree-agent-aa4c321a5526f367d kept: not merged)
- 2026-12-03T05:49:44Z unblocked
- 2026-12-03T05:52:51Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5851.builder.md
- 2026-12-03T07:40:41Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/wf_26d65610-899-105: its start point is now this checkout's (was f97fe0b01); work done in the other is not in this diff
- 2026-12-03T07:40:41Z focused
- 2026-12-03T07:43:08Z focused
- 2026-12-03T07:43:30Z focused
- 2026-12-04T00:39:49Z land: parked: conflicts with foreman/build: plugin/lib/sampo/lanes.py (not a pure insertion on both sides that compiles with no repeated name)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4224 [FEATURE M, planned, 4 steps] big tiers part C2 (T-4219): children land on the integration branch by train, the parent closes and lands once
- T-4603 [FIX M, done, 1 steps] Sampo lane land --merged treats a lane with no commit of its own (tip is an ancestor of… — lesson: A test that asks only whether a commit i…
- T-4049 [FIX S, done, 1 steps] FIX: sampo task finish inside a lane without --commit leaves the CHANGELOG line it wrote…
- decision 2026-11-14: Disk at 100% (1.5 GB free) stopped the merge train: freed 4 GB with sampo tidy --apply, sampo lane rm on 10 clean lanes already on the trunk, and gi…
- similar finished tasks took 1–1 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_close_fields_tail.py, plugin/tests/test_close_fields_why.py, plugin/tests/test_lane_behaviour_lock.py, plugin/tests/test_lane_overlap.py, pl…
## Close fields
CHANGELOG: sampo lane recover re-briefs a recovered lane past the land backlog bar and the unmerged cap (it adds no lane) and runs the brief's gates before it removes the worktree, so a refused brief no longer leaves the work on an orphan branch (T-5851).
TITLE: lane recover passes the land backlog gates, checks them before removing the worktree (T-5851)
LESSON: a step that destroys state and then asks a gate for permission must ask the gate first; and a gate that counts lanes must not count the one it is bringing back.
NUMBERS: none: a behaviour fix, no metric
DOCS: none: internal gate order, no user doc names it
WHY-NOT-CAUGHT: no test drove recover over a backlog past the bar: every recover test ran with an empty land backlog
LENSES: cost: one extra load_briefs plus _slots per resume or recover, rare, x ~100 agents negligible; error: the gates run before any removal and refusals raise, so it fails closed with the worktree kept; races: load or the cap may change between preflight and the brief, the second pass still refuses and the branch is kept; test: LaneRecovery.test_recover_backlog_a_recovered_lane_passes_the_land_backlog_and_the_unmerged_cap; input: no new outside text or paths, only brief meta already read
## Preflight
Changed in scope since this was planned (2026-11-22): plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py; re-ground the plan against them before editing
