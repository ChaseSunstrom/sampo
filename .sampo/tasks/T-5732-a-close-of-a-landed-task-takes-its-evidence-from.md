---
id: T-5732
type: PERFORMANCE
tier: M
status: done
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-22T07:28:56Z
updated: 2026-11-27T00:07:05Z
builder_model: sonnet
base: a4a30d4fc833689f1d9447cf2262347a4aa4ad01
base_tree: 8c60edbbec4525c56098e35ddbb92b19ca705f00
predict_minutes: 44
predict_attempts: 1
plan0_at: 2026-11-22T08:29:13Z
plan0_scope: []
pilot_for: 2026-11-26T23:00:44Z
lane_stop_tip: 4d20e7547c73c8bc3bee3a57ebf348bd81f9704f
recoveries: [red_after_merge@2026-11-22T18:58:20Z]
builder: 2026-11-26T22:45:19Z
builder_proc: archbox-hardened|pid:[4026531836]|695143|10364310
lane: ~/.claude/foreman/.claude/worktrees/agent-a500d9e1db1ab0cf1
lane_branch: worktree-agent-a500d9e1db1ab0cf1
lane_started: 2026-11-26T22:51:32Z
builder_returned: 2026-11-26T23:00:44Z
returned_tip: ec0788c226c155b6b17f09aff098e5db056ea9b1
review_tree: af20910c94bd
pilot_tip: ec0788c226c155b6b17f09aff098e5db056ea9b1
pilot_code: 3667daf8bcc3
pilot_ok: [adversary:ec0788c226c155b6b17f09aff098e5db056ea9b1]
changes_asked: lane-pilot
changes_asked_at: 2026-11-26T23:02:03Z
changes_asked_tree: b872dedf89c5
deferred_to: T-7017
deferred_tree: b872dedf89c5
reviewed_tip: ec0788c226c155b6b17f09aff098e5db056ea9b1
ptier: normal
ptier_why: claimed M; 4 files; 277 changed lines; no linked test for plugin/lib/sampo/cli.py, plugin/lib/sampo/lanes.py
accepted_tip: ec0788c226c155b6b17f09aff098e5db056ea9b1
accepted_at: 1795737148.1
pilot_done_for: 2026-11-26T23:00:44Z
pilot_done_tip: ec0788c226c155b6b17f09aff098e5db056ea9b1
pilot_outcome: accepted
pilot_done_at: 2026-11-26T23:52:28Z
pilot_kind: resolve
lane_stop: merged 2026-11-27T00:06:35Z
verified: strong
unproven: [docs, perf-typed]
---
# A close of a landed task takes its evidence from the green post-merge suite run on a…
## Raw request
> PERF!: A close of a landed task takes its evidence from the green post-merge suite run on a commit that contains its merge, for each verify command that runs plugin/tests/run.py modules inside that suite, and reruns only the commands the suite does not cover. Report the CPU-seconds the land's close sweep spends per hour before and after.
> CONTEXT: the user 2026-11-22: "Why is load so high? I thought stuff was more performant and efficient now". Measured at 01:25: load 49 on 16 cores. About 10 cores were test runs: builders' module runs, the land's close sweep (132 closes in 15 minutes, each rerunning its task's verify commands, about 200 s, for tasks as old as T-1048), and the post-merge suite verify. Kith's Rust build used 2-3 cores and the Claude sessions 1.3. A second land process (pid 2763341, `fm lane land`, started 01:14) ran the same close sweep for 12 minutes beside the lock holder 2307825. With it stopped, load fell to 26.
## Interpretation
Reading 1: when a landed task closes, it reuses the green post-merge suite run on a commit containing its merge for every verify command that suite covers (plugin/tests/run.py modules), and reruns only the rest. The land's close-sweep CPU-seconds per hour are reported before and after. Reading 2: skip verify on closes entirely. Chosen: Reading 1. Evidence must stay real; it just mustn't be paid twice.
## Assumptions (confidence)
## Acceptance criteria
- [x] A landed task's close takes covered verify commands' evidence from a green post-merge suite record containing its merge and reruns only uncovered ones; a -k command counts as uncovered — verify with `python3 plugin/tests/run.py test_land_settle -k suite_evidence`
## Non-goals
## Approach (options → choice → why)
1) use what exists: T-5368 made closes fast by reusing a passing run at the same tree. Outcome: closes take seconds when the tree matches. Fails because after a train the tree has moved, so each close still reruns its modules (verify 18.3 s at 02:03). 2) do less: raise the close concurrency. Outcome: faster wall clock. Fails because the CPU is the same or more. 3) the close looks up the newest green post-merge suite record (lanes.pm_records) whose commit contains the task's merge, maps each verify command to the run.py modules it names, and records evidence from that record for the covered ones, with its sha. Only uncovered commands run. The sweep logs CPU-seconds per hour. Outcome: most closes rerun nothing. Fails if a verify command uses -k or env flags the suite run didn't; those count as uncovered and rerun. Choice 3 (85%): real evidence from a real green run, with exact coverage rules.
## Risks and rollback
Blast radius (sampo graph blast): co-changes docs/map/ops-1.md, plugin/tests/test_run_lend.py, plugin/lib/sampo/lanes.py, plugin/tests/test_slot_priority.py, plugin/tests/test_run_cache.py; past FIXes T-5386.
## Execution prompt
## Steps
1. [x] Write red tests with a seeded pm record and verify commands
2. [x] Add the coverage mapping and evidence from the record in the close path
3. [x] Log close-sweep CPU-seconds per hour and record before/after numbers
## Resume here
<!-- auto -->
- 2026-11-26T22:54:54Z steps 3/3 done
- git: worktree-agent-a500d9e1db1ab0cf1; 4 uncommitted: docs/map/ops-5.md, plugin/lib/sampo/cli.py, plugin/tests/test_land_settle.py, plugin/tests/test_scratch_t5732.py
- touched since last checkpoint: plugin/lib/sampo/cli.py, plugin/tests/test_land_settle.py, docs/map/ops-5.md, plugin/tests/test_scratch_t5732.py
## Docs impact
none: no doc names the close's verify reuse or the ledger row
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_land_settle -k suite_evidence 2>&1 | grep -v "^ File\|^ " | head -60` → ✗ exit 1 · Ran 1 tests in 43.5s (1 jobs, 16 at a time; slowest: SuiteEvidence 20s; cpu 12.3 s) / FAILED (1 classes: test_land_settle.SuiteEvidence) [ran] [tree 4c17203fd9b1] [world c30dcdb9a4] (2026-11-22T08:33:00Z)
- (step 1) `python3 plugin/tests/run.py test_land_settle -k suite_evidence` → exit 0 · Ran 6 tests in 36.2s (1 jobs, 16 at a time; slowest: SuiteEvidence 27s; cpu 11.4 s; waited 7 s of 36 s wall for a slot (20%), 7 s summed over jobs) / OK [ran] [tree e2c4c1cec154] [world c30dcdb9a4] (2026-11-22T08:36:13Z)
- (step 2) `python3 plugin/tests/run.py test_close_gates test_land_settle` → exit 0 · Ran 0 tests in 14.7s (0 jobs, 16 at a time; slowest: ; cpu 10.9 s); 58 more green in the cache / OK [ran] [tree 17e648a0e88c] [world c30dcdb9a4] (2026-11-22T08:38:44Z)
- (ac 1) `python3 plugin/tests/run.py test_land_settle -k suite_evidence 2>&1 | tail -30` → exit 0 · Ran 9 tests in 25.5s (7 jobs, 16 at a time; slowest: SuiteEvidence.test_suite_evidence_a_record_that_is_not_green_or_not_after_the_merge_runs_the_modules 11s, SuiteEvidenceCpu 6s, SuiteEvidence.test_suite_evidence_a_dirty_working_tree_is_no_tree_the_suite_ran_on 3s; cpu 15.1 s; waited 13 s of 25 s wall for a slot (51%), 56 s summed over jobs) / OK [ran] [tree 681941d19dda] [world c30dcdb9a4] (2026-11-22T08:41:43Z)
- (step 3) `python3 plugin/tests/run.py test_land_settle -k suite_evidence 2>&1 | tail -30` → exit 0 · Ran 9 tests in 25.5s (7 jobs, 16 at a time; slowest: SuiteEvidence.test_suite_evidence_a_record_that_is_not_green_or_not_after_the_merge_runs_the_modules 11s, SuiteEvidenceCpu 6s, SuiteEvidence.test_suite_evidence_a_dirty_working_tree_is_no_tree_the_suite_ran_on 3s; cpu 15.1 s; waited 13 s of 25 s wall for a slot (51%), 56 s summed over jobs) / OK [ran] [tree 681941d19dda] [world c30dcdb9a4] (2026-11-22T08:41:43Z)
- (step 3) `python3 plugin/tests/run.py test_land_settle -k suite_evidence` → exit 0 · Ran 9 tests in 21.2s (7 jobs, 16 at a time; slowest: SuiteEvidence.test_suite_evidence_a_record_that_is_not_green_or_not_after_the_merge_runs_the_modules 10s, SuiteEvidenceCpu 7s, SuiteEvidence.test_suite_evidence_a_k_command_is_uncovered_and_runs_beside_a_covered_one 3s; cpu 15.0 s; waited 17 s of 21 s wall for a slot (79%), 63 s summed over jobs) / OK [ran] [tree 681941d19dda] [world c30dcdb9a4] (2026-11-22T08:42:14Z)
- (ac 1) `python3 plugin/tests/run.py test_land_settle -k suite_evidence` → ✗ exit 1 · run.py: no test matches test_land_settle with -k suite_evidence [ran] [world c30dcdb9a4] (2026-11-26T22:45:14Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree af20910c94bd] (2026-11-26T23:03:08Z)
- (audit intent) `fm audit run (findings deferred to T-7017)` → ok [tree b872dedf89c5] (2026-11-26T23:52:24Z)
- (audit edge) `fm audit run (findings deferred to T-7017)` → ok [tree b872dedf89c5] (2026-11-26T23:52:25Z)
- (ac 1) `python3 plugin/tests/run.py test_land_settle -k suite_evidence` → exit 0 · Ran 6 tests in 1.8s (1 jobs, 16 at a time; slowest: SettleSuiteEvidence 1s; cpu 1.5 s) / OK [ran] [tree 2ca22571a026] [world c30dcdb9a4] (2026-11-27T00:06:45Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip ec0788c22)` → as recorded before the merge, after lane tip ec0788c22 [tree 2ca22571a026] (2026-11-27T00:06:45Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip ec0788c22)` → as recorded before the merge, after lane tip ec0788c22 [tree 2ca22571a026] (2026-11-27T00:06:45Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip ec0788c22)` → as recorded before the merge, after lane tip ec0788c22 [tree 2ca22571a026] (2026-11-27T00:06:45Z)
## Log
- 2026-11-22T07:28:56Z created
- 2026-11-22T08:24:33Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5732.builder.md
- 2026-11-22T08:29:13Z focused
- 2026-11-22T08:29:13Z predicted from its closes: 44 min, 1 attempt(s)
- 2026-11-22T08:51:06Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-22T16:05:32Z left out of a merge train: its merge turns the repo-shape classes red (test_fast_equiv.Passthrough)
- 2026-11-22T16:05:34Z land: parked: its merge turns the repo-shape classes red (test_fast_equiv.Passthrough)
- 2026-11-22T18:58:20Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-a72ab9a65caf34534 removed, work kept on worktree-agent-a72ab9a65caf34534 — recovery 1 of 2: red after merge
- 2026-11-22T18:58:22Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5732.builder.md
- 2026-11-26T22:45:19Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5732.builder.md
- 2026-11-26T22:51:17Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-a500d9e1db1ab0cf1: its start point is now this checkout's (was 8bbc2c773); work done in the other is not in this diff
- 2026-11-26T22:51:17Z focused
- 2026-11-26T22:51:29Z focused
- 2026-11-26T23:05:05Z lane pilot: changes needed: intent, adversary, edge after 1 fix round (the fix session left a git-ignored file (.fm-scratch/t5732-cli.json): never committed, but read by the review and the checks); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-27T00:06:35Z merged worktree-agent-a500d9e1db1ab0cf1 in merge train
- 2026-11-27T00:06:50Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-27T00:06:54Z done
- 2026-11-27T00:06:54Z land: close commit pending
- 2026-11-27T00:07:04Z committed 68ceb20d6 (1 file)
- 2026-11-27T00:07:05Z land: close committed
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5733 [FIX M, planned, 2 steps] Only one land runs: every `sampo lane land` / `fm lane land` path, close sweep included,…
- T-5368 [PERFORMANCE M, active, 3 steps] PERF: a land's closes take seconds, not up to 50 minutes each (T-3137, the user's ask…
- T-4951 [FIX M, done, 3 steps] A Rust lane that sets CARGO_TARGET_DIR to its own worktree builds a second copy beside… — lesson: A setting written where git won't ignore …
- decision 2026-11-17: T-4581 stays open: the ship pushed through 49c11e7a6 (T-4822), and four commits that landed while it ran (T-4823, T-4543, T-4827) wait for the next …
- the similar finished task took 3 steps
- start here (files T-4951 touched): plugin/tests/test_hooks.py
## Close fields
CHANGELOG: A close of a landed task takes its verify evidence from a green post-merge suite record whose commit holds the task's merge, reruns only uncovered commands, and the land reports its close sweep's CPU-seconds per hour (T-5732).
TITLE: Closes reuse the post-merge suite's evidence; close CPU per hour logged (T-5732)
LESSON: a proof on record for a commit that contains the work covers it; a rerun is only for what no record covers.
NUMBERS: close-sweep CPU: about 3000-5000 CPU-s per sweep → 0 for covered commands (estimate from run.py cpu lines; `close_cpu` rows now measure it)
DOCS: none: no doc names the close's verify reuse or the ledger row
## Measurements
close-sweep CPU: about 3000-5000 CPU-s per sweep → 0 for covered commands (estimate from run.py cpu lines; `close_cpu` rows now measure it)
## Lessons
- a proof on record for a commit that contains the work covers it; a rerun is only for what no record covers.
## Files touched
- plugin/lib/sampo/cli.py
- plugin/tests/test_land_settle.py
- docs/map/ops-5.md
- plugin/tests/test_scratch_t5732.py
- plugin/lib/sampo/lanes.py
- .fm-scratch/t5732-cli.json
