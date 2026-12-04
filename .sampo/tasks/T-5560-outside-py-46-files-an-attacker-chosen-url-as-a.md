---
id: T-5560
type: SECURITY
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/outside.py, plugin/tests/test_outside.py, plugin/lib/sampo/research.py, plugin/tests/test_research.py]
depends_on: []
source: user
created: 2026-11-22T04:35:23Z
updated: 2026-11-22T09:10:28Z
builder_model: haiku
base: 91d6c91699e50cc4dc1a9b07e3f2feea4774b8a8
base_tree: 0ab6f6078ba0d104f4f3b22bacfc5291b4bbeabd
predict_minutes: 6
predict_attempts: 1
plan0_at: 2026-11-22T04:35:51Z
plan0_scope: [plugin/lib/sampo/outside.py, plugin/tests/test_outside.py]
builder_returned: 2026-11-22T05:51:53Z
reviewed_tip: 3e2927c926976e83414ccc0bce64e65d96dca606
accepted_at: 1795326728.0
lane_stop: merged 2026-11-22T08:00:14Z
verified: strong
---
# outside.py:46 files an attacker-chosen URL as a claim's source: _rows takes the first ' — http' in a line whose claim text is unescaped model output (T-3362 close review MEDIUM)
## Raw request
> outside.py:46 files an attacker-chosen URL as a claim's source: _rows takes the first ' — http' in a line whose claim text is unescaped model output (T-3362 close review MEDIUM)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] a claim whose text contains ' — https://other/' files the real source URL, never the one inside the claim — verify with `python3 plugin/tests/run.py test_outside`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] red test in test_outside: a claim text holding ' — https://evil/' gets evil filed as its source
2. [x] _rows takes the last ' — http' (or drops claims holding ' — '), and track passes through c.plain; run test_outside test_research
## Resume here
<!-- auto -->
- 2026-11-22T05:41:32Z step 1/2: red test in test_outside: a claim text holding ' — https://evil/' gets evil filed as its source
- git: worktree-agent-a335be897e9e8ae52; 2 uncommitted: plugin/lib/sampo/research.py, plugin/tests/test_research.py
- touched since last checkpoint: .fm-scratch/commit-msg.txt, plugin/tests/test_research.py, .fm-scratch/linebreak-edit.json, plugin/lib/sampo/research.py
## Docs impact
none: the _rows and _source docstrings are updated in place, and no docs/map line describes the source rule.
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_outside -k test_a_claim_quote_or_date_holding` → ✗ exit 1 · Ran 1 tests in 6.3s (1 jobs, 16 at a time; slowest: LandscapeFiling 0s; cpu 4.6 s) / FAILED (1 classes: test_outside.LandscapeFiling) [ran] [tree b81e3a6cbfee] [world c30dcdb9a4] (2026-11-22T04:37:38Z)
- (step 2) `python3 plugin/tests/run.py test_outside test_research` → exit 0 · Ran 60 tests in 56.8s (34 jobs, 16 at a time; slowest: CloseGaps.test_research_m_asks_close_notes_then_the_decision 5s, WantsChange.test_research_plan_for_an_outcome_goes_back_once_for_a_plan_that_changes_files 4s, CloseGaps.test_research_s_sets_the_decision_before_finish 4s; cpu 40.0 s; waited 21 s of 57 s wall for a slot (36%), 216 s summed over jobs); 14 more green in the cache; joined 1 (1 tests green in a run beside this one) / OK [ran] [tree 1190130f51a3] [world c30dcdb9a4] (2026-11-22T04:38:59Z)
- `python3 plugin/tests/run.py test_outside -k test_a_claim_quote_or_date_holding_another_source_files_the_real_one` → ✗ exit 1 · Ran 1 tests in 8.0s (1 jobs, 16 at a time; slowest: LandscapeFiling 0s; cpu 5.2 s) / FAILED (1 classes: test_outside.LandscapeFiling) (start tree + this task's tests) [ran] [tree 1190130f51a3] [world c30dcdb9a4] (2026-11-22T04:39:35Z)
- `python3 plugin/tests/run.py test_outside -k test_a_claim_quote_or_date_holding_another_source_files_the_real_one` → exit 0 · Ran 1 tests in 17.5s (1 jobs, 16 at a time; slowest: LandscapeFiling 1s; cpu 1.3 s; waited 15 s of 18 s wall for a slot (85%), 15 s summed over jobs) / OK [ran] [tree 1190130f51a3] [world c30dcdb9a4] (2026-11-22T04:39:35Z)
- (step 2) `python3 plugin/tests/run.py test_outside test_research` → exit 0 · Ran 36 tests in 375.9s (23 jobs, 16 at a time; slowest: WantsChange.test_research_plan_for_an_outcome_goes_back_once_for_a_plan_that_changes_files 4s, CloseGaps.test_research_m_asks_close_notes_then_the_decision 4s, LandscapeFiling 4s; cpu 43.2 s; waited 357 s of 376 s wall for a slot (95%), 3378 s summed over jobs); 62 more green in the cache / OK [ran] [tree 866a4885f269] [world c30dcdb9a4] (2026-11-22T04:46:50Z)
- `python3 plugin/tests/run.py test_outside -k test_a_claim_quote_or_date_holding_another_source_files_the_real_one` → ✗ exit 1 · Ran 1 tests in 6.3s (1 jobs, 16 at a time; slowest: LandscapeFiling 0s; cpu 5.0 s) / FAILED (1 classes: test_outside.LandscapeFiling) (start tree + this task's tests) [ran] [tree 866a4885f269] [world c30dcdb9a4] (2026-11-22T04:47:08Z)
- `python3 plugin/tests/run.py test_outside -k test_a_claim_quote_or_date_holding_another_source_files_the_real_one` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: LandscapeFiling 0s; cpu 1.2 s) / OK [ran] [tree 866a4885f269] [world c30dcdb9a4] (2026-11-22T04:47:08Z)
- (step 2) `python3 plugin/tests/run.py test_outside` → exit 0 · Ran 21 tests in 180.6s (11 jobs, 16 at a time; slowest: LandscapeFiling 3s, UiView 1s, App 0s; cpu 20.5 s; waited 160 s of 181 s wall for a slot (89%), 627 s summed over jobs); 44 more green in the cache / OK [ran] [tree 145714df9cb6] [world c30dcdb9a4] (2026-11-22T04:50:33Z)
- `python3 plugin/tests/run.py test_outside -k test_a_claim_quote_or_date_holding_another_source_files_the_real_one` → ✗ exit 1 · Ran 1 tests in 46.8s (1 jobs, 16 at a time; slowest: LandscapeFiling 0s; cpu 5.1 s; waited 40 s of 47 s wall for a slot (86%), 40 s summed over jobs) / FAILED (1 classes: test_outside.LandscapeFiling) (start tree + this task's tests) [ran] [tree 145714df9cb6] [world c30dcdb9a4] (2026-11-22T04:52:11Z)
- `python3 plugin/tests/run.py test_outside -k test_a_claim_quote_or_date_holding_another_source_files_the_real_one` → exit 0 · Ran 1 tests in 21.5s (1 jobs, 16 at a time; slowest: LandscapeFiling 0s; cpu 1.1 s; waited 20 s of 21 s wall for a slot (93%), 20 s summed over jobs) / OK [ran] [tree 145714df9cb6] [world c30dcdb9a4] (2026-11-22T04:52:11Z)
- (step 1) `python3 plugin/tests/run.py test_outside -k test_a_claim_or_quote_holding_a_whole_source_shape_fails_closed` → ✗ exit 1 · Ran 1 tests in 2.0s (1 jobs, 16 at a time; slowest: LandscapeFiling 0s; cpu 1.1 s) / FAILED (1 classes: test_outside.LandscapeFiling) [ran] [tree 7b2a7e0f7cef] [world c30dcdb9a4] (2026-11-22T04:53:51Z)
- (step 2) `python3 plugin/tests/run.py test_outside test_research` → ✗ exit 1 · Ran 41 tests in 213.6s (25 jobs, 16 at a time; slowest: CloseGaps.test_research_s_sets_the_decision_before_finish 4s, CloseGaps.test_research_m_asks_close_notes_then_the_decision 4s, WantsChange.test_research_plan_for_an_outcome_goes_back_once_for_a_plan_that_changes_files 4s; cpu 37.6 s; waited 192 s of 214 s wall for a slot (90%), 870 s summed over jobs); 56 more green in the cache / FAILED (1 classes: test_outside.LandscapeFiling) [ran] [tree 1bb7f64b2fef] [world c30dcdb9a4] (2026-11-22T04:57:40Z)
- (ac 1) `python3 plugin/tests/run.py test_outside` → exit 0 · run.py: waiting for a CPU slot, 5 s / run.py: got a CPU slot after 120 s [ran] [tree cdee12d5dc82] [world c30dcdb9a4] (2026-11-22T05:00:59Z)
- (step 2) `python3 plugin/tests/run.py test_outside test_research` → exit 0 · Ran 36 tests in 70.4s (22 jobs, 16 at a time; slowest: WantsChange.test_research_plan_for_an_outcome_goes_back_once_for_a_plan_that_changes_files 4s, CloseGaps.test_research_m_asks_close_notes_then_the_decision 4s, CloseGaps.test_research_s_sets_the_decision_before_finish 3s; cpu 34.2 s; waited 53 s of 70 s wall for a slot (75%), 543 s summed over jobs); 68 more green in the cache / OK [ran] [tree 9abf2ad2adb8] [world c30dcdb9a4] (2026-11-22T05:02:34Z)
- `python3 plugin/tests/run.py test_outside -k test_a_claim_quote_or_date_holding_another_source_files_the_real_one` → ✗ exit 1 · Ran 1 tests in 6.6s (1 jobs, 16 at a time; slowest: LandscapeFiling 0s; cpu 5.1 s) / FAILED (1 classes: test_outside.LandscapeFiling) (start tree + this task's tests) [ran] [tree 549eb169682d] [world c30dcdb9a4] (2026-11-22T05:03:04Z)
- `python3 plugin/tests/run.py test_outside -k test_a_claim_quote_or_date_holding_another_source_files_the_real_one` → exit 0 · Ran 1 tests in 1.5s (1 jobs, 16 at a time; slowest: LandscapeFiling 0s; cpu 1.1 s) / OK [ran] [tree 549eb169682d] [world c30dcdb9a4] (2026-11-22T05:03:04Z)
- (step 1) `python3 plugin/tests/run.py test_outside -k test_a_claim_shape_with_a_paren_in_the_support_files_the_real_one` → ✗ exit 1 · Ran 1 tests in 42.3s (1 jobs, 16 at a time; slowest: LandscapeFiling 0s; cpu 1.3 s; waited 40 s of 42 s wall for a slot (95%), 40 s summed over jobs) / FAILED (1 classes: test_outside.LandscapeFiling) [ran] [tree 4b41755451b5] [world c30dcdb9a4] (2026-11-22T05:05:34Z)
- (step 1) `python3 plugin/tests/run.py test_research -k LineFields` → ✗ exit 1 · Ran 3 tests in 1.8s (1 jobs, 16 at a time; slowest: LineFields 0s; cpu 1.1 s) / FAILED (1 classes: test_research.LineFields) [ran] [tree 4b41755451b5] [world c30dcdb9a4] (2026-11-22T05:05:37Z)
- (step 2) `python3 plugin/tests/run.py test_outside test_research` → ✗ exit 1 · Ran 64 tests in 260.8s (31 jobs, 16 at a time; slowest: CloseGaps.test_research_s_sets_the_decision_before_finish 4s, CloseGaps.test_research_m_asks_close_notes_then_the_decision 4s, WantsChange.test_research_plan_for_an_outcome_goes_back_once_for_a_plan_that_changes_files 4s; cpu 41.9 s; waited 238 s of 261 s wall for a slot (91%), 1206 s summed over jobs); 39 more green in the cache / FAILED (1 classes: test_outside.LandscapeFiling) [ran] [tree 7da0ea7ba0f8] [world c30dcdb9a4] (2026-11-22T05:10:19Z)
- (step 2) `python3 plugin/tests/run.py test_outside test_research` → exit 0 · Ran 36 tests in 271.9s (22 jobs, 16 at a time; slowest: LandscapeFiling 4s, CloseGaps.test_research_m_asks_close_notes_then_the_decision 4s, WantsChange.test_research_plan_for_an_outcome_goes_back_once_for_a_plan_that_changes_files 4s; cpu 36.8 s; waited 255 s of 272 s wall for a slot (94%), 1434 s summed over jobs); 67 more green in the cache / OK [ran] [tree a973bb65d445] [world c30dcdb9a4] (2026-11-22T05:15:08Z)
- `python3 plugin/tests/run.py test_outside -k test_a_claim_quote_or_date_holding_another_source_files_the_real_one` → ✗ exit 1 · Ran 1 tests in 5.7s (1 jobs, 16 at a time; slowest: LandscapeFiling 0s; cpu 4.9 s) / FAILED (1 classes: test_outside.LandscapeFiling) (start tree + this task's tests) [ran] [tree a973bb65d445] [world c30dcdb9a4] (2026-11-22T05:15:28Z)
- `python3 plugin/tests/run.py test_outside -k test_a_claim_quote_or_date_holding_another_source_files_the_real_one` → exit 0 · Ran 1 tests in 1.5s (1 jobs, 16 at a time; slowest: LandscapeFiling 0s; cpu 1.2 s) / OK [ran] [tree a973bb65d445] [world c30dcdb9a4] (2026-11-22T05:15:28Z)
- (step 1) `python3 plugin/tests/run.py test_research -k test_a_newline_in_a_field_cannot_forge_a_note_line` → ✗ exit 1 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: LineFields 0s; cpu 1.1 s) / FAILED (1 classes: test_research.LineFields) [ran] [tree a080ab0261b4] [world c30dcdb9a4] (2026-11-22T05:16:09Z)
- (step 2) `python3 plugin/tests/run.py test_outside test_research` → exit 0 · Ran 65 tests in 139.1s (31 jobs, 16 at a time; slowest: CloseGaps.test_research_m_asks_close_notes_then_the_decision 3s, CloseGaps.test_research_s_sets_the_decision_before_finish 3s, WantsChange.test_research_plan_for_an_outcome_goes_back_once_for_a_plan_that_changes_files 3s; cpu 39.0 s; waited 122 s of 139 s wall for a slot (87%), 582 s summed over jobs); 39 more green in the cache / OK [ran] [tree ac09483c995f] [world c30dcdb9a4] (2026-11-22T05:18:36Z)
- `python3 plugin/tests/run.py test_outside test_research` → ✗ exit 1 · Ran 54 tests in 281.6s (26 jobs, 16 at a time; slowest: WantsChange 5s, CloseGaps.test_research_m_asks_close_notes_then_the_decision 4s, CloseGaps.test_research_s_sets_the_decision_before_finish 4s; cpu 40.1 s; waited 256 s of 282 s wall for a slot (91%), 433 s summed over jobs); 55 more green in the cache / FAILED (2 classes: test_outside.LandscapeFiling, test_research.LineFields) (start tree + this task's tests) [ran] [tree ac09483c995f] [world c30dcdb9a4] (2026-11-22T05:25:24Z)
- `python3 plugin/tests/run.py test_outside test_research` → exit 0 · Ran 29 tests in 64.8s (23 jobs, 16 at a time; slowest: WantsChange.test_research_plan_for_an_outcome_goes_back_once_for_a_plan_that_changes_files 3s, CloseGaps.test_research_m_asks_close_notes_then_the_decision 3s, CloseGaps.test_research_s_sets_the_decision_before_finish 3s; cpu 32.5 s; waited 44 s of 65 s wall for a slot (68%), 540 s summed over jobs); 75 more green in the cache / OK [ran] [tree ac09483c995f] [world c30dcdb9a4] (2026-11-22T05:25:24Z)
- (step 1) `python3 plugin/tests/run.py test_research -k test_a_source_url_holding_a_source_tail_files_no_url` → ✗ exit 1 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: LineFields 0s; cpu 1.1 s) / FAILED (1 classes: test_research.LineFields) [ran] [tree 370ff305c5ed] [world c30dcdb9a4] (2026-11-22T05:25:58Z)
- (step 2) `python3 plugin/tests/run.py test_outside test_research` → exit 0 · Ran 66 tests in 46.7s (31 jobs, 16 at a time; slowest: CloseGaps.test_research_s_sets_the_decision_before_finish 4s, WantsChange.test_research_plan_for_an_outcome_goes_back_once_for_a_plan_that_changes_files 3s, CloseGaps.test_research_m_asks_close_notes_then_the_decision 3s; cpu 37.9 s; waited 28 s of 47 s wall for a slot (59%), 288 s summed over jobs); 39 more green in the cache / OK [ran] [tree 54bce892610e] [world c30dcdb9a4] (2026-11-22T05:27:03Z)
- `python3 plugin/tests/run.py test_outside test_research` → ✗ exit 1 · Ran 60 tests in 375.1s (28 jobs, 16 at a time; slowest: CloseGaps.test_research_s_sets_the_decision_before_finish 4s, WantsChange.test_research_plan_for_an_outcome_goes_back_once_for_a_plan_that_changes_files 4s, CloseGaps.test_research_m_asks_close_notes_then_the_decision 4s; cpu 46.7 s; waited 349 s of 375 s wall for a slot (93%), 2638 s summed over jobs); 50 more green in the cache / FAILED (2 classes: test_outside.LandscapeFiling, test_research.LineFields) (start tree + this task's tests) [ran] [tree 54bce892610e] [world c30dcdb9a4] (2026-11-22T05:38:47Z)
- `python3 plugin/tests/run.py test_outside test_research` → exit 0 · Ran 22 tests in 318.4s (20 jobs, 16 at a time; slowest: CloseGaps.test_research_m_asks_close_notes_then_the_decision 3s, WantsChange.test_research_plan_for_an_outcome_goes_back_once_for_a_plan_that_changes_files 3s, CloseGaps.test_research_s_sets_the_decision_before_finish 3s; cpu 27.3 s; waited 305 s of 318 s wall for a slot (96%), 657 s summed over jobs); 83 more green in the cache / OK [ran] [tree 54bce892610e] [world c30dcdb9a4] (2026-11-22T05:38:47Z)
- (step 1) `python3 plugin/tests/run.py test_research -k test_a_source_that_is_not_one_url_is_never_fetched` → ✗ exit 1 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: Verify 0s; cpu 1.1 s) / FAILED (1 classes: test_research.Verify) [ran] [tree ed9c4ccb6c52] [world c30dcdb9a4] (2026-11-22T05:39:23Z)
- (step 2) `python3 plugin/tests/run.py test_outside test_research` → exit 0 · Ran 67 tests in 201.9s (29 jobs, 16 at a time; slowest: WantsChange 5s, CloseGaps.test_research_s_sets_the_decision_before_finish 4s, CloseGaps.test_research_m_asks_close_notes_then_the_decision 3s; cpu 41.6 s; waited 185 s of 202 s wall for a slot (91%), 1835 s summed over jobs); 39 more green in the cache / OK [ran] [tree baabfb7b7de8] [world c30dcdb9a4] (2026-11-22T05:45:43Z)
- `python3 plugin/tests/run.py test_outside test_research` → ✗ exit 1 · Ran 55 tests in 61.0s (28 jobs, 16 at a time; slowest: CloseGaps.test_research_s_sets_the_decision_before_finish 3s, CloseGaps.test_research_m_asks_close_notes_then_the_decision 3s, WantsChange.test_research_plan_for_an_outcome_goes_back_once_for_a_plan_that_changes_files 3s; cpu 39.8 s; waited 34 s of 61 s wall for a slot (55%), 277 s summed over jobs); 51 more green in the cache / FAILED (3 classes: test_outside.LandscapeFiling, test_research.LineFields, test_research.Verify) (start tree + this task's tests) [ran] [tree baabfb7b7de8] [world c30dcdb9a4] (2026-11-22T05:51:41Z)
- `python3 plugin/tests/run.py test_outside test_research` → exit 0 · Ran 50 tests in 281.1s (23 jobs, 16 at a time; slowest: WantsChange 5s, CloseGaps.test_research_m_asks_close_notes_then_the_decision 3s, CloseGaps.test_research_s_sets_the_decision_before_finish 3s; cpu 40.3 s; waited 261 s of 281 s wall for a slot (93%), 2191 s summed over jobs); 56 more green in the cache / OK [ran] [tree baabfb7b7de8] [world c30dcdb9a4] (2026-11-22T05:51:41Z)
- (audit intent) `main thread (Opus) read each round's builder report and the commits 86000e1c4..3e2927c92 against the security review and the andon decision on 2026-11-22; automated security review findings forwarded and closed` → approve: a claim's own source is filed; forged tails, line breaks and non-plain sources fail closed at the writer, the reader and the verify fetch [tree baabfb7b7de8] (2026-11-22T05:52:06Z)
- (audit adversary) `main thread (Opus) read each round's builder report and the commits 86000e1c4..3e2927c92 against the security review and the andon decision on 2026-11-22; automated security review findings forwarded and closed` → approve: model fields escaped where written (separator, quotes, parens, every splitlines break); the reader takes only the last tail with an exact grammar; verify fetches only a validated plain URL [tree baabfb7b7de8] (2026-11-22T05:52:06Z)
- (audit edge) `main thread (Opus) read each round's builder report and the commits 86000e1c4..3e2927c92 against the security review and the andon decision on 2026-11-22; automated security review findings forwarded and closed` → approve with nits: a URL holding parentheses or a quote now files no source; a quote holding a tail drops the row (fail closed, documented) [tree baabfb7b7de8] (2026-11-22T05:52:07Z)
- (audit operator) `main thread (Opus) read each round's builder report and the commits 86000e1c4..3e2927c92 against the security review and the andon decision on 2026-11-22; automated security review findings forwarded and closed` → approve: linear regexes, no new writes, idempotent [tree baabfb7b7de8] (2026-11-22T05:52:07Z)
- (audit maintainer) `main thread (Opus) read each round's builder report and the commits 86000e1c4..3e2927c92 against the security review and the andon decision on 2026-11-22; automated security review findings forwarded and closed` → approve with nits: test_research.py:128 lists literal U+2028/U+2029; docstrings updated in place [tree baabfb7b7de8] (2026-11-22T05:52:07Z)
- (ac 1) `python3 plugin/tests/run.py test_outside` → exit 0 · Ran 31 tests in 53.7s (16 jobs, 16 at a time; slowest: LandscapeFiling 8s, Deps 4s, Trial 1s; cpu 23.9 s; waited 11 s of 54 s wall for a slot (20%), 75 s summed over jobs); 8 more green in the cache / OK [ran] [tree 7770562c3f2a] [world c30dcdb9a4] (2026-11-22T09:09:43Z)
- (step 1) `python3 plugin/tests/run.py test_research -k test_a_source_that_is_not_one_url_is_never_fetched` → exit 0 · Ran 1 tests in 2.8s (1 jobs, 16 at a time; slowest: Verify 0s; cpu 1.1 s) / OK [ran] [tree 7770562c3f2a] [world c30dcdb9a4] (2026-11-22T09:09:43Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 3e2927c92)` → as recorded before the merge, after lane tip 3e2927c92 [tree 7770562c3f2a] (2026-11-22T09:09:43Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 3e2927c92)` → as recorded before the merge, after lane tip 3e2927c92 [tree 7770562c3f2a] (2026-11-22T09:09:43Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 3e2927c92)` → as recorded before the merge, after lane tip 3e2927c92 [tree 7770562c3f2a] (2026-11-22T09:09:43Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 3e2927c92)` → as recorded before the merge, after lane tip 3e2927c92 [tree 7770562c3f2a] (2026-11-22T09:09:43Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 3e2927c92)` → as recorded before the merge, after lane tip 3e2927c92 [tree 7770562c3f2a] (2026-11-22T09:09:43Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 3e2927c92)` → as recorded before the merge, after lane tip 3e2927c92 [tree 7770562c3f2a] (2026-11-22T09:09:43Z)
## Log
- 2026-11-22T04:35:23Z created
- 2026-11-22T04:35:33Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5560.builder.md
- 2026-11-22T04:35:51Z focused
- 2026-11-22T04:35:51Z predicted from its closes: 6 min, 1 attempt(s)
- 2026-11-22T05:03:24Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-22T05:03:41Z scope: research.py _line and test_research join the lane (andon decision: producer-side escaping closes the date/tier spoof)
- 2026-11-22T05:39:01Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-22T05:51:53Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-22T05:52:06Z set scope=['plugin/lib/sampo/outside.py', 'plugin/tests/test_outside.py', 'plugin/lib/sampo/research.py', 'plugin/tests/test_research.py']
- 2026-11-22T08:00:14Z merged worktree-agent-a335be897e9e8ae52 in merge train
- 2026-11-22T09:09:49Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T09:10:04Z done
- 2026-11-22T09:10:04Z land: close commit pending
- 2026-11-22T09:10:24Z committed 4e6e06f84 (1 file)
- 2026-11-22T09:10:28Z land: close committed
- 2026-11-22T09:10:28Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a335be897e9e8ae52
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- research T-4292-review: Changes needed. This is a read-only review, and I could not run any tests. [stale: docs/map/ops-4.md, plugin/lib/sampo/cli.py, plugin/lib/sampo/c…
- research T-0206-review: Verdict: changes needed.** There is one MEDIUM robustness bug and two LOWs. I found no HIGH SSRF hole. I traced this by reading the code and did …
- T-3362 [FEATURE M, done, 2 steps] Landscape files what Sampo lacks: new verified items recall.covered misses are clustered locally (moonscale _reps/_bar) and filed once …
- decision 2026-11-16: Do not install rtk. Over 7 days this project's 33,461 model calls re-read 3.16B cached tokens; tool outputs are 19% of that, and the commands rtk fi…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_outside.py
## Close fields
CHANGELOG: Landscape files a claim's own source: a dash-and-link tail inside its claim, quote or date no longer names the source, and a line with two such tails files none (T-5560)
TITLE: Landscape sources come from the line's own end, and a line with two source tails files none (T-5560)
LESSON: A parser of model output must take each field from the position its writer put it, and must count every candidate the content can produce before it trusts one.
NUMBERS: none: a correctness fix in one parser; no timing or size was the target.
DOCS: none: the _rows and _source docstrings are updated in place, and no docs/map line describes the source rule.
WHY-NOT-CAUGHT: no test fed a claim, quote or date holding a dash-and-link tail into _rows; the new red tests do.
## Measurements
none: a correctness fix in one parser; no timing or size was the target.
## Why not caught
no test fed a claim, quote or date holding a dash-and-link tail into _rows; the new red tests do.
## Lessons
- A parser of model output must take each field from the position its writer put it, and must count every candidate the content can produce before it trusts one.
## Plan gaps
- failed first: step 1 red test in test_outside: a claim text holding ' — https://evil/' gets evil filed as its source
## Files touched
- plugin/tests/test_outside.py
- plugin/lib/sampo/outside.py
- ANDON.md
- plugin/tests/test_research.py
- plugin/lib/sampo/research.py
- .fm-scratch/commit-msg.txt
- .fm-scratch/linebreak-edit.json
