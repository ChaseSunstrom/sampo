---
id: T-6063
type: PERFORMANCE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-23T00:45:38Z
updated: 2026-11-23T02:29:54Z
asked: verbatim
builder_model: sonnet
base: 28428a1b28764cefe5a3ecad686108375846e7c7
base_tree: e0c418a4c1e694f28ef8f170d79c6fca390d3d4a
predict_minutes: 33
predict_attempts: 1
plan0_at: 2026-11-23T00:55:46Z
plan0_scope: []
pilot_for: 2026-11-23T02:03:45Z
review_tree: 68a1a1a9cf48
pilot_tip: 20d5a43a055ceb2a8fdcf16e83d83d61d7d5d463
pilot_done_for: 2026-11-23T02:03:45Z
pilot_done_tip: 20d5a43a055ceb2a8fdcf16e83d83d61d7d5d463
pilot_outcome: changes
reviewed_tip: 20d5a43a055ceb2a8fdcf16e83d83d61d7d5d463
ptier: risky
ptier_why: sensitive: plugin/tests/test_session_fixes.py
accepted_tip: 20d5a43a055ceb2a8fdcf16e83d83d61d7d5d463
accepted_at: 1795399433.1
lane_stop: merged 2026-11-23T02:29:12Z
lane_stop_tip: ffe421d6ddba3a1672cd8ffbc075be0aede9b64a
builder_returned: 2026-11-23T02:03:45Z
verified: strong
unproven: [docs, perf-typed]
---
# Close already-true tasks at intake: before a brief is written, each criterion's verify…
## Raw request
> PERF: Close already-true tasks at intake: before a brief is written, each criterion's verify runs on trunk HEAD; all green closes the task with zero builder tokens (with the run as evidence), a mix briefs only the red criteria
> CONTEXT: the user's goal (2026-11-22): "not just cost saving for you, but all subagents, etc. 10x cheaper than native claude code, as the goal"; measured: exam s8-049 Sampo $1.83 vs plain Claude Code $0.93 per solved task (~2x MORE); per landed lane lead 465k, builder 778k, reviewer 293k tokens
> CONTEXT: a builder subagent alone is roughly a native Claude Code session doing the task, so 10x cheaper than native means Claude tokens per task must fall ~20x from today: work moves off Claude (local models, scripts) and every Claude call carries far less context
> CONTEXT: no Claude-model exam or bench runs; measure from real lane telemetry; every feature works in Claude Code and headless/local runs
> DONE-WHEN: a task whose criteria all pass on HEAD closes at brief time with no builder launched and its evidence recorded; a mixed task's brief lists only the red criteria
## Interpretation
Several tasks today were already true on trunk and still paid for a plan, a brief and a builder. Reading 1 (chosen): sampo lane brief runs each criterion's verify on trunk HEAD before writing the brief (using the run cache, bounded time); all criteria green closes the task with zero builder tokens and the runs as evidence; a mix writes a brief that lists only the red criteria; a verify that ran zero tests, or a -k filter that matched nothing, is red, never green. Reading 2: run the check at intake; ruled out, most criteria verifies name tests the builder hasn't written yet, so intake is too early to matter and brief time is when the builder is about to be paid.
## Assumptions (confidence)
## Acceptance criteria
- [x] sampo lane brief on a task whose criteria all pass on HEAD closes it with the runs as evidence and launches nothing; a mixed task's brief lists only the red criteria; a verify that ran zero tests or matched no test is red; a timeout is red — verify with `python3 plugin/tests/run.py test_lane_brief -k AlreadyTrue`
## Non-goals
## Approach (options → choice → why)
1) Use what exists: the criteria 'text :: cmd' parse, sampo task prove's run of a verify on a tree, the run cache (runcover) so a green class isn't rerun, and sampo task finish's evidence path for the close. fails if: a verify is slow or flaky: cap each at the cache's budget and treat a timeout as red. 2) A model judges whether the task is done. fails if: costs a call per brief and guesses. 3) Do less: warn only. fails if: briefs still go out (today). Choice 1 (85%).
## Risks and rollback
## Execution prompt
## Steps
1. [x] test-first: AlreadyTrue (all green closes, mixed lists red only, zero tests red, no-match -k red, timeout red), red on trunk
2. [x] brief-time verify on HEAD through the run cache, the close with evidence, the red-only brief
## Resume here
<!-- auto -->
- 2026-11-23T01:20:56Z steps 2/2 done
- git: worktree-agent-a029801c8ed9d126e; 2 uncommitted: plugin/lib/sampo/lanes.py, plugin/tests/test_lane_brief.py
- touched since last checkpoint: plugin/tests/test_lane_brief.py, plugin/lib/sampo/lanes.py
## Docs impact
none: the --no-verify flag is in the lane parser help; no doc lists lane brief flags
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_lane_brief -k AlreadyTrue 2>&1 | tail -40` → ✗ exit 1 · Ran 6 tests in 8.2s (1 jobs, 16 at a time; slowest: AlreadyTrue 2s; cpu 5.6 s) / FAILED (1 classes: test_lane_brief.AlreadyTrue) [ran] [tree 9253f5051ba2] [world c30dcdb9a4] (2026-11-23T00:59:58Z)
- (step 1) `python3 plugin/tests/run.py test_lane_brief -k AlreadyTrue` → red as expected (exit 1) · Ran 6 tests in 4.3s (1 jobs, 16 at a time; slowest: AlreadyTrue 1s; cpu 2.2 s) / FAILED (1 classes: test_lane_brief.AlreadyTrue) [ran] [tree 9253f5051ba2] [world c30dcdb9a4] (2026-11-23T01:00:05Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_brief -k AlreadyTrue 2>&1 | tail -40` → ✗ exit 1 · Ran 6 tests in 10.5s (1 jobs, 16 at a time; slowest: AlreadyTrue 4s; cpu 3.4 s) / FAILED (1 classes: test_lane_brief.AlreadyTrue) [ran] [tree 171de00f0e87] [world c30dcdb9a4] (2026-11-23T01:01:47Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_brief -k AlreadyTrue 2>&1 | tail -25` → exit 0 · Ran 6 tests in 5.1s (1 jobs, 16 at a time; slowest: AlreadyTrue 4s; cpu 2.8 s) / OK [ran] [tree e64df03e1b20] [world c30dcdb9a4] (2026-11-23T01:02:02Z)
- (step 2) `python3 plugin/tests/run.py test_lane_brief -k AlreadyTrue 2>&1 | tail -25` → exit 0 · Ran 6 tests in 5.1s (1 jobs, 16 at a time; slowest: AlreadyTrue 4s; cpu 2.8 s) / OK [ran] [tree e64df03e1b20] [world c30dcdb9a4] (2026-11-23T01:02:02Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_brief -k AlreadyTrue 2>&1 | tail -20` → exit 0 · Ran 9 tests in 6.9s (1 jobs, 16 at a time; slowest: AlreadyTrue 5s; cpu 4.3 s) / OK [ran] [tree 1790c08735a0] [world c30dcdb9a4] (2026-11-23T01:02:34Z)
- (step 2) `python3 plugin/tests/run.py test_lane_brief -k AlreadyTrue` → exit 0 · Ran 9 tests in 4.8s (9 jobs, 16 at a time; slowest: AlreadyTrue.test_a_timeout_is_red 1s, AlreadyTrue.test_an_m_task_all_green_closes_too 1s, AlreadyTrue.test_brief_ready_closes_the_true_one_and_briefs_the_other 1s; cpu 5.3 s) / OK [ran] [tree 67f00fb3d10c] [world c30dcdb9a4] (2026-11-23T01:08:39Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_brief -k AlreadyTrue 2>&1 | tail -60` → ✗ exit 1 · Ran 23 tests in 15.6s (20 jobs, 16 at a time; slowest: AlreadyTrue.test_the_ready_sweep_stops_checking_when_its_total_is_spent_and_says_which_tasks_were_not_checked 2s, AlreadyTrue.test_a_timeout_is_red 1s, AlreadyTrue.test_a_vacuous_verify_never_closes_a_task 1s; cpu 11.5 s; waited 12 s of 16 s wall for a slot (74%), 89 s summed over jobs) / FAILED (2 classes: test_lane_brief.AlreadyTrue.test_a_race_is_never_closed_as_already_true, test_lane_brief.AlreadyTrue.test_a_vacuous_verify_never_closes_a_task) [ran] [tree 245f8ec21bf6] [world c30dcdb9a4] (2026-11-23T01:22:26Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_brief -k AlreadyTrue 2>&1 | tail -40` → ✗ exit 1 · Ran 20 tests in 11.4s (20 jobs, 16 at a time; slowest: AlreadyTrue.test_the_ready_sweep_stops_checking_when_its_total_is_spent_and_says_which_tasks_were_not_checked 2s, AlreadyTrue.test_a_timeout_is_red 1s, AlreadyTrue.test_a_vacuous_verify_never_closes_a_task 1s; cpu 11.4 s; waited 8 s of 11 s wall for a slot (72%), 65 s summed over jobs) / FAILED (1 classes: test_lane_brief.AlreadyTrue.test_a_race_is_never_closed_as_already_true) [ran] [tree 5c00060da2b8] [world c30dcdb9a4] (2026-11-23T01:22:44Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_brief -k AlreadyTrue 2>&1 | tail -30` → exit 0 · Ran 20 tests in 15.0s (20 jobs, 16 at a time; slowest: AlreadyTrue.test_the_ready_sweep_stops_checking_when_its_total_is_spent_and_says_which_tasks_were_not_checked 1s, AlreadyTrue.test_a_timeout_is_red 1s, AlreadyTrue.test_a_vacuous_verify_never_closes_a_task 1s; cpu 11.4 s; waited 13 s of 15 s wall for a slot (87%), 103 s summed over jobs) / OK [ran] [tree 62860aa95f7d] [world c30dcdb9a4] (2026-11-23T01:23:09Z)
- (step 2) `python3 plugin/tests/run.py test_lane_brief -k AlreadyTrue` → exit 0 · Ran 20 tests in 13.1s (20 jobs, 16 at a time; slowest: AlreadyTrue.test_the_ready_sweep_stops_checking_when_its_total_is_spent_and_says_which_tasks_were_not_checked 1s, AlreadyTrue.test_a_timeout_is_red 1s, AlreadyTrue.test_a_vacuous_verify_never_closes_a_task 1s; cpu 11.3 s; waited 11 s of 13 s wall for a slot (87%), 87 s summed over jobs) / OK [ran] [tree 0c4930fb5fbe] [world c30dcdb9a4] (2026-11-23T01:27:57Z)
- (audit intent) `pilot 5-lens review, one fix round: verifies run on a clean HEAD checkout, vacuous verifies never close, sweep capped` → ok [tree 0c4930fb5fbe] (2026-11-23T01:34:02Z)
- (audit edge) `20 AlreadyTrue tests incl. vacuous true/grep/echo, a verify that writes a file, the 300 s sweep cap, race and resume; 945 neighbour tests green except a trunk red T-6067 fixes` → ok [tree 0c4930fb5fbe] (2026-11-23T01:34:02Z)
- (audit maintainer) `verify_at_head / close_already_true / brief_ready, docs/map/ops-1.md bullet` → ok [tree 0c4930fb5fbe] (2026-11-23T01:34:02Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_brief -k AlreadyTrue 2>&1 | tail -30` → exit 0 · Ran 23 tests in 11.7s (23 jobs, 16 at a time; slowest: AlreadyTrue.test_the_ready_sweep_stops_checking_when_its_total_is_spent_and_says_which_tasks_were_not_checked 1s, AlreadyTrue.test_a_timeout_is_red 1s, AlreadyTrue.test_a_vacuous_verify_never_closes_a_task 1s; cpu 13.8 s; waited 9 s of 12 s wall for a slot (74%), 81 s summed over jobs) / OK [ran] [tree 01fb0925a42f] [world c30dcdb9a4] (2026-11-23T01:38:12Z)
- (audit intent) `pilot 5-lens review, one fix round, then a merge of foreman/build: already-true check first, the T-6047 size cap reads the reduced brief` → ok [tree 01fb0925a42f] (2026-11-23T01:39:19Z)
- (audit edge) `all-green past the cap closes, mixed that fits after reduction is briefed, mixed still over the cap refused naming --oversize; AlreadyTrue 23, SizeCap 9, test_lane_brief 38 green` → ok [tree 01fb0925a42f] (2026-11-23T01:39:19Z)
- (audit maintainer) `builder_brief check/single flags, one reduced block, docs/map/ops-1.md bullet` → ok [tree 01fb0925a42f] (2026-11-23T01:39:19Z)
- (audit adversary) `test_session_fixes.py arrives only through the merge of foreman/build (T-6020's hunk, adversary-reviewed at its accept); the lane's own verify runs task text under guard_stored in a scratch_tree checkout, never main; a vacuous verify (true/grep/echo, no test run) cannot close a task; the close re-runs the check in main and fails closed` → held [tree 01fb0925a42f] (2026-11-23T01:39:19Z)
- (audit intent) `pilot 5-lens review, one fix round, two merges of foreman/build; ClosureReuse red was a missing LISTED_GIVEN entry for verify_at_head (runs a command the task gave it)` → ok [tree 68a1a1a9cf48] (2026-11-23T02:03:51Z)
- (audit edge) `ClosureReuse 11 uncached, test_lane_brief 38 (AlreadyTrue, SizeCap), test_run 497 uncached green` → ok [tree 68a1a1a9cf48] (2026-11-23T02:03:51Z)
- (audit maintainer) `the new run_command caller is listed with its reason, no code change` → ok [tree 68a1a1a9cf48] (2026-11-23T02:03:52Z)
- (audit adversary) `test_session_fixes.py only through the trunk merge (T-6020, adversary-reviewed); verify_at_head runs task text under guard_stored in a scratch_tree checkout, never main; vacuous verifies cannot close; the close re-runs in main and fails closed` → held [tree 68a1a1a9cf48] (2026-11-23T02:03:52Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 68a1a1a9cf48] (2026-11-23T02:05:33Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 68a1a1a9cf48] (2026-11-23T02:05:34Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 68a1a1a9cf48] (2026-11-23T02:05:34Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 68a1a1a9cf48] (2026-11-23T02:05:34Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_brief -k AlreadyTrue` → exit 0 · Ran 23 tests in 3.2s (23 jobs, 16 at a time; slowest: AlreadyTrue.test_the_ready_sweep_stops_checking_when_its_total_is_spent_and_says_which_tasks_were_not_checked 2s, AlreadyTrue.test_a_timeout_is_red 2s, AlreadyTrue.test_an_all_green_task_past_the_size_cap_closes_and_is_never_size_checked 1s; cpu 12.8 s) / OK [ran] [tree 504dee0c616d] [world c30dcdb9a4] (2026-11-23T02:29:26Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 20d5a43a0)` → as recorded before the merge, after lane tip 20d5a43a0 [tree 504dee0c616d] (2026-11-23T02:29:26Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 20d5a43a0)` → as recorded before the merge, after lane tip 20d5a43a0 [tree 504dee0c616d] (2026-11-23T02:29:26Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 20d5a43a0)` → as recorded before the merge, after lane tip 20d5a43a0 [tree 504dee0c616d] (2026-11-23T02:29:26Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 20d5a43a0)` → as recorded before the merge, after lane tip 20d5a43a0 [tree 504dee0c616d] (2026-11-23T02:29:26Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 20d5a43a0)` → as recorded before the merge, after lane tip 20d5a43a0 [tree 504dee0c616d] (2026-11-23T02:29:26Z)
## Log
- 2026-11-23T00:45:38Z created
- 2026-11-23T00:55:25Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6063.builder.md
- 2026-11-23T00:55:46Z focused
- 2026-11-23T00:55:46Z predicted from its closes: 33 min, 1 attempt(s)
- 2026-11-23T01:10:24Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, lenses
- 2026-11-23T01:28:10Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-23T01:36:53Z land: parked: conflicts with foreman/build: plugin/lib/sampo/lanes.py, plugin/tests/test_lane_brief.py (not a pure insertion on both sides that compiles with no repeated name)
- 2026-11-23T01:39:07Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-23T01:39:08Z lane pilot: not awaiting a merge (still running, parked, or its last merge failed)
- 2026-11-23T01:59:40Z left out of a merge train: its merge turns the repo-shape classes red (test_run.ClosureReuse)
- 2026-11-23T02:01:22Z land: parked: its merge turns the repo-shape classes red (test_run.ClosureReuse)
- 2026-11-23T02:03:45Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-23T02:29:12Z merged worktree-agent-a029801c8ed9d126e in merge train
- 2026-11-23T02:29:37Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-23T02:29:41Z done
- 2026-11-23T02:29:41Z land: close commit pending
- 2026-11-23T02:29:52Z committed 534ecff83 (1 file)
- 2026-11-23T02:29:53Z land: close committed
- 2026-11-23T02:29:54Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a029801c8ed9d126e
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6062 [PERFORMANCE M, planned, 2 steps] Builder explore/edit split: a cheap explorer (Haiku or local) writes a working-set note…
- T-6065 [CLEAN M, planned, 2 steps] Fold follow-ups into the unlanded parent lane: a review finding or follow-up on a lane…
- T-6060 [FEATURE M, active, 3 steps] Cost meter against native: dollars per landed lane across all roles (lead, builders,…
- decision 2026-11-04: [cites: user steer 2026-11-04: MOON CATALOGUE AT SCALE: grow the Moons catalogue to 10,000 candidate moons, all about what Sampo can do for its user…
## Close fields
CHANGELOG: sampo lane brief runs each criterion's verify on trunk HEAD first: all green closes the task with those runs as evidence and no builder, a mix briefs only the red criteria, and a run that ran zero tests, matched no -k or timed out counts red (T-6063).
TITLE: Brief-time verify closes already-true tasks (T-6063)
LESSON: Check a task's criteria against trunk before spending a builder on them; a run that measured nothing is red, never green.
NUMBERS: none: no corpus measured; the saving is a whole builder lane per already-true task
DOCS: none: the --no-verify flag is in the lane parser help; no doc lists lane brief flags
LENSES: cost: up to 600 s verify per brief x one brief per task x ~100 agents, serial per task, saves a builder lane when all green; error: fails closed, a refused close leaves the task planned with evidence kept; races: tree change during runs makes all red, dirty main skipped; test: AlreadyTrue.test_every_criterion_green_closes_the_task_with_the_runs_as_evidence_and_no_builder; input: verify commands are the task's own, run under guard_stored, no new outside text trusted
## Measurements
none: no corpus measured; the saving is a whole builder lane per already-true task
## Lessons
- Check a task's criteria against trunk before spending a builder on them; a run that measured nothing is red, never green.
## Files touched
- plugin/tests/helpers.py
- plugin/tests/test_lane_brief.py
- plugin/lib/sampo/lanes.py
- plugin/lib/sampo/cli.py
- plugin/tests/run.py
- plugin/lib/sampo/big.py
- docs/map/ops-1.md
- CHANGELOG.md
- docs/map/files-lib-4.md
- docs/map/ops-2.md
- docs/map/ops-5.md
- plugin/data/model-prices.json
- plugin/data/native-reference.json
- plugin/lib/sampo/ambient.py
- plugin/lib/sampo/auditrun.py
- plugin/lib/sampo/core.py
- plugin/lib/sampo/cost.py
- plugin/lib/sampo/gatemap.py
- plugin/lib/sampo/hooks.py
- plugin/lib/sampo/lanepilot.py
- plugin/lib/sampo/live.py
- plugin/lib/sampo/pilotsig.py
- plugin/lib/sampo/release.py
- plugin/lib/sampo/selfcheck.py
- plugin/lib/sampo/selfgate.py
- plugin/lib/sampo/train.py
- plugin/tests/test_audit_run.py
- plugin/tests/test_bench_family.py
- plugin/tests/test_close_fields_tail.py
- plugin/tests/test_close_gates.py
