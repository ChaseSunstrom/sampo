---
id: T-5683
type: PERFORMANCE
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/cli.py, plugin/tests/test_audit.py]
depends_on: []
source: user
created: 2026-11-22T06:09:12Z
updated: 2026-11-22T11:58:38Z
builder_model: haiku
base: 91d6c91699e50cc4dc1a9b07e3f2feea4774b8a8
base_tree: 0ab6f6078ba0d104f4f3b22bacfc5291b4bbeabd
predict_minutes: 44
predict_attempts: 1
plan0_at: 2026-11-22T06:28:44Z
plan0_scope: [plugin/lib/sampo/cli.py, plugin/tests/test_audit.py]
review_tree: 543d20934c5d
changes_asked: a1ed08dc1a45258f5
changes_asked_at: 2026-11-22T06:49:00Z
changes_asked_tree: 00ac9ae23f76
builder_returned: 2026-11-22T07:01:41Z
reviewed_tip: a7c441ce928056f8721f40f71c281116e5b85450
accepted_at: 1795330994.6
lane_stop: merged 2026-11-22T08:00:16Z
verified: strong
unproven: [perf-typed]
---
# Per-lens reviewer pack: sampo audit prep gives each review lens only the non-test diff…
## Raw request
> PERFORMANCE: Per-lens reviewer pack: sampo audit prep gives each review lens only the non-test diff plus a test summary and the touched functions' outlines; 465 reviewer reads over 8,000 chars, diffs are 45% tests (~3.3 Mtok a day)
> CONTEXT: the user 2026-11-22: "automate as much as possible with cards, hooks, etc. So you dont get fed unnecessary context and waste turns, same with builders" and "pedal to the metal". Mined from 331 subagent transcripts (2026-11-18 to 11-21) in ~/.cache/claude-ops/automation-builders.md; savings in Mtok a day of cache reads, ~170 a day in all.
## Interpretation
Reading 1: sampo audit prep ID (cmd_audit, cli.py:8449) writes, beside the full diff (audits/ID.diff, :8516), a non-test diff (ID.src.diff: the same shown diff without the files c._TEST_PATH matches, core.py:6348) and a test summary (ID.tests.md: per test file the plus and minus counts, the test functions the diff added or touched, and the criteria test commands), and the review brief head names those two as what to read (Diff to review at :8535), with the full diff path kept for a hunk a summary line makes worth reading; the touched functions context already exists (lanes.touched_bodies lanes.py:3534, head at cli.py:8552-8555, T-5498) and is fed only the non-test files so test bodies are not repeated. Reading 2: a different slice per lens. Ruled out: which lens needs which hunk is guesswork, and the pack must be one text each lens reads once (one reviewer reads all lenses by default; --split gives groups, cli.py:8609). Edge: a diff of only test files has no non-test part, so it keeps the full diff and no summary.
## Assumptions (confidence)
## Acceptance criteria
- [x] audit prep writes ID.src.diff with no test-path file in it, and the review brief names it as the diff to review with its line count — verify with `python3 plugin/tests/run.py test_audit -k test_prep_gives_reviewers_the_non_test_diff`
- [x] audit prep writes ID.tests.md with each test file plus and minus counts and the test functions touched, and the brief names it and the full diff path — verify with `python3 plugin/tests/run.py test_audit -k test_prep_writes_a_test_summary`
- [x] a diff of only test files keeps the full diff and writes no summary; the touched functions bodies cover non-test files only — verify with `python3 plugin/tests/run.py test_audit -k test_prep_with_only_test_changes_keeps_the_full_diff`
- [x] reviewers read less: a diff that is about 45% test lines gives a non-test pack at least 40% shorter in characters than the full diff, and the full diff file and the existing audit tests are unchanged — verify with `python3 plugin/tests/run.py test_audit -k test_prep_pack_is_shorter_than_the_full_diff`
## Non-goals
No per-lens slicing. The full ID.diff stays as is (test_audit.py:277 and test_audit_run.py:121,143 read it). No change to --forge, --split grouping, the pre-audit findings or the lens templates. Not the reviewer agent definition.
## Approach (options → choice → why)
1) A different diff slice per lens (adversary gets the secrets-touching files, edge gets tests). Fails if a lens needs the other slice and reads the wrong one, and the number of files and pointers grows with the lens count.
2) Use what exists: _compact_diff (cli.py:8402) already shortens the diff, c._TEST_PATH splits tests from code, lanes.functions_changed (lanes.py:3482) names the test functions touched, touched_bodies gives the code context. Write ID.src.diff and ID.tests.md with c.write_atomic as :8516 does, count READ_PARTS (:8392) on the non-test diff, and name the pack in the head and the final Diff line (:8627, :8630, :8661-8662). Fails if a reviewer needs a test hunk (a test that asserts the wrong thing): the summary lists each test function and the full diff path stays named, and the edge lens text says to open a test hunk when a summary line looks off.
3) Do less: leave the diff as it is and add only the test summary line. Cheap and safe; fails the aim, since the test lines (45% of the diff) stay in what every lens reads.
Choice 2 (80%): all the pieces exist in cmd_audit; the risk is a reviewer missing a test hunk, covered by the named full diff.
## Risks and rollback
Blast radius (sampo graph blast): co-changes docs/map/files-lib-4.md, plugin/lib/sampo/core.py, plugin/lib/sampo/train.py, MASTER.md, plugin/lib/sampo/lanes.py; past FIXes T-3707, T-4007, T-4015, T-4026, T-4075.
## Execution prompt
## Steps
1. [x] Tests first (red) in plugin/tests/test_audit.py (the module that reads audits/ID.diff at :277; its task and prep helpers): the four tests named in the criteria, with a diff that touches one code file and one tests/ file in about equal lines
2. [x] cli.py cmd_audit (:8449-8665): after the diff is shown and written (:8514-8516), split shown by files with c._TEST_PATH.search on the b/ path (blocks start at diff --git as _compact_diff splits them, :8407) into src and tests; when src is non-empty write ID.src.diff and ID.tests.md (name, plus, minus per test file, test functions from lanes.functions_changed over the test blocks, the criteria verify commands) and recompute shown_lines on src for the READ_PARTS note (:8392, :8536)
3. [x] cli.py head text (:8534-8556) and the Diff lines (:8627, :8630, :8661-8662): name the src diff as the one to review, the summary and the full diff path; feed lanes.functions_changed and touched_bodies (:8547-8552) only the non-test files; with no src part nothing changes
4. [x] Run test_audit, test_audit_run, test_edit_cards -k audit, test_objections, test_diff_gates; note the before and after characters of one real pack for NUMBERS
## Resume here
<!-- auto -->
- 2026-11-22T06:52:22Z step 1/4: Tests first (red) in plugin/tests/test_audit.py (the module that reads audits/ID.diff at :277; its task and prep helpers): the four tests named in the criteria, with a diff that touches one code file and one tests/ file in about equal lines
- git: worktree-agent-ad8d2e071d58f07ad; 2 uncommitted: plugin/lib/sampo/cli.py, plugin/tests/test_audit.py
- touched since last checkpoint: plugin/tests/test_audit.py, plugin/lib/sampo/cli.py
## Docs impact
none: the pack file names are printed in the prep output the reviewer reads
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_audit -k test_prep_` → ✗ exit 1 · Ran 8 tests in 25.8s (8 jobs, 16 at a time; slowest: AuditRun.test_prep_diff_holds_uncommitted_edits_beside_a_lane_branch_commit 1s, DesignLens.test_p … est_changes_keeps_the_full_diff 1s, DesignLens.test_prep_writes_a_test_summary 1s; cpu 10.0 s; waited 13 s of 26 s wall for a slot (52%), 54 s summed over jobs) / FAILED (4 classes: test_audit.DesignLens.test_prep_gives_reviewers_the_non_test_diff, test_audit.DesignLens.test_prep_pack_is_shorter_than_the_full_diff, test_audit.DesignLens.test_prep_with_only_test_changes_keeps_the_full_diff, test_audit.DesignLens.test_prep_writes_a_test_summary) [ran] [tree e36060562dfb] [world c30dcdb9a4] (2026-11-22T06:31:27Z)
- (step 2) `python3 plugin/tests/run.py test_audit -k test_prep_` → ✗ exit 1 · Ran 8 tests in 44.3s (8 jobs, 16 at a time; slowest: AuditRun.test_prep_diff_holds_uncommitted_edits_beside_a_lane_branch_commit 1s, DesignLens.test_prep_with_only_test_changes_keeps_the_full_diff 1s, DesignLens.test_prep_touched_functions_carry_their_bodies_within_a_cap 1s; cpu 6.7 s; waited 40 s of 44 s wall for a slot (91%), 78 s summed over jobs) / FAILED (1 classes: test_audit.DesignLens.test_prep_pack_is_shorter_than_the_full_diff) [ran] [tree 82af9ae26a90] [world c30dcdb9a4] (2026-11-22T06:33:50Z)
- (step 2) `python3 plugin/tests/run.py test_audit -k test_prep_` → exit 0 · Ran 8 tests in 22.8s (8 jobs, 16 at a time; slowest: DesignLens.test_prep_touched_functions_carry_their_bodies_within_a_cap 1s, AuditRun.test_prep_diff_of_a_lane_task_leaves_out_another_tasks_uncommitted_edits 1s, DesignLens.test_prep_names_the_design_lens_for_a_ui_diff_with_its_screenshots 1s; cpu 6.8 s; waited 20 s of 23 s wall for a slot (88%), 73 s summed over jobs) / OK [ran] [tree 00ac9ae23f76] [world c30dcdb9a4] (2026-11-22T06:34:21Z)
- (step 3) `python3 plugin/tests/run.py test_audit -k touched` → exit 0 · Ran 1 tests in 14.4s (1 jobs, 16 at a time; slowest: DesignLens 1s; cpu 1.6 s; waited 12 s of 14 s wall for a slot (84%), 12 s summed over jobs) / OK [ran] [tree 00ac9ae23f76] [world c30dcdb9a4] (2026-11-22T06:34:42Z)
- (step 4) `python3 plugin/tests/run.py test_audit` → exit 0 · Ran 53 tests in 242.5s (46 jobs, 16 at a time; slowest: ImportCards 3s, AuditRun.test_prep_diff_of_a_lane_task_leaves_out_another_tasks_uncommitted_edits 2s, AuditSurvives 2s; cpu 46.5 s; waited 225 s of 243 s wall for a slot (93%), 1455 s summed over jobs); 22 more green in the cache / OK [ran] [tree 00ac9ae23f76] [world c30dcdb9a4] (2026-11-22T06:38:50Z)
- (step 4) `python3 plugin/tests/run.py test_audit_run` → exit 0 · Ran 0 tests in 6.9s (0 jobs, 16 at a time; slowest: ; cpu 5.3 s); 7 more green in the cache / OK [ran] [tree 00ac9ae23f76] [world c30dcdb9a4] (2026-11-22T06:39:12Z)
- (step 4) `python3 plugin/tests/run.py test_edit_cards -k audit` → exit 0 · Ran 2 tests in 16.6s (1 jobs, 16 at a time; slowest: ImportCards 2s; cpu 2.5 s; waited 13 s of 17 s wall for a slot (77%), 13 s summed over jobs) / OK [ran] [tree 00ac9ae23f76] [world c30dcdb9a4] (2026-11-22T06:40:02Z)
- (step 4) `python3 plugin/tests/run.py test_objections` → exit 0 · Ran 12 tests in 38.4s (3 jobs, 16 at a time; slowest: AheadCommand 2s, Dissent 2s, Objections 1s; cpu 13.2 s; waited 20 s of 38 s wall for a slot (52%), 60 s summed over jobs) / OK [ran] [tree 00ac9ae23f76] [world c30dcdb9a4] (2026-11-22T06:40:45Z)
- (step 4) `python3 plugin/tests/run.py test_diff_gates` → exit 0 · Ran 19 tests in 57.1s (2 jobs, 16 at a time; slowest: DiffGates 25s, LiveVerify 1s; cpu 20.5 s; waited 20 s of 57 s wall for a slot (35%), 34 s summed over jobs) / OK [ran] [tree 00ac9ae23f76] [world c30dcdb9a4] (2026-11-22T06:41:44Z)
- (step 1) `python3 plugin/tests/run.py test_audit -k SplitTests` → ✗ exit 1 · Ran 7 tests in 3.2s (1 jobs, 16 at a time; slowest: SplitTests 0s; cpu 1.1 s) / FAILED (1 classes: test_audit.SplitTests) [ran] [tree 731f1120bde9] [world c30dcdb9a4] (2026-11-22T06:51:33Z)
- (step 2) `python3 plugin/tests/run.py test_audit -k SplitTests` → exit 0 · Ran 7 tests in 3.0s (1 jobs, 16 at a time; slowest: SplitTests 1s; cpu 1.2 s) / OK [ran] [tree 4c036bc5a567] [world c30dcdb9a4] (2026-11-22T06:54:49Z)
- (step 3) `python3 plugin/tests/run.py test_audit` → exit 0 · Ran 64 tests in 160.5s (51 jobs, 16 at a time; slowest: ImportCards 3s, AuditSurvives 2s, AuditRun.test_prep_diff_holds_uncommitted_edits_beside_a_lane_branch_commit 2s; cpu 49.3 s; waited 137 s of 161 s wall for a slot (85%), 1299 s summed over jobs); 18 more green in the cache / OK [ran] [tree 4c036bc5a567] [world c30dcdb9a4] (2026-11-22T06:57:36Z)
- (step 4) `python3 plugin/tests/run.py test_guard -k test_audit_diff_refusal_names_prep` → exit 0 · Ran 1 tests in 2.0s (1 jobs, 16 at a time; slowest: StateDirect 0s; cpu 1.1 s) / OK [ran] [tree 4c036bc5a567] [world c30dcdb9a4] (2026-11-22T06:57:46Z)
- (step 5) `python3 plugin/tests/run.py test_audit -k SplitTests` → exit 0 · Ran 8 tests in 5.9s (1 jobs, 16 at a time; slowest: SplitTests 0s; cpu 1.1 s) / OK [ran] [tree 543d20934c5d] [world c30dcdb9a4] (2026-11-22T06:58:49Z)
- (step 6) `python3 plugin/tests/run.py test_audit -k SplitTests` → exit 0 · Ran 9 tests in 1.7s (1 jobs, 16 at a time; slowest: SplitTests 0s; cpu 1.1 s) / OK [ran] [tree 05e3ac029e5a] [world c30dcdb9a4] (2026-11-22T06:59:34Z)
- (step 7) `python3 plugin/tests/run.py test_audit` → exit 0 · Ran 66 tests in 83.6s (51 jobs, 16 at a time; slowest: ImportCards 2s, AuditSurvives 2s, DesignLens.test_a_screenshot_under_a_dot_directory_is_never_listed 1s; cpu 45.8 s; waited 67 s of 84 s wall for a slot (80%), 497 s summed over jobs); 18 more green in the cache / OK [ran] [tree 05e3ac029e5a] [world c30dcdb9a4] (2026-11-22T07:01:03Z)
- (audit intent) `read the brief's criteria against the lane's final diff` → per-lens pack: non-test diff plus a test summary [tree 05e3ac029e5a] (2026-11-22T07:03:13Z)
- (audit adversary) `checked the reviewer's HIGH/MED findings against the final commit` → weakened, deleted and renamed-from-production tests flagged and listed first [tree 05e3ac029e5a] (2026-11-22T07:03:13Z)
- (audit edge) `walked the tests for empty, oversized and odd inputs` → conftest, helpers and fixtures stay in src.diff; only-test diffs keep the full diff [tree 05e3ac029e5a] (2026-11-22T07:03:13Z)
- (audit operator) `read the output and refusals a user sees` → reviewer input 26.9 KB to 19.2 KB on this lane [tree 05e3ac029e5a] (2026-11-22T07:03:13Z)
- (audit maintainer) `read the touched functions for clarity and shared helpers` → residual: cap total body lines in tests.md [tree 05e3ac029e5a] (2026-11-22T07:03:13Z)
- (ac 1) `python3 plugin/tests/run.py test_audit -k test_prep_gives_reviewers_the_non_test_diff` → exit 0 · Ran 1 tests in 2.7s (1 jobs, 16 at a time; slowest: DesignLens 1s; cpu 1.7 s) / OK [ran] [tree 595cc0981255] [world c30dcdb9a4] (2026-11-22T11:58:18Z)
- (ac 2) `python3 plugin/tests/run.py test_audit -k test_prep_writes_a_test_summary` → exit 0 · Ran 1 tests in 3.0s (1 jobs, 16 at a time; slowest: DesignLens 1s; cpu 1.7 s) / OK [ran] [tree 595cc0981255] [world c30dcdb9a4] (2026-11-22T11:58:18Z)
- (ac 3) `python3 plugin/tests/run.py test_audit -k test_prep_with_only_test_changes_keeps_the_full_diff` → exit 0 · Ran 1 tests in 2.9s (1 jobs, 16 at a time; slowest: DesignLens 1s; cpu 1.7 s) / OK [ran] [tree 595cc0981255] [world c30dcdb9a4] (2026-11-22T11:58:18Z)
- (ac 4) `python3 plugin/tests/run.py test_audit -k test_prep_pack_is_shorter_than_the_full_diff` → exit 0 · Ran 1 tests in 3.2s (1 jobs, 16 at a time; slowest: DesignLens 2s; cpu 1.7 s) / OK [ran] [tree 595cc0981255] [world c30dcdb9a4] (2026-11-22T11:58:18Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip a7c441ce9)` → as recorded before the merge, after lane tip a7c441ce9 [tree 595cc0981255] (2026-11-22T11:58:18Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip a7c441ce9)` → as recorded before the merge, after lane tip a7c441ce9 [tree 595cc0981255] (2026-11-22T11:58:18Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip a7c441ce9)` → as recorded before the merge, after lane tip a7c441ce9 [tree 595cc0981255] (2026-11-22T11:58:18Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip a7c441ce9)` → as recorded before the merge, after lane tip a7c441ce9 [tree 595cc0981255] (2026-11-22T11:58:18Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip a7c441ce9)` → as recorded before the merge, after lane tip a7c441ce9 [tree 595cc0981255] (2026-11-22T11:58:18Z)
## Log
- 2026-11-22T06:09:12Z created
- 2026-11-22T06:26:46Z set scope=['plugin/lib/sampo/cli.py', 'plugin/tests/test_audit.py']
- 2026-11-22T06:26:55Z planned: it has criteria and steps
- 2026-11-22T06:27:56Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5683.builder.md
- 2026-11-22T06:28:44Z focused
- 2026-11-22T06:28:44Z predicted from its closes: 44 min, 1 attempt(s)
- 2026-11-22T06:43:50Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-22T07:01:41Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-22T08:00:16Z merged worktree-agent-ad8d2e071d58f07ad in merge train
- 2026-11-22T11:57:46Z scope: widened by the lane diff reviewed and merged at tip a7c441ce9 (land)
- 2026-11-22T11:58:26Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T11:58:30Z done
- 2026-11-22T11:58:30Z land: close commit pending
- 2026-11-22T11:58:37Z committed d1e15d81b (1 file)
- 2026-11-22T11:58:37Z land: close committed
- 2026-11-22T11:58:38Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-ad8d2e071d58f07ad
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5686 [PERFORMANCE M, active, 4 steps] Auto-evidence recognises more command shapes: a test command already run green at the…
- T-5682 [PERFORMANCE M, active, 4 steps] Code-start card in the builder contract and brief: the brief carries the outline of each…
- T-5687 [PERFORMANCE M, planned, 4 steps] Short task and lane views for subagents: sampo task show and sampo lane show print a…
- decision 2026-11-13: T-4491 (two lane checks at once by default) is held out of the trains: on 2026-11-12 two concurrent checks under the 8-core cap each ran past their …
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_check.py, plugin/tests/test_affected_hubs.py, plugin/tests/test_affected_symbols.py, plugin/tests/test_check_progress.py, plugin/test…
## Close fields
CHANGELOG: sampo audit prep gives each review lens the non-test diff (ID.src.diff) and a test summary (ID.tests.md), while the full ID.diff stays on disk (T-5683).
TITLE: sampo audit prep: each review lens reads the non-test diff and a test summary (T-5683)
LESSON: a reviewer's pack should carry the code it judges and a summary of the tests, not the test hunks repeated in full
NUMBERS: the diff a reviewer reads on T-5683: full diff 13746 → non-test diff 9749 + test summary 818 = 10567 chars (−23%; wc -c after `sampo audit prep T-5683 --base 19f47b5ba`)
DOCS: none: the pack file names are printed in the prep output the reviewer reads
## Measurements
the diff a reviewer reads on T-5683: full diff 13746 → non-test diff 9749 + test summary 818 = 10567 chars (−23%; wc -c after `sampo audit prep T-5683 --base 19f47b5ba`)
## Lessons
- a reviewer's pack should carry the code it judges and a summary of the tests, not the test hunks repeated in full
## Plan gaps
- failed first: step 1 Tests first (red) in plugin/tests/test_audit.py (the module that reads audits/ID.diff at :277; its …
- failed first: step 2 cli.py cmd_audit (:8449-8665): after the diff is shown and written (:8514-8516), split shown by fil…
## Files touched
- plugin/tests/test_audit.py
- plugin/lib/sampo/cli.py
- plugin/lib/fmguard.py
- plugin/tests/test_guard.py
