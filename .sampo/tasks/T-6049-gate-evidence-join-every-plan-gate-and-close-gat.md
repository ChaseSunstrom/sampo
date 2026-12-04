---
id: T-6049
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-23T00:36:33Z
updated: 2026-11-23T02:30:03Z
asked: verbatim
builder_model: sonnet
base: f3558830f937f4eff39b7291a92469773fe1f021
base_tree: ea413cae415e928588c28bd648ce29eb3385e5aa
predict_minutes: 42
predict_attempts: 1
plan0_at: 2026-11-23T00:45:15Z
plan0_scope: []
base_note: Calibration: this plan states Choice 70% where FEATURE M closes (850) held on the first finish 96% of the time: 26 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
pilot_for: 2026-11-23T01:26:05Z
review_tree: bf5b53365f71
pilot_tip: df1b2f49447891581ac2b19c949b40d756d8159a
pilot_done_for: 2026-11-23T01:26:05Z
pilot_done_tip: df1b2f49447891581ac2b19c949b40d756d8159a
pilot_outcome: changes
builder_returned: 2026-11-23T01:26:05Z
reviewed_tip: df1b2f49447891581ac2b19c949b40d756d8159a
ptier: normal
ptier_why: claimed M; 7 files; 455 changed lines; no linked test for plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, plugin/lib/sampo/gatemap.py, 1 left out
accepted_tip: df1b2f49447891581ac2b19c949b40d756d8159a
accepted_at: 1795397227.7
lane_stop: merged 2026-11-23T01:36:48Z
verified: strong
unproven: [docs]
---
# Gate evidence: join every plan-gate and close-gate refusal and every review finding to…
## Raw request
> FEATURE: Gate evidence: join every plan-gate and close-gate refusal and every review finding to its outcome (did the lane change because of it, did its merge go red later) and print a cry-wolf table per gate, read-only; gates that never change an outcome are named as removal candidates
> CONTEXT: re-architecture brainstorm T-6036 (research brainstorm-2026-11-22-rearch); baseline per landed lane: lead 465k, builder 778k, reviewer 293k tokens; 1.64 review rounds; lead 4,686 turns/24 h at 180k cache read
> CONTEXT: every feature works in Claude Code and in headless/local-model runs; safety guards never weakened
> DONE-WHEN: sampo gates --evidence prints, per gate, refusals, refusals followed by a change, later reds, and a removal-candidate mark, from the ledger
## Interpretation
Sampo's gates (plan gates such as the rival read trigger, close gates, review findings) are kept on faith; nobody knows which refusals ever changed an outcome, and the user wants fewer turns and reviews. Reading 1 (chosen): a read-only report, sampo gates --evidence, joins every gate refusal and review finding in the ledger to what followed (the task changed after it, the merge went red later, or nothing changed and the gate was passed by rewording/override) and prints per gate: refusals, refusals followed by a change, later reds, and a removal-candidate mark under a threshold. Reading 2: start ablating gates on a holdout of lanes now; ruled out until the read-only numbers exist (sample sizes unknown).
## Assumptions (confidence)
## Acceptance criteria
- [x] sampo gates --evidence prints per gate: refusals, refusals followed by a change, later reds, and a removal-candidate mark when changes+reds per refusal fall under the threshold, from the ledger; a gate with no id is listed as unmeasured — verify with `python3 plugin/tests/run.py test_close_gates -k GateEvidence`
## Non-goals
## Approach (options → choice → why)
1) Use what exists: the ledger events (refusals, pilot findings, lane_landed, verify red/revert), outcomes.py joins (panel_join, calibration_rows) and backtest.py's replay style; group by gate id; a change after a refusal = a commit or plan edit on the task within the window before it passed. fails if: refusals are not logged with a gate id: add the id at the refusal sites first (one helper) and report only gates that carry it. 2) A dashboard panel. fails if: no numbers exist yet to show. 3) Do less: count refusals only. fails if: counts say nothing about value. Choice 1 (70%).
## Risks and rollback
## Execution prompt
## Steps
1. [x] test-first: a synthetic ledger with a crying-wolf gate, a useful gate and an unmeasured one; red on trunk; put it in the module that tests sampo gates (grep plugin/tests for cmd_gates) and fix the verify with sampo task ac ID edit 1 --verify if not test_close_gates
2. [x] refusal sites log a gate id through one helper where missing; the join and the report
## Resume here
<!-- auto -->
- 2026-11-23T01:17:14Z steps 2/2 done
- git: worktree-agent-a3cdc94727c0f84f9; 0 uncommitted
## Docs impact
docs/map/ops-5.md (sampo gates --evidence)
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_close_gates -k GateEvidence 2>&1 | tail -30` → exit 0 · Ran 6 tests in 4.6s (1 jobs, 16 at a time; slowest: GateEvidence 0s; cpu 4.2 s) / OK [ran] [tree f29cb07f9225] [world c30dcdb9a4] (2026-11-23T00:47:52Z)
- (step 1) `python3 plugin/tests/run.py test_close_gates -k GateEvidence 2>&1 | tail -30` → exit 0 · Ran 6 tests in 4.6s (1 jobs, 16 at a time; slowest: GateEvidence 0s; cpu 4.2 s) / OK [ran] [tree f29cb07f9225] [world c30dcdb9a4] (2026-11-23T00:47:52Z)
- (step 1) `python3 plugin/tests/run.py test_close_gates -k GateEvidence` → exit 0 · Ran 6 tests in 1.1s (1 jobs, 16 at a time; slowest: GateEvidence 0s; cpu 1.0 s) / OK [ran] [tree 12ff0d700a75] [world c30dcdb9a4] (2026-11-23T00:49:43Z)
- (step 2) `python3 plugin/tests/run.py test_close_gates test_gatemap` → exit 0 · Ran 49 tests in 17.6s (49 jobs, 16 at a time; slowest: PostMergeProof.test_post_merge_proof_is_for_the_exact_names_command_only 8s, PostMergeProof.test_post_merge_red_pending_running_or_reverted_proves_nothing 6s, PostMergeProof.test_a_green_excused_by_unrelated_or_flaky_proves_no_criterion_naming_the_excused_module 5s; cpu 69.5 s; waited 5 s of 18 s wall for a slot (30%), 6 s summed over jobs); 17 more green in the cache / OK [ran] [tree 12ff0d700a75] [world c30dcdb9a4] (2026-11-23T00:50:01Z)
- (ac 1) `python3 plugin/tests/run.py test_close_gates -k GateEvidence` → exit 0 · Ran 6 tests in 1.1s (1 jobs, 16 at a time; slowest: GateEvidence 0s; cpu 0.9 s) / OK [ran] [tree 12ff0d700a75] [world c30dcdb9a4] (2026-11-23T00:50:06Z)
- (ac 1) `python3 plugin/tests/run.py test_close_gates -k GateEvidence 2>&1 | tail -30` → ✗ exit 1 · Ran 10 tests in 7.8s (1 jobs, 16 at a time; slowest: GateEvidence 2s; cpu 2.7 s) / FAILED (1 classes: test_close_gates.GateEvidence) [ran] [tree b2d8bf918fc3] [world c30dcdb9a4] (2026-11-23T01:00:58Z)
- (ac 1) `python3 plugin/tests/run.py test_close_gates -k GateEvidence 2>&1 | grep -v "ResourceWarning\|open(ledger\|before = " | tail -25` → exit 0 · Ran 10 tests in 3.9s (1 jobs, 16 at a time; slowest: GateEvidence 2s; cpu 2.1 s) / OK [ran] [tree fc37c88749db] [world c30dcdb9a4] (2026-11-23T01:01:11Z)
- (ac 1) `python3 plugin/tests/run.py test_close_gates -k GateEvidence` → exit 0 · Ran 10 tests in 2.8s (1 jobs, 16 at a time; slowest: GateEvidence 1s; cpu 2.2 s) / OK [ran] [tree c0a5c8723414] [world c30dcdb9a4] (2026-11-23T01:10:34Z)
- (ac 1) `python3 plugin/tests/run.py test_close_gates -k GateEvidence 2>&1 | tail -25` → ✗ exit 1 · Ran 14 tests in 5.0s (1 jobs, 16 at a time; slowest: GateEvidence 3s; cpu 3.6 s) / FAILED (1 classes: test_close_gates.GateEvidence) [ran] [tree 1ae144f10522] [world c30dcdb9a4] (2026-11-23T01:20:39Z)
- (ac 1) `python3 plugin/tests/run.py test_close_gates -k GateEvidence` → exit 0 · Ran 14 tests in 4.8s (1 jobs, 16 at a time; slowest: GateEvidence 3s; cpu 3.3 s) / OK [ran] [tree bf5b53365f71] [world c30dcdb9a4] (2026-11-23T01:25:53Z)
- (audit intent) `pilot 5-lens review, one fix round: real change event names, reported findings only, bounded read` → ok [tree bf5b53365f71] (2026-11-23T01:27:06Z)
- (audit edge) `six real CLI edits after a refusal read as changed; --days bounded and refused without --evidence; 14 GateEvidence tests green` → ok [tree bf5b53365f71] (2026-11-23T01:27:06Z)
- (audit maintainer) `LoggedRefusal exit code replaces text matching between land and finish` → ok [tree bf5b53365f71] (2026-11-23T01:27:06Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree bf5b53365f71] (2026-11-23T01:28:40Z)
- (ac 1) `python3 plugin/tests/run.py test_close_gates -k GateEvidence` → exit 0 · Ran 14 tests in 6.0s (1 jobs, 16 at a time; slowest: GateEvidence 4s; cpu 3.3 s) / OK [ran] [tree cbcaa1316835] [world c30dcdb9a4] (2026-11-23T01:39:30Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip df1b2f494)` → as recorded before the merge, after lane tip df1b2f494 [tree cbcaa1316835] (2026-11-23T01:39:30Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip df1b2f494)` → as recorded before the merge, after lane tip df1b2f494 [tree cbcaa1316835] (2026-11-23T01:39:30Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip df1b2f494)` → as recorded before the merge, after lane tip df1b2f494 [tree cbcaa1316835] (2026-11-23T01:39:30Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip df1b2f494)` → as recorded before the merge, after lane tip df1b2f494 [tree cbcaa1316835] (2026-11-23T01:39:30Z)
## Log
- 2026-11-23T00:36:33Z created
- 2026-11-23T00:42:53Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6049.builder.md
- 2026-11-23T00:45:15Z focused
- 2026-11-23T00:45:15Z predicted from its closes: 42 min, 1 attempt(s)
- 2026-11-23T00:50:17Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, lenses
- 2026-11-23T01:10:49Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-23T01:26:06Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-23T01:36:48Z merged worktree-agent-a3cdc94727c0f84f9 in merge train
- 2026-11-23T01:39:42Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-23T01:39:49Z done
- 2026-11-23T01:39:49Z land: close commit pending
- 2026-11-23T02:30:01Z committed 2f50f140a (1 file)
- 2026-11-23T02:30:02Z land: close committed
- 2026-11-23T02:30:03Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a3cdc94727c0f84f9
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6047 [PERFORMANCE M, active, 2 steps] Sampo lane brief refuses a builder brief over about 8k chars at plan time and prints how…
- research brainstorm-2026-11-22-rearch: Request (verbatim): "run a brainstorm on how we can improve speed, performance, quality, less turns/reviews, more one shots, and s…
- T-5736 [FEATURE M, planned, 3 steps] `sampo measure cpu-per-lane`: CPU core-minutes per merged lane each day, split by where…
- decision 2026-11-22: [costly] Parked T-5736 at a one-way, ambiguous step: Add the cpu_per_lane measure in measure.py from the run cache, close records, train ledger and …
## Close fields
CHANGELOG: sampo gates --evidence prints per gate the ledger's refusals, those followed by a change, later reds and a removal-candidate mark, and counts refusals with no gate id as unmeasured; close refusals now log their gate id (T-6049).
TITLE: Gate evidence: cry-wolf table per gate from the ledger (T-6049)
LESSON: a gate kept on faith needs its refusals logged with a stable id, or no report can tell which ones ever changed an outcome.
NUMBERS: none: a read-only report; no baseline metric moves
DOCS: docs/map/ops-5.md (sampo gates --evidence)
LENSES: cost: one ledger read per `gates --evidence` call, on demand only, plus one extra ledger line per close refusal, not a model call; error: the report fails closed (no id means unmeasured, no task means unjoined) and the refusal logger swallows its own errors so a refusal reaches the caller unchanged; races: events are joined in ledger order, not by timestamp, so same-second events cannot reorder; test: test_close_gates.GateEvidence.test_a_gate_that_never_changes_an_outcome_is_a_removal_candidate_and_a_useful_one_is_not; input: ledger gate names and lens text are passed through c.plain and cut to 60 or 30 characters, and the close gate id comes from a fixed list.
## Measurements
none: a read-only report; no baseline metric moves
## Lessons
- a gate kept on faith needs its refusals logged with a stable id, or no report can tell which ones ever changed an outcome.
## Files touched
- plugin/tests/test_close_gates.py
- plugin/lib/sampo/core.py
- plugin/lib/sampo/gatemap.py
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/train.py
- docs/map/ops-5.md
- plugin/tests/test_close_fields_tail.py
