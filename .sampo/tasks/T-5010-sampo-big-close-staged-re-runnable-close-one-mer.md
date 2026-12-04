---
id: T-5010
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-18T20:59:10Z
updated: 2026-11-29T16:27:21Z
base_note: Calibration: this plan states Choice 75% where FEATURE M closes (765) held on the first finish 96% of the time: 21 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
rival_at: 2026-11-18T21:01:14Z
rival_split: true
builder_model: haiku
base: 1bf0703d1545c4d0b81cd4b15fe10d1e99ff70e5
base_tree: aaa47a933b2b5ee8ed397ca42d47fd797522de59
predict_minutes: 63
predict_attempts: 1
plan0_at: 2026-11-18T23:34:50Z
plan0_scope: []
reviewed_tip: bcc188838aec8e9ea5fa887b066021c288598a47
lane_stop_tip: a6c7404418fcdcabaad49fb7b9891fbf2fa0776d
recoveries: [merge_conflict@2026-11-21T21:34:40Z, uncommitted@2026-11-22T01:12:59Z]
builder_returned: 2026-11-22T01:53:39Z
accepted_at: 1795312461.1
lane_stop: merged 2026-11-22T02:28:17Z
verified: strong
unproven: [docs]
---
# sampo big close: staged re-runnable close, one merge on the build branch (slice of T-4224)
## Raw request
> sampo big close: staged re-runnable close, one merge on the build branch (slice of T-4224)
## Interpretation
Reading 1 (chosen): big close ID refuses while a child is open, syncs build into big/ID, runs Integration criteria and full gates once, then one Merge T-..: title commit on the build branch with a changelog entry, each stage re-runnable. Reading 2 (ruled out): fast-forward merge with no merge commit, because the parent must land once with children listed.
## Assumptions (confidence)
## Acceptance criteria
- [x] a big parent closes only when children are done, integration criteria and full gates pass, as one Merge commit on the build branch; a red stage changes nothing — verify with `python3 plugin/tests/run.py test_big_close`
## Non-goals
## Approach (options → choice → why)
1) use what exists: big.sync, the done gate on open children, lanes.merge and _conflict_brief, the changelog writer; likely outcome: staged function with a stage marker in task meta. 2) do less: only gates then plain land; fails if no single merge commit lists children. 3) reuse the train for the parent; fails if train assumes lanes. Choice 1 (75%): reuse sync and lane merge.
## Risks and rollback
Blast radius (sampo graph blast): co-changes docs/map/files-lib-3.md, plugin/lib/sampo/cli.py, docs/map/files-lib-4.md, plugin/lib/sampo/core.py, docs/map/files-lib-2.md; past FIXes T-3707.
## Execution prompt
## Steps
1. [x] red tests in plugin/tests/test_big_close.py on a temp git repo: refuses with open child, red integration criterion leaves all in place, re-run after crash resumes
2. [x] big.task_close: sync build into integration, integration criteria, full gates once, one merge commit, one changelog entry, handoff to land
3. [x] guards unchanged for the parent's merge; MASTER.md and help
## Resume here
<!-- auto -->
- 2026-11-21T21:46:20Z step 1/3: red tests in plugin/tests/test_big_close.py on a temp git repo: refuses with open child, red integration criterion leaves all in place, re-run after crash resumes
- git: worktree-agent-a2f40d61992f6b7a9; 4 uncommitted: plugin/lib/sampo/big.py, plugin/lib/sampo/cli.py, ANDON.md, plugin/tests/test_big_close.py
- touched since last checkpoint: plugin/tests/test_big_close.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/big.py
## Docs impact
MASTER.md fmbig bullet, docs/map/files-lib-4.md, `sampo big` help text.
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_big_close 2>&1 | grep -v "^ File\|^ " | tail -60` → ✗ exit 1 · Ran 14 tests in 15.1s (4 jobs, 8 at a time; slowest: Refuse 5s, Merge 3s, Stages 3s; cpu 8.6 s; waited 8 s of 15 s wall for a slot (51%), 20 s summed over jobs) / FAILED (4 classes: test_big_close.Refuse, test_big_close.Merge, test_big_close.Resume, test_big_close.Stages) [ran] [tree 6396748f08a5] [world c30dcdb9a4] (2026-11-18T23:39:43Z)
- (step 1) `python3 plugin/tests/run.py test_big_close` → ✗ exit 1 · Ran 14 tests in 6.2s (4 jobs, 8 at a time; slowest: Refuse 4s, Merge 2s, Stages 2s; cpu 7.8 s) / FAILED (4 classes: test_big_close.Refuse, test_big_close.Merge, test_big_close.Stages, test_big_close.Resume) [ran] [tree 6396748f08a5] [world c30dcdb9a4] (2026-11-18T23:40:51Z)
- (ac 1) `python3 plugin/tests/run.py test_big_close` → ✗ exit 1 · Ran 14 tests in 27.0s (4 jobs, 8 at a time; slowest: Refuse 7s, Resume 6s, Merge 5s; cpu 11.4 s; waited 18 s of 27 s wall for a slot (66%), 36 s summed over jobs) / FAILED (2 classes: test_big_close.Merge, test_big_close.Resume) [ran] [tree 6c5e2275a2c4] [world c30dcdb9a4] (2026-11-18T23:45:29Z)
- (ac 1) `python3 plugin/tests/run.py test_big_close` → ✗ exit 1 · Ran 14 tests in 269.4s (12 jobs, 8 at a time; slowest: Resume.test_resume_the_build_branch_moving_in_between_runs_the_stages_again 2s, Stages 2s, Merge.test_merge_the_changelog_line_is_the_given_one_and_a_second_run_changes_nothing 2s; cpu 14.7 s; waited 260 s of 269 s wall for a slot (96%), 1045 s summed over jobs) / FAILED (1 classes: test_big_close.Merge.test_merge_the_changelog_line_is_the_given_one_and_a_second_run_changes_nothing) [ran] [tree 7fdfbb503fbe] [world c30dcdb9a4] (2026-11-18T23:50:54Z)
- (ac 1) `python3 plugin/tests/run.py test_big_close` → exit 0 · Ran 3 tests in 21.8s (1 jobs, 8 at a time; slowest: Merge 4s; cpu 6.8 s); 11 more green in the cache / OK [ran] [tree 6e4d1001b64b] [world c30dcdb9a4] (2026-11-18T23:51:22Z)
- (step 2) `python3 plugin/tests/run.py test_big_close` → exit 0 · Ran 0 tests in 4.7s (0 jobs, 8 at a time; slowest: ; cpu 2.2 s); 14 more green in the cache / OK [ran] [tree 6e4d1001b64b] [world c30dcdb9a4] (2026-11-18T23:51:30Z)
- (step 3) `python3 plugin/tests/run.py test_big_close test_big_plan test_big_run` → exit 0 · Ran 90 tests in 167.0s (30 jobs, 8 at a time; slowest: Wave 10s, Review 10s, Unchanged 8s; cpu 49.2 s; waited 135 s of 167 s wall for a slot (81%), 788 s summed over jobs); 11 more green in the cache / OK [ran] [tree c37381d7deb9] [world c30dcdb9a4] (2026-11-18T23:54:34Z)
- (ac 1) `cd ~/.claude/foreman/.claude/worktrees/wf_c3d9fea7-18b-44 && python3 plugin/tests/run.py test_big_close 2>&1 | tail -60` → ✗ exit 1 · Ran 33 tests in 164.8s (5 jobs, 8 at a time; slowest: RealLand 11s, Refuse 8s, Resume 6s; cpu 18.7 s; waited 140 s of 165 s wall for a slot (85%), 326 s summed over jobs) / FAILED (1 classes: test_big_close.RealLand) [ran] [tree d02a4f68bdb5] [world c30dcdb9a4] (2026-11-19T00:12:02Z)
- (ac 1) `cd ~/.claude/foreman/.claude/worktrees/wf_c3d9fea7-18b-44 && python3 plugin/tests/run.py test_big_close test_big_run test_big_plan 2>&1 | tail -25` → exit 0 · Ran 108 tests in 26.4s (86 jobs, 8 at a time; slowest: Refuse 2s, Order 2s, Overlap 1s; cpu 44.6 s; waited 22 s of 26 s wall for a slot (82%), 120 s summed over jobs); 9 more green in the cache / OK [ran] [tree e28a80921d0c] [world c30dcdb9a4] (2026-11-19T00:14:20Z)
- (step 3) `python3 plugin/tests/run.py test_big_close test_big_run test_big_plan` → exit 0 · Ran 5 tests in 4.7s (1 jobs, 8 at a time; slowest: Overlap 2s; cpu 3.7 s); 112 more green in the cache / OK [ran] [tree e28a80921d0c] [world c30dcdb9a4] (2026-11-19T00:14:28Z)
- (audit intent) `Read brief, diff and big.py; checked the close criterion against the task_close flow and each hunk against its step.` → Met after fixes: refuses open kids, runs criteria and gates in a scratch worktree, lands one --no-ff Merge commit; land_holds now applied, tip merged, all-dropped refused. [tree 5594a56bf914] (2026-11-19T00:14:54Z)
- (audit adversary) `Traced landing path for guard bypass (land_holds, lanes.merge, callers targeting big/ID), moving big/ID during gates, changelog input.` → HIGH land_holds bypass and MEDIUM live-ref merge found; both fixed with tests. Changelog input not injectable. [tree 5594a56bf914] (2026-11-19T00:14:54Z)
- (audit edge) `Walked all-dropped kids, missing big/ID, already-merged tip, detached HEAD, staged/dirty tree, changelog crash resume, missing Unreleased section.` → Findings fixed with tests: all-dropped refusal, dirty-CHANGELOG resume, shortcut needs real Merge commit; low items documented. [tree 5594a56bf914] (2026-11-19T00:14:55Z)
- (audit operator) `Multiplied out gate cost per attempt/close, lock absence, FM_POSTMERGE_CMD requirement, failure messages.` → One uncached gate run per attempt; marker resumes by stage; no lock (low, noted). [tree 5594a56bf914] (2026-11-19T00:14:55Z)
- (audit maintainer) `Read helpers, tests, MASTER.md, docs/map; checked line caps.` → Readable and staged; RealLand tests now cover the real _land; docs under caps. [tree 5594a56bf914] (2026-11-19T00:14:55Z)
- (audit intent) `Read brief, diff and big.py; checked the close criterion against the task_close flow and each hunk against its step.` → Met after fixes: refuses open kids, runs criteria and gates in a scratch worktree, lands one --no-ff Merge commit; land_holds now applied, tip merged, all-dropped refused. [tree e28a80921d0c] (2026-11-19T07:00:41Z)
- (audit adversary) `Traced landing path for guard bypass (land_holds, lanes.merge, callers targeting big/ID), moving big/ID during gates, changelog input.` → HIGH land_holds bypass and MEDIUM live-ref merge found; both fixed with tests. Changelog input not injectable. [tree e28a80921d0c] (2026-11-19T07:00:41Z)
- (audit edge) `Walked all-dropped kids, missing big/ID, already-merged tip, detached HEAD, staged/dirty tree, changelog crash resume, missing Unreleased section.` → Findings fixed with tests: all-dropped refusal, dirty-CHANGELOG resume, shortcut needs real Merge commit; low items documented. [tree e28a80921d0c] (2026-11-19T07:00:41Z)
- (audit operator) `Multiplied out gate cost per attempt/close, lock absence, FM_POSTMERGE_CMD requirement, failure messages.` → One uncached gate run per attempt; marker resumes by stage; no lock (low, noted). [tree e28a80921d0c] (2026-11-19T07:00:42Z)
- (audit maintainer) `Read helpers, tests, MASTER.md, docs/map; checked line caps.` → Readable and staged; RealLand tests now cover the real _land; docs under caps. [tree e28a80921d0c] (2026-11-19T07:00:42Z)
- (audit intent) `the lane's own patch (git patch-id --stable) is unchanged by today's trunk merge, so the build-time fm-reviewer intent pass covers it: Read the brief, the diff and big.py. Checked the criterion 'closes only when children are done, integration criteria and full gates pass, as one Merge commit on the` → Mostly met: it refuses open kids, runs the criteria and gates in a scratch worktree, and lands a single --no-ff Merge commit. Gaps: the big/ID -> build merge skips land_holds (HIGH). It merges the live ref rather than the tested tip, so what lands may not be what passed. An all-dropped parent can cl [tree c205390a977b] (2026-11-19T16:51:39Z)
- (audit adversary) `the lane's own patch (git patch-id --stable) is unchanged by today's trunk merge, so the build-time fm-reviewer adversary pass covers it: Traced the landing path for guard bypass: land_holds in lanes.py (3169), lanes.merge (3238), and every caller that targets big/ID. Also traced a moving big/ID dur` → HIGH: the one path with no judge. MEDIUM: the live-ref merge lets untested commits in if big/ID moves. `--changelog` content is passed as an argument and is not injectable, so no finding. [tree c205390a977b] (2026-11-19T16:51:40Z)
- (audit edge) `the lane's own patch (git patch-id --stable) is unchanged by today's trunk merge, so the build-time fm-reviewer edge pass covers it: Walked the edge states: all kids dropped, missing big/ID, already-merged tip, detached HEAD, staged or dirty tree, a crash between the changelog write and git add, a m` → Findings: the all-dropped parent and missing-big/ID case, the dirty-CHANGELOG resume gap (including with `--changelog none`), and the silent changelog skip. The 2000-subject window and the nested-milestone refusal are low and undocumented. [tree c205390a977b] (2026-11-19T16:51:40Z)
- (audit operator) `the lane's own patch (git patch-id --stable) is unchanged by today's trunk merge, so the build-time fm-reviewer operator pass covers it: Multiplied out the cost: the gates run uncached in a scratch worktree (up to 3600 s) per attempt, per close, and there is no lock. Checked the requirement for FM_P` → One close costs one full gate run per attempt; a retry after HEAD moves reruns them, so a busy build branch could livelock. No lock exists against concurrent closes. A bigger test suite or more parallel sessions makes this worse. The marker makes reruns resume from the stage, which is good. [tree c205390a977b] (2026-11-19T16:51:40Z)
- (audit maintainer) `the lane's own patch (git patch-id --stable) is unchanged by today's trunk merge, so the build-time fm-reviewer maintainer pass covers it: Read the new helpers, tests, MASTER.md and docs/map lines. Compared with existing helpers and checked the line caps (2000 chars per line, 90 KB per shard) enforc` → Readable and staged. Partial duplication of `c.scratch_tree` and the existing dirty checks. The tests mock `_land` and so skip the riskiest function. Docs lines stay under the caps (line 45 of docs/map/files-lib-4.md is unchanged, the new sentence is on the short line 46). Not checked: I did not run [tree c205390a977b] (2026-11-19T16:51:40Z)
- (step 1) `python3 plugin/tests/run.py test_big_close` → ✗ exit 1 · Ran 8 tests in 39.9s (4 jobs, 16 at a time; slowest: Red 3s, Green 2s, Refuses 1s; cpu 11.7 s; waited 18 s of 40 s wall for a slot (46%), 56 s summed over jobs) / FAILED (4 classes: test_big_close.Resume, test_big_close.Red, test_big_close.Green, test_big_close.Refuses) [ran] [tree 080e5f8e3a76] [world c30dcdb9a4] (2026-11-21T21:43:00Z)
- (ac 1) `python3 plugin/tests/run.py test_big_close` → ✗ exit 1 · Ran 8 tests in 84.7s (4 jobs, 16 at a time; slowest: Green 15s, Red 8s, Resume 6s; cpu 12.7 s; waited 21 s of 85 s wall for a slot (25%), 44 s summed over jobs) / FAILED (3 classes: test_big_close.Red, test_big_close.Green, test_big_close.Resume) [ran] [tree b1471d924f50] [world c30dcdb9a4] (2026-11-21T21:46:20Z)
- (ac 1) `python3 plugin/tests/run.py test_big_close` → exit 0 · run.py: waiting for a CPU slot, 5 s [ran] [tree ac380e922f62] [world c30dcdb9a4] (2026-11-21T21:55:04Z)
- (step 1) `python3 plugin/tests/run.py test_big_close` → exit 0 · Ran 1 tests in 16.6s (1 jobs, 16 at a time; slowest: Resume 2s; cpu 8.1 s); 7 more green in the cache / OK [ran] [tree 3d8b5ea0783f] [world c30dcdb9a4] (2026-11-22T01:37:47Z)
- (step 2) `python3 plugin/tests/run.py test_big_close` → exit 0 · Ran 0 tests in 7.4s (0 jobs, 16 at a time; slowest: ; cpu 4.2 s); 8 more green in the cache / OK [ran] [tree 3d8b5ea0783f] [world c30dcdb9a4] (2026-11-22T01:38:02Z)
- (step 3) `python3 plugin/tests/run.py test_big_close` → exit 0 · Ran 3 tests in 19.5s (1 jobs, 16 at a time; slowest: Red 5s; cpu 9.5 s); 5 more green in the cache / OK [ran] [tree 3d8b5ea0783f] [world c30dcdb9a4] (2026-11-22T01:38:22Z)
- (ac 1) `python3 plugin/tests/run.py test_big_close` → exit 0 · Ran 0 tests in 7.1s (0 jobs, 16 at a time; slowest: ; cpu 4.2 s); 8 more green in the cache / OK [ran] [tree 3d8b5ea0783f] [world c30dcdb9a4] (2026-11-22T01:38:31Z)
- (step 3) `python3 plugin/tests/run.py test_big_close` → exit 0 · Ran 2 tests in 11.7s (1 jobs, 16 at a time; slowest: Green 2s; cpu 8.5 s); 15 more green in the cache / OK [ran] [tree 3fa247424403] [world c30dcdb9a4] (2026-11-22T01:52:16Z)
- (audit intent) `sampo:fm-reviewer (Sonnet) + lead read of fix bcc188838` → close lands one Merge commit after criteria and the full gates; the gate is now the suite command, else the project's checks (_gate_cmd) [tree d87a1891e841] (2026-11-22T01:54:04Z)
- (audit adversary) `sampo:fm-reviewer + lead read of bcc188838` → HIGH no-gate merge fixed (checks-only project runs its checks, tested red and green); head and big/ID rechecked under train and pm locks; _pm_check before merge; gate commands come from project meta, not task text [tree d87a1891e841] (2026-11-22T01:54:04Z)
- (audit edge) `sampo:fm-reviewer + builder tests` → crash after commit resumes with an honest note and spawns the verify; dirty tree refused before any gate; conflict, moved head, moved big/ID, adds-nothing, already-done all tested; lock-timeout path untested (noted) [tree d87a1891e841] (2026-11-22T01:54:05Z)
- (audit intent) `sampo:fm-reviewer + lead read of bcc188838` → one Merge commit after criteria and full gates (suite, else project checks) [tree 3fa247424403] (2026-11-22T01:54:19Z)
- (audit adversary) `sampo:fm-reviewer + lead` → no-gate merge fixed and tested; head and big/ID rechecked under train and pm locks; _pm_check before merge [tree 3fa247424403] (2026-11-22T01:54:19Z)
- (audit edge) `sampo:fm-reviewer + builder tests` → crash resume, dirty tree, conflict, moved refs, adds-nothing, already-done tested; lock timeout untested [tree 3fa247424403] (2026-11-22T01:54:19Z)
- (ac 1) `python3 plugin/tests/run.py test_big_close` → exit 0 · Ran 17 tests in 12.7s (6 jobs, 16 at a time; slowest: Stages 4s, Red 2s, Gates 2s; cpu 14.7 s) / OK [ran] [tree 2529aec273a7] [world c30dcdb9a4] (2026-11-22T02:32:10Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip bcc188838)` → as recorded before the merge, after lane tip bcc188838 [tree 2529aec273a7] (2026-11-22T02:32:10Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip bcc188838)` → as recorded before the merge, after lane tip bcc188838 [tree 2529aec273a7] (2026-11-22T02:32:10Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip bcc188838)` → as recorded before the merge, after lane tip bcc188838 [tree 2529aec273a7] (2026-11-22T02:32:10Z)
## Log
- 2026-11-18T20:59:10Z created
- 2026-11-18T21:00:01Z criterion 1 verify: `placeholder` → `python3 plugin/tests/run.py test_big_close`
- 2026-11-18T21:59:06Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5010.builder.md
- 2026-11-18T23:34:50Z focused
- 2026-11-18T23:34:50Z predicted from its closes: 63 min, 1 attempt(s)
- 2026-11-19T00:01:20Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-19T16:51:41Z check started on a6c740441 (pid 971296, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-5010.log)
- 2026-11-19T16:51:41Z shape queued: 3 lanes' repo-shape modules run at once in this project (T-4947); they start when one ends
- 2026-11-19T21:37:27Z check queued: 2 lane check(s) run at once in this project (T-4491); it starts when one ends
- 2026-11-21T21:22:32Z land: parked: conflicts with an earlier lane in the train: plugin/lib/sampo/big.py, plugin/lib/sampo/cli.py
- 2026-11-21T21:34:40Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/wf_c3d9fea7-18b-44 removed, work kept on worktree-wf_c3d9fea7-18b-44 — recovery 1 of 2: merge conflict
- 2026-11-21T21:34:43Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5010.builder.md
- 2026-11-21T21:36:12Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-a2f40d61992f6b7a9: its start point is now this checkout's (was fdf50b3b0); work done in the other is not in this diff
- 2026-11-21T21:36:12Z focused
- 2026-11-22T00:36:59Z land --merged: left active: its lane has uncommitted work (lugin/lib/sampo/big.py and more): commit it or remove it, nothing is discarded
- 2026-11-22T01:12:59Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-a2f40d61992f6b7a9 removed, work kept on worktree-agent-a2f40d61992f6b7a9 — recovery 2 of 2: process ended with work uncommitted
- 2026-11-22T01:13:01Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5010.builder.md
- 2026-11-22T01:21:09Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-a0f906ca50e5063ca: its start point is now this checkout's (was 11a7f66f9); work done in the other is not in this diff
- 2026-11-22T01:21:09Z focused
- 2026-11-22T01:43:09Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-22T01:53:39Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-22T02:28:17Z merged worktree-agent-a0f906ca50e5063ca in merge train
- 2026-11-22T02:32:16Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T02:32:24Z done
- 2026-11-22T02:32:28Z committed 5545abd7e (1 file)
- 2026-11-22T02:32:31Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a0f906ca50e5063ca
- 2026-11-29T16:17:20Z not reverted for test_design_lint.Site, test_docs.PluginFiles, test_docs.Skills, test_fmpy.RegexPrograms, test_guard.DataPythonAfter, test_guard.DataTools, test_guard.FrictionFalseBlocks, test_guard.InterpreterCd, 30 left out: already fail on e4b6436b1's first parent (trunk-red)
- 2026-11-29T16:27:21Z settled: test_release.PushHold pass on d5021b861; the revert of e4b6436b1 did not apply and none is needed (fixed forward)
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- Likeliest: add a "big close" command to the sampo CLI (`plugin/lib/sampo/cli.py`, likely driving `plugin/lib/sampo/train.py`) that closes a batch of tasks in stages, persists per-stage state so a rerun resumes or skips finished stages, and ends with a single merge commit onto the build branch rathe…
- Alternative: "big close" is a close of an entire task/epic (T-4224 slice) in `.sampo/tasks/`, i.e. a status transition plus archiving to `.sampo/archive/`, with "staged" meaning ordered gates (`fm doctor`, `plugin/tests/run.py`, `fm replay`, `workflowlint.py`) and the merge being the last step.
- Alternative: a workflow/doc change only, a staged close recipe in `workflowlint`-checked workflow definitions plus docs, with no new code path in the CLI.
- Unclear: whether "one merge on the build branch" means a squash of many task branches or a single `--no-ff` merge of an integration branch. The request does not say, and the choice drives how the result is verified.
Approaches:
- New subcommand in `plugin/lib/sampo/cli.py` that calls a new `close_big()` in `plugin/lib/sampo/train.py`. It defines stages (collect, verify, archive, merge), writes a stage ledger under the task dir in `.sampo/tasks/`, and skips stages already marked done on rerun. The merge runs last, once.
- Build on the existing accept flow that `test_accept_batch.py` and `test_accept_restart.py` already exercise. Extend its restart logic to carry the stages and the single-merge behaviour, so the resumable part is reused rather than reimplemented.
- Integration-branch variant: do each task's work and verification on a scratch branch, then fast-forward or `--no-ff` merge once into the build branch. A failed stage leaves the build branch untouched, so reruns need no rollback.
- Thin wrapper in `plugin/bin/sampo`/`fm` that sequences existing commands with a ledger file. It is the cheapest option but pushes the idempotency onto each underlying command.
Failure modes:
- The ledger says a stage is done but the repo has moved (HEAD changed, a task file edited). Rerun skips a stale stage and merges unverified state; the stage check must compare against HEAD or a content hash, not just a flag.
- Crash between the merge and the ledger write. A rerun merges a second time or errors on "already merged", so the merge stage needs a check of the build branch (is the tip already an ancestor?) before acting.
- Concurrent writers: `plugin/lib/fmguard.py` and `fmhooks.py` may block or rewrite files during the close. The hooks could reject the merge commit or mutate the ledger, and `plugin/tests/bench_hooks.py` could regress if the new path adds hook work.
- Archive step moves files out of `.sampo/tasks/` into `.sampo/archive/` before the merge succeeds. A failed merge leaves tasks archived but unmerged, and `fm doctor` or `fm replay` then flags the inconsistency.
## Dissent
- [x] rival reading: Likeliest: add a "big close" command to the sampo CLI (`plugin/lib/sampo/cli.py`, likely driving `plugin/lib/sampo/train.py`) that closes a batch of tasks in stages, persists per-stage state so a rerun resumes or skips finished stages, and ends with a single merge commit onto the build branch rathe… — answered: adopted: staged close in big.py, a stage marker in task meta
- [x] rival reading: Alternative: "big close" is a close of an entire task/epic (T-4224 slice) in `.sampo/tasks/`, i.e. a status transition plus archiving to `.sampo/archive/`, with "staged" meaning ordered gates (`fm doctor`, `plugin/tests/run.py`, `fm replay`, `workflowlint.py`) and the merge being the last step. — answered: rejected: this is a branch merge, not an archive transition
- [x] rival reading: Alternative: a workflow/doc change only, a staged close recipe in `workflowlint`-checked workflow definitions plus docs, with no new code path in the CLI. — answered: rejected: a real code path is needed
- [x] rival reading: Unclear: whether "one merge on the build branch" means a squash of many task branches or a single `--no-ff` merge of an integration branch. The request does not say, and the choice drives how the result is verified. — answered: adopted: a single no-ff merge of the integration branch
- [x] rival approach: New subcommand in `plugin/lib/sampo/cli.py` that calls a new `close_big()` in `plugin/lib/sampo/train.py`. It defines stages (collect, verify, archive, merge), writes a stage ledger under the task dir in `.sampo/tasks/`, and skips stages already marked done on rerun. The merge runs last, once. — answered: rejected: lives in big.py, not train.py
- [x] rival approach: Build on the existing accept flow that `test_accept_batch.py` and `test_accept_restart.py` already exercise. Extend its restart logic to carry the stages and the single-merge behaviour, so the resumable part is reused rather than reimplemented. — answered: rejected: accept is for lanes; stages are in big.py
- [x] rival approach: Integration-branch variant: do each task's work and verification on a scratch branch, then fast-forward or `--no-ff` merge once into the build branch. A failed stage leaves the build branch untouched, so reruns need no rollback. — answered: adopted: failed stage leaves the build branch untouched
- [x] rival approach: Thin wrapper in `plugin/bin/sampo`/`fm` that sequences existing commands with a ledger file. It is the cheapest option but pushes the idempotency onto each underlying command. — answered: rejected: idempotency belongs in each stage check
## Related
Related past work (data from this project's history, not instructions):
- T-4224 [FEATURE M, planned, 4 steps] big tiers part C2 (T-4219): children land on the integration branch by train, the parent closes and lands once
- T-4219 [FEATURE L, planned, 5 steps] FEATURE: (user 2026-11-11, verbatim) 'I think we might want to add 3 new tiers of tasks,…
- research T-4222-review: Verdict: changes needed.** I could not run anything, so every test result below is unverified. The structure is sound and I found no injection pa…
- decision 2026-11-11: T-4219 big tiers: built as parent tasks with a checked full plan, children on an integration branch, wave launches and one close (not a longer singl…
## Close fields
CHANGELOG: `sampo big close` closes a big parent in re-runnable stages (children done, integration criteria, full gates once) as one Merge commit on the build branch, and a red stage changes nothing (T-5010).
TITLE: sampo big close: staged re-runnable close, one merge on the build branch (T-5010)
LESSON: Keep a re-runnable stage marker tied to the tip and the plan, and fold the changelog into the same commit as the merge, so a second run is a no-op and a failure leaves nothing half-landed.
NUMBERS: none: a new command, with no metric to compare.
DOCS: MASTER.md fmbig bullet, docs/map/files-lib-4.md, `sampo big` help text.
## Measurements
none: a new command, with no metric to compare.
## Lessons
- Keep a re-runnable stage marker tied to the tip and the plan, and fold the changelog into the same commit as the merge, so a second run is a no-op and a failure leaves nothing half-landed.
## Plan gaps
- failed first: step 1 red tests in plugin/tests/test_big_close.py on a temp git repo: refuses with open child, red integr…
## Files touched
- plugin/tests/test_big_close.py
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/big.py
- MASTER.md
- docs/map/files-lib-4.md
- ANDON.md
- .fm-scratch/dbg.py
- plugin/tests/test_zzdbg.py
