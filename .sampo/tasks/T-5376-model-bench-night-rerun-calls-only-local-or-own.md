---
id: T-5376
type: SECURITY
tier: S
status: done
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-19T15:49:08Z
updated: 2026-11-22T15:12:09Z
builder_model: sonnet
base: 5d98f2aaf8180c24b3f45abdfcdd82a234ac68c4
base_tree: 13acb7d4a03abc4cf4d1e5f23eae367a45bfbd57
predict_minutes: 6
predict_attempts: 1
plan0_at: 2026-11-19T15:51:05Z
plan0_scope: []
reviewed_tip: c6fe5cc36dbdd13e70269e6c2204333ddbf0cde8
accepted_at: 1795356552.2
lane_stop_tip: 3f2b9f225cf7b79fbaaa68a553fc2b48790339de
recoveries: [merge_conflict@2026-11-21T21:35:30Z, uncommitted@2026-11-22T01:20:32Z]
group: model bench audit fixes
builder_returned: 2026-11-22T14:06:46Z
pilot_for: 2026-11-22T14:06:46Z
lane_stop: merged 2026-11-22T15:10:09Z
ptier: risky
ptier_why: SECURITY
verified: strong
---
# Model bench night rerun calls only local or own model endpoints (T-2886 audit)
## Raw request
> Model bench night rerun calls only local or own model endpoints (T-2886 audit)
## Interpretation
Reading 1 (chosen): bench_night (and so exam models run --night) passes a local_only flag to bench_models, which keeps only decision, embedding and generation profiles whose host is loopback (models.profile_local) or own=True; any other is skipped with a logged skipped row naming the profile and why, and is never called (no task text, no key). A plain exam models run (user-started) is unchanged. Reading 2 (ruled out): filter inside models.configured so every caller loses remote profiles, because the manual bench and routing legitimately use them.
## Assumptions (confidence)
## Acceptance criteria
- [x] bench_night and exam models run --night score only loopback or own=True systemone profiles; a remote non-own profile is skipped with a logged reason and gets no task text or key — verify with `python3 plugin/tests/run.py test_louhi_models test_night`
## Non-goals
## Approach (options → choice → why)
1) use what exists: models.profile_local plus the own flag, applied in bench_models next to the existing sensitive loopback skip (louhi.py ~1237, 1249, 1252) via one helper _bench_allowed(prof, local_only); likely outcome: a few lines, one test. 2) do less: filter only the decision arm; fails if embedding or generation arms still send text to a remote host. 3) filter in night.py only; fails if exam models run --night is run by hand, which bypasses it. Choice 1 (90%): one helper in the one function every arm goes through, switched on by bench_night so the manual run keeps working.
## Risks and rollback
## Execution prompt
## Steps
1. [x] Failing test: a models.json with a remote non-own systemone profile; the night bench never calls it
2. [x] Filter profiles in bench_night (louhi.py ~1215) and the --night path; record skipped ones
## Resume here
<!-- auto -->
- 2026-11-21T21:41:31Z step 1/2: Failing test: a models.json with a remote non-own systemone profile; the night bench never calls it
- git: worktree-agent-a7a94777e10179b49; 2 uncommitted: plugin/lib/sampo/louhi.py, plugin/tests/test_louhi_models.py
- touched since last checkpoint: plugin/tests/test_louhi_models.py, plugin/lib/sampo/louhi.py
## Docs impact
none: no user-facing doc names the night bench's profile selection.
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_louhi_models -k night_bench -k models_json -k manual_bench` → ✗ exit 1 · Ran 3 tests in 3.6s (1 jobs, 8 at a time; slowest: LouhiModels 2s; cpu 2.5 s) / FAILED (1 classes: test_louhi_models.LouhiModels) [ran] [tree 7cea38daa4b9] [world c30dcdb9a4] (2026-11-19T15:52:21Z)
- (step 2) `python3 plugin/tests/run.py test_louhi_models test_night` → ✗ exit 1 · Ran 98 tests in 387.6s (32 jobs, 8 at a time; slowest: LouhiModels 8s, Night.test_a_night_runs_its_jobs_and_the_digest_says_so 6s, Night.test_a_night_records_the_tasks_the_queue_closed_and_the_digest_says_so 4s; cpu 43.5 s; waited 371 s of 388 s wall for a slot (96%), 2647 s summed over jobs; left free slots to others: a priority run 2 s of 388 s wall); 9 more green in the cache / FAILED (1 classes: test_louhi_models.LouhiModels) [ran] [tree ad273a20e47f] [world c30dcdb9a4] (2026-11-19T15:59:13Z)
- (step 2) `python3 plugin/tests/run.py test_louhi_models` → exit 0 · Ran 34 tests in 18.2s (13 jobs, 8 at a time; slowest: ModelBenchVisible 1s, LouhiModels.test_backends_run_grouped_by_endpoint_the_served_model_first 1s, LouhiModels.test_cap_leaves_rows_out_and_show_says_how_many 1s; cpu 14.5 s; waited 10 s of 18 s wall for a slot (54%), 57 s summed over jobs); 4 more green in the cache / OK [ran] [tree b57007466065] [world c30dcdb9a4] (2026-11-19T15:59:34Z)
- (ac 1) `python3 plugin/tests/run.py test_louhi_models test_night` → exit 0 · Ran 32 tests in 30.8s (12 jobs, 8 at a time; slowest: NightTimers 5s, NightInstall 4s, NightTick 3s; cpu 17.5 s; waited 16 s of 31 s wall for a slot (53%), 69 s summed over jobs); 75 more green in the cache / OK [ran] [tree b57007466065] [world c30dcdb9a4] (2026-11-19T16:04:37Z)
- (step 2) `python3 plugin/tests/run.py test_louhi_models` → exit 0 · Ran 14 tests in 13.6s (12 jobs, 8 at a time; slowest: LouhiModels.test_retrieval_rows_vote_from_the_nearest_train_requests_and_abstain_when_split 1s, LouhiModels.test_backends_run_grouped_by_endpoint_the_served_model_first 1s, LouhiModels.test_a_failing_backend_counts_errors_and_a_second_run_appends_a_new_run 1s; cpu 11.6 s; waited 7 s of 14 s wall for a slot (55%), 33 s summed over jobs); 24 more green in the cache / OK [ran] [tree f96c1f50cb5e] [world c30dcdb9a4] (2026-11-19T16:06:50Z)
- (audit adversary) `patch-id of the lane's own diff before and after merging trunk (git patch-id --stable)` → met: trunk merged clean and the lane's own patch is unchanged (bdb759058fffe5e0688399bab75612b95efbb0a2); its earlier fm-reviewer lenses stand [tree 630eb718b77d] (2026-11-19T16:46:58Z)
- (step 1) `python3 plugin/tests/run.py test_louhi_models -k night_bench -k exam_models_run_night -k manual_bench_still` → ✗ exit 1 · Ran 4 tests in 59.4s (4 jobs, 16 at a time; slowest: LouhiModels.test_the_night_bench_asks_only_loopback_or_own_profiles_and_logs_a_skipped_row_for_ea … te_profile 2s; cpu 8.6 s; waited 41 s of 59 s wall for a slot (69%), 53 s summed over jobs) / FAILED (3 classes: test_louhi_models.LouhiModels.test_exam_models_run_night_reads_models_json_and_skips_the_remote_profile, test_louhi_models.LouhiModels.test_the_night_bench_reads_models_json_and_never_calls_its_remote_profile, test_louhi_models.LouhiModels.test_the_night_bench_asks_only_loopback_or_own_profiles_and_logs_a_skipped_row_for_each_other) [ran] [tree 96f25a2e2c08] [world c30dcdb9a4] (2026-11-21T21:40:37Z)
- (step 2) `python3 plugin/tests/run.py test_louhi_models -k night_bench -k exam_models_run_night -k manual_bench_still` → exit 0 · Ran 4 tests in 10.9s (4 jobs, 16 at a time; slowest: LouhiModels.test_exam_models_run_night_reads_models_json_and_skips_the_remote_profile 2s, LouhiModels.test_the_night_bench_reads_models_json_and_never_calls_its_remote_profile 2s, LouhiModels.test_a_manual_bench_still_asks_a_remote_profile 2s; cpu 4.8 s; waited 6 s of 11 s wall for a slot (55%), 12 s summed over jobs) / OK [ran] [tree f708f908ce5c] [world c30dcdb9a4] (2026-11-21T21:41:28Z)
- (ac 1) `python3 plugin/tests/run.py test_louhi_models test_night` → ✗ exit 1 · Ran 139 tests in 29.6s (64 jobs, 16 at a time; slowest: Night.test_a_night_runs_its_jobs_and_the_digest_says_so 11s, Night.test_a_night_records_the_tasks_the_queue_closed_and_the_digest_says_so 9s, BenchAudit.test_a_cut_backend_keeps_the_generation_due_and_runs_first_next_night 4s; cpu 97.7 s; waited 11 s of 30 s wall for a slot (38%), 56 s summed over jobs); 2 more green in the cache / FAILED (3 classes: test_night.NightLong, test_night.Stranger, test_night.StrangerGuards) [ran] [tree 59c1698ac47d] [world c30dcdb9a4] (2026-11-22T14:05:03Z)
- (audit intent) `recovery merged the accepted branch (tip 3f2b9f225) onto trunk; test_louhi_models 57 OK; test_night's 3 red classes are trunk's (claude_bench gate, red on trunk 6cf53e3bf too, filed as its own FIX)` → pass: the night bench asks only loopback or own endpoints and logs a named skipped row for each other profile [tree 59c1698ac47d] (2026-11-22T14:09:09Z)
- (audit adversary) `checked a remote non-own profile and the host check` → pass: never called (tested); skipped rows go through trunk's incremental put() [tree 59c1698ac47d] (2026-11-22T14:09:10Z)
- (audit edge) `checked trunk's deadline arg beside local_only` → pass: bench_night passes both; docstring covers T-5377 and T-5376 [tree 59c1698ac47d] (2026-11-22T14:09:10Z)
- (audit operator) `checked calls` → pass: fewer calls (remote profiles skipped) [tree 59c1698ac47d] (2026-11-22T14:09:10Z)
- (audit maintainer) `read _bench_allowed, _bench_split, bench_models, bench_night` → pass: kept trunk's writer, WIP's rows += dropped [tree 59c1698ac47d] (2026-11-22T14:09:10Z)
- (ac 1) `python3 plugin/tests/run.py test_louhi_models test_night` → exit 0 · Ran 143 tests in 57.7s (90 jobs, 16 at a time; slowest: Night.test_a_night_runs_its_jobs_and_the_digest_says_so 7s, Night.test_a_night_records_the_tasks_the_queue_closed_and_the_digest_says_so 7s, BenchAudit.test_decision_and_embedding_rows_record_the_timeout_they_asked_with 5s; cpu 108.3 s; waited 18 s of 58 s wall for a slot (31%), 122 s summed over jobs; left free slots to others: fair share 2 s of 58 s wall) / OK [ran] [tree c2ff5bb88b3f] [world c30dcdb9a4] (2026-11-22T15:11:39Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip c6fe5cc36)` → as recorded before the merge, after lane tip c6fe5cc36 [tree c2ff5bb88b3f] (2026-11-22T15:11:39Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip c6fe5cc36)` → as recorded before the merge, after lane tip c6fe5cc36 [tree c2ff5bb88b3f] (2026-11-22T15:11:39Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip c6fe5cc36)` → as recorded before the merge, after lane tip c6fe5cc36 [tree c2ff5bb88b3f] (2026-11-22T15:11:39Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip c6fe5cc36)` → as recorded before the merge, after lane tip c6fe5cc36 [tree c2ff5bb88b3f] (2026-11-22T15:11:39Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip c6fe5cc36)` → as recorded before the merge, after lane tip c6fe5cc36 [tree c2ff5bb88b3f] (2026-11-22T15:11:39Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip c6fe5cc36)` → as recorded before the merge, after lane tip c6fe5cc36 [tree c2ff5bb88b3f] (2026-11-22T15:11:39Z)
## Log
- 2026-11-19T15:49:08Z created
- 2026-11-19T15:49:25Z criterion 1 verify: `placeholder` → `python3 plugin/tests/run.py test_louhi_models test_night`
- 2026-11-19T15:49:46Z audit finding (fm-reviewer 2026-11-19 on T-2886): bench_models (louhi.py ~1215) takes every models.json kind=systemone profile whatever its base_url; exam models run --night adds no loopback filter; the night gate moonscale._local only checks that some local model exists; so held-out task text and the bearer key can go to a remote or paid endpoint nightly. Keep only loopback or own=True profiles. Coordinate with T-5377 (same file, bench_models/bench_night).
- 2026-11-19T15:50:48Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5376.builder.md
- 2026-11-19T15:51:05Z focused
- 2026-11-19T15:51:05Z predicted from its closes: 6 min, 1 attempt(s)
- 2026-11-19T16:04:49Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-19T16:46:59Z check started on 3f2b9f225 (pid 859392, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-5376.log)
- 2026-11-19T16:57:55Z repo-shape modules green on 3f2b9f225: the check runs the rest without the classes
- 2026-11-19T16:57:55Z check queued: 2 lane check(s) run at once in this project (T-4491); it starts when one ends
- 2026-11-21T06:45:22Z check green on 3f2b9f225 as one of a batch of 2 lanes checked together on b934c5b20 (one run)
- 2026-11-21T19:33:26Z land: parked: conflicts with foreman/build: plugin/lib/sampo/louhi.py
- 2026-11-21T21:35:30Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/wf_8d3a6233-3bf-3 removed, work kept on worktree-wf_8d3a6233-3bf-3 — recovery 1 of 2: merge conflict
- 2026-11-21T21:35:32Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5376.builder.md
- 2026-11-21T21:36:41Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-a7a94777e10179b49: its start point is now this checkout's (was 045b17dea); work done in the other is not in this diff
- 2026-11-21T21:36:41Z focused
- 2026-11-22T01:20:32Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-a7a94777e10179b49 removed, work kept on worktree-agent-a7a94777e10179b49 — recovery 2 of 2: process ended with work uncommitted
- 2026-11-22T08:32:42Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5376.builder.md
- 2026-11-22T14:03:41Z set priority=urgent
- 2026-11-22T14:03:43Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5376.builder.md
- 2026-11-22T14:04:06Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-aae9f824b47f6bf0b: its start point is now this checkout's (was 11a7f66f9); work done in the other is not in this diff
- 2026-11-22T14:04:06Z focused
- 2026-11-22T14:06:46Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-22T15:10:09Z merged worktree-agent-aae9f824b47f6bf0b in merge train
- 2026-11-22T15:11:45Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T15:11:53Z done
- 2026-11-22T15:11:53Z land: close commit pending
- 2026-11-22T15:12:07Z committed 66ec37838 (1 file)
- 2026-11-22T15:12:08Z land: close committed
- 2026-11-22T15:12:09Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-aae9f824b47f6bf0b
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-2894 [FEATURE M, done, 4 steps] Model bench part 2: every held-out closed task's raw request as data (not only shadow rows), option descriptions for every decision (sy…
- research T-4362-review: Verdict:** changes needed. A vacuous repair can pass the gate, and the "once per criterion per run" bound resets on resume. I read the worktree s…
- T-4297 [FEATURE M, done, 4 steps] FEATURE: sampo code's default thinking arm for a local profile is off, after T-4290 and… — lesson: A kept decision needs its evidence's…
- decision 2026-10-31: [costly] Tower filing waits for the user's call on the cold-read rule: Missions 5-8's files and the Mission 3-4 critiques stay unfiled after 4-12 pu…
## Close fields
CHANGELOG: The nightly model bench (and `exam models run --night`) now asks only loopback or own-server profiles, skipping and logging every other one without sending it task text or a key (T-5376).
TITLE: Night model bench calls only local or own endpoints (T-5376)
LESSON: A filter on a security boundary belongs in the one function every arm passes through, switched on by the unattended caller, so a hand-run path keeps working and no arm is missed.
NUMBERS: none: a behaviour guard, nothing measured.
DOCS: none: no user-facing doc names the night bench's profile selection.
WHY-NOT-CAUGHT: none: no test or guard compared the night bench's endpoint list against the loopback/own rule, and T-2886's audit was the first to look.
## Measurements
none: a behaviour guard, nothing measured.
## Why not caught
none: no test or guard compared the night bench's endpoint list against the loopback/own rule, and T-2886's audit was the first to look.
## Lessons
- A filter on a security boundary belongs in the one function every arm passes through, switched on by the unattended caller, so a hand-run path keeps working and no arm is missed.
## Files touched
- plugin/tests/test_louhi_models.py
- plugin/lib/sampo/louhi.py
