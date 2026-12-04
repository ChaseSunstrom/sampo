---
id: T-4564
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-13T14:37:38Z
updated: 2026-11-14T01:07:37Z
builder_model: haiku
base: 686e4ba10f014c1da615a4067daac65f4da396a0
base_tree: 36184d2a89950d0cbb7089590cee37a5f49ea14c
predict_minutes: 35
predict_attempts: 1
plan0_at: 2026-11-13T15:17:30Z
plan0_scope: []
builder_returned: 2026-11-13T15:23:31Z
lane_stop: merged 2026-11-13T16:26:45Z
lane_verified: b6484e4decf3df12e4c9c5b7bb9a5b25293d7337
group: task evidence records
verified: strong
unproven: [docs]
---
# FIX: sampo task evidence records cut the result line of a long test run, so the final OK…
## Raw request
> FIX: sampo task evidence records cut the result line of a long test run, so the final OK or FAILED tail is not in sampo task show (two builders on 2026-11-13 could not quote it); keep the last lines of the output in the record. Also an evidence run served whole from the test cache prints 'Ran 0 tests', which reads as if nothing ran: say how many were green in the cache on that line
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] a sampo task evidence record of a long run keeps the run's last lines (the Ran line and OK or FAILED with the failed classes) so sampo task show prints them; a run served whole from the test cache prints how many tests were green in the cache instead of only 'Ran 0 tests' — verify with `python3 plugin/tests/run.py test_evidence_tail`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] failing tests in plugin/tests/test_evidence_tail.py, then keep head and tail when the record is cut, and the cache-only result line in plugin/tests/run.py
## Resume here
## Docs impact
docs/map/ops-1.md (the evidence record's kept length)
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_evidence_tail` → ✗ exit 1 · Ran 3212 tests in 4.6s (2 jobs, 8 at a time; slowest: EvidenceRecord 0s, RunResult 0s; cpu 4.4 s) / FAILED (1 classes: test_evidence_tail.RunResult) [ran] [tree b073d834dd3c] [world c30dcdb9a4] (2026-11-13T15:19:25Z)
- (step 1) `python3 plugin/tests/run.py test_evidence_tail` → ✗ exit 1 · Ran 3212 tests in 2.9s (2 jobs, 8 at a time; slowest: EvidenceRecord 0s, RunResult 0s; cpu 2.8 s) / FAILED (1 classes: test_evidence_tail.RunResult) [ran] [tree 6f60a0970237] [world c30dcdb9a4] (2026-11-13T15:19:39Z)
- (step 1) `python3 plugin/tests/run.py test_evidence_tail` → exit 0 · Ran 5 tests in 2.8s (1 jobs, 8 at a time; slowest: RunResult 0s; cpu 2.6 s); 2 more green in the cache / OK [ran] [tree 299ff4d79566] [world c30dcdb9a4] (2026-11-13T15:19:46Z)
- (step 1) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_evidence_tail` → exit 0 · Ran 8 tests in 1.0s (2 jobs, 8 at a time; slowest: EvidenceRecord 0s, RunResult 0s; cpu 0.9 s) / OK [ran] [tree 8f0f4cc082de] [world c30dcdb9a4] (2026-11-13T15:20:21Z)
- (step 1) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_docs test_left_out test_rename_aliases test_rename_scan test_run test_fast_equiv test_evidence_tail test_suite_hygiene test_selfcheck test_evidence_quality test_bookkeeping test_round_i test_verifying test_outcomes test_accept_check test_never_ran test_run_cache` → exit 0 · Ran 696 tests in 51.8s (339 jobs, 8 at a time; slowest: PerTestJobs.test_a_killed_class_is_timed_and_split_next_run 13s, Fences.test_a_panel_that_quits_or_hangs_never_passes 11s, SuiteSlot.test_the_switch_skips_the_slot_and_a_wait_runs_out_beside_the_holder 9s; cpu 217.7 s; waited 20 s for a slot) / OK [ran] [tree 8f0f4cc082de] [world c30dcdb9a4] (2026-11-13T15:21:19Z)
- (step 1) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_docs test_left_out test_rename_aliases test_rename_scan test_run test_fast_equiv test_evidence_tail test_suite_hygiene test_selfcheck test_evidence_quality test_bookkeeping test_round_i test_verifying test_outcomes test_accept_check test_never_ran test_run_cache` → exit 0 · Ran 696 tests in 101.9s (304 jobs, 8 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 13s, RenameScan.test_no_fm_only_command_regex 9s, Outward.test_schedulers_and_guarded_tools_defer 9s; cpu 225.8 s; waited 387 s for a slot) / OK [ran] [tree 69da0eb10b68] [world c30dcdb9a4] (2026-11-13T15:23:16Z)
- (audit intent) `read the builder's report for tip 3c1e72ac7 against the criterion` → an evidence record keeps up to 600 characters of the run's last two lines, head and tail when cut, redacted before the cut, so the Ran line and OK or FAILED survive; run.py already printed the cache count and is unchanged, the record had been cutting it off [tree d8b8c0e40e7f] (2026-11-13T15:27:30Z)
- (audit edge) `asked about a result line longer than 600 characters and a token at the cut` → a count in the middle of a very long line can still be dropped (named, left); redaction runs before the cut so a secret is not split [tree d8b8c0e40e7f] (2026-11-13T15:27:31Z)
- (audit adversary) `asked what grows and what was not proven` → each evidence line grows from 200 to at most 600 characters; the two end-to-end tests were not seen red on the old code, the unit class was. The builder ran test_evidence_tail, test_run_cache, test_evidence_quality and 14 more modules with the shape modules at the tip: 696 tests, OK [tree d8b8c0e40e7f] (2026-11-13T15:27:31Z)
- (ac 1) `python3 plugin/tests/run.py test_evidence_tail` → exit 0 · Ran 0 tests in 1.4s (0 jobs, 8 at a time; slowest: ; cpu 1.2 s); 8 more green in the cache / OK [ran] [tree 531627921e53] [world c30dcdb9a4] (2026-11-14T01:07:19Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 3c1e72ac7)` → as recorded before the merge, after lane tip 3c1e72ac7 [tree 531627921e53] (2026-11-14T01:07:19Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 3c1e72ac7)` → as recorded before the merge, after lane tip 3c1e72ac7 [tree 531627921e53] (2026-11-14T01:07:19Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 3c1e72ac7)` → as recorded before the merge, after lane tip 3c1e72ac7 [tree 531627921e53] (2026-11-14T01:07:19Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 3c1e72ac7)` → as recorded before the merge, after lane tip 3c1e72ac7 [tree 531627921e53] (2026-11-14T01:07:19Z)
## Log
- 2026-11-13T14:37:38Z created
- 2026-11-13T15:17:14Z planned: it has criteria and steps
- 2026-11-13T15:17:17Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4564.builder.md
- 2026-11-13T15:17:30Z focused
- 2026-11-13T15:17:30Z predicted from its closes: 35 min, 1 attempt(s)
- 2026-11-13T15:23:32Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-13T16:26:45Z merged worktree-agent-a2d8327a63edb36a9 in merge train
- 2026-11-13T16:54:57Z verified: the full suite is green on b6484e4de, which contains b6484e4de
- 2026-11-14T01:07:27Z done
- 2026-11-14T01:07:30Z committed 5166218db (1 file)
- 2026-11-14T01:07:37Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a2d8327a63edb36a9
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4152 [FIX M, active, 3 steps] FIX: the budget gate denied subagents 'while usage is ahead of pace' 9 times against the…
- T-4269 [PERFORMANCE M, planned, 5 steps] Tests cost part C (T-4266): a class known red on the same inputs runs first and the verdict is said at once
- T-4268 [PERFORMANCE M, done, 5 steps] Tests cost part B (T-4266): a red run leaves a record; the per-class times are shared by every worktree — lesson: A record shared a…
- decision 2026-11-11: T-4358: plan calls stay with thinking off for the local model. On the twelve seed-8 goal requests the two arms with plan thinking scored 16 (E, 83 m…
- similar past tasks were M: consider --tier M
- the similar finished task took 5 steps
## Close fields
CHANGELOG: `sampo task evidence` records keep a long test run's Ran and OK or FAILED lines and say how many tests were green in the cache (T-4564).
TITLE: FIX: a task's evidence record keeps a long run's last lines, head and tail when cut (T-4564)
LESSON: a record that cuts output must keep the verdict at the end, not the start, and must redact before cutting.
NUMBERS: record length: 200 → up to 600 characters (kept verdict; measured by the new unit tests)
DOCS: docs/map/ops-1.md (the evidence record's kept length)
## Measurements
record length: 200 → up to 600 characters (kept verdict; measured by the new unit tests)
## Lessons
- a record that cuts output must keep the verdict at the end, not the start, and must redact before cutting.
## Plan gaps
- failed first: step 1 failing tests in plugin/tests/test_evidence_tail.py, then keep head and tail when the record is cut…
## Files touched
- plugin/tests/test_evidence_tail.py
- plugin/lib/sampo/core.py
- docs/map/ops-1.md
