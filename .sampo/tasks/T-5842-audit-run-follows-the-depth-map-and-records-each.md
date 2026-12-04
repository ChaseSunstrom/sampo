---
id: T-5842
type: FEATURE
tier: M
status: done
priority: urgent
scope: [plugin/lib/sampo/auditrun.py, plugin/lib/sampo/ideas.py, plugin/tests/test_audit_run.py, docs/map/]
depends_on: [T-5841]
source: user
created: 2026-11-22T11:56:19Z
updated: 2026-11-22T20:00:31Z
asked: derived
builder_model: haiku
base: e43bde7865840d98cc78516faf7bb420f8064b6e
base_tree: fec5fd02c4f6fce23214f073c1a292c41371017c
predict_minutes: 58
predict_attempts: 1
plan0_at: 2026-11-22T12:36:10Z
plan0_scope: [plugin/lib/sampo/auditrun.py, plugin/lib/sampo/ideas.py, plugin/tests/test_audit_run.py, docs/map/]
builder_returned: 2026-11-22T12:40:23Z
pilot_for: 2026-11-22T12:40:23Z
reviewed_tip: d4b88c3c8d0cbaac9e0edefb1ad6f4e8272f0246
accepted_at: 1795355459.7
lane_stop_tip: cf1834ea16ba65e61ac57bc869b5777dc2c35a78
recoveries: [merge_conflict@2026-11-22T13:36:49Z]
lane_stop: merged 2026-11-22T14:22:33Z
ptier: risky
ptier_why: sensitive: exec(
verified: strong
unproven: [docs]
---
# audit run follows the depth map and records each lens's review tokens (part 2 of T-5767)
## Raw request
> audit run follows the depth map and records each lens's review tokens (part 2 of T-5767)
## Interpretation
Reading 1: auditrun.run asks lanes.review_depth for its lenses and model when the caller gave neither, passes a usage list to ideas.run_children to get each lens reviewer's tokens, and logs one review_cost event per run; the lane pilot, which runs audit run, then gets the depth map by not passing --lens or --model. Reading 2: record review cost in the SubagentStop hook from reviewer transcripts. Chosen: Reading 1, because the headless path (audit run, the pilot) is where depth is applied, the hook only sees Agent-tool reviewers which budget.record already counts by type, and per-run events keyed by task are what measure review-cost sums.
## Assumptions (confidence)
- claude -p --output-format json returns usage {input_tokens, output_tokens, cache_read_input_tokens, cache_creation_input_tokens} and total_cost_usd, as ideas._cache_tokens and budget.result already read (85%)
- Decided, not assumed: this task changes only audit run's defaults; the lane pilot (T-5706, not on trunk) is out of scope, and whatever it passes still wins because an explicit --lens or --model overrides the map (criterion 1), so the pilot keeps working either way; aligning its own tier-to-model choice is a follow-up in that module (85%)
- run_children is the only path that spawns the lens reviewers (auditrun.py:76), and an optional usage=None parameter leaves the other callers unchanged (90%)
- A timed-out reviewer has unknown cost: its usage entry is None and the event sums the known ones (80%)
## Acceptance criteria
- [x] sampo audit run with no --lens and no --model runs the depth map's lenses on the depth map's model for the task, an explicit --lens or --model still wins, and SAMPO_REVIEW_DEPTH=full runs the five lenses — verify with `python3 plugin/tests/run.py test_audit_run -k depth_map`
- [x] Each audit run appends one review_cost ledger event per task with the model, the lenses run, and the summed input, output and cache tokens and dollars of those lens reviewers, so a lane's review cost is on record — verify with `python3 plugin/tests/run.py test_audit_run -k review_cost`
## Non-goals
## Approach (options → choice → why)
1) use what exists: the spend.jsonl rows run_children already writes (feature audit, usd, detail lens). Outcome: no code. Fails because the rows carry no task id and no model and their tokens are None, so a lane's review cost cannot be summed. 2) do less: put the task id into the job detail only. Outcome: tiny. Fails because tokens still are not recorded. 3) a usage tally from run_children, one review_cost event per audit run, and the depth-map defaults. Outcome: each lane's review cost is on record. Fails if an older claude omits usage; the tally then keeps usd and records tokens as 0, and the stub tests cover plain-text output. Choice 3 (80%).
## Risks and rollback
ideas.run_children is shared with brainstorm and research: the new parameter defaults to None and adds nothing for them. A wrong default model would weaken reviews: the map's floors apply, and SAMPO_REVIEW_DEPTH=full restores five lenses (cost is still recorded). It depends on part 1. Rollback: git revert.
Blast radius (sampo graph blast): unknown, no co-change history for plugin/lib/sampo/auditrun.py, plugin/lib/sampo/ideas.py, plugin/tests/test_audit_run.py.
## Execution prompt
## Steps
1. [x] Write red tests in plugin/tests/test_audit_run.py (depth_map, review_cost) on the existing stub claude: a low-risk task runs intent and adversary on haiku, a protected-path task runs five, an explicit --lens stands, one review_cost event with tokens per run
2. [x] In ideas.run_children add an optional usage list that gets one {usd, input, output, cache_read, cache_creation} dict per job from the claude -p json (beside _cache_tokens); no other caller changes
3. [x] In auditrun.run take lenses and model from lanes.review_depth when args.lens and args.model are unset, pass usage to run_children, and log one review_cost event after the verdicts are recorded; run test_audit_run, test_audit and test_ideas; add the docs/map line
## Resume here
## Docs impact
docs/map/ops-5.md and docs/map/files-lib-1.md audit run lines
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_audit_run -k depth_map` → exit 0 · Ran 4 tests in 7.7s (4 jobs, 16 at a time; slowest: AuditRun.test_depth_map_a_protected_path_runs_all_five_on_sonnet 2s, AuditRun.test_depth_map_an_explicit_lens_or_model_wins 1s, AuditRun.test_depth_map_review_depth_full_runs_the_five_lenses 1s; cpu 4.8 s) / OK [ran] [tree 073f9cf57b29] [world c30dcdb9a4] (2026-11-22T12:37:53Z)
- (step 2) `python3 plugin/tests/run.py test_audit_run -k review_cost` → exit 0 · Ran 3 tests in 1.9s (3 jobs, 16 at a time; slowest: AuditRun.test_review_cost_one_event_per_run_sums_the_lens_reviewers 1s, AuditRun.test_review_cost_counts_a_run_whose_reviewer_failed 1s, AuditRun.test_review_cost_plain_text_output_records_zero_tokens 1s; cpu 3.1 s) / OK [ran] [tree 473629ff3065] [world c30dcdb9a4] (2026-11-22T12:38:33Z)
- (step 3) `python3 plugin/tests/run.py test_audit_run test_audit test_ideas --deadline 500` → exit 0 · Ran 139 tests in 45.4s (91 jobs, 16 at a time; slowest: Ideas.test_the_pack_is_one_cached_system_prompt_and_the_first_child_warms_it 4s, ImportCards 3s, DesignLens.test_an_unsplit_prep_removes_the_split_files_of_an_earlier_prep 2s; cpu 78.2 s; waited 17 s of 45 s wall for a slot (36%), 161 s summed over jobs); 21 more green in the cache / OK [ran] [tree 473629ff3065] [world c30dcdb9a4] (2026-11-22T12:39:21Z)
- (audit intent) `read the diff over T-5841 (auditrun.run, ideas._usage_row, run_children); test_audit_run -k depth_map 4 OK, -k review_cost 3 OK (red first)` → pass: audit run follows the depth map (pinned) and logs one review_cost event per run with model, lenses and summed tokens and dollars [tree 473629ff3065] (2026-11-22T12:40:53Z)
- (audit adversary) `checked malformed claude output and a timeout` → pass: _usage_row returns zeros on non-JSON, missing usage or a bad cost; a timed-out reviewer adds a zero row; nothing raises [tree 473629ff3065] (2026-11-22T12:40:53Z)
- (audit edge) `checked a failed batch and the event's place` → pass: the event logs after verdicts and before a failure error; an OSError mid-run loses that run's event (rare, noted by the builder) [tree 473629ff3065] (2026-11-22T12:40:53Z)
- (audit operator) `checked ledger growth` → pass: one ledger line per audit run, under the same project lock the finding events use [tree 473629ff3065] (2026-11-22T12:40:53Z)
- (audit maintainer) `read _usage_row and the usage= parameter` → pass: optional parameter, other callers unchanged; test_audit_run test_audit test_ideas 139 OK [tree 473629ff3065] (2026-11-22T12:40:54Z)
- (step 3) `python3 plugin/tests/run.py test_audit_run -k depth_map` → exit 0 · Ran 4 tests in 5.6s (4 jobs, 16 at a time; slowest: AuditRun.test_depth_map_review_depth_full_runs_the_five_lenses 1s, AuditRun.test_depth_map_an_explicit_lens_or_model_wins 1s, AuditRun.test_depth_map_a_protected_path_runs_all_five_on_sonnet 1s; cpu 4.9 s) / OK [ran] [tree 742a99cce8ab] [world c30dcdb9a4] (2026-11-22T13:49:21Z)
- (step 3) `python3 plugin/tests/run.py test_audit_run -k review_cost` → exit 0 · Ran 3 tests in 3.9s (3 jobs, 16 at a time; slowest: AuditRun.test_review_cost_one_event_per_run_sums_the_lens_reviewers 1s, AuditRun.test_review_cost_plain_text_output_records_zero_tokens 1s, AuditRun.test_review_cost_counts_a_run_whose_reviewer_failed 1s; cpu 3.8 s) / OK [ran] [tree 742a99cce8ab] [world c30dcdb9a4] (2026-11-22T13:49:26Z)
- (audit intent) `recovery stacked on T-5841's new branch: all merges clean, no hand resolution; test_audit_run -k depth_map 4 OK, -k review_cost 3 OK, test_audit_run test_audit test_ideas 105 OK` → pass: audit run follows the depth map when no lens or model is given and logs one review_cost event per run [tree 742a99cce8ab] (2026-11-22T13:50:57Z)
- (audit adversary) `checked malformed usage and timeouts (unchanged from the reviewed tip)` → pass: zeros on bad JSON or missing usage; a timed-out reviewer adds a zero row [tree 742a99cce8ab] (2026-11-22T13:50:57Z)
- (audit edge) `checked the merge order shares T-5841's cmd_audit resolution` → pass: T-5841 merged first, its resolution stands [tree 742a99cce8ab] (2026-11-22T13:50:58Z)
- (audit operator) `checked ledger growth` → pass: one ledger line per audit run under the project lock [tree 742a99cce8ab] (2026-11-22T13:50:58Z)
- (audit maintainer) `read the merge` → pass: no new code beyond the reviewed tip; T-5843 merges this branch next [tree 742a99cce8ab] (2026-11-22T13:50:58Z)
- (ac 1) `python3 plugin/tests/run.py test_audit_run -k depth_map` → exit 0 · Ran 4 tests in 6.7s (1 jobs, 16 at a time; slowest: AuditRun 6s; cpu 3.7 s) / OK [ran] [tree 87ee164b5c68] [world c30dcdb9a4] (2026-11-22T19:43:48Z)
- (ac 2) `python3 plugin/tests/run.py test_audit_run -k review_cost` → exit 0 · Ran 3 tests in 5.2s (1 jobs, 16 at a time; slowest: AuditRun 3s; cpu 3.2 s) / OK [ran] [tree 87ee164b5c68] [world c30dcdb9a4] (2026-11-22T19:43:48Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip d4b88c3c8)` → as recorded before the merge, after lane tip d4b88c3c8 [tree 87ee164b5c68] (2026-11-22T19:43:48Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip d4b88c3c8)` → as recorded before the merge, after lane tip d4b88c3c8 [tree 87ee164b5c68] (2026-11-22T19:43:48Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip d4b88c3c8)` → as recorded before the merge, after lane tip d4b88c3c8 [tree 87ee164b5c68] (2026-11-22T19:43:48Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip d4b88c3c8)` → as recorded before the merge, after lane tip d4b88c3c8 [tree 87ee164b5c68] (2026-11-22T19:43:48Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip d4b88c3c8)` → as recorded before the merge, after lane tip d4b88c3c8 [tree 87ee164b5c68] (2026-11-22T19:43:48Z)
## Log
- 2026-11-22T11:56:19Z created
- 2026-11-22T11:56:42Z set priority=urgent
- 2026-11-22T11:56:43Z part of T-5767
- 2026-11-22T11:56:46Z set depends_on=['T-5841']
- 2026-11-22T12:34:53Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5842.builder.md
- 2026-11-22T12:36:10Z focused
- 2026-11-22T12:36:10Z predicted from its closes: 58 min, 1 attempt(s)
- 2026-11-22T12:40:24Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-22T13:20:57Z land: parked: conflicts with foreman/build: plugin/lib/sampo/cli.py
- 2026-11-22T13:36:49Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-ad7a3f8f7f003a11e removed, work kept on worktree-agent-ad7a3f8f7f003a11e — recovery 1 of 2: merge conflict
- 2026-11-22T13:36:54Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5842.builder.md
- 2026-11-22T13:47:17Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-ab76f3a92b120547c: its start point is now this checkout's (was 1d8ffb4cc); work done in the other is not in this diff
- 2026-11-22T13:47:17Z focused
- 2026-11-22T13:50:18Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-22T14:22:33Z merged worktree-agent-ab76f3a92b120547c in merge train
- 2026-11-22T19:43:23Z scope: widened by the lane diff reviewed and merged at tip d4b88c3c8 (land)
- 2026-11-22T19:43:55Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T19:44:02Z done
- 2026-11-22T19:44:02Z land: close commit pending
- 2026-11-22T20:00:28Z committed cea29953b (1 file)
- 2026-11-22T20:00:30Z land: close committed
- 2026-11-22T20:00:31Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-ab76f3a92b120547c
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5767 [PERFORMANCE L, planned, 4 steps] Risk-scaled review depth. `sampo audit prep` and the lane pilot pick the lenses and…
- T-5841 [FEATURE M, active, 3 steps] Review depth map: lenses and model from the process tier, protected-path floor, derived floor and SAMPO_REVIEW_DEPTH=full, printed by…
- T-5569 [FEATURE L, planned, 1 steps] Lane autopilot (the user: 'get all tasks done in the queue faster ... genuinely…
- decision 2026-11-22: Recommendation: build in this order: the user's own asks first (T-5494), the event-driven lane (T-5495), builders write close material (T-5496), eve…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_affected_rules.py, plugin/tests/test_ambient.py, plugin/tests/test_big_adopt.py, plugin/tests/test_board_export.py, plugin/tests/test_bookke…
## Close fields
CHANGELOG: sampo audit run logs one review_cost event per run with its lens reviewers' summed tokens and dollars, and tests pin that it follows the review depth map (T-5842).
TITLE: Audit run records each lens's review tokens (T-5842)
LESSON: A cost that must be summed per task needs a per-run record keyed by task: per-call spend rows without task id and tokens cannot answer it.
NUMBERS: none: new ledger event, no speed or size metric moved
DOCS: docs/map/ops-5.md and docs/map/files-lib-1.md audit run lines
## Preflight
Changed in scope since this was planned (2026-11-22): docs/map/files-lib-8.md, docs/map/ops-1.md, docs/map/ops-2.md, docs/map/ops-5.md; re-ground the plan against them before editing
## Measurements
none: new ledger event, no speed or size metric moved
## Lessons
- A cost that must be summed per task needs a per-run record keyed by task: per-call spend rows without task id and tokens cannot answer it.
## Files touched
- plugin/tests/test_audit_run.py
- plugin/lib/sampo/ideas.py
- plugin/lib/sampo/auditrun.py
- docs/map/ops-5.md
- docs/map/files-lib-1.md
- plugin/tests/test_accept_check.py
- plugin/tests/test_audit.py
- plugin/tests/test_close_one_view.py
- plugin/tests/test_diff_gates.py
- plugin/tests/test_ptier_score.py
