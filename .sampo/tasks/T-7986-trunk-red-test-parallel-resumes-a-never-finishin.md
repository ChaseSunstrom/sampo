---
id: T-7986
type: FIX
tier: S
status: done
priority: urgent
scope: [plugin/lib/sampo/serve.py, plugin/tests/test_parallel.py]
depends_on: []
source: user
created: 2026-11-29T10:19:55Z
updated: 2026-11-30T15:23:49Z
asked: derived
builder: 2026-11-29T10:20:49Z
builder_model: local
builder_local: jarvis
lane: ~/.claude/foreman/.claude/worktrees/agent-a76d81300590400e8
lane_branch: worktree-agent-a76d81300590400e8
base: 5512f1aacd9893bfc6c568cca3fd18e8f61ff8a2
base_tree: b25f1d0add472a1cdd2e6bcabd7ed06454846704
predict_minutes: 18
predict_attempts: 1
plan0_at: 2026-11-29T10:21:44Z
plan0_scope: [plugin/lib/sampo/serve.py, plugin/tests/test_parallel.py]
lane_started: 2026-11-29T10:21:55Z
builder_returned: 2026-11-29T10:24:01Z
returned_tip: 67d94a52b5d89e3aeeaf19d61f38c669d1a3c41e
pilot_for: 2026-11-29T10:24:01Z
lane_passed: {"tree": "ab458f058ef0d14a11be9b4f0c24818780f48094", "cmds": ["python3 plugin/tests/run.py test_parallel -k test_a_lane_that_never_finishes_is_resumed_up_to_the_cap_across_runs"]}
review_tree: ab458f058ef0
reviewed_tip: 67d94a52b5d89e3aeeaf19d61f38c669d1a3c41e
ptier: trivial
ptier_why: tests only
accepted_tip: 67d94a52b5d89e3aeeaf19d61f38c669d1a3c41e
accepted_at: 1795947886.1
pilot_tip: 67d94a52b5d89e3aeeaf19d61f38c669d1a3c41e
pilot_inputs: 90541cec2c04e4b9c29480cc9e580f944d9e0cdbf8000b11faf496a206479db9
pilot_code: 0afbd83ae7fc
pilot_ok: [adversary:67d94a52b5d89e3aeeaf19d61f38c669d1a3c41e]
changes_asked: lane-pilot
changes_asked_at: 2026-11-29T10:24:08Z
changes_asked_tree: 9ff6f2aab2ee
pilot_outcome: exception
pilot_reason: changes needed: intent after 1 fix round (the fix session left a git-ignored file (ANDON.md): never committed, but read by the review and the checks); marked changes_asked, not accepted: sampo next names the relay
pilot_done_for: 2026-11-29T10:24:01Z
pilot_done_tip: beb8421917e0f06d508b4642fcd3d6a1131f95c3
pilot_done_at: 2026-11-29T10:25:06Z
pilot_exc_tip: beb8421917e0f06d508b4642fcd3d6a1131f95c3
pilot_exc_tries: 1
pilot_exc_code: 0afbd83ae7fc
pilot_exc_at: 2026-11-29T10:25:06Z
lane_stop: merged 2026-11-29T10:52:25Z
run_kept: ~/.claude/foreman/.claude/worktrees/agent-a76d81300590400e8
resume_why: the lane pilot asked for changes (intent after 1 fix round) and nothing took them up; its builder left uncommitted work in the lane: read git status, keep what is good, finish and commit it; its andon: # ANDON: T-7986 cap: 3 starts (user) vs RESUME_CAP = 3 resumes (T-7797) (decide it with your default, record it with sampo decide, then run sampo lane andon in the lane); the pilot's findings: changes needed: intent after 1 fix round (the fix session left a git-ignored file (ANDON.md): never committed, but read by the review and the checks); marked ch
recoveries: [run_unfinished@2026-11-29T11:43:04Z, run_unfinished@2026-11-29T19:37:19Z]
verified: strong
resume_model: sonnet
---
# Trunk red: test_parallel resumes a never-finishing lane 4 times where the cap is 1 + RECOVERIES_MAX = 3
## Raw request
> Trunk red: test_parallel resumes a never-finishing lane 4 times where the cap is 1 + RECOVERIES_MAX = 3
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] the cap test passes — verify with `python3 plugin/tests/run.py test_parallel -k test_a_lane_that_never_finishes_is_resumed_up_to_the_cap_across_runs`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] red: the test fails on trunk (4 != 3 starts) and already at 3ea8e668a4; find the commit that turned it red
2. [x] fix the cause (an extra resume or a stale test), test-first
## Resume here
## Docs impact
none: not stated by the builder
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_parallel -k test_a_lane_that_never_finishes_is_resumed_up_to_the_cap_across_runs` → ✗ exit 1 · Ran 1 tests in 8.1s (1 jobs, 16 at a time; slowest: Parallel 2s; cpu 7.7 s) / FAILED (1 classes: test_parallel.Parallel) [ran] [world c30dcdb9a4] (2026-11-29T10:20:40Z)
- (ac 1) `python3 plugin/tests/run.py test_parallel -k test_a_lane_that_never_finishes_is_resumed_up_to_the_cap_across_runs` → exit 0 · Ran 1 tests in 3.4s (1 jobs, 16 at a time; slowest: Parallel 2s; cpu 2.8 s) / OK [ran] [tree ab458f058ef0] [world c30dcdb9a4] (2026-11-29T10:22:33Z)
- (step 1) `python3 plugin/tests/run.py test_parallel -k test_a_lane_that_never_finishes_is_resumed_up_to_the_cap_across_runs` → exit 0 · Ran 1 tests in 3.4s (1 jobs, 16 at a time; slowest: Parallel 2s; cpu 2.8 s) / OK [ran] [tree ab458f058ef0] [world c30dcdb9a4] (2026-11-29T10:22:33Z)
- (ac 1) `python3 plugin/tests/run.py test_parallel -k test_a_lane_that_never_finishes_is_resumed_up_to_the_cap_across_runs` → exit 0 · Ran 1 tests in 2.6s (1 jobs, 16 at a time; slowest: Parallel 2s; cpu 2.4 s) / OK [ran] [tree ab458f058ef0d14a11be9b4f0c24818780f48094] [world c30dcdb9a4] (2026-11-29T10:24:06Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree ab458f058ef0] (2026-11-29T10:24:24Z)
- (audit intent) `read the diff and 9bb5b79fef: T-7797 set RESUME_CAP = RECOVERIES_MAX + 1 on purpose; the test still asserted RECOVERIES_MAX` → pass: test-only, asserts lanes.RESUME_CAP; bisect parent 037f932a12 green, culprit red; test_parallel 59 OK [tree ab458f058ef0] (2026-11-29T10:24:43Z)
- (ac 1) `python3 plugin/tests/run.py test_parallel -k test_a_lane_that_never_finishes_is_resumed_up_to_the_cap_across_runs` → exit 0 · Ran 1 tests in 7.7s (1 jobs, 16 at a time; slowest: Parallel 2s; cpu 2.8 s) / OK [ran] [tree c7e278fcd0b8] [world c30dcdb9a4] (2026-11-29T11:58:52Z)
- (step 2) `python3 plugin/tests/run.py test_parallel -k test_a_lane_that_never_finishes_is_resumed_up_to_the_cap_across_runs` → exit 0 · Ran 1 tests in 7.7s (1 jobs, 16 at a time; slowest: Parallel 2s; cpu 2.8 s) / OK [ran] [tree c7e278fcd0b8] [world c30dcdb9a4] (2026-11-29T11:58:52Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 67d94a52b5)` → as recorded before the merge, after lane tip 67d94a52b5 [tree c7e278fcd0b8] (2026-11-29T11:58:52Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 67d94a52b5)` → as recorded before the merge, after lane tip 67d94a52b5 [tree c7e278fcd0b8] (2026-11-29T11:58:52Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 67d94a52b5)` → as recorded before the merge, after lane tip 67d94a52b5 [tree c7e278fcd0b8] (2026-11-29T11:58:52Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 67d94a52b5)` → as recorded before the merge, after lane tip 67d94a52b5 [tree 62ea3939c548] (2026-11-29T12:43:16Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 67d94a52b5)` → as recorded before the merge, after lane tip 67d94a52b5 [tree 62ea3939c548] (2026-11-29T12:43:16Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 67d94a52b5)` → as recorded before the merge, after lane tip 67d94a52b5 [tree 62ea3939c548] (2026-11-29T12:43:16Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 67d94a52b5)` → as recorded before the merge, after lane tip 67d94a52b5 [tree b53573d59e82] (2026-11-29T14:19:07Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 67d94a52b5)` → as recorded before the merge, after lane tip 67d94a52b5 [tree b53573d59e82] (2026-11-29T14:19:07Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 67d94a52b5)` → as recorded before the merge, after lane tip 67d94a52b5 [tree b53573d59e82] (2026-11-29T14:19:07Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 67d94a52b5)` → as recorded before the merge, after lane tip 67d94a52b5 [tree 9f13433706ad] (2026-11-29T15:17:50Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 67d94a52b5)` → as recorded before the merge, after lane tip 67d94a52b5 [tree 9f13433706ad] (2026-11-29T15:17:50Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 67d94a52b5)` → as recorded before the merge, after lane tip 67d94a52b5 [tree 9f13433706ad] (2026-11-29T15:17:50Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 67d94a52b5)` → as recorded before the merge, after lane tip 67d94a52b5 [tree 582e91f6e7ee] (2026-11-29T16:11:34Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 67d94a52b5)` → as recorded before the merge, after lane tip 67d94a52b5 [tree 582e91f6e7ee] (2026-11-29T16:11:34Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 67d94a52b5)` → as recorded before the merge, after lane tip 67d94a52b5 [tree 582e91f6e7ee] (2026-11-29T16:11:34Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 67d94a52b5)` → as recorded before the merge, after lane tip 67d94a52b5 [tree fb23997ea2f7] (2026-11-29T16:46:28Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 67d94a52b5)` → as recorded before the merge, after lane tip 67d94a52b5 [tree fb23997ea2f7] (2026-11-29T16:46:28Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 67d94a52b5)` → as recorded before the merge, after lane tip 67d94a52b5 [tree fb23997ea2f7] (2026-11-29T16:46:28Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 67d94a52b5)` → as recorded before the merge, after lane tip 67d94a52b5 [tree 40dbbca00c5c] (2026-11-29T16:53:32Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 67d94a52b5)` → as recorded before the merge, after lane tip 67d94a52b5 [tree 40dbbca00c5c] (2026-11-29T16:53:32Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 67d94a52b5)` → as recorded before the merge, after lane tip 67d94a52b5 [tree 40dbbca00c5c] (2026-11-29T16:53:32Z)
- `fm prove --infra` → exit 0 · pass     research/formal/run.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree b8765664ac54] [world c30dcdb9a4] (2026-11-30T04:09:22Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 67d94a52b5)` → as recorded before the merge, after lane tip 67d94a52b5 [tree b8765664ac54] (2026-11-30T04:09:22Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 67d94a52b5)` → as recorded before the merge, after lane tip 67d94a52b5 [tree b8765664ac54] (2026-11-30T04:09:22Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 67d94a52b5)` → as recorded before the merge, after lane tip 67d94a52b5 [tree b8765664ac54] (2026-11-30T04:09:22Z)
- `fm prove --infra` → exit 0 · pass     research/formal/run.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree 3b31fdf5f4b6] [world c30dcdb9a4] (2026-11-30T04:21:25Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 67d94a52b5)` → as recorded before the merge, after lane tip 67d94a52b5 [tree 3b31fdf5f4b6] (2026-11-30T04:21:25Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 67d94a52b5)` → as recorded before the merge, after lane tip 67d94a52b5 [tree 3b31fdf5f4b6] (2026-11-30T04:21:25Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 67d94a52b5)` → as recorded before the merge, after lane tip 67d94a52b5 [tree 3b31fdf5f4b6] (2026-11-30T04:21:25Z)
- `fm prove --infra` → exit 0 · pass     research/formal/run.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree 7b16c702f0d4] [world c30dcdb9a4] (2026-11-30T09:05:41Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 67d94a52b5)` → as recorded before the merge, after lane tip 67d94a52b5 [tree 7b16c702f0d4] (2026-11-30T09:05:41Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 67d94a52b5)` → as recorded before the merge, after lane tip 67d94a52b5 [tree 7b16c702f0d4] (2026-11-30T09:05:41Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 67d94a52b5)` → as recorded before the merge, after lane tip 67d94a52b5 [tree 7b16c702f0d4] (2026-11-30T09:05:41Z)
- `fm prove --infra` → exit 0 · pass     research/formal/run.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree b1b152c35d85] [world c30dcdb9a4] (2026-11-30T12:33:47Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 67d94a52b5)` → as recorded before the merge, after lane tip 67d94a52b5 [tree b1b152c35d85] (2026-11-30T12:33:47Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 67d94a52b5)` → as recorded before the merge, after lane tip 67d94a52b5 [tree b1b152c35d85] (2026-11-30T12:33:47Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 67d94a52b5)` → as recorded before the merge, after lane tip 67d94a52b5 [tree b1b152c35d85] (2026-11-30T12:33:47Z)
- `fm prove --infra` → exit 0 · pass     research/formal/run.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree 21ff04e2f54c] [world c30dcdb9a4] (2026-11-30T12:59:32Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 67d94a52b5)` → as recorded before the merge, after lane tip 67d94a52b5 [tree 21ff04e2f54c] (2026-11-30T12:59:32Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 67d94a52b5)` → as recorded before the merge, after lane tip 67d94a52b5 [tree 21ff04e2f54c] (2026-11-30T12:59:32Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 67d94a52b5)` → as recorded before the merge, after lane tip 67d94a52b5 [tree 21ff04e2f54c] (2026-11-30T12:59:32Z)
- `fm prove --infra` → exit 0 · pass     research/formal/run.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree c8313dcc42e3] [world c30dcdb9a4] (2026-11-30T15:01:05Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 67d94a52b5)` → as recorded before the merge, after lane tip 67d94a52b5 [tree c8313dcc42e3] (2026-11-30T15:01:05Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 67d94a52b5)` → as recorded before the merge, after lane tip 67d94a52b5 [tree c8313dcc42e3] (2026-11-30T15:01:05Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 67d94a52b5)` → as recorded before the merge, after lane tip 67d94a52b5 [tree c8313dcc42e3] (2026-11-30T15:01:05Z)
## Log
- 2026-11-29T10:19:55Z created
- 2026-11-29T10:20:49Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-7986.builder.md
- 2026-11-29T10:21:44Z focused
- 2026-11-29T10:21:44Z predicted from its closes: 18 min, 1 attempt(s)
- 2026-11-29T10:21:52Z focused
- 2026-11-29T10:24:36Z set priority=urgent
- 2026-11-29T10:25:06Z lane pilot: changes needed: intent after 1 fix round (the fix session left a git-ignored file (ANDON.md): never committed, but read by the review and the checks); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-29T10:52:25Z merged worktree-agent-a76d81300590400e8 in merge train
- 2026-11-29T11:58:31Z scope: widened by the lane diff reviewed and merged at tip 67d94a52b5 (land)
- 2026-11-29T11:58:59Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-29T11:59:04Z done
- 2026-11-29T11:59:04Z land: close commit pending
- 2026-11-29T12:43:23Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-29T12:43:28Z done
- 2026-11-29T12:43:28Z land: close commit pending
- 2026-11-29T13:18:31Z committed d93d852d3d (1 file)
- 2026-11-29T13:18:32Z land: close committed
- 2026-11-29T14:18:59Z scope: widened by the lane diff reviewed and merged at tip 67d94a52b5 (land)
- 2026-11-29T14:19:14Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-29T14:19:25Z done
- 2026-11-29T14:19:25Z land: close commit pending
- 2026-11-29T14:40:01Z land: close committed
- 2026-11-29T15:17:57Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-29T15:18:04Z done
- 2026-11-29T15:18:04Z land: close commit pending
- 2026-11-29T15:43:12Z land: close committed
- 2026-11-29T16:11:41Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-29T16:11:52Z done
- 2026-11-29T16:11:52Z land: close commit pending
- 2026-11-29T16:25:53Z land: close committed
- 2026-11-29T16:46:35Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-29T16:46:42Z done
- 2026-11-29T16:46:42Z land: close commit pending
- 2026-11-29T16:53:39Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-29T16:53:43Z done
- 2026-11-29T16:53:43Z land: close commit pending
- 2026-11-29T17:17:35Z land: close committed
- 2026-11-30T00:13:29Z land --merged: left active: its lane has uncommitted work (lugin/tests/test_parallel.py): commit it or remove it, nothing is discarded
- 2026-11-30T04:09:31Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-30T04:09:39Z done
- 2026-11-30T04:09:39Z land: close commit pending
- 2026-11-30T04:21:35Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-30T04:21:55Z done
- 2026-11-30T04:21:55Z land: close commit pending
- 2026-11-30T04:22:35Z land: close committed
- 2026-11-30T09:05:55Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-30T09:06:03Z done
- 2026-11-30T09:06:03Z land: close commit pending
- 2026-11-30T09:27:49Z land: close committed
- 2026-11-30T12:33:55Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-30T12:34:05Z done
- 2026-11-30T12:34:05Z land: close commit pending
- 2026-11-30T12:59:40Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-30T12:59:54Z done
- 2026-11-30T12:59:54Z land: close commit pending
- 2026-11-30T13:35:19Z land: close committed
- 2026-11-30T15:01:13Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-30T15:01:21Z done
- 2026-11-30T15:01:21Z land: close commit pending
- 2026-11-30T15:23:49Z land: close committed
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5906 [FIX S, done, 1 steps] Local lanes resume and recover as local runs, not Claude agents, and their trailers carry a real lesson and numbers — lesson: A Mock run st…
- T-6442 [FEATURE M, done, 1 steps] Sampo run resumes a lane it kept with work (worker timeout or stall) once in the same… — lesson: a kept lane must carry its path on the…
- T-7047 [FEATURE M, blocked, 3 steps] Circuit breakers: any pipeline loop that repeats stops itself and files one task — lesson: An unknown tip, a detached HEAD, or a sto…
- decision 2026-11-27: T-3353: commit the foreman/build merge into this lane; keep the 3 test_lanes classes red (RecoverAfterStop, DerivedChangelog, Lanes.test_a_lane_with…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_batch_T6632.py, plugin/tests/test_serve.py
## Measurements
none: not measured by the builder
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Lessons
- none: not stated by the builder
- none: not stated by the builder
- none: not stated by the builder
- none: not stated by the builder
- none: not stated by the builder
- none: not stated by the builder
- none: not stated by the builder
- none: not stated by the builder
- none: not stated by the builder
- none: not stated by the builder
- none: not stated by the builder
- none: not stated by the builder
- none: not stated by the builder
## Files touched
- plugin/tests/test_parallel.py
