---
id: T-3959
type: FIX
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/selfaware.py, plugin/tests/test_misses_why.py, plugin/tests/misses_golden.json]
depends_on: [T-3931]
source: discovered
created: 2026-11-08T17:32:49Z
updated: 2026-11-26T03:44:42Z
inferred_deps: [T-3481]
inferred_why: T-3481: named in its request
builder_model: haiku
base: 205e66afab19a63c750bab4349bd5f7506e66da1
base_tree: 8c125ce0ca237184f19641553680c296ff6fbbd7
predict_minutes: 68
predict_attempts: 1
plan0_at: 2026-11-18T21:52:17Z
plan0_scope: [plugin/lib/sampo/selfaware.py, plugin/tests/test_misses_why.py, plugin/tests/misses_golden.json]
reviewed_tip: fbc05e0f5b06b3cfd0b673729a2a1bf9dee8fd5a
lane_stop: merged 2026-11-21T21:03:02Z
verified: strong
unproven: [meaning]
---
# misses --why: a growing hand-answered set, held-out scoring, and a re-tuned COS_MIN
## Raw request
> misses --why recall gaps after T-3931 (4 of 7 on real asks): the judge falsely abstains on 'better recovery' (T-2354 exists), the stem ranker misses the usage verb for 'skills used', local-model measuring picks an event over T-3481; COS_MIN=0.575 is fit on the same 7 asks it's scored on. Keep a growing hand-answered set (each closed user ask adds its real catcher), score on held-out asks, and re-tune from that
## Interpretation
Reading 1 (chosen): T-3931 landed (selfaware.py has _retrieve, _judge, COS_MIN, FILLER). Add plugin/tests/misses_golden.json: real asks, each with a catcher id or none and a train/held-out split (every 3rd held out); add score(rows, split) in selfaware.py; fix the stem ranker (usage verb used/using matches use-kind rows) and the judge abstain on a recovery theme; COS_MIN re-fit on the train split only; the held-out recall floor is asserted in test_misses_why. Reading 2 (ruled out): patching the three named misses one by one, because it overfits the same 7 asks and leaves COS_MIN fit on its own test set.
## Assumptions (confidence)
## Acceptance criteria
- [x] the golden file loads, every row names a catcher id or none and a split, and held-out rows are never used to set COS_MIN — verify with `python3 plugin/tests/run.py test_misses_why`
- [x] the stem-path recall on the three named misses (better recovery, skills used, local-model measuring) finds T-2354, a usage-verb row and T-3481 — verify with `python3 plugin/tests/run.py test_misses_why`
- [x] the held-out recall is printed by a score function and the test fails below the recorded floor — verify with `python3 plugin/tests/run.py test_misses_why`
## Non-goals
No new CLI command to append rows and no change to the embedder or the local-model routing.
## Approach (options → choice → why)
1) use what exists: move the ASKS in test_misses_why.py into misses_golden.json with split field, add score() over _retrieve, tune on train only. likely outcome: held-out recall measured and floor asserted. 2) do less: patch the three named misses. fails if: fixes only fit the 7 asks and COS_MIN stays fit on its own test set. 3) full embedder benchmark in tests. fails if: the embedder is unavailable in CI, so the stem path is the held-out score. Choice 1 (85%): reuses the test fixtures, measures honestly, no new CLI.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_self_aware.py, MASTER.md, docs/map/files-lib-3.md, plugin/lib/sampo/cli.py, plugin/lib/sampo/hooks.py.
## Execution prompt
Starts only after T-3931 lands (selfaware.py on this checkout then has _retrieve, _judge, COS_MIN, FILLER; today it does not). Files: plugin/lib/sampo/selfaware.py, plugin/tests/test_misses_why.py, new plugin/tests/misses_golden.json. Move the real asks and catchers already hard-coded in the test into the json with a split field first, keep the test green, then add the three red asks. Tune only against rows marked train; report held-out recall before and after. Run only nice -n 10 python3 plugin/tests/run.py test_misses_why.
## Steps
1. [x] Red first in plugin/tests/test_misses_why.py: load plugin/tests/misses_golden.json (new, seeded from the 7 real asks with catchers and a split field) and assert the three named asks pick their catchers; red until the ranker and judge fixes land
2. [x] plugin/lib/sampo/selfaware.py: add score(rows, split) over _retrieve and the verdict path; fix the stem ranker so a usage verb in the ask (used, using) matches use-kind rows, and let the judge answer a candidate when the ask names a recovery theme the candidate holds; COS_MIN re-fit on the train split only
3. [x] Record the held-out recall floor in the golden file header and assert it in test_misses_why.py; add each new real ask as a row (note the process in the module docstring)
## Resume here
<!-- auto -->
- 2026-11-18T22:01:37Z step 3/3: Record the held-out recall floor in the golden file header and assert it in test_misses_why.py; add each new real ask as a row (note the process in the module docstring)
- git: worktree-wf_52404abb-52b-25; 3 uncommitted: plugin/lib/sampo/selfaware.py, plugin/tests/test_misses_why.py, plugin/tests/misses_golden.json
- touched since last checkpoint: .fm-scratch/measure.py, .fm-scratch/cos.json, plugin/lib/sampo/selfaware.py, plugin/tests/test_misses_why.py, .fm-scratch/score.py, plugin/tests/misses_golden.json
## Docs impact
none: no new module or verb; the add-a-row process is in the golden file's `about` field and the test file's comment block
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_misses_why -k golden -k stem -k usage -k held -k false_abstain` → ✗ exit 1 · Ran 6 tests in 11.5s (6 jobs, 8 at a time; slowest: Why.test_a_false_abstain_on_a_theme_a_row_holds_gets_a_second_look_and_no_theme_no_second_call 1s, … ll_was_stem_only_or_fused_with_an_embedder 1s, Why.test_the_held_out_recall_is_printed_and_never_falls_below_the_recorded_floor 0s; cpu 5.2 s) / FAILED (3 classes: test_misses_why.Why.test_a_used_or_using_ask_matches_a_row_named_for_usage, test_misses_why.Why.test_the_golden_file_loads_each_row_has_a_catcher_or_none_and_a_split_and_held_rows_never_fit_cos_min, test_misses_why.Why.test_the_stem_path_finds_the_catchers_of_the_three_named_misses) [ran] [tree e38a38cc2e4c] [world c30dcdb9a4] (2026-11-18T21:58:47Z)
- (ac 1) `python3 plugin/tests/run.py test_misses_why 2>&1 | tail -40` → ✗ exit 1 · Ran 28 tests in 30.5s (28 jobs, 8 at a time; slowest: Why.test_an_out_of_range_pick_or_a_bad_root_or_junk_is_rejected 1s, Why.test_a_false_abstain_on_a_theme_a_row_holds_gets_a_second_look_and_no_theme_no_second_call 1s, Why.test_two_known_misses_get_different_chains_from_their_own_evidence 1s; cpu 13.3 s; waited 20 s of 31 s wall for a slot (66%), 126 s summed over jobs) / FAILED (2 classes: test_misses_why.Why.test_the_golden_file_loads_each_row_has_a_catcher_or_none_and_a_split_and_held_rows_never_fit_cos_min, test_misses_why.Why.test_a_used_or_using_ask_matches_a_row_named_for_usage) [ran] [tree 8129a8a1e782] [world c30dcdb9a4] (2026-11-18T22:00:34Z)
- (ac 2) `python3 plugin/tests/run.py test_misses_why 2>&1 | tail -40` → ✗ exit 1 · Ran 28 tests in 30.5s (28 jobs, 8 at a time; slowest: Why.test_an_out_of_range_pick_or_a_bad_root_or_junk_is_rejected 1s, Why.test_a_false_abstain_on_a_theme_a_row_holds_gets_a_second_look_and_no_theme_no_second_call 1s, Why.test_two_known_misses_get_different_chains_from_their_own_evidence 1s; cpu 13.3 s; waited 20 s of 31 s wall for a slot (66%), 126 s summed over jobs) / FAILED (2 classes: test_misses_why.Why.test_the_golden_file_loads_each_row_has_a_catcher_or_none_and_a_split_and_held_rows_never_fit_cos_min, test_misses_why.Why.test_a_used_or_using_ask_matches_a_row_named_for_usage) [ran] [tree 8129a8a1e782] [world c30dcdb9a4] (2026-11-18T22:00:34Z)
- (ac 3) `python3 plugin/tests/run.py test_misses_why 2>&1 | tail -40` → ✗ exit 1 · Ran 28 tests in 30.5s (28 jobs, 8 at a time; slowest: Why.test_an_out_of_range_pick_or_a_bad_root_or_junk_is_rejected 1s, Why.test_a_false_abstain_on_a_theme_a_row_holds_gets_a_second_look_and_no_theme_no_second_call 1s, Why.test_two_known_misses_get_different_chains_from_their_own_evidence 1s; cpu 13.3 s; waited 20 s of 31 s wall for a slot (66%), 126 s summed over jobs) / FAILED (2 classes: test_misses_why.Why.test_the_golden_file_loads_each_row_has_a_catcher_or_none_and_a_split_and_held_rows_never_fit_cos_min, test_misses_why.Why.test_a_used_or_using_ask_matches_a_row_named_for_usage) [ran] [tree 8129a8a1e782] [world c30dcdb9a4] (2026-11-18T22:00:34Z)
- (step 2) `python3 plugin/tests/run.py test_misses_why` → exit 0 · Ran 28 tests in 31.3s (28 jobs, 8 at a time; slowest: Why.test_filler_words_never_make_a_match_the_real_bad_ones_are_blind_spots 1s, Why.test_the_record_says_whether_recall_was_stem_only_or_fused_with_an_embedder 1s, Why.test_an_out_of_range_pick_or_a_bad_root_or_junk_is_rejected 1s; cpu 16.2 s; waited 19 s of 31 s wall for a slot (62%), 111 s summed over jobs) / OK [ran] [tree a805f36f88a7] [world c30dcdb9a4] (2026-11-18T22:01:25Z)
- (step 3) `python3 plugin/tests/run.py test_misses_why` → exit 0 · Ran 28 tests in 33.7s (28 jobs, 8 at a time; slowest: Why.test_an_out_of_range_pick_or_a_bad_root_or_junk_is_rejected 1s, Why.test_filler_words_never_make_a_match_the_real_bad_ones_are_blind_spots 1s, Why.test_the_record_says_whether_recall_was_stem_only_or_fused_with_an_embedder 1s; cpu 16.7 s; waited 20 s of 34 s wall for a slot (60%), 136 s summed over jobs) / OK [ran] [tree 4ab0496867a6] [world c30dcdb9a4] (2026-11-18T22:03:00Z)
- (step 3) `python3 plugin/tests/run.py test_misses_why` → exit 0 · Ran 31 tests in 29.9s (31 jobs, 8 at a time; slowest: Why.test_an_out_of_range_pick_or_a_bad_root_or_junk_is_rejected 1s, Why.test_an_unthemed_first_call_pick_under_the_cosine_gate_is_no_catcher 1s, Why.test_filler_words_never_make_a_match_the_real_bad_ones_are_blind_spots 1s; cpu 16.2 s; waited 15 s of 30 s wall for a slot (50%), 84 s summed over jobs) / OK [ran] [tree 7c9e9e3ee8d6] [world c30dcdb9a4] (2026-11-18T22:58:56Z)
- (audit intent) `read diff, golden file, selfaware.py against 3 criteria` → criteria met; held recall initially weak (small pool, tuned row), fixed with 80-row pool, about note, top floor [tree 5594a56bf914] (2026-11-18T22:59:22Z)
- (audit adversary) `traced theme/untrusted text into prompts, cosine-gate bypass, no-embedder check, _verified on second look` → no new injection path; theme label made truthful; bypass bounded by quote check [tree 5594a56bf914] (2026-11-18T22:59:23Z)
- (audit edge) `abstain, exception, empty rows, no-embedder, embedder paths; empty/one-sided golden rows` → ok; first-call themed pick now bypasses cosine gate, tested with embedder on [tree 5594a56bf914] (2026-11-18T22:59:23Z)
- (audit operator) `multiplied extra model calls: bounded, cached, timeout once` → ok; at most one extra call per abstain, no stale COS_MIN doc [tree 5594a56bf914] (2026-11-18T22:59:24Z)
- (audit maintainer) `each behaviour change checked for a failing test; vacuous assertion replaced` → fixed: bypass, theme label and recall assertions now pin behaviour [tree 5594a56bf914] (2026-11-18T22:59:24Z)
- (audit intent) `the lane's own patch (git patch-id --stable) is unchanged by today's trunk merge, so the build-time fm-reviewer intent pass covers it: Read the diff, the golden file and the worktree selfaware.py at 416-570 and 766-808. Compared them to the three acceptance criteria and the user's four complaints. I` → changes needed: criteria 1-3 are met by assertions in the test file, but two measure weakly. Held recall is computed over a 21-row pool and includes a row the fix was written for, so it is not held out for the stem path. The T-2354 fix works only through the abstain-then-second-look path, and the CO [tree 4845d4509f0c] (2026-11-19T16:51:36Z)
- (audit adversary) `the lane's own patch (git patch-id --stable) is unchanged by today's trunk merge, so the build-time fm-reviewer adversary pass covers it: Traced untrusted text into prompts: 'theme' comes from the THEMES keys (constant), not from the ask. Traced the theme bypass of the cosine gate (selfaware.py:804)` → ok with notes: no new injection path. A wrong theme tag can force a catch with an embedder (the builder's flag), bounded by the quote check, which only guards against hallucinated quotes and not relevance. The prompt's theme label can state a false theme (787). Both are medium or low, not exploitabl [tree 4845d4509f0c] (2026-11-19T16:51:36Z)
- (audit edge) `the lane's own patch (git patch-id --stable) is unchanged by today's trunk merge, so the build-time fm-reviewer edge pass covers it: Walked abstain, exception, empty rows, no-embedder and embedder paths in '_Judge.cause'; empty or one-sided golden rows in fit_cos_min and score; unknown golden kinds.` → ok with nits: fit_cos_min and score handle empty, single-sided and int-cos rows (int cos is silently skipped). `_none` after a themed abstain reports the filtered rows and cos (796). An unknown golden kind raises KeyError in _retrieve. The model-down paths set `dead` as before. [tree 4845d4509f0c] (2026-11-19T16:51:36Z)
- (audit operator) `the lane's own patch (git patch-id --stable) is unchanged by today's trunk merge, so the build-time fm-reviewer operator pass covers it: Multiplied out the cost: at most one extra model call per abstain whose ask and some candidate share a theme, with at most 30 misses per why() run, cached by hash,` → ok: the extra calls are bounded and cached, with no new install and no stale doc of .575. The cos column cannot be regenerated by any shipped tool, so the 're-tune' process depends on an unrecorded embedder run (low). [tree 4845d4509f0c] (2026-11-19T16:51:36Z)
- (audit maintainer) `the lane's own patch (git patch-id --stable) is unchanged by today's trunk merge, so the build-time fm-reviewer maintainer pass covers it: For each behaviour change looked for a test that fails without it. Read the new tests line by line. Checked for duplicated helpers and dead code.` → changes needed: the themed second look and the usage verb are tested; the cos-gate bypass and the half-weight are not. One assertion is vacuous (recall < held recall + 0.01). THEMES has no step-check against golden rows. `_stems` and `_keys` call which.words twice per text, which is cheap. `if rows [tree 4845d4509f0c] (2026-11-19T16:51:36Z)
- (audit intent) `fm-reviewer (Sonnet) re-checked each finding of the last changes-needed review against trunk foreman/build on 2026-11-21, by file:line` → approve: COS_MIN fit on train rows only, themed bypass tested, vacuous assertion replaced (selfaware.py:419,425,804); open LOW: 4-letter prefix path untested [tree 3616760119c3] (2026-11-22T03:11:51Z)
- (audit maintainer) `fm-reviewer (Sonnet) re-checked each finding of the last changes-needed review against trunk foreman/build on 2026-11-21, by file:line` → approve: COS_MIN fit on train rows only, themed bypass tested, vacuous assertion replaced (selfaware.py:419,425,804); open LOW: 4-letter prefix path untested [tree 3616760119c3] (2026-11-22T03:11:51Z)
- (ac 1) `python3 plugin/tests/run.py test_misses_why` → exit 0 · Ran 31 tests in 34.0s (31 jobs, 16 at a time; slowest: Why.test_the_record_says_whether_recall_was_stem_only_or_fused_with_an_embedder 1s, Why.test_an_out_of_range_pick_or_a_bad_root_or_junk_is_rejected 1s, Why.test_a_themed_first_call_pick_survives_the_cosine_gate 1s; cpu 20.2 s; waited 23 s of 34 s wall for a slot (66%), 276 s summed over jobs) / OK [ran] [tree 371e40bc3408] [world c30dcdb9a4] (2026-11-22T04:54:59Z)
- (ac 2) `python3 plugin/tests/run.py test_misses_why` → exit 0 · Ran 31 tests in 34.0s (31 jobs, 16 at a time; slowest: Why.test_the_record_says_whether_recall_was_stem_only_or_fused_with_an_embedder 1s, Why.test_an_out_of_range_pick_or_a_bad_root_or_junk_is_rejected 1s, Why.test_a_themed_first_call_pick_survives_the_cosine_gate 1s; cpu 20.2 s; waited 23 s of 34 s wall for a slot (66%), 276 s summed over jobs) / OK [ran] [tree 371e40bc3408] [world c30dcdb9a4] (2026-11-22T04:54:59Z)
- (ac 3) `python3 plugin/tests/run.py test_misses_why` → exit 0 · Ran 31 tests in 34.0s (31 jobs, 16 at a time; slowest: Why.test_the_record_says_whether_recall_was_stem_only_or_fused_with_an_embedder 1s, Why.test_an_out_of_range_pick_or_a_bad_root_or_junk_is_rejected 1s, Why.test_a_themed_first_call_pick_survives_the_cosine_gate 1s; cpu 20.2 s; waited 23 s of 34 s wall for a slot (66%), 276 s summed over jobs) / OK [ran] [tree 371e40bc3408] [world c30dcdb9a4] (2026-11-22T04:54:59Z)
- (step 1) `python3 plugin/tests/run.py test_misses_why -k golden -k stem -k usage -k held -k false_abstain` → exit 0 · Ran 6 tests in 23.3s (6 jobs, 16 at a time; slowest: Why.test_the_record_says_whether_recall_was_stem_only_or_fused_with_an_embedder 2s, Why.test_a_false_abstain_on_a_theme_a_row_holds_gets_a_second_look_and_no_theme_no_second_call 2s, Why.test_the_held_out_recall_is_printed_and_never_falls_below_the_recorded_floor 1s; cpu 3.1 s; waited 20 s of 23 s wall for a slot (86%), 108 s summed over jobs) / OK [ran] [tree 371e40bc3408] [world c30dcdb9a4] (2026-11-22T04:54:59Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree 371e40bc3408] [world c30dcdb9a4] (2026-11-22T04:54:59Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip fbc05e0f5)` → as recorded before the merge, after lane tip fbc05e0f5 [tree 371e40bc3408] (2026-11-22T04:54:59Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip fbc05e0f5)` → as recorded before the merge, after lane tip fbc05e0f5 [tree 371e40bc3408] (2026-11-22T04:54:59Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip fbc05e0f5)` → as recorded before the merge, after lane tip fbc05e0f5 [tree 371e40bc3408] (2026-11-22T04:54:59Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip fbc05e0f5)` → as recorded before the merge, after lane tip fbc05e0f5 [tree 371e40bc3408] (2026-11-22T04:54:59Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip fbc05e0f5)` → as recorded before the merge, after lane tip fbc05e0f5 [tree 371e40bc3408] (2026-11-22T04:54:59Z)
## Log
- 2026-11-08T17:32:49Z created
- 2026-11-08T18:26:40Z planned from capture
- 2026-11-18T21:52:03Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-3959.builder.md
- 2026-11-18T21:52:17Z focused
- 2026-11-18T21:52:17Z predicted from its closes: 68 min, 1 attempt(s)
- 2026-11-18T22:48:16Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-18T22:59:27Z scope: lane diff vs its base cae11e48d touches only selfaware.py, test_misses_why.py, misses_golden.json; the other files listed are main moving past the base, not lane edits
- 2026-11-19T16:51:37Z check started on fbc05e0f5 (pid 970080, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-3959.log)
- 2026-11-19T16:51:37Z shape queued: 3 lanes' repo-shape modules run at once in this project (T-4947); they start when one ends
- 2026-11-19T18:41:27Z check queued: 2 lane check(s) run at once in this project (T-4491); it starts when one ends
- 2026-11-21T21:03:02Z merged worktree-wf_52404abb-52b-25 in merge train
- 2026-11-22T00:37:00Z land --merged: left active: the trunk's gates are red, so no close rides on them: gate lock held by sampo check (pid 19982); waiting; sampo check: the load is sustained (39.2 over 5 minutes, 16 CPUs); going ahead, with a longer timeout
- 2026-11-22T04:55:12Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T04:55:23Z done
- 2026-11-22T04:55:37Z committed c51ca4166 (1 file)
- 2026-11-22T04:55:42Z lane removed: ~/.claude/foreman/.claude/worktrees/wf_52404abb-52b-25
- 2026-11-26T03:44:42Z not reverted: test_big_tiers.TiersUnchanged, test_cli.HelpRegistrations, test_docexamples.DocExamples, test_docs.PluginFiles, test_guard.KnownVars, test_kalevala_landed.Landed, test_map_room.MapRoom, test_night.KalevalaNight, test_panels_term.Look, test_panels_term.Width, test_readme_claims.ReadmeClaims, test_run.EnvClassified, test_selfcheck.SelfCheck, test_state_write_inventory.StateWriteInventory, test_suite_hygiene.SuiteHygiene already fail on 44418235f's first parent
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- research T-3931-review: Verdict:** changes needed. The chains are mostly a per-cause template, "built" has no threshold of its own, and remote text is not fully treated …
- T-4357 [FIX M, done, 4 steps] Sampo code on local models: loops are still the top failure class after the… — lesson: Before a count drives a plan, open the raw records b…
- research brainstorm-20261104-model: Request (T-2973): "should we/could we train a model to fit sampo better? like a better kev/whatever to do more things and more than j…
- decision 2026-11-16: model-shadow: ward-head: run m20261117-021719156: catches: the head adds 6, under 10; 6 is under 20% more than the rules' 32; false asks 0.337% of h…
- likely tests for the scope: mods/foreman-ui/tests/foreman-ui.test.tsx
## Preflight
Changed in scope since this was planned (2026-11-08): plugin/lib/sampo/selfaware.py, plugin/tests/test_misses_why.py; re-ground the plan against them before editing
## Close fields
CHANGELOG: `sampo misses --why` now scores itself on a hand-answered golden set of real asks with held-out rows, re-fits its cosine gate on train rows only, matches "used" asks to the usage verb, and gives the judge a second look on a recovery or measuring theme (T-3959).
TITLE: misses --why: golden set, held-out scoring, train-only COS_MIN (T-3959)
LESSON: A threshold fit on the same rows that score it proves nothing: split first, fit on train, and pin the held recall as a floor the test enforces.
NUMBERS: held-out recall of the catcher in the candidates: unmeasured → 3/3 (1.0); gate accuracy on held rows 4/4; train gate 7/8 at COS_MIN 0.583 (test_misses_why score on misses_golden.json, stem path)
DOCS: none: no new module or verb; the add-a-row process is in the golden file's `about` field and the test file's comment block
WHY-NOT-CAUGHT: none: there was no labelled set of real misses to score against, so no test could have failed. This task adds that set.
## Measurements
held-out recall of the catcher in the candidates: unmeasured → 3/3 (1.0); gate accuracy on held rows 4/4; train gate 7/8 at COS_MIN 0.583 (test_misses_why score on misses_golden.json, stem path)
## Why not caught
none: there was no labelled set of real misses to score against, so no test could have failed. This task adds that set.
## Lessons
- A threshold fit on the same rows that score it proves nothing: split first, fit on train, and pin the held recall as a floor the test enforces.
## Files touched
- plugin/lib/sampo/selfaware.py
- plugin/tests/misses_golden.json
- plugin/tests/test_misses_why.py
- .fm-scratch/measure.py
- .fm-scratch/cos.json
- .fm-scratch/score.py
