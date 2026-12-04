---
id: T-5902
type: FEATURE
tier: M
status: done
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-22T17:37:12Z
updated: 2026-11-23T02:53:50Z
asked: derived
builder_model: sonnet
base: 0fd41193262095e2e08b3171197f1dcc99a23c73
base_tree: a42f1fde24f3b033e656ebee6eef248fb2fc7386
predict_minutes: 58
predict_attempts: 1
plan0_at: 2026-11-22T18:25:38Z
plan0_scope: []
pilot_for: 2026-11-22T18:57:06Z
review_tree: e233cedd3878
builder_returned: 2026-11-22T18:57:06Z
reviewed_tip: 74f491f16fd617d6fdbe912572c8610d463908d2
ptier: normal
ptier_why: agent-driving prose: plugin/skills/intake/references/audit.md
accepted_at: 1795375139.9
lane_stop: merged 2026-11-22T19:37:09Z
verified: strong
unproven: [docs]
---
# Reviewers get every destructive sink a diff adds or reaches from its tests: kill/killpg/pkill, rm -rf, rmtree, git clean/reset --hard with a computed target, for any language
## Raw request
> Reviewers get every destructive sink a diff adds or reaches from its tests: kill/killpg/pkill, rm -rf, rmtree, git clean/reset --hard with a computed target, for any language
## Interpretation
1) Give reviewers a mechanical list so the blast radius is checked every time (chosen). 2) A new reviewer lens alone (ruled out: an LLM lens without the list misses what it isn't shown, which is how this got past).
## Assumptions (confidence)
## Acceptance criteria
- [x] a static pass over a diff lists each added or changed call to a destructive sink whose target is computed (a variable, an attribute such as proc.pid, a glob), in Python, shell and the languages Sampo maps, with file:line — verify with `python3 plugin/tests/run.py test_sinks`
- [x] sampo audit prep puts that list in the reviewer brief, and the adversary lens must clear each line (a stub, None, 0, 1, -1, an empty string, / as the target) — verify with `python3 plugin/tests/run.py test_sinks`
- [x] a test file in the diff that patches subprocess.Popen/os.kill without giving the stub an int pid is flagged — verify with `python3 plugin/tests/run.py test_sinks`
## Non-goals
## Approach (options → choice → why)
1) Static sink list in audit prep plus an adversary checklist line per sink. fails if: noise from safe constant targets (filter computed targets only). 2) Use what exists: grep in the guard on each edit. fails if: the guard sees edits, not the merged diff, and no reviewer reads it. 3) Do less: Python only. fails if: shell rm -rf $VAR stays unchecked. Choice 1 (85%).
## Risks and rollback
## Execution prompt
## Steps
1. [x] Write the sink table and the computed-target detector (ast for Python, regex for shell) with tests from the T-5899 case
2. [x] Wire it into audit prep and the adversary lens checklist; add the stubbed-Popen test check
## Resume here
<!-- auto -->
- 2026-11-22T18:49:08Z steps 2/2 done
- git: worktree-agent-aa2d711423a403511; 3 uncommitted: plugin/lib/sampo/cli.py, plugin/lib/sampo/sinks.py, plugin/tests/test_sinks.py
- touched since last checkpoint: plugin/lib/sampo/sinks.py, plugin/tests/test_sinks.py, plugin/lib/sampo/cli.py, .fm-scratch/probe2.py
## Docs impact
MASTER.md fmsinks bullet, docs/map/files-lib-8.md entry, plugin/skills/intake/references/audit.md adversary template
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_sinks` → ✗ exit 1 · Ran 66 tests in 26.9s (8 jobs, 16 at a time; slowest: Prep 20s, Stub 0s, Python 0s; cpu 18.4 s; waited 5 s of 27 s wall for a slot (19%), 24 s summed over jobs) / FAILED (4 classes: test_sinks.Prep, test_sinks.Stub, test_sinks.Shell, test_sinks.Languages) [ran] [tree 4bf657421e6a] [world c30dcdb9a4] (2026-11-22T18:33:04Z)
- (ac 2) `python3 plugin/tests/run.py test_sinks` → ✗ exit 1 · Ran 66 tests in 26.9s (8 jobs, 16 at a time; slowest: Prep 20s, Stub 0s, Python 0s; cpu 18.4 s; waited 5 s of 27 s wall for a slot (19%), 24 s summed over jobs) / FAILED (4 classes: test_sinks.Prep, test_sinks.Stub, test_sinks.Shell, test_sinks.Languages) [ran] [tree 4bf657421e6a] [world c30dcdb9a4] (2026-11-22T18:33:04Z)
- (ac 3) `python3 plugin/tests/run.py test_sinks` → ✗ exit 1 · Ran 66 tests in 26.9s (8 jobs, 16 at a time; slowest: Prep 20s, Stub 0s, Python 0s; cpu 18.4 s; waited 5 s of 27 s wall for a slot (19%), 24 s summed over jobs) / FAILED (4 classes: test_sinks.Prep, test_sinks.Stub, test_sinks.Shell, test_sinks.Languages) [ran] [tree 4bf657421e6a] [world c30dcdb9a4] (2026-11-22T18:33:04Z)
- (ac 1) `python3 plugin/tests/run.py test_sinks` → ✗ exit 1 · Ran 66 tests in 15.7s (38 jobs, 16 at a time; slowest: Prep.test_a_screenshot_under_a_dot_directory_is_never_listed 1s, Prep.test_a_test_that_stubs_popen_with_no_int_pid_reaches_the_brief 1s, Prep.test_builder_lens_pass_is_stored_and_printed_under_its_heading 1s; cpu 24.1 s; waited 9 s of 16 s wall for a slot (55%), 103 s summed over jobs) / FAILED (2 classes: test_sinks.Prep.test_a_diff_with_no_sink_adds_nothing, test_sinks.Prep.test_the_brief_lists_each_sink_and_the_adversary_section_must_clear_them) [ran] [tree 621e73118547] [world c30dcdb9a4] (2026-11-22T18:34:32Z)
- (ac 2) `python3 plugin/tests/run.py test_sinks` → ✗ exit 1 · Ran 66 tests in 15.7s (38 jobs, 16 at a time; slowest: Prep.test_a_screenshot_under_a_dot_directory_is_never_listed 1s, Prep.test_a_test_that_stubs_popen_with_no_int_pid_reaches_the_brief 1s, Prep.test_builder_lens_pass_is_stored_and_printed_under_its_heading 1s; cpu 24.1 s; waited 9 s of 16 s wall for a slot (55%), 103 s summed over jobs) / FAILED (2 classes: test_sinks.Prep.test_a_diff_with_no_sink_adds_nothing, test_sinks.Prep.test_the_brief_lists_each_sink_and_the_adversary_section_must_clear_them) [ran] [tree 621e73118547] [world c30dcdb9a4] (2026-11-22T18:34:32Z)
- (ac 3) `python3 plugin/tests/run.py test_sinks` → ✗ exit 1 · Ran 66 tests in 15.7s (38 jobs, 16 at a time; slowest: Prep.test_a_screenshot_under_a_dot_directory_is_never_listed 1s, Prep.test_a_test_that_stubs_popen_with_no_int_pid_reaches_the_brief 1s, Prep.test_builder_lens_pass_is_stored_and_printed_under_its_heading 1s; cpu 24.1 s; waited 9 s of 16 s wall for a slot (55%), 103 s summed over jobs) / FAILED (2 classes: test_sinks.Prep.test_a_diff_with_no_sink_adds_nothing, test_sinks.Prep.test_the_brief_lists_each_sink_and_the_adversary_section_must_clear_them) [ran] [tree 621e73118547] [world c30dcdb9a4] (2026-11-22T18:34:32Z)
- (ac 1) `python3 plugin/tests/run.py test_sinks` → exit 0 · Ran 31 tests in 16.0s (31 jobs, 16 at a time; slowest: Prep.test_prep_gives_reviewers_the_non_test_diff 1s, Prep.test_an_unsplit_prep_removes_the_split_files_of_an_earlier_prep 1s, Prep.test_prep_names_the_design_lens_for_a_ui_diff_with_its_screenshots 1s; cpu 24.0 s; waited 10 s of 16 s wall for a slot (60%), 96 s summed over jobs); 35 more green in the cache / OK [ran] [tree a158111a3f4d] [world c30dcdb9a4] (2026-11-22T18:34:58Z)
- (ac 2) `python3 plugin/tests/run.py test_sinks` → exit 0 · Ran 31 tests in 16.0s (31 jobs, 16 at a time; slowest: Prep.test_prep_gives_reviewers_the_non_test_diff 1s, Prep.test_an_unsplit_prep_removes_the_split_files_of_an_earlier_prep 1s, Prep.test_prep_names_the_design_lens_for_a_ui_diff_with_its_screenshots 1s; cpu 24.0 s; waited 10 s of 16 s wall for a slot (60%), 96 s summed over jobs); 35 more green in the cache / OK [ran] [tree a158111a3f4d] [world c30dcdb9a4] (2026-11-22T18:34:58Z)
- (ac 3) `python3 plugin/tests/run.py test_sinks` → exit 0 · Ran 31 tests in 16.0s (31 jobs, 16 at a time; slowest: Prep.test_prep_gives_reviewers_the_non_test_diff 1s, Prep.test_an_unsplit_prep_removes_the_split_files_of_an_earlier_prep 1s, Prep.test_prep_names_the_design_lens_for_a_ui_diff_with_its_screenshots 1s; cpu 24.0 s; waited 10 s of 16 s wall for a slot (60%), 96 s summed over jobs); 35 more green in the cache / OK [ran] [tree a158111a3f4d] [world c30dcdb9a4] (2026-11-22T18:34:58Z)
- (step 1) `python3 plugin/tests/run.py test_sinks` → exit 0 · Ran 31 tests in 16.0s (31 jobs, 16 at a time; slowest: Prep.test_prep_gives_reviewers_the_non_test_diff 1s, Prep.test_an_unsplit_prep_removes_the_split_files_of_an_earlier_prep 1s, Prep.test_prep_names_the_design_lens_for_a_ui_diff_with_its_screenshots 1s; cpu 24.0 s; waited 10 s of 16 s wall for a slot (60%), 96 s summed over jobs); 35 more green in the cache / OK [ran] [tree a158111a3f4d] [world c30dcdb9a4] (2026-11-22T18:34:58Z)
- (ac 1) `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_sinks` → exit 0 · Ran 39 tests in 1.8s (11 jobs, 16 at a time; slowest: Prep.test_a_diff_with_no_sink_adds_nothing 1s, Prep.test_a_test_that_stubs_popen_with_no_int_pid_reaches_the_brief 1s, Prep.test_the_brief_lists_each_sink_and_the_adversary_section_must_clear_them 1s; cpu 3.4 s) / OK [ran] [tree 901afe8482b6] [world c30dcdb9a4] (2026-11-22T18:35:07Z)
- (ac 2) `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_sinks` → exit 0 · Ran 39 tests in 1.8s (11 jobs, 16 at a time; slowest: Prep.test_a_diff_with_no_sink_adds_nothing 1s, Prep.test_a_test_that_stubs_popen_with_no_int_pid_reaches_the_brief 1s, Prep.test_the_brief_lists_each_sink_and_the_adversary_section_must_clear_them 1s; cpu 3.4 s) / OK [ran] [tree 901afe8482b6] [world c30dcdb9a4] (2026-11-22T18:35:07Z)
- (ac 3) `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_sinks` → exit 0 · Ran 39 tests in 1.8s (11 jobs, 16 at a time; slowest: Prep.test_a_diff_with_no_sink_adds_nothing 1s, Prep.test_a_test_that_stubs_popen_with_no_int_pid_reaches_the_brief 1s, Prep.test_the_brief_lists_each_sink_and_the_adversary_section_must_clear_them 1s; cpu 3.4 s) / OK [ran] [tree 901afe8482b6] [world c30dcdb9a4] (2026-11-22T18:35:07Z)
- (step 2) `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_sinks` → exit 0 · Ran 39 tests in 1.8s (11 jobs, 16 at a time; slowest: Prep.test_a_diff_with_no_sink_adds_nothing 1s, Prep.test_a_test_that_stubs_popen_with_no_int_pid_reaches_the_brief 1s, Prep.test_the_brief_lists_each_sink_and_the_adversary_section_must_clear_them 1s; cpu 3.4 s) / OK [ran] [tree 901afe8482b6] [world c30dcdb9a4] (2026-11-22T18:35:07Z)
- (step 1) `python3 plugin/tests/run.py test_sinks` → exit 0 · Ran 40 tests in 4.6s (8 jobs, 16 at a time; slowest: Prep 2s, Stub 0s, T5899Case 0s; cpu 5.1 s) / OK [ran] [tree 25cd68056296] [world c30dcdb9a4] (2026-11-22T18:35:49Z)
- (step 2) `python3 plugin/tests/run.py test_sinks` → exit 0 · Ran 0 tests in 3.9s (0 jobs, 16 at a time; slowest: ; cpu 3.5 s); 40 more green in the cache / OK [ran] [tree 25cd68056296] [world c30dcdb9a4] (2026-11-22T18:35:55Z)
- (ac 1) `python3 plugin/tests/run.py test_sinks 2>&1 | tail -15` → ✗ exit 1 · Ran 65 tests in 23.1s (14 jobs, 16 at a time; slowest: Prep 3s, Render 0s, Reached 0s; cpu 10.2 s; waited 12 s of 23 s wall for a slot (52%), 61 s summed over jobs) / FAILED (8 classes: test_sinks.Helpers, test_sinks.Cut, test_sinks.Pairs, test_sinks.Reach, test_sinks.Prep, +3 more) [ran] [tree ee3fefe3a9cc] [world c30dcdb9a4] (2026-11-22T18:45:04Z)
- (ac 2) `python3 plugin/tests/run.py test_sinks 2>&1 | tail -15` → ✗ exit 1 · Ran 65 tests in 23.1s (14 jobs, 16 at a time; slowest: Prep 3s, Render 0s, Reached 0s; cpu 10.2 s; waited 12 s of 23 s wall for a slot (52%), 61 s summed over jobs) / FAILED (8 classes: test_sinks.Helpers, test_sinks.Cut, test_sinks.Pairs, test_sinks.Reach, test_sinks.Prep, +3 more) [ran] [tree ee3fefe3a9cc] [world c30dcdb9a4] (2026-11-22T18:45:04Z)
- (ac 3) `python3 plugin/tests/run.py test_sinks 2>&1 | tail -15` → ✗ exit 1 · Ran 65 tests in 23.1s (14 jobs, 16 at a time; slowest: Prep 3s, Render 0s, Reached 0s; cpu 10.2 s; waited 12 s of 23 s wall for a slot (52%), 61 s summed over jobs) / FAILED (8 classes: test_sinks.Helpers, test_sinks.Cut, test_sinks.Pairs, test_sinks.Reach, test_sinks.Prep, +3 more) [ran] [tree ee3fefe3a9cc] [world c30dcdb9a4] (2026-11-22T18:45:04Z)
- (ac 1) `python3 plugin/tests/run.py test_sinks 2>&1 | tail -60` → ✗ exit 1 · Ran 65 tests in 24.1s (14 jobs, 16 at a time; slowest: Prep 4s, Python 0s, Reach 0s; cpu 10.5 s; waited 7 s of 24 s wall for a slot (29%), 78 s summed over jobs) / FAILED (4 classes: test_sinks.Prep, test_sinks.Languages, test_sinks.Reached, test_sinks.Helpers) [ran] [tree cf88043a0c99] [world c30dcdb9a4] (2026-11-22T18:47:47Z)
- (ac 2) `python3 plugin/tests/run.py test_sinks 2>&1 | tail -60` → ✗ exit 1 · Ran 65 tests in 24.1s (14 jobs, 16 at a time; slowest: Prep 4s, Python 0s, Reach 0s; cpu 10.5 s; waited 7 s of 24 s wall for a slot (29%), 78 s summed over jobs) / FAILED (4 classes: test_sinks.Prep, test_sinks.Languages, test_sinks.Reached, test_sinks.Helpers) [ran] [tree cf88043a0c99] [world c30dcdb9a4] (2026-11-22T18:47:47Z)
- (ac 3) `python3 plugin/tests/run.py test_sinks 2>&1 | tail -60` → ✗ exit 1 · Ran 65 tests in 24.1s (14 jobs, 16 at a time; slowest: Prep 4s, Python 0s, Reach 0s; cpu 10.5 s; waited 7 s of 24 s wall for a slot (29%), 78 s summed over jobs) / FAILED (4 classes: test_sinks.Prep, test_sinks.Languages, test_sinks.Reached, test_sinks.Helpers) [ran] [tree cf88043a0c99] [world c30dcdb9a4] (2026-11-22T18:47:47Z)
- (ac 1) `python3 plugin/tests/run.py test_sinks 2>&1 | grep -B3 -A22 "^FAIL:\|^ERROR:" | head -120` → ✗ exit 1 · Ran 3 tests in 0.032s / FAILED (failures=1) [ran] [tree 7985c999c5b5] [world c30dcdb9a4] (2026-11-22T18:48:10Z)
- (ac 2) `python3 plugin/tests/run.py test_sinks 2>&1 | grep -B3 -A22 "^FAIL:\|^ERROR:" | head -120` → ✗ exit 1 · Ran 3 tests in 0.032s / FAILED (failures=1) [ran] [tree 7985c999c5b5] [world c30dcdb9a4] (2026-11-22T18:48:10Z)
- (ac 3) `python3 plugin/tests/run.py test_sinks 2>&1 | grep -B3 -A22 "^FAIL:\|^ERROR:" | head -120` → ✗ exit 1 · Ran 3 tests in 0.032s / FAILED (failures=1) [ran] [tree 7985c999c5b5] [world c30dcdb9a4] (2026-11-22T18:48:10Z)
- (ac 1) `python3 plugin/tests/run.py test_audit test_sinks` → exit 0 · Ran 82 tests in 179.2s (64 jobs, 16 at a time; slowest: RiskDepthPrep 5s, Prep 3s, DesignLens.test_the_full_diff_is_named_with_its_fixtures_and_duplicates_elided 2s; cpu 60.7 s; waited 163 s of 179 s wall for a slot (91%), 1155 s summed over jobs; left free slots to others: a priority run 34 s of 179 s wall); 101 more green in the cache / OK [ran] [tree 4d98da09f19b] [world c30dcdb9a4] (2026-11-22T18:52:57Z)
- (ac 2) `python3 plugin/tests/run.py test_audit test_sinks` → exit 0 · Ran 82 tests in 179.2s (64 jobs, 16 at a time; slowest: RiskDepthPrep 5s, Prep 3s, DesignLens.test_the_full_diff_is_named_with_its_fixtures_and_duplicates_elided 2s; cpu 60.7 s; waited 163 s of 179 s wall for a slot (91%), 1155 s summed over jobs; left free slots to others: a priority run 34 s of 179 s wall); 101 more green in the cache / OK [ran] [tree 4d98da09f19b] [world c30dcdb9a4] (2026-11-22T18:52:57Z)
- (ac 3) `python3 plugin/tests/run.py test_audit test_sinks` → exit 0 · Ran 82 tests in 179.2s (64 jobs, 16 at a time; slowest: RiskDepthPrep 5s, Prep 3s, DesignLens.test_the_full_diff_is_named_with_its_fixtures_and_duplicates_elided 2s; cpu 60.7 s; waited 163 s of 179 s wall for a slot (91%), 1155 s summed over jobs; left free slots to others: a priority run 34 s of 179 s wall); 101 more green in the cache / OK [ran] [tree 4d98da09f19b] [world c30dcdb9a4] (2026-11-22T18:52:57Z)
- (step 1) `python3 plugin/tests/run.py test_sinks` → exit 0 · Ran 0 tests in 5.7s (0 jobs, 16 at a time; slowest: ; cpu 4.8 s); 65 more green in the cache / OK [ran] [tree 4d98da09f19b] [world c30dcdb9a4] (2026-11-22T18:55:15Z)
- (ac 1) `python3 plugin/tests/run.py test_left_out test_docs test_sinks` → exit 0 · Ran 145 tests in 68.5s (37 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 9s, Prep 4s, DocsProof 3s; cpu 33.5 s; waited 53 s of 69 s wall for a slot (77%), 378 s summed over jobs); 50 more green in the cache / OK [ran] [tree e233cedd3878] [world c30dcdb9a4] (2026-11-22T18:56:43Z)
- (ac 2) `python3 plugin/tests/run.py test_left_out test_docs test_sinks` → exit 0 · Ran 145 tests in 68.5s (37 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 9s, Prep 4s, DocsProof 3s; cpu 33.5 s; waited 53 s of 69 s wall for a slot (77%), 378 s summed over jobs); 50 more green in the cache / OK [ran] [tree e233cedd3878] [world c30dcdb9a4] (2026-11-22T18:56:43Z)
- (ac 3) `python3 plugin/tests/run.py test_left_out test_docs test_sinks` → exit 0 · Ran 145 tests in 68.5s (37 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 9s, Prep 4s, DocsProof 3s; cpu 33.5 s; waited 53 s of 69 s wall for a slot (77%), 378 s summed over jobs); 50 more green in the cache / OK [ran] [tree e233cedd3878] [world c30dcdb9a4] (2026-11-22T18:56:43Z)
- (step 1) `python3 plugin/tests/run.py test_sinks` → exit 0 · Ran 0 tests in 5.6s (0 jobs, 16 at a time; slowest: ; cpu 4.6 s); 65 more green in the cache / OK [ran] [tree e233cedd3878] [world c30dcdb9a4] (2026-11-22T18:56:51Z)
- (audit intent) `sampo:fm-reviewer a91ae69356736436a` → approve with nits, 0 findings, round 2 after 1 changes needed [tree e233cedd3878] (2026-11-22T18:59:02Z)
- (audit adversary) `sampo:fm-reviewer a91ae69356736436a` → approve with nits, 0 findings, round 2 after 1 changes needed [tree e233cedd3878] (2026-11-22T18:59:02Z)
- (audit edge) `sampo:fm-reviewer a91ae69356736436a` → approve with nits, 0 findings, round 2 after 1 changes needed [tree e233cedd3878] (2026-11-22T18:59:02Z)
- (audit adversary) `fm-reviewer, 2 rounds (full, then delta 74f491f16)` → approve with LOW nits: git helpers, kill helpers, 3-hop reach, stub-first ordering all met; would catch T-5899 [tree e233cedd3878] (2026-11-22T18:59:31Z)
- (audit intent) `fm-reviewer, 2 rounds (full, then delta 74f491f16)` → approve with LOW nits: git helpers, kill helpers, 3-hop reach, stub-first ordering all met; would catch T-5899 [tree e233cedd3878] (2026-11-22T18:59:31Z)
- (audit edge) `fm-reviewer, 2 rounds (full, then delta 74f491f16)` → approve with LOW nits: git helpers, kill helpers, 3-hop reach, stub-first ordering all met; would catch T-5899 [tree e233cedd3878] (2026-11-22T18:59:32Z)
- (ac 1) `python3 plugin/tests/run.py test_sinks` → exit 0 · Ran 65 tests in 8.6s (14 jobs, 16 at a time; slowest: Prep 2s, Cut 0s, Helpers 0s; cpu 10.1 s) / OK [ran] [tree f26e4da91190] [world c30dcdb9a4] (2026-11-23T02:51:04Z)
- (ac 2) `python3 plugin/tests/run.py test_sinks` → exit 0 · Ran 65 tests in 8.6s (14 jobs, 16 at a time; slowest: Prep 2s, Cut 0s, Helpers 0s; cpu 10.1 s) / OK [ran] [tree f26e4da91190] [world c30dcdb9a4] (2026-11-23T02:51:04Z)
- (ac 3) `python3 plugin/tests/run.py test_sinks` → exit 0 · Ran 65 tests in 8.6s (14 jobs, 16 at a time; slowest: Prep 2s, Cut 0s, Helpers 0s; cpu 10.1 s) / OK [ran] [tree f26e4da91190] [world c30dcdb9a4] (2026-11-23T02:51:04Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 74f491f16)` → as recorded before the merge, after lane tip 74f491f16 [tree f26e4da91190] (2026-11-23T02:51:04Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 74f491f16)` → as recorded before the merge, after lane tip 74f491f16 [tree f26e4da91190] (2026-11-23T02:51:04Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 74f491f16)` → as recorded before the merge, after lane tip 74f491f16 [tree f26e4da91190] (2026-11-23T02:51:04Z)
## Log
- 2026-11-22T17:37:12Z created
- 2026-11-22T18:25:19Z set priority=urgent
- 2026-11-22T18:25:22Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5902.builder.md
- 2026-11-22T18:25:38Z focused
- 2026-11-22T18:25:38Z predicted from its closes: 58 min, 1 attempt(s)
- 2026-11-22T18:37:04Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, lenses
- 2026-11-22T18:57:06Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-22T18:59:02Z review tree moved 25cd68056296 to e233cedd3878: the delta round's prompt names the lane's head
- 2026-11-22T19:37:09Z merged worktree-agent-aa2d711423a403511 in merge train
- 2026-11-22T19:41:54Z land: close refused: T-5902 not finished, nothing ran: 1 thing missing; docs impact names references/audit.md, which doesn't exist (plugin/skills/intake/references/audit.md?); its lane is kept @ a8744193c281 74f491f16 83e73d0d932a
- 2026-11-22T20:28:21Z land: close refused: T-5902 not finished, nothing ran: 1 thing missing; docs impact names references/audit.md, which doesn't exist (plugin/skills/intake/references/audit.md?); its lane is kept @ a8744193c281 74f491f16 43dedc7f8b7d
- 2026-11-22T21:20:07Z land: close refused: T-5902 not finished, nothing ran: 1 thing missing; docs impact names references/audit.md, which doesn't exist (plugin/skills/intake/references/audit.md?); its lane is kept @ a8744193c281 74f491f16 1b55ee0c5f21
- 2026-11-22T22:05:56Z land: close refused: T-5902 not finished, nothing ran: 1 thing missing; docs impact names references/audit.md, which doesn't exist (plugin/skills/intake/references/audit.md?); its lane is kept @ a8744193c281 74f491f16 539f36767e4f
- 2026-11-22T23:28:36Z land: close refused: T-5902 not finished, nothing ran: 1 thing missing; docs impact names references/audit.md, which doesn't exist (plugin/skills/intake/references/audit.md?); its lane is kept @ a8744193c281 74f491f16 eb68c6d14cee
- 2026-11-23T02:51:09Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-23T02:51:19Z done
- 2026-11-23T02:51:19Z land: close commit pending
- 2026-11-23T02:53:48Z committed 05e4b68fe (1 file)
- 2026-11-23T02:53:49Z land: close committed
- 2026-11-23T02:53:50Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-aa2d711423a403511
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5901 [FIX M, planned, 3 steps] Test and verify commands Sampo runs live in their own user+pid namespace, so no test, stub or bug can signal the user's session (kill -1…
- research T-4758-review2: Re-check of T-4758 at 93a480dac.** I could only read files here, not run tests or `git show`. Verified by reading the current code and tests.
- research T-4147-review: Verdict: approve with nits.** The core change is correct and reads clean. `--audit`, a bad `--lens`, the red full check, the CHANGELOG line and t…
- decision 2026-11-11: [costly] The hard exam's packs are written by Opus sessions (three at a time) and measured on Fable alone and with Sampo: a problem that is hard for…
## Close fields
CHANGELOG: Audit prep puts every kill, killpg, pkill, rm -rf, rmtree and git reset --hard with a computed or global target into the reviewer brief, in Python, shell and Sampo's mapped languages, flags a test that stubs Popen with no int pid, and makes the adversary lens clear each line (T-5902).
TITLE: Audit prep lists every destructive sink a diff adds or a test reaches, and the adversary lens clears each (T-5902)
LESSON: An LLM lens can't flag a line it isn't shown: list the dangerous calls mechanically (computed targets only, to keep it short) and make the lens clear each line.
NUMBERS: none: static scan over the -U0 diff; on the last 40 commits it lists 22 sinks (measured with a probe script)
DOCS: MASTER.md fmsinks bullet, docs/map/files-lib-8.md entry, references/audit.md adversary template
LENSES: cost: one git ls-files plus one git show per file read, only when a test file is in the diff, ~0.1 s x 1 prep x ~100 agents; error: the scan is in try/except, and a failure leaves a "grep for the sinks yourself" line, so the audit still runs; races: reads the frozen tree id, so late edits don't move it; test: test_sinks.T5899Case.test_the_killpg_of_a_computed_pid_is_listed_with_file_and_line; input: repo text is redacted and bounded in render, passed as git argv only, with no shell and no eval.
## Measurements
none: static scan over the -U0 diff; on the last 40 commits it lists 22 sinks (measured with a probe script)
## Lessons
- An LLM lens can't flag a line it isn't shown: list the dangerous calls mechanically (computed targets only, to keep it short) and make the lens clear each line.
## Files touched
- plugin/lib/sampo/sinks.py
- plugin/tests/test_sinks.py
- plugin/lib/sampo/cli.py
- plugin/skills/intake/references/audit.md
- .fm-scratch/probe.py
- plugin/lib/fmsinks.py
- MASTER.md
- docs/map/files-lib-8.md
- .fm-scratch/probe2.py
- .fm-scratch/map19.txt
- .fm-scratch/swap.py
