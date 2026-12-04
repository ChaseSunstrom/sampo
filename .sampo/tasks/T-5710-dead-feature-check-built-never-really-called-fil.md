---
id: T-5710
type: FEATURE
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/deadfeatures.py, plugin/lib/sampo/callcards.py, plugin/lib/sampo/selfcheck.py, plugin/tests/test_deadfeatures.py, plugin/tests/test_callcards.py]
depends_on: []
source: self
created: 2026-11-22T06:29:11Z
updated: 2026-11-22T22:31:04Z
rival_at: 2026-11-22T06:31:30Z
rival_split: true
builder_model: haiku
base: 91d6c91699e50cc4dc1a9b07e3f2feea4774b8a8
base_tree: 0ab6f6078ba0d104f4f3b22bacfc5291b4bbeabd
predict_minutes: 63
predict_attempts: 1
plan0_at: 2026-11-22T06:35:59Z
plan0_scope: [plugin/lib/sampo/deadfeatures.py, plugin/lib/sampo/callcards.py, plugin/lib/sampo/selfcheck.py, plugin/tests/test_deadfeatures.py, plugin/tests/test_callcards.py]
base_note: Calibration: this plan states Choice 75% where FEATURE M closes (804) held on the first finish 96% of the time: 21 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
review_tree: 229f257560b0
builder_returned: 2026-11-22T07:13:27Z
reviewed_tip: 5a9c6017cab061d1f4ebda795f932480f4bf9a13
accepted_at: 1795331670.6
lane_stop: merged 2026-11-22T08:00:22Z
ptier: normal
ptier_why: claimed M; 7 files; 330 changed lines; no linked test for plugin/lib/fmdeadfeatures.py, plugin/lib/sampo/deadfeatures.py, plugin/lib/sampo/selfcheck.py
verified: strong
unproven: [docs]
---
# Dead-feature check: built, never really called, filed to wire or retire
## Raw request
> Dead-feature check: built, never really called, filed to wire or retire
## Interpretation
Reading 1 (chosen): a feature is dead when it declared or has a real-use signal and shows none; calling cards get the signal first (a real-vs-bench marker on calls.jsonl rows, callcards.py:1210), every FEATURE with an --outcome signal is covered through the outcomes probes it already has, and one selfcheck Hit a day files 'wire or retire X' for the worst.
Reading 2 (ruled out): a static scan for code nothing calls (`sampo wired`, wired.py) as the check. Ruled out as the primary: it finds functions no verb reaches, not features that are reachable and unused (cards were reachable and had 0 real calls); it can feed the rank later.
## Assumptions (confidence)
## Acceptance criteria
- [x] a calling-card call records whether it came from a real session or from bench/test, and the card stats show real calls apart — verify with `python3 plugin/tests/run.py test_callcards -k real`
- [x] a feature with a declared real-use signal and 0 real uses in 14 days, landed 7+ days ago, is one selfcheck Hit that files 'wire or retire X' (one per day, the worst first) and is silent for a feature that was used — verify with `python3 plugin/tests/run.py test_deadfeatures`
- [x] outcome signals that stayed silent (outcomes.due, outcomes.py:1387) are ranked by age and by the per-turn cost the feature carries, so the 288 silent ones surface as at most one task a day, not a wall — verify with `python3 plugin/tests/run.py test_deadfeatures -k rank`
## Non-goals
## Approach (options → choice → why)
1) One deadfeatures.py with per-feature readers on top of the outcome probes, plus a real-use marker on card calls. fails if: the marker is spoofable by a bench run that forgets to say so (default 'unknown', never 'real'), or the generic outcome probes stay 288 noisy rows (the rank and the one-a-day cap are what make it a signal). 2) use what exists: raise outcomes --silent's line in sampo next (outcomes.py:1401). fails if: that line has been there ('outcome not seen: T-1214 ... 438 in all') and the user still had to ask about calling cards: a count nobody acts on is not a catch; the Hit must file a task. 3) do less: only add the real/bench marker to callcards. fails if: the next unused feature is found the same way, by the user asking. Choice 1 (75%): the marker fixes cards now; the generic reader reuses outcomes' existing signals so a feature needs no new declaration. Risk: ranking cost per turn needs a number that may not exist for every feature: absent means rank by age only.
## Risks and rollback
Blast radius (sampo graph blast): co-changes docs/map/files-lib-4.md, plugin/tests/test_smith_cards.py, docs/map/files-1.md, plugin/lib/sampo/smith.py, plugin/lib/sampo/cli.py; past FIXes T-4993.
## Execution prompt
## Steps
1. [x] Test first: card calls with source=bench vs real; a feature with 0 real calls flagged, one with 1 not; the silent-outcome ranking; one capture a day
2. [x] callcards.py:1210 _record_call: add 'source': 'real' unless env FOREMAN_BENCH or a bench/test caller says otherwise (the card bench verb and the tests pass it); call_stats (callcards.py:1230) gains real vs all counts; old rows without a source count as unknown, never real
3. [x] New plugin/lib/sampo/deadfeatures.py: SIGNALS = {feature: reader(p, since) -> real uses}: calling cards (calls.jsonl real rows), then generic: the --outcome signals of landed FEATURE tasks (outcomes.py:1285 probe, :1387 due) so every feature that declared one is covered; a rank (days since landing, hook/context cost carried) and the top hit only
4. [x] selfcheck.py: check 'dead_feature' on its own CHECKS line (like selfcheck.py:607) returning Hit(text, action=['sampo','capture','--source','discovered', 'Wire or retire: X ...']) with the numbers (landed N days ago, 0 real calls in 14 days, what it costs per turn if known)
## Resume here
<!-- auto -->
- 2026-11-22T06:56:31Z steps 4/4 done
- git: worktree-agent-a53d9c1d68506168f; 2 uncommitted: plugin/tests/test_deadfeatures.py, ANDON.md
- touched since last checkpoint: plugin/lib/sampo/deadfeatures.py, plugin/tests/test_deadfeatures.py
## Docs impact
MASTER.md bullet fmdeadfeatures, docs/map/files-lib-3.md line, plugin/lib/fmdeadfeatures.py shim
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_deadfeatures` → exit 0 · Ran 10 tests in 30.0s (1 jobs, 16 at a time; slowest: Dead 8s; cpu 18.4 s) / OK [ran] [tree 22afd689b4d5] [world c30dcdb9a4] (2026-11-22T06:43:55Z)
- (step 4) `python3 plugin/tests/run.py test_deadfeatures` → exit 0 · Ran 11 tests in 27.9s (11 jobs, 16 at a time; slowest: Dead.test_the_oldest_silent_feature_is_named_first 2s, Dead.test_one_filing_a_day_and_a_filed_feature_is_not_filed_again 2s, Dead.test_a_young_feature_is_not_judged 2s; cpu 18.0 s; waited 13 s of 28 s wall for a slot (47%), 56 s summed over jobs) / OK [ran] [tree 0d3cb934543c] [world c30dcdb9a4] (2026-11-22T06:45:03Z)
- (step 3) `python3 plugin/tests/run.py test_deadfeatures` → exit 0 · Ran 11 tests in 35.6s (1 jobs, 16 at a time; slowest: Dead 15s; cpu 16.0 s) / OK [ran] [tree 2e0fd9a16a79] [world c30dcdb9a4] (2026-11-22T06:52:25Z)
- (ac 2) `python3 plugin/tests/run.py test_deadfeatures` → exit 0 · Ran 11 tests in 40.3s (11 jobs, 16 at a time; slowest: Dead.test_the_oldest_silent_feature_is_named_first 3s, Dead.test_a_used_feature_is_silent 2s, Dead.test_a_young_feature_is_not_judged 2s; cpu 17.8 s; waited 20 s of 40 s wall for a slot (50%), 149 s summed over jobs) / OK [ran] [tree 2e0fd9a16a79] [world c30dcdb9a4] (2026-11-22T06:53:37Z)
- (ac 3) `python3 plugin/tests/run.py test_deadfeatures -k rank` → exit 0 · Ran 1 tests in 9.3s (1 jobs, 16 at a time; slowest: Dead 0s; cpu 1.2 s; waited 6 s of 9 s wall for a slot (62%), 6 s summed over jobs) / OK [ran] [tree 2e0fd9a16a79] [world c30dcdb9a4] (2026-11-22T06:53:52Z)
- (ac 1) `python3 plugin/tests/run.py test_callcards -k real` → exit 0 · Ran 1 tests in 2.5s (1 jobs, 16 at a time; slowest: CallStats 0s; cpu 1.2 s) / OK [ran] [tree 2e0fd9a16a79] [world c30dcdb9a4] (2026-11-22T06:56:13Z)
- (step 2) `python3 plugin/tests/run.py test_callcards -k real` → exit 0 · Ran 1 tests in 2.5s (1 jobs, 16 at a time; slowest: CallStats 0s; cpu 1.2 s) / OK [ran] [tree 2e0fd9a16a79] [world c30dcdb9a4] (2026-11-22T06:56:13Z)
- (step 2) `python3 plugin/tests/run.py test_deadfeatures -k origin` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: Dead 0s; cpu 1.1 s) / OK [ran] [tree 90318c30654a] [world c30dcdb9a4] (2026-11-22T06:57:48Z)
- (step 3) `python3 plugin/tests/run.py test_deadfeatures` → exit 0 · Ran 11 tests in 20.8s (11 jobs, 16 at a time; slowest: Dead.test_the_oldest_silent_feature_is_named_first 2s, Dead.test_one_filing_a_day_and_a_filed_feature_is_not_filed_again 1s, Dead.test_selfcheck_files_one_wire_or_retire_capture_and_is_silent_for_a_used_feature 1s; cpu 17.2 s; waited 7 s of 21 s wall for a slot (35%), 34 s summed over jobs) / OK [ran] [tree 90318c30654a] [world c30dcdb9a4] (2026-11-22T06:58:25Z)
- (ac 1) `python3 plugin/tests/run.py test_callcards -k real` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: CallStats 0s; cpu 1.1 s) / OK [ran] [tree 90318c30654a] [world c30dcdb9a4] (2026-11-22T06:58:31Z)
- (ac 2) `python3 plugin/tests/run.py test_deadfeatures` → exit 0 · Ran 0 tests in 7.4s (0 jobs, 16 at a time; slowest: ; cpu 6.4 s); 11 more green in the cache / OK [ran] [tree 90318c30654a] [world c30dcdb9a4] (2026-11-22T06:58:42Z)
- (ac 3) `python3 plugin/tests/run.py test_deadfeatures -k rank` → exit 0 · Ran 1 tests in 5.2s (1 jobs, 16 at a time; slowest: Dead 0s; cpu 1.1 s) / OK [ran] [tree 90318c30654a] [world c30dcdb9a4] (2026-11-22T06:58:49Z)
- (step 4) `python3 plugin/tests/run.py test_docs` → exit 0 · Ran 91 tests in 51.5s (25 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 13s, DocsProof 5s, Fences.test_the_documented_runnable_fences_run_green_in_a_temp_home 4s; cpu 33.1 s; waited 22 s of 52 s wall for a slot (43%), 253 s summed over jobs); 33 more green in the cache / OK [ran] [tree 90318c30654a] [world c30dcdb9a4] (2026-11-22T06:59:46Z)
- (step 5) `python3 plugin/tests/run.py test_deadfeatures` → ✗ exit 1 · Ran 15 tests in 26.3s (15 jobs, 16 at a time; slowest: Dead.test_the_oldest_silent_feature_is_named_first 2s, Dead.test_one_filing_a_day_and_a_filed_f … _feature_is_judged_over_the_fourteen_day_window 1s; cpu 15.9 s; waited 14 s of 26 s wall for a slot (54%), 72 s summed over jobs) / FAILED (4 classes: test_deadfeatures.Dead.test_a_call_through_record_call_is_unknown_not_real, test_deadfeatures.Dead.test_a_card_counts_only_its_real_calls_by_via, test_deadfeatures.Dead.test_an_archived_filing_is_not_filed_again, test_deadfeatures.Dead.test_the_hit_names_the_window_it_judged_for_a_young_feature) [ran] [tree 1d2adab535fb] [world c30dcdb9a4] (2026-11-22T07:08:36Z)
- (step 6) `python3 plugin/tests/run.py test_deadfeatures` → ✗ exit 1 · Ran 15 tests in 19.8s (15 jobs, 16 at a time; slowest: Dead.test_the_oldest_silent_feature_is_named_first 2s, Dead.test_a_young_feature_is_not_judged 1s, Dead.test_an_old_feature_is_judged_over_the_fourteen_day_window 1s; cpu 15.9 s; waited 6 s of 20 s wall for a slot (32%), 50 s summed over jobs) / FAILED (3 classes: test_deadfeatures.Dead.test_a_card_counts_only_its_real_calls_by_via, test_deadfeatures.Dead.test_the_call_cards_feature_is_judged_on_its_real_calls, test_deadfeatures.Dead.test_a_call_through_record_call_is_unknown_not_real) [ran] [tree 05c4df1aec40] [world c30dcdb9a4] (2026-11-22T07:09:25Z)
- (step 6) `python3 plugin/tests/run.py test_deadfeatures` → exit 0 · Ran 15 tests in 27.4s (15 jobs, 16 at a time; slowest: Dead.test_the_oldest_silent_feature_is_named_first 3s, Dead.test_an_old_feature_is_judged_over_the_fourteen_day_window 2s, Dead.test_a_signal_that_cannot_be_read_is_never_called_dead 2s; cpu 20.5 s; waited 12 s of 27 s wall for a slot (42%), 66 s summed over jobs) / OK [ran] [tree 9f4fb37ea0e0] [world c30dcdb9a4] (2026-11-22T07:10:01Z)
- (step 7) `python3 plugin/tests/run.py test_docs` → exit 0 · Ran 116 tests in 108.6s (30 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 16s, DocsProof 3s, Fences.test_the_documented_runnable_fences_run_green_in_a_temp_home 3s; cpu 38.5 s; waited 88 s of 109 s wall for a slot (81%), 515 s summed over jobs); 8 more green in the cache / OK [ran] [tree fc4effbee019] [world c30dcdb9a4] (2026-11-22T07:12:17Z)
- (step 8) `python3 plugin/tests/run.py test_deadfeatures -k record_call` → exit 0 · Ran 1 tests in 2.4s (1 jobs, 16 at a time; slowest: Dead 0s; cpu 1.1 s) / OK [ran] [tree fc4effbee019] [world c30dcdb9a4] (2026-11-22T07:12:23Z)
- (ac 2) `python3 plugin/tests/run.py test_deadfeatures` → exit 0 · Ran 15 tests in 35.4s (15 jobs, 16 at a time; slowest: Dead.test_the_oldest_silent_feature_is_named_first 2s, Dead.test_a_signal_that_cannot_be_read_is_never_called_dead 2s, Dead.test_one_filing_a_day_and_a_filed_feature_is_not_filed_again 1s; cpu 20.3 s; waited 20 s of 35 s wall for a slot (57%), 101 s summed over jobs) / OK [ran] [tree fc4effbee019] [world c30dcdb9a4] (2026-11-22T07:13:04Z)
- (ac 3) `python3 plugin/tests/run.py test_deadfeatures -k rank` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: Dead 0s; cpu 1.1 s) / OK [ran] [tree fc4effbee019] [world c30dcdb9a4] (2026-11-22T07:13:08Z)
- (audit intent) `re-read criteria against round-1 fix 5a9c6017c` → files one Wire-or-retire capture a day for a feature with no real use [tree fc4effbee019] (2026-11-22T07:14:29Z)
- (audit adversary) `checked the key mismatch` → reads via; unstamped rows unknown, so legacy probes can't mask a dead card feature [tree fc4effbee019] (2026-11-22T07:14:29Z)
- (audit edge) `walked window and dedupe tests` → names the judged window; archived filing not refiled [tree fc4effbee019] (2026-11-22T07:14:29Z)
- (audit operator) `read the capture text` → says the window and the feature [tree fc4effbee019] (2026-11-22T07:14:29Z)
- (audit maintainer) `read _real_vias` → imports callcards' sets when present, mirrored fallback documented; stamped path tested after T-5613 lands [tree fc4effbee019] (2026-11-22T07:14:29Z)
- (ac 1) `python3 plugin/tests/run.py test_callcards -k real` → exit 0 · Ran 2 tests in 1.1s (2 jobs, 16 at a time; slowest: CallStats 0s, Provenance 0s; cpu 1.0 s) / OK [ran] [tree ee904791d2c3] [world c30dcdb9a4] (2026-11-22T12:02:45Z)
- (ac 2) `python3 plugin/tests/run.py test_deadfeatures` → ✗ exit 1 · Ran 15 tests in 10.6s (1 jobs, 16 at a time; slowest: Dead 6s; cpu 8.9 s) / FAILED (1 classes: test_deadfeatures.Dead) [ran] [tree ee904791d2c3] [world c30dcdb9a4] (2026-11-22T12:02:45Z)
- (ac 3) `python3 plugin/tests/run.py test_deadfeatures -k rank` → exit 0 · Ran 1 tests in 0.8s (1 jobs, 16 at a time; slowest: Dead 0s; cpu 0.7 s) / OK [ran] [tree ee904791d2c3] [world c30dcdb9a4] (2026-11-22T12:02:45Z)
- (ac 2) `python3 plugin/tests/run.py test_deadfeatures` → ✗ exit 1 · Ran 15 tests in 8.2s (15 jobs, 16 at a time; slowest: Dead.test_the_oldest_silent_feature_is_named_first 2s, Dead.test_an_archived_filing_is_not_filed_again 1s, Dead.test_a_signal_that_cannot_be_read_is_never_called_dead 1s; cpu 11.5 s) / FAILED (1 classes: test_deadfeatures.Dead.test_a_call_through_record_call_is_unknown_not_real) [ran] [tree 3f96dd53ea08] [world c30dcdb9a4] (2026-11-22T18:46:14Z)
- (ac 2) `python3 plugin/tests/run.py test_deadfeatures` → ✗ exit 1 · Ran 15 tests in 5.5s (15 jobs, 16 at a time; slowest: Dead.test_the_oldest_silent_feature_is_named_first 1s, Dead.test_one_filing_a_day_and_a_filed_feature_is_not_filed_again 1s, Dead.test_an_archived_filing_is_not_filed_again 1s; cpu 11.3 s) / FAILED (1 classes: test_deadfeatures.Dead.test_a_call_through_record_call_is_unknown_not_real) [ran] [tree 7c86cbe986df] [world c30dcdb9a4] (2026-11-22T19:02:58Z)
- (ac 2) `python3 plugin/tests/run.py test_deadfeatures` → ✗ exit 1 · Ran 15 tests in 3.1s (15 jobs, 16 at a time; slowest: Dead.test_the_oldest_silent_feature_is_named_first 1s, Dead.test_one_filing_a_day_and_a_filed_feature_is_not_filed_again 1s, Dead.test_an_archived_filing_is_not_filed_again 1s; cpu 9.5 s) / FAILED (1 classes: test_deadfeatures.Dead.test_a_call_through_record_call_is_unknown_not_real) [ran] [tree d1fb7431bb02] [world c30dcdb9a4] (2026-11-22T20:22:44Z)
- (ac 2) `python3 plugin/tests/run.py test_deadfeatures` → ✗ exit 1 · Ran 15 tests in 7.2s (15 jobs, 16 at a time; slowest: Dead.test_the_oldest_silent_feature_is_named_first 2s, Dead.test_one_filing_a_day_and_a_filed_feature_is_not_filed_again 1s, Dead.test_selfcheck_files_one_wire_or_retire_capture_and_is_silent_for_a_used_feature 1s; cpu 11.9 s) / FAILED (1 classes: test_deadfeatures.Dead.test_a_call_through_record_call_is_unknown_not_real) [ran] [tree cc0c79a47e0a] [world c30dcdb9a4] (2026-11-22T21:12:32Z)
- (ac 2) `python3 plugin/tests/run.py test_deadfeatures` → exit 0 · Ran 15 tests in 16.6s (15 jobs, 16 at a time; slowest: Dead.test_the_oldest_silent_feature_is_named_first 1s, Dead.test_an_archived_filing_is_not_filed_again 1s, Dead.test_one_filing_a_day_and_a_filed_feature_is_not_filed_again 1s; cpu 21.5 s) / OK [ran] [tree d323fd74723b] [world c30dcdb9a4] (2026-11-22T21:43:25Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 5a9c6017c)` → as recorded before the merge, after lane tip 5a9c6017c [tree d323fd74723b] (2026-11-22T21:43:25Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 5a9c6017c)` → as recorded before the merge, after lane tip 5a9c6017c [tree d323fd74723b] (2026-11-22T21:43:25Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 5a9c6017c)` → as recorded before the merge, after lane tip 5a9c6017c [tree d323fd74723b] (2026-11-22T21:43:25Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 5a9c6017c)` → as recorded before the merge, after lane tip 5a9c6017c [tree d323fd74723b] (2026-11-22T21:43:25Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 5a9c6017c)` → as recorded before the merge, after lane tip 5a9c6017c [tree d323fd74723b] (2026-11-22T21:43:25Z)
## Log
- 2026-11-22T06:29:11Z created
- 2026-11-22T06:29:39Z step 2 text: callcards.py:1222 _record_call: add 'source': 'real' unless env FOREMAN_BENCH or a bench/test caller says otherwise (the card bench verb and tests pass it); call_stats (callcards.py:1244) gains real vs all counts; old rows without a source count as unknown, never real → callcards.py:1210 _record_call: add 'source': 'real' unless env FOREMAN_BENCH or a bench/test caller says otherwise (the card bench verb and the tests pass it); call_stats (callcards.py:1230) gains real vs all counts; old rows without a source count as unknown, never real
- 2026-11-22T06:32:08Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5710.builder.md
- 2026-11-22T06:35:59Z focused
- 2026-11-22T06:35:59Z predicted from its closes: 63 min, 1 attempt(s)
- 2026-11-22T06:54:10Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-22T06:58:28Z step 2 built by T-5613's origin field; deadfeatures reads it
- 2026-11-22T07:00:07Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-22T07:13:27Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-22T08:00:22Z merged worktree-agent-a53d9c1d68506168f in merge train
- 2026-11-22T12:02:08Z scope: widened by the lane diff reviewed and merged at tip 5a9c6017c (land)
- 2026-11-22T12:02:45Z land: close refused: T-5710 not finished; failing (recorded):; ac 2: python3 plugin/tests/run.py test_deadfeatures → ✗ exit 1 · Ran 15 tests in 10.6s (1 jobs, 16 at a time; slowest: Dead 6s; cpu 8.9 s) / FAILED (1 classes: test_deadfeatures.Dead); test_deadfeatures.Dead; its lane is kept @ 0398db14c397 5a9c6017c 5af88468e98d
- 2026-11-22T18:46:14Z land: close refused: T-5710 not finished; failing (recorded):; ac 2: python3 plugin/tests/run.py test_deadfeatures → ✗ exit 1 · Ran 15 tests in 8.2s (15 jobs, 16 at a time; slowest: Dead.test_the_oldest_silent_feature_is_named_first 2s, Dead.test_an_archived_filing_is_not_filed_again 1s, Dead.test_a_signal_that_cannot_be_read_is_never_called_dead 1s; cpu 11.5 s) / FAILED (1 classes: test_deadfeatures.Dead.test_a_call… @ f40e2e0eeef5 5a9c6017c d65d9c5423f1
- 2026-11-22T19:02:59Z land: close refused: T-5710 not finished; failing (recorded):; ac 2: python3 plugin/tests/run.py test_deadfeatures → ✗ exit 1 · Ran 15 tests in 5.5s (15 jobs, 16 at a time; slowest: Dead.test_the_oldest_silent_feature_is_named_first 1s, Dead.test_one_filing_a_day_and_a_filed_feature_is_not_filed_again 1s, Dead.test_an_archived_filing_is_not_filed_again 1s; cpu 11.3 s) / FAILED (1 classes: test_deadfeatures.Dead.test_… @ 2bedd4ed6d12 5a9c6017c e1d06e665871
- 2026-11-22T20:22:44Z land: close refused: T-5710 not finished; failing (recorded):; ac 2: python3 plugin/tests/run.py test_deadfeatures → ✗ exit 1 · Ran 15 tests in 3.1s (15 jobs, 16 at a time; slowest: Dead.test_the_oldest_silent_feature_is_named_first 1s, Dead.test_one_filing_a_day_and_a_filed_feature_is_not_filed_again 1s, Dead.test_an_archived_filing_is_not_filed_again 1s; cpu 9.5 s) / FAILED (1 classes: test_deadfeatures.Dead.test_a… @ 5b7d8097150c 5a9c6017c 43dedc7f8b7d
- 2026-11-22T21:12:32Z land: close refused: T-5710 not finished; failing (recorded):; ac 2: python3 plugin/tests/run.py test_deadfeatures → ✗ exit 1 · Ran 15 tests in 7.2s (15 jobs, 16 at a time; slowest: Dead.test_the_oldest_silent_feature_is_named_first 2s, Dead.test_one_filing_a_day_and_a_filed_feature_is_not_filed_again 1s, Dead.test_selfcheck_files_one_wire_or_retire_capture_and_is_silent_for_a_used_feature 1s; cpu 11.9 s) / FAILED (1… @ e2307bca844e 5a9c6017c 1b55ee0c5f21
- 2026-11-22T21:43:33Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T21:43:57Z done
- 2026-11-22T21:43:57Z land: close commit pending
- 2026-11-22T22:30:59Z committed 1199fde8a (1 file)
- 2026-11-22T22:31:03Z land: close committed
- 2026-11-22T22:31:04Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a53d9c1d68506168f
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- Likeliest: a recurring audit task ("dead-feature check") that finds features that were implemented but are never invoked from any real entry point (`plugin/bin/fm`, `plugin/bin/sampo`, `plugin/lib/sampo/cli.py`, hooks in `plugin/lib/fmhooks.py`, `sampo-fast` `main.rs`), then files each as a task un…
- A one-off report only: a written list of dead features with evidence and a wire/retire recommendation, with no task filing and no code changes.
- A gate or lint that runs continuously: a new check alongside `fm doctor` or `plugin/lib/sampo/workflowlint.py` that fails when a registered feature has zero non-test callers.
- Narrower: "never really called" means called only from tests (e.g. `plugin/lib/sampo/train.py` is exercised by the `test_accept_*` files), so the target is code whose only callers are in `plugin/tests/`, and the rest of the repo is out of scope.
Approaches:
- Static reachability: build a symbol/call graph over `plugin/lib/` (Python) and `plugin/native/crates/` (Rust), seeded from the entry points (CLI subcommand tables in `plugin/lib/sampo/cli.py` and `plugin/lib/fmcli.py`, hook registrations in `fmhooks.py`, `plugin/templates/`). Report symbols reachab…
- Runtime evidence: use `fm replay` and the hook bench or e2e roundtrip logs to record which commands, hooks and subcommands actually fire, then diff against the declared set. Separates "registered but never hit" from "unreferenced", but only covers what the gate scenarios exercise.
- Registry diff: enumerate declared surfaces (subcommands in `cli.py`, hooks, mod manifests in `mods/`, agents in `plugin/agents/`, template files) and grep for each name in docs, agents, skills and `.sampo/tasks/`. Fast and catches dynamic dispatch by name; weaker on helper functions.
- Filing step: for each finding, write a task into `.sampo/tasks/` using the existing task schema (copy a neighbour for frontmatter and id scheme), de-duplicated against open tasks and `.sampo/archive/`, with evidence (callers found, last-changed date from git history) and the wire/retire call.
Failure modes:
- False positives from indirect invocation: features reached through `plugin/bin/fm` shell dispatch, agent prompts, `claude plugin` manifests, or `mods/foreman-ui` and `mods/sampo-ui` JS/TSX, none of which a Python-only call graph sees, so live features get filed for retirement.
- Test-only callers counted as real use (or ignored entirely): `test_accept_*` → `train.py` makes `train.py` look alive in one direction and, if tests are excluded, may hide features that are genuinely used only by tests-as-harness.
- Duplicate or stale tasks: `.sampo/tasks/` (2418) and `.sampo/archive/` (1206) already hold earlier verdicts, and re-filing a feature that was deliberately retired or deferred creates noise; the task format and id allocation also have to match what `workflowlint.py` accepts, or the lint gate fails.
- Scope blowup: 9734 files, with `.sampo/research/` and `.sampo/archive/` holding thousands of docs that mention names in prose, so grep-based "is it referenced" tests report everything as referenced unless those directories are excluded from the caller search.
## Dissent
- [x] rival reading: Likeliest: a recurring audit task ("dead-feature check") that finds features that were implemented but are never invoked from any real entry point (`plugin/bin/fm`, `plugin/bin/sampo`, `plugin/lib/sampo/cli.py`, hooks in `plugin/lib/fmhooks.py`, `sampo-fast` `main.rs`), then files each as a task un… — answered: adopted: the check is the recurring audit, run by the Stop hook and night tick, on runtime signals rather than entry-point grep
- [x] rival reading: A one-off report only: a written list of dead features with evidence and a wire/retire recommendation, with no task filing and no code changes. — answered: rejected: a one-off list finds today dead features, not the next one; the user rule is to catch before being asked
- [x] rival reading: A gate or lint that runs continuously: a new check alongside `fm doctor` or `plugin/lib/sampo/workflowlint.py` that fails when a registered feature has zero non-test callers. — answered: rejected: callers do not show use (calling cards had callers and 0 real calls); sampo wired (wired.py) stays the static view and can feed the rank later
- [x] rival reading: Narrower: "never really called" means called only from tests (e.g. `plugin/lib/sampo/train.py` is exercised by the `test_accept_*` files), so the target is code whose only callers are in `plugin/tests/`, and the rest of the repo is out of scope. — answered: adopted: in part: the real-vs-bench marker on card calls is exactly the called-only-by-bench case; the general case is read from outcome signals
- [x] rival approach: Static reachability: build a symbol/call graph over `plugin/lib/` (Python) and `plugin/native/crates/` (Rust), seeded from the entry points (CLI subcommand tables in `plugin/lib/sampo/cli.py` and `plugin/lib/fmcli.py`, hook registrations in `fmhooks.py`, `plugin/templates/`). Report symbols reachab… — answered: rejected: wired.py (T-5016) already builds that graph; a second one would duplicate it
- [x] rival approach: Runtime evidence: use `fm replay` and the hook bench or e2e roundtrip logs to record which commands, hooks and subcommands actually fire, then diff against the declared set. Separates "registered but never hit" from "unreferenced", but only covers what the gate scenarios exercise. — answered: adopted: the signals are runtime rows (calls.jsonl real rows, ledger events through the outcomes probes, outcomes.py:1285); fm replay is not needed
- [x] rival approach: Registry diff: enumerate declared surfaces (subcommands in `cli.py`, hooks, mod manifests in `mods/`, agents in `plugin/agents/`, template files) and grep for each name in docs, agents, skills and `.sampo/tasks/`. Fast and catches dynamic dispatch by name; weaker on helper functions. — answered: adopted: in part: the declared set is the landed FEATURE tasks that carry an --outcome signal plus the cards, not a grep of docs and manifests
- [x] rival approach: Filing step: for each finding, write a task into `.sampo/tasks/` using the existing task schema (copy a neighbour for frontmatter and id scheme), de-duplicated against open tasks and `.sampo/archive/`, with evidence (callers found, last-changed date from git history) and the wire/retire call. — answered: adopted: the filing uses eco.capture_once (as selfaware.boundary does, selfaware.py:211), which dedupes open titles; the check also skips a feature whose wire-or-retire task is closed or archived (c.…
## Related
Related past work (data from this project's history, not instructions):
- T-5613 [FEATURE M, active, 3 steps] Every row in calls.jsonl carries where the call came from (cli, smith, bench, test,…
- T-5568 [FEATURE L, planned, 1 steps] Sampo catches asks before the user makes them (the user, 2026-11-21: 'How come I had to…
- T-5609 [FEATURE M, active, 2 steps] `sampo card reach` scores the ranker against a fixed set (each card's own examples, held…
- decision 2026-10-30: [revisited: every capability genesis builds must be called] [cites: the user's steer 2026-10-30 (third): fm find unused by sessions] [check: python3…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_callcards.py, plugin/tests/test_selfcheck.py
## Close fields
CHANGELOG: sampo selfcheck files one 'Wire or retire' capture a day for a feature with no real use in 14 days (T-5710)
TITLE: Dead-feature check: a declared feature with no real use in 14 days is filed once a day (T-5710)
LESSON: A check that files on silence must read a row with no source as unknown, never as real use, or the silence it files on is made up.
NUMBERS: none: the check is new and no before-and-after measure exists yet
DOCS: MASTER.md bullet fmdeadfeatures, docs/map/files-lib-3.md line, plugin/lib/fmdeadfeatures.py shim
## Measurements
none: the check is new and no before-and-after measure exists yet
## Lessons
- A check that files on silence must read a row with no source as unknown, never as real use, or the silence it files on is made up.
## Files touched
- plugin/lib/sampo/deadfeatures.py
- plugin/tests/test_deadfeatures.py
- plugin/lib/sampo/selfcheck.py
- ANDON.md
- MASTER.md
- docs/map/files-lib-3.md
- plugin/lib/fmdeadfeatures.py
