---
id: T-5613
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-22T06:07:16Z
updated: 2026-11-22T11:53:52Z
builder_model: haiku
base: 91d6c91699e50cc4dc1a9b07e3f2feea4774b8a8
base_tree: 0ab6f6078ba0d104f4f3b22bacfc5291b4bbeabd
predict_minutes: 63
predict_attempts: 1
plan0_at: 2026-11-22T06:30:46Z
plan0_scope: []
builder_returned: 2026-11-22T06:51:04Z
review_tree: 3a03dded4b4e
reviewed_tip: d0734d1e0a11ca93d49dfdcce72ea4e8d64a48b6
accepted_at: 1795330987.8
lane_stop: merged 2026-11-22T08:00:21Z
verified: strong
unproven: [docs]
---
# Every row in calls.jsonl carries where the call came from (cli, smith, bench, test,…
## Raw request
> FEATURE: every row in calls.jsonl carries where the call came from (cli, smith, bench, test, harness) and `sampo doctor` prints one calling-cards line, so real use, bench noise and dead cards can be told apart
> CONTEXT: the user 2026-11-22: "read all of your past tool calls and turns and all of the other sessions too, and see how we can automate as much as possible with cards, hooks, etc. So you dont get fed unnecessary context and waste turns, same with builders" and "I want to hit the pedal to the metal". Mined in ~/.cache/claude-ops/automation-lead.md and automation-sessions.md (savings in input-equivalent tokens a day; the lead spends ~31M a day, kith ~166M).
> CONTEXT: the writer exists: _record_call (callcards.py:1210) appends {at, card, class, seconds, cached}, rotates at CALLS_CAP (:62), call_stats (:1230) feeds rank (:1730); but rows have no origin, so a bench arm (callcards.py:1648, fm code in a throwaway copy), the harness pre-run (smith.py:4185) and a person's `sampo card call` write identical rows. calls.jsonl did not exist until grounding probes wrote its first 12 rows (py-callers x2 at 22.92 s and 20.99 s, py-outline x7, pick-function and locate-function failed or machine rows): no real call was ever recorded, and these probe rows already reorder rank (callcards.py:1730), which sorts what fits by the smoothed pass rate of exactly these rows. doctor has a stack-card line only (doctor.py:2976 check_enforce, "cards named N, cards read M", registered at :3545) and nothing for calling cards. T-4919 built the row and the ranking; T-4344 shows doctor must not start a model call.
> CONTEXT: tier M; this is the foundation: the funnel, value, bounds, ablation and digest tasks read its rows
> DONE-WHEN: a `sampo card call` row has via cli, an fm code call via smith, a bench arm via bench, and call_stats leaves bench and test rows out of the pass rate :: python3 plugin/tests/run.py test_callcards -k provenance
> DONE-WHEN: `sampo doctor` prints one `calling cards:` line (real calls in 14 days, cards never called, lowest pass rate) and starts no model call :: python3 plugin/tests/run.py test_doctor -k card_line
## Interpretation
Reading 1 (chosen): each row _record_call (callcards.py:1210) writes gains a key 'via' with one of cli, smith, harness, bench, test, mcp. The Python keyword is named origin, NOT via: callcards.call and _call already take via= (callcards.py:1270, :1282), a callable that runs a chain's steps, so reusing the name would collide. Writers: cmd_card's call action (callcards.py:1924) passes origin from env SAMPO_CARD_ORIGIN when it names one of the six, else 'cli'; callcards.Session (callcards.py:1366; built at smith.py:4175) carries origin 'smith' by default, or the env value, and Session.call takes an origin so harness_call (smith.py:4185) records 'harness'; bench (callcards.py:1648) sets SAMPO_CARD_ORIGIN=bench in the arm's env so its throwaway fm code rows say bench; 'test' and 'mcp' are in the vocabulary for the test code and for T-5603's card_call to set. call_stats (callcards.py:1230) skips rows whose via is bench or test entirely (calls, pass rate and rank order), and counts rows with no via (written before this) as real. 'sampo doctor' gains one Result line 'calling cards' beside check_model_backends (doctor.py:773, wired at :3554): real calls in the last 14 days (by each row's 'at'), cards in the deck never called in the window, and the lowest pass rate with its card name; information only (PASS), no model call, no card run. Reading 2 (ruled out): inferring the origin from the process or cwd, which cannot tell a bench copy from a person; and deleting the 12 probe rows already in state/callcards/calls.jsonl (the guard refuses direct removal of state; they carry no via and age out of the 14-day window).
## Assumptions (confidence)
## Acceptance criteria
- [x] a 'sampo card call' row has via cli, an fm code Session call via smith, the harness pre-run via harness, a bench arm via bench, and call_stats leaves bench and test rows out of the pass rate while counting a row with no via — verify with `python3 plugin/tests/run.py test_callcards -k provenance`
- [x] 'sampo doctor' prints one 'calling cards:' line (real calls in 14 days, cards never called, lowest pass rate) and starts no model call — verify with `python3 plugin/tests/run.py test_doctor -k card_line`
## Non-goals
No removal or rewrite of existing rows, no inputs or file text in rows (the ledger stays inputs-free, callcards.py:1211 docstring), no funnel, value or digest report (later tasks read via), no change to rank's formula, no set of SAMPO_CARD_ORIGIN in the test helpers (tests set it per case).
## Approach (options → choice → why)
Options. 1) an origin keyword plus the SAMPO_CARD_ORIGIN env for the processes that cannot pass it (a bench arm's fm code), row key 'via', call_stats filter, doctor line. Fails if: a chain step's rows lose the origin (the nested via= lambda at callcards.py:1303 and :1410 must pass origin on), a bench row still counts in rank's pass rate (test writes bench rows and asserts call_stats unchanged), or the doctor line starts a model call. 2) a second ledger file for non-real calls. Fails if: two files to rotate and read, and rank has to merge them. 3) use what exists: the existing 'machine' class (callcards.py:63) for bench noise. Fails if: machine means confinement or environment failures and rate ignores it, so a bench pass would still be dropped as noise but a bench failure still counts as a call; it hides origin, it does not record it. 4) do less: add the key, no filter and no doctor line. Fails if: bench and test rows still move rank's order (callcards.py:1730), the corruption the request names. Choice 1 (86%): one key on a row that is already written, a filter in the one reader, and one doctor Result; the foundation T-5605, T-5612 and later ledger tasks read.
## Risks and rollback
## Execution prompt
## Steps
1. [x] RED first: test_callcards provenance tests (cli, smith, harness, env override, unknown env value falls back to cli, chain step keeps origin, bench and test rows excluded from call_stats, legacy row without via counted) and test_doctor card_line
2. [x] callcards.py: origin keyword through call, _call and _record_call (row key via), Session origin, cmd_card passes cli or the env value, bench sets the env for its arm, call_stats filter; smith.py:4185 harness_call passes harness
3. [x] doctor.py: check_card_calls(p) beside check_model_backends (doctor.py:773) appended at :3554; reads calls.jsonl only; 14-day window
## Resume here
<!-- auto -->
- 2026-11-22T06:34:10Z step 1/3: RED first: test_callcards provenance tests (cli, smith, harness, env override, unknown env value falls back to cli, chain step keeps origin, bench and test rows excluded from call_stats, legacy row without via counted) and test_doctor card_line
- git: worktree-agent-a9f420b6466716b23; 1 uncommitted: plugin/tests/test_callcards.py
- touched since last checkpoint: plugin/tests/test_callcards.py
## Docs impact
docs/map/files-1.md (the plugin/cards row: via, and bench and test rows left out of the rate, the rank and the doctor line)
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_callcards -k provenance` → ✗ exit 1 · Ran 10 tests in 14.4s (1 jobs, 16 at a time; slowest: Provenance 2s; cpu 5.6 s) / FAILED (1 classes: test_callcards.Provenance) [ran] [tree fd7cf6483b31] [world c30dcdb9a4] (2026-11-22T06:36:08Z)
- (step 1) `python3 plugin/tests/run.py test_doctor -k card_line` → ✗ exit 1 · Ran 3 tests in 5.4s (1 jobs, 16 at a time; slowest: CardLine 1s; cpu 1.2 s) / FAILED (1 classes: test_doctor.CardLine) [ran] [tree fd7cf6483b31] [world c30dcdb9a4] (2026-11-22T06:36:18Z)
- (step 2) `python3 plugin/tests/run.py test_callcards -k provenance` → exit 0 · Ran 10 tests in 5.1s (1 jobs, 16 at a time; slowest: Provenance 2s; cpu 2.5 s) / OK [ran] [tree 8b23eda3cc3c] [world c30dcdb9a4] (2026-11-22T06:37:28Z)
- (step 2) `python3 plugin/tests/run.py test_callcards -k CallStats` → exit 0 · Ran 16 tests in 5.8s (1 jobs, 16 at a time; slowest: CallStats 1s; cpu 1.6 s) / OK [ran] [tree 8b23eda3cc3c] [world c30dcdb9a4] (2026-11-22T06:37:37Z)
- (step 3) `python3 plugin/tests/run.py test_doctor -k card_line` → exit 0 · Ran 3 tests in 1.9s (1 jobs, 16 at a time; slowest: CardLine 0s; cpu 1.2 s) / OK [ran] [tree 5185850f6039] [world c30dcdb9a4] (2026-11-22T06:38:21Z)
- (step 3) `python3 plugin/tests/run.py test_callcards -k provenance` → exit 0 · Ran 10 tests in 3.8s (1 jobs, 16 at a time; slowest: Provenance 3s; cpu 2.4 s) / OK [ran] [tree 5185850f6039] [world c30dcdb9a4] (2026-11-22T06:38:28Z)
- (step 3) `python3 plugin/tests/run.py test_callcards --deadline 500` → exit 0 · Ran 127 tests in 209.5s (48 jobs, 16 at a time; slowest: Apply 4s, Confinement.test_a_process_left_behind_cant_change_the_checked_output 3s, ModelStep 3s; cpu 33.8 s; waited 188 s of 209 s wall for a slot (90%), 1648 s summed over jobs) / OK [ran] [tree 5185850f6039] [world c30dcdb9a4] (2026-11-22T06:42:02Z)
- (step 3) `python3 plugin/tests/run.py test_callcards --deadline 500` → exit 0 · Ran 9 tests in 30.1s (9 jobs, 16 at a time; slowest: Confinement.test_a_process_left_behind_cant_change_the_checked_output 3s, Confinement.test_no_network_connection_tcp_udp_or_unix 2s, Confinement.test_no_write_outside_the_scratch_copy 1s; cpu 11.3 s; waited 18 s of 30 s wall for a slot (60%), 86 s summed over jobs); 118 more green in the cache / OK [ran] [tree 5185850f6039] [world c30dcdb9a4] (2026-11-22T06:42:46Z)
- (step 3) `python3 plugin/tests/run.py test_smith_cards --deadline 500` → exit 0 · Ran 27 tests in 199.9s (21 jobs, 16 at a time; slowest: Harness.test_a_matched_fix_card_is_applied_and_the_model_fills_one_schema_slot 6s, Harness.test_a_method_is_fixed_by_its_dotted_name_not_a_same_named_module_function 6s, Harness.test_no_model_means_no_slot_is_asked_and_nothing_is_changed 5s; cpu 56.6 s; waited 179 s of 200 s wall for a slot (89%), 1086 s summed over jobs) / OK [ran] [tree 5185850f6039] [world c30dcdb9a4] (2026-11-22T06:46:22Z)
- (step 3) `python3 plugin/tests/run.py test_doctor --deadline 500` → exit 0 · Ran 182 tests in 304.3s (61 jobs, 16 at a time; slowest: ViewsRepair 15s, Fits 9s, LockProbe 7s; cpu 70.0 s; waited 286 s of 304 s wall for a slot (94%), 2142 s summed over jobs); 13 more green in the cache / OK [ran] [tree 5185850f6039] [world c30dcdb9a4] (2026-11-22T06:47:57Z)
- (step 3) `python3 plugin/tests/run.py test_smith_cards --deadline 500` → exit 0 · Ran 0 tests in 9.1s (0 jobs, 16 at a time; slowest: ; cpu 7.3 s); 27 more green in the cache / OK [ran] [tree 5185850f6039] [world c30dcdb9a4] (2026-11-22T06:48:15Z)
- (step 3) `python3 plugin/tests/run.py test_docs --deadline 500` → exit 0 · Ran 95 tests in 60.0s (25 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 10s, DocsProof 3s, Site 2s; cpu 31.9 s; waited 41 s of 60 s wall for a slot (68%), 319 s summed over jobs); 29 more green in the cache / OK [ran] [tree 3a03dded4b4e] [world c30dcdb9a4] (2026-11-22T06:49:40Z)
- (ac 1) `python3 plugin/tests/run.py test_callcards -k provenance` → exit 0 · Ran 10 tests in 23.2s (1 jobs, 16 at a time; slowest: Provenance 2s; cpu 2.4 s; waited 20 s of 23 s wall for a slot (86%), 20 s summed over jobs) / OK [ran] [tree 3a03dded4b4e] [world c30dcdb9a4] (2026-11-22T06:50:07Z)
- (ac 2) `python3 plugin/tests/run.py test_doctor -k card_line` → exit 0 · Ran 3 tests in 12.1s (1 jobs, 16 at a time; slowest: CardLine 0s; cpu 1.2 s; waited 10 s of 12 s wall for a slot (86%), 10 s summed over jobs) / OK [ran] [tree 3a03dded4b4e] [world c30dcdb9a4] (2026-11-22T06:50:20Z)
- (audit intent) `read the brief's criteria against the lane's final diff` → card calls record origin; doctor prints a calling cards line [tree 3a03dded4b4e] (2026-11-22T07:03:06Z)
- (audit adversary) `checked the reviewer's HIGH/MED findings against the final commit` → env origin can only hide rows, not inflate them (residual recorded) [tree 3a03dded4b4e] (2026-11-22T07:03:06Z)
- (audit edge) `walked the tests for empty, oversized and odd inputs` → 14-day edge, no-ledger case, legacy rows counted real [tree 3a03dded4b4e] (2026-11-22T07:03:06Z)
- (audit operator) `read the output and refusals a user sees` → doctor line never calls a card or model [tree 3a03dded4b4e] (2026-11-22T07:03:07Z)
- (audit maintainer) `read the touched functions for clarity and shared helpers` → residual: tag the 12 legacy probe rows; mcp origin has no producer yet [tree 3a03dded4b4e] (2026-11-22T07:03:07Z)
- (ac 1) `python3 plugin/tests/run.py test_callcards -k provenance` → exit 0 · Ran 10 tests in 1.4s (10 jobs, 16 at a time; slowest: Provenance.test_provenance_a_card_call_from_the_shell_is_cli 1s, Provenance.test_provenance_an_unknown_env_value_falls_back_to_the_callers_origin 0s, Provenance.test_provenance_the_env_names_the_origin_of_the_process 0s; cpu 3.0 s) / OK [ran] [tree c7ee2a80215f] [world c30dcdb9a4] (2026-11-22T11:53:30Z)
- (ac 2) `python3 plugin/tests/run.py test_doctor -k card_line` → exit 0 · Ran 3 tests in 0.9s (1 jobs, 16 at a time; slowest: CardLine 0s; cpu 0.7 s) / OK [ran] [tree c7ee2a80215f] [world c30dcdb9a4] (2026-11-22T11:53:30Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip d0734d1e0)` → as recorded before the merge, after lane tip d0734d1e0 [tree c7ee2a80215f] (2026-11-22T11:53:30Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip d0734d1e0)` → as recorded before the merge, after lane tip d0734d1e0 [tree c7ee2a80215f] (2026-11-22T11:53:30Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip d0734d1e0)` → as recorded before the merge, after lane tip d0734d1e0 [tree c7ee2a80215f] (2026-11-22T11:53:30Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip d0734d1e0)` → as recorded before the merge, after lane tip d0734d1e0 [tree c7ee2a80215f] (2026-11-22T11:53:30Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip d0734d1e0)` → as recorded before the merge, after lane tip d0734d1e0 [tree c7ee2a80215f] (2026-11-22T11:53:30Z)
## Log
- 2026-11-22T06:07:16Z created
- 2026-11-22T06:29:24Z planned: it has criteria and steps
- 2026-11-22T06:29:29Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5613.builder.md
- 2026-11-22T06:30:46Z focused
- 2026-11-22T06:30:46Z predicted from its closes: 63 min, 1 attempt(s)
- 2026-11-22T06:51:05Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-22T08:00:21Z merged worktree-agent-a9f420b6466716b23 in merge train
- 2026-11-22T11:53:39Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T11:53:44Z done
- 2026-11-22T11:53:44Z land: close commit pending
- 2026-11-22T11:53:51Z committed 9a6dd6421 (1 file)
- 2026-11-22T11:53:52Z land: close committed
- 2026-11-22T11:53:52Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a9f420b6466716b23
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5603 [FEATURE M, active, 3 steps] `sampo mcp` serves card_find and card_call (read cards only) so a Claude Code session…
- T-5609 [FEATURE M, planned, 2 steps] `sampo card reach` scores the ranker against a fixed set (each card's own examples, held…
- T-5607 [FEATURE M, active, 4 steps] A prompt that names an existing large source file arrives with that file's outline (at…
- decision 2026-11-22: T-5565: every grounded brainstorm idea is built, with no checklist page; the slate is ordered by how much each cuts the lead's own tokens and contex…
## Close fields
CHANGELOG: Calling-card calls record who made them (cli, smith, harness, bench, test or mcp), bench and test calls stay out of pass rates and the rank, and sampo doctor prints a calling cards line (T-5613).
TITLE: Calling-card calls record their origin; bench and test rows leave the rate and rank out; doctor prints a calling cards line (T-5613)
LESSON: A measurement that counts its own test traffic as real use reorders what it ranks; tag each row where it is written so every reader can filter it.
NUMBERS: none: the row gains one key (via) and the doctor line reads the ledger it already reads for the rank; no call is timed differently.
DOCS: docs/map/files-1.md (the plugin/cards row: via, and bench and test rows left out of the rate, the rank and the doctor line)
## Measurements
none: the row gains one key (via) and the doctor line reads the ledger it already reads for the rank; no call is timed differently.
## Lessons
- A measurement that counts its own test traffic as real use reorders what it ranks; tag each row where it is written so every reader can filter it.
## Plan gaps
- failed first: step 1 RED first: test_callcards provenance tests (cli, smith, harness, env override, unknown env value fa…
## Files touched
- plugin/tests/test_callcards.py
- plugin/tests/test_doctor.py
- plugin/lib/sampo/callcards.py
- plugin/lib/sampo/smith.py
- plugin/lib/sampo/doctor.py
- docs/map/files-1.md
