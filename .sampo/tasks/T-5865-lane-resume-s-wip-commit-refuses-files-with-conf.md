---
id: T-5865
type: FIX
tier: S
status: done
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-22T15:18:23Z
updated: 2026-11-26T23:20:47Z
asked: derived
builder_model: haiku
base: 70a1eca77a72a1802dc3753731e587562c27c730
base_tree: d6ec4674278feef852c807905a4ec8b43148cce9
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-22T15:19:33Z
plan0_scope: []
pilot_for: 2026-11-26T23:11:03Z
ptier: small
ptier_why: claimed S
lane_stop_tip: a211fe9c2e6fd2e812ee461d1be5f000bd9bd73b
recoveries: [red_after_merge@2026-11-22T18:59:15Z]
inferred_deps: [T-5610]
inferred_why: T-5610: named in its request
review_tree: dfe5c97ab56d
pilot_tip: 39bb9dfdb32254efa154f44b2a592a5bae1b7b95
pilot_code: 3667daf8bcc3
pilot_ok: []
changes_asked: lane-pilot
changes_asked_tree: 178bc2fb6989
pilot_outcome: accepted
pilot_done_for: 2026-11-26T23:11:03Z
pilot_done_tip: fa3533887638938166b239be0e7bdf096b779ad1
builder_returned: 2026-11-26T23:11:03Z
returned_tip: fed38cb5e90e3532aad2b09782d8404a64a814d9
deferred_to: T-6993
deferred_tree: dfe5c97ab56d
reviewed_tip: fa3533887638938166b239be0e7bdf096b779ad1
accepted_tip: fa3533887638938166b239be0e7bdf096b779ad1
accepted_at: 1795734893.2
lane_stop: merged 2026-11-26T23:19:14Z
verified: strong
---
# lane resume's WIP commit refuses files with conflict markers: abort an unfinished merge (or stop with the file list) instead of committing <<<<<<< lines, so a parked lane never carries unparsable code (T-5610's kept branch did)
## Raw request
> lane resume's WIP commit refuses files with conflict markers: abort an unfinished merge (or stop with the file list) instead of committing <<<<<<< lines, so a parked lane never carries unparsable code (T-5610's kept branch did)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] a resume of a lane whose tree has an unfinished merge or marker lines commits no marker line and says which files — verify with `python3 plugin/tests/run.py test_lanes -k resume_markers`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] red test, then the check in lanes.resume's WIP commit
## Resume here
## Docs impact
none: the behaviour is in the `resume` docstring and no doc describes the WIP commit's checks.
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_lanes -k resume_markers 2>&1 | tail -20` → ✗ exit 1 · Ran 2 tests in 8.5s (2 jobs, 16 at a time; slowest: Lanes.test_resume_markers_stop_an_unfinished_merge 1s, Lanes.test_resume_markers_stop_the_wip_commit_and_name_the_files 1s; cpu 5.4 s) / FAILED (2 classes: test_lanes.Lanes.test_resume_markers_stop_an_unfinished_merge, test_lanes.Lanes.test_resume_markers_stop_the_wip_commit_and_name_the_files) [ran] [tree da20d5ef949d] [world c30dcdb9a4] (2026-11-22T15:21:52Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k resume_markers` → exit 0 · Ran 2 tests in 1.4s (2 jobs, 16 at a time; slowest: Lanes.test_resume_markers_stop_the_wip_commit_and_name_the_files 0s, Lanes.test_resume_markers_stop_an_unfinished_merge 0s; cpu 1.4 s) / OK [ran] [tree aadefe52d922] [world c30dcdb9a4] (2026-11-22T15:22:18Z)
- `python3 plugin/tests/run.py test_lanes -k resume_markers` → ✗ exit 1 · Ran 2 tests in 6.0s (2 jobs, 16 at a time; slowest: Lanes.test_resume_markers_stop_an_unfinished_merge 0s, Lanes.test_resume_markers_stop_the_wip_commit_and_name_the_files 0s; cpu 5.0 s) / FAILED (2 classes: test_lanes.Lanes.test_resume_markers_stop_the_wip_commit_and_name_the_files, test_lanes.Lanes.test_resume_markers_stop_an_unfinished_merge) (start tree + this task's tests) [ran] [tree aadefe52d922] [world c30dcdb9a4] (2026-11-22T15:22:27Z)
- `python3 plugin/tests/run.py test_lanes -k resume_markers` → exit 0 · Ran 2 tests in 1.5s (2 jobs, 16 at a time; slowest: Lanes.test_resume_markers_stop_the_wip_commit_and_name_the_files 0s, Lanes.test_resume_markers_stop_an_unfinished_merge 0s; cpu 1.5 s) / OK [ran] [tree aadefe52d922] [world c30dcdb9a4] (2026-11-22T15:22:27Z)
- (audit intent) `builder: test_lanes -k resume_markers 2 OK (task prove red then green), test_lanes -k resume 18 OK, test_left_out test_docs 130 OK, EnvClassified OK` → pass: lane resume stops before its WIP commit when the tree has an unmerged path or a file with both <<<<<<< and >>>>>>> lines, naming the files; nothing committed or removed [tree aadefe52d922] (2026-11-22T15:23:36Z)
- (audit adversary) `read _conflicted before git add -A` → pass: git add -A would mark unmerged paths resolved; the check runs first; symlinks skipped, 2 MB read cap [tree aadefe52d922] (2026-11-22T15:23:36Z)
- (audit edge) `checked a bare ======= underline, an unfinished real merge` → pass: underline still commits; UU merge refused with the branch tip unchanged [tree aadefe52d922] (2026-11-22T15:23:37Z)
- (audit operator) `checked cost` → pass: one git diff and a bounded read of changed files per resume [tree aadefe52d922] (2026-11-22T15:23:37Z)
- (audit maintainer) `read resume()` → pass: refusal over abort keeps a half-done resolution [tree aadefe52d922] (2026-11-22T15:23:37Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k resume_markers` → ✗ exit 1 · run.py: no test matches test_lanes with -k resume_markers [ran] [world c30dcdb9a4] (2026-11-26T22:47:33Z)
- `prlimit --data=6000000000 timeout 900 python3 plugin/tests/run.py test_lanes -k resume_markers` → ✗ exit 1 · Ran 9 tests in 14.5s (9 jobs, 16 at a time; slowest: Lanes.test_resume_markers_let_a_lone_marker_line_through 1s, Lanes.test_resume_markers_name_a_fil … arkers_never_follow_a_link 1s; cpu 9.9 s) / FAILED (6 classes: test_lanes.Lanes.test_resume_markers_stop_before_the_wip_commit_and_name_the_files, test_lanes.Lanes.test_resume_markers_name_a_file_whose_name_git_quotes, test_lanes.Lanes.test_resume_markers_refuse_markers_the_lane_already_committed, test_lanes.Lanes.test_resume_markers_skip_a_blob_over_the_cap, test_lanes.Lanes.test_resume_markers_refuse_an_unfinished_merge_and_name_it, +1 more) (start tree + this task's tests) [ran] [tree eaa67c34f347] [world c30dcdb9a4] (2026-11-26T23:10:43Z)
- `prlimit --data=6000000000 timeout 900 python3 plugin/tests/run.py test_lanes -k resume_markers` → exit 0 · Ran 9 tests in 5.7s (9 jobs, 16 at a time; slowest: Lanes.test_resume_markers_let_a_lone_marker_line_through 1s, Lanes.test_resume_markers_never_follow_a_link 1s, Lanes.test_resume_markers_force_with_a_reason_parks_them 1s; cpu 4.9 s) / OK [ran] [tree eaa67c34f347] [world c30dcdb9a4] (2026-11-26T23:10:43Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree eaa67c34f347] (2026-11-26T23:12:53Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree dfe5c97ab56d] (2026-11-26T23:14:50Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree dfe5c97ab56d] (2026-11-26T23:14:50Z)
- (audit adversary) `fm audit run (findings deferred to T-6993)` → ok [tree dfe5c97ab56d] (2026-11-26T23:14:50Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k resume_markers` → exit 0 · Ran 12 tests in 4.1s (12 jobs, 16 at a time; slowest: Lanes.test_resume_markers_let_a_lone_marker_line_through 2s, Lanes.test_resume_markers_force_with_a_reason_parks_them 2s, Lanes.test_resume_markers_never_follow_a_link 2s; cpu 9.4 s) / OK [ran] [tree 1d340c368a7e] [world c30dcdb9a4] (2026-11-26T23:20:20Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip fa3533887)` → as recorded before the merge, after lane tip fa3533887 [tree 1d340c368a7e] (2026-11-26T23:20:20Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip fa3533887)` → as recorded before the merge, after lane tip fa3533887 [tree 1d340c368a7e] (2026-11-26T23:20:20Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip fa3533887)` → as recorded before the merge, after lane tip fa3533887 [tree 1d340c368a7e] (2026-11-26T23:20:20Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip fa3533887)` → as recorded before the merge, after lane tip fa3533887 [tree 1d340c368a7e] (2026-11-26T23:20:20Z)
## Log
- 2026-11-22T15:18:23Z created
- 2026-11-22T15:19:10Z set priority=urgent
- 2026-11-22T15:19:13Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5865.builder.md
- 2026-11-22T15:19:33Z focused
- 2026-11-22T15:19:33Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-22T15:23:00Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-22T16:05:31Z left out of a merge train: its merge turns the repo-shape classes red (test_fast_equiv.Passthrough)
- 2026-11-22T16:05:33Z land: parked: its merge turns the repo-shape classes red (test_fast_equiv.Passthrough)
- 2026-11-22T18:59:15Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-a126c147e47bc3055 removed, work kept on worktree-agent-a126c147e47bc3055 — recovery 1 of 2: red after merge
- 2026-11-22T18:59:16Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5865.builder.md
- 2026-11-26T22:47:39Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5865.builder.md
- 2026-11-26T22:50:06Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-a16c7b2a6c7b3fe30: its start point is now this checkout's (was 66ec37838); work done in the other is not in this diff
- 2026-11-26T22:50:06Z focused
- 2026-11-26T22:50:13Z focused
- 2026-11-26T22:56:51Z lane pilot: changes needed: intent, adversary, edge after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-26T23:04:57Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-a16c7b2a6c7b3fe30 removed, work kept on worktree-agent-a16c7b2a6c7b3fe30
- 2026-11-26T23:05:07Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5865.builder.md
- 2026-11-26T23:05:34Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-a22d8029e588de31b: its start point is now this checkout's (was d3e8267c9); work done in the other is not in this diff
- 2026-11-26T23:05:34Z focused
- 2026-11-26T23:05:42Z focused
- 2026-11-26T23:19:14Z merged worktree-agent-a22d8029e588de31b in merge train
- 2026-11-26T23:20:28Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-26T23:20:33Z done
- 2026-11-26T23:20:33Z land: close commit pending
- 2026-11-26T23:20:46Z committed 5bda9d038 (1 file)
- 2026-11-26T23:20:46Z land: close committed
- 2026-11-26T23:20:47Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a22d8029e588de31b
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4349 [FEATURE M, planned, 4 steps] FEATURE: sampo lane sync ID [--onto BRANCH]: a finished lane that conflicts with main…
- T-5472 [FIX M, done, 3 steps] MASTER.md and docs/map merge with a key-aware driver: a line the lane left as its base had it never comes back when trunk changed or moved …
- research T-2354-review: Verdict: changes needed.** I could not run anything (read-only), so these are from reading the code. [stale: plugin/lib/fmlanes.py, plugin/tests/…
- decision 2026-11-13: T-4491 (two lane checks at once by default) is held out of the trains: on 2026-11-12 two concurrent checks under the 8-core cap each ran past their …
- similar past tasks were M: consider --tier M
## Close fields
CHANGELOG: `fm lane resume` now stops before its WIP commit, naming the files, when the lane tree has an unfinished merge or conflict-marker lines, so a parked lane never carries unparsable code (T-5865).
TITLE: lane resume refuses a WIP commit with conflict markers (T-5865)
LESSON: An auto-commit of a work tree must check for unmerged paths and marker lines before `git add -A`, which silently marks conflicts resolved.
NUMBERS: none: a guard on an existing path, with no measured quantity.
DOCS: none: the behaviour is in the `resume` docstring and no doc describes the WIP commit's checks.
WHY-NOT-CAUGHT: none: no test ever resumed a lane with a conflicted or marker-laden tree.
## Measurements
none: a guard on an existing path, with no measured quantity.
## Why not caught
none: no test ever resumed a lane with a conflicted or marker-laden tree.
## Lessons
- An auto-commit of a work tree must check for unmerged paths and marker lines before `git add -A`, which silently marks conflicts resolved.
## Files touched
- plugin/tests/test_lanes.py
- plugin/lib/sampo/lanes.py
