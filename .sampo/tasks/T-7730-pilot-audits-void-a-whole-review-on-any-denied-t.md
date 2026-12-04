---
id: T-7730
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-28T17:43:55Z
updated: 2026-11-28T18:46:31Z
asked: derived
base: 5e4d51399879e87a9550aee4f319e2ed2da6e30b
base_tree: e6465174bab6618388b3ca4d8dd447470bf8c79d
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-28T17:49:07Z
plan0_scope: []
review_tree: dc552614e828
changes_asked: ab0de206538f3920d
changes_asked_at: 2026-11-28T18:21:16Z
changes_asked_tree: aa4e517fcc0f
ptier: normal
ptier_why: claimed M; no files to measure; 215 changed lines
verified: strong
pilot_for: tip:9f3d94a422f408c20886997728dfc0233e630e6b
pilot_outcome: exception
pilot_reason: budget: audit would spend about $0.20; today $130.73 of $130.00 is spent; or raise it: fm budget set --day N --because "<why>"
pilot_done_for: tip:9f3d94a422f408c20886997728dfc0233e630e6b
pilot_done_tip: 9f3d94a422f408c20886997728dfc0233e630e6b
pilot_done_at: 2026-11-28T18:33:32Z
pilot_exc_tip: 9f3d94a422f408c20886997728dfc0233e630e6b
pilot_exc_tries: 1
reviewed_tip: 9f3d94a422f408c20886997728dfc0233e630e6b
accepted_tip: 9f3d94a422f408c20886997728dfc0233e630e6b
accepted_at: 1795891012.8
lane_stop: merged 2026-11-28T18:46:29Z
---
# Pilot audits void a whole review on any denied tool call, so lanes never land
## Raw request
> Pilot audits void a whole review on any denied tool call, so lanes never land
## Interpretation
Reading 1 (chosen): a denial only voids a review when it hides something the reviewer needed: a path inside the lane it reviews, a relative or path-less call, or an old row with a count and no paths; a denied absolute path outside the lane (the embedded audits/ files, the main checkout) hid nothing, because the lane is all it reviews and the embedded files are already in its prompt. Reading 2 (ruled out alone): stop the reviewer reading the embedded file by rewording the embed header; a model can still Read any outside path, so the void-on-any-denial stays and lanes stay held. The header reword is kept as a second, cheap layer.
## Assumptions (confidence)
## Acceptance criteria
- [x] a typed verdict whose only denials fall outside the lane and the embedded files is a review, and a denial inside the lane or with no verdict is still refused, naming the denied tool and path — verify with `python3 plugin/tests/run.py test_audit_run`
## Non-goals
## Approach (options → choice → why)
1) Judge each denial by its path: _usage_row keeps the denied tools and paths, refused() blocks only on a denial inside the lane, relative, path-less or of unknown shape; the failure reason names tool and path. likely outcome: T-7678 and the other held lanes get verdicts; a blind in-lane review stays refused.
2) use what exists: add the audits folder to --add-dir so the Read succeeds. fails if: it opens the whole state folder (other tasks audits, private state) to every reviewer, and a Read of the main checkout still voids the run.
3) do less: reword only the embed header so reviewers stop reading it. fails if: a model reads it anyway or reads another outside path; every such review is still void.
4) Ignore denials whenever a typed verdict exists. fails if: a reviewer refused on the very lane file it reviews answers ok blind, reopening the T-7418 hole.
Choice 1 (85%): it fixes the judge for every outside path, keeps the T-7418 guard for the lane, and adds 3 as a second layer at no cost.
## Risks and rollback
## Execution prompt
## Steps
1. [x] test first: denied-path rows in the stub and refused() cases
2. [x] ideas._usage_row keeps the denied tools and paths; refused() judges by them; the reason names them
## Resume here
## Docs impact
none: internal judge of reviewer refusals
## Verification evidence
- `python3 plugin/tests/run.py test_audit_run -k Denied` → exit 0 · Ran 6 tests in 9.6s (1 jobs, 16 at a time; slowest: DeniedLens 4s; cpu 8.8 s) / OK (start tree: baseline, a test-only repair of a trunk red) [ran] [tree 8cc734f1c323] [world c30dcdb9a4] (2026-11-28T17:57:14Z)
- `python3 plugin/tests/run.py test_audit_run -k Denied` → ✗ exit 1 · Ran 13 tests in 12.3s (1 jobs, 16 at a time; slowest: DeniedLens 8s; cpu 11.1 s) / FAILED (1 classes: test_audit_run.DeniedLens) [ran] [tree 8cc734f1c323] [world c30dcdb9a4] (2026-11-28T17:57:14Z)
- `python3 plugin/tests/run.py test_audit_run -k Denied` → ✗ exit 1 · Ran 13 tests in 20.4s (1 jobs, 16 at a time; slowest: DeniedLens 12s; cpu 15.2 s) / FAILED (1 classes: test_audit_run.DeniedLens) (start tree + this task's tests) [ran] [tree bdae68878ab5] [world c30dcdb9a4] (2026-11-28T18:01:49Z)
- `python3 plugin/tests/run.py test_audit_run -k Denied` → exit 0 · Ran 13 tests in 13.2s (1 jobs, 16 at a time; slowest: DeniedLens 12s; cpu 9.9 s) / OK [ran] [tree bdae68878ab5] [world c30dcdb9a4] (2026-11-28T18:01:49Z)
- (step 1) `python3 plugin/tests/run.py test_audit_run` → exit 0 · Ran 98 tests in 47.5s (83 jobs, 16 at a time; slowest: DeniedLens 12s, Replay 3s, BareVerdict 2s; cpu 95.7 s; waited 27 s of 47 s wall for a slot (56%), 286 s summed over jobs; left free slots to others: a priority run 6 s of 47 s wall) / OK [ran] [tree bdae68878ab5] [world c30dcdb9a4] (2026-11-28T18:04:32Z)
- (step 2) `python3 plugin/tests/run.py test_audit_run test_lane_accept_audit test_lanepilot` → exit 0 · Ran 416 tests in 94.2s (322 jobs, 16 at a time; slowest: SpendCap 5s, LastLineReaders 4s, SweepParallel.test_a_child_ending_frees_its_slot_for_a_lane_returned_at_once 4s; cpu 421.5 s; waited 74 s of 94 s wall for a slot (79%), 657 s summed over jobs; left free slots to others: a priority run 17 s of 94 s wall); 192 more green in the cache / OK [ran] [tree bdae68878ab5] [world c30dcdb9a4] (2026-11-28T18:06:21Z)
- (step 2) `python3 plugin/tests/run.py test_audit_run test_lane_accept_audit test_lanepilot` → ✗ exit 1 · Ran 515 tests in 75.5s (337 jobs, 16 at a time; slowest: DeniedLens 18s, StampRetry 12s, ConfigParity 11s; cpu 494.5 s; waited 58 s of 75 s wall for a slot (77%), 118 s summed over jobs); 94 more green in the cache / FAILED (1 classes: test_audit_run.DeniedLens) [ran] [tree b9ea8283edd1] [world c30dcdb9a4] (2026-11-28T18:08:51Z)
- `python3 plugin/tests/run.py test_audit_run -k DeniedLens -v` → ✗ exit 2 · [names ...] / run.py: error: unrecognized arguments: -v (start tree + this task's tests) [ran] [tree b9ea8283edd1] [world c30dcdb9a4] (2026-11-28T18:09:14Z)
- `python3 plugin/tests/run.py test_audit_run -k DeniedLens -v` → ✗ exit 2 · [names ...] / run.py: error: unrecognized arguments: -v [ran] [tree b9ea8283edd1] [world c30dcdb9a4] (2026-11-28T18:09:14Z)
- (step 2) `python3 plugin/tests/run.py test_audit_run -k DeniedLens` → ✗ exit 1 · Ran 14 tests in 3.9s (14 jobs, 16 at a time; slowest: DeniedLens.test_a_lane_path_reached_through_dotdot_or_a_link_is_inside_the_lane 1s, DeniedLens.test_a_refusal_named_in_the_reply_text_is_a_refused_run 1s, DeniedLens.test_a_refused_lens_is_retried_once_and_refused_again_is_a_failed_run 1s; cpu 11.7 s) / FAILED (1 classes: test_audit_run.DeniedLens.test_a_search_over_the_lane_or_a_state_folder_around_it_still_refuses) [ran] [tree b9ea8283edd1] [world c30dcdb9a4] (2026-11-28T18:10:08Z)
- (step 2) `python3 plugin/tests/run.py test_audit_run test_lane_accept_audit test_lanepilot` → exit 0 · Ran 466 tests in 119.0s (425 jobs, 16 at a time; slowest: Replay 5s, CheckRunning 5s, SweepParallel.test_a_child_ending_frees_its_slot_for_a_lane_returned_at_once 4s; cpu 522.0 s; waited 95 s of 119 s wall for a slot (80%), 661 s summed over jobs); 143 more green in the cache / OK [ran] [tree aa4e517fcc0f] [world c30dcdb9a4] (2026-11-28T18:12:31Z)
- (ac 1) `python3 plugin/tests/run.py test_audit_run` → exit 0 · Ran 99 tests in 26.4s (96 jobs, 16 at a time; slowest: Replay 4s, BareVerdict 2s, AuditRun.test_a_spilled_briefs_context_and_checklists_are_in_each_reviewers_prompt 2s; cpu 93.9 s; waited 13 s of 26 s wall for a slot (48%), 86 s summed over jobs) / OK [ran] [tree aa4e517fcc0f] [world c30dcdb9a4] (2026-11-28T18:14:00Z)
- `python3 plugin/tests/run.py test_audit_run -k DeniedLens` → ✗ exit 1 · Ran 15 tests in 7.5s (15 jobs, 16 at a time; slowest: DeniedLens.test_a_lane_path_reached_through_dotdot_or_a_link_is_inside_the_lane 1s, DeniedLens.t … DeniedLens.test_a_typed_ok_whose_only_denial_is_an_embedded_state_file_is_a_review, test_audit_run.DeniedLens.test_a_typed_ok_whose_only_denial_is_outside_the_lane_is_a_review, test_audit_run.DeniedLens.test_a_denied_read_inside_the_lane_is_refused_and_the_reason_names_it, test_audit_run.DeniedLens.test_a_search_over_the_lane_or_a_state_folder_around_it_still_refuses, test_audit_run.DeniedLens.test_every_path_a_denial_names_is_judged, +2 more) (start tree + this task's tests) [ran] [tree dc552614e828] [world c30dcdb9a4] (2026-11-28T18:29:08Z)
- `python3 plugin/tests/run.py test_audit_run -k DeniedLens` → exit 0 · Ran 15 tests in 2.9s (15 jobs, 16 at a time; slowest: DeniedLens.test_a_lane_path_reached_through_dotdot_or_a_link_is_inside_the_lane 1s, DeniedLens.test_a_denied_read_inside_the_lane_is_refused_and_the_reason_names_it 1s, DeniedLens.test_a_refusal_the_retry_clears_is_read 1s; cpu 11.5 s) / OK [ran] [tree dc552614e828] [world c30dcdb9a4] (2026-11-28T18:29:08Z)
- (step 2) `python3 plugin/tests/run.py test_audit_run -k DeniedLens` → exit 0 · Ran 15 tests in 3.5s (15 jobs, 16 at a time; slowest: DeniedLens.test_a_lane_path_reached_through_dotdot_or_a_link_is_inside_the_lane 1s, DeniedLens.test_a_refusal_named_in_the_reply_text_is_a_refused_run 1s, DeniedLens.test_a_refusal_the_retry_clears_is_read 1s; cpu 12.1 s) / OK [ran] [tree dc552614e828] [world c30dcdb9a4] (2026-11-28T18:29:13Z)
- (step 2) `python3 plugin/tests/run.py test_audit_run test_ideas test_guard_sampo` → exit 0 · Ran 142 tests in 33.6s (121 jobs, 16 at a time; slowest: SameAsFm 16s, Replay 4s, Ideas.test_the_pack_is_one_cached_system_prompt_and_the_first_child_warms_it 4s; cpu 122.4 s; waited 15 s of 34 s wall for a slot (45%), 106 s summed over jobs); 59 more green in the cache / OK [ran] [tree dc552614e828] [world c30dcdb9a4] (2026-11-28T18:29:58Z)
- (ac 1) `python3 plugin/tests/run.py test_audit_run` → exit 0 · Ran 91 tests in 23.5s (88 jobs, 16 at a time; slowest: Replay 3s, BareVerdict 2s, AuditRun.test_a_spilled_briefs_context_and_checklists_are_in_each_reviewers_prompt 2s; cpu 86.1 s; waited 12 s of 23 s wall for a slot (51%), 86 s summed over jobs) / OK [ran] [tree e6465174bab6] [world c30dcdb9a4] (2026-11-28T18:30:57Z)
- (audit intent) `adversary review by fm-reviewer (research/T-7730-review.md); every MEDIUM and LOW fixed test-first in 9f3d94a422; DeniedLens 15/15 and test_audit_run+test_ideas+test_guard_sampo 142 green` → a reviewer whose only denied reads were embedded audit files or paths outside the lane now gives a verdict instead of a void review and a paid retry; any denial that could have hidden lane code or a credential still refuses [tree e6465174bab6] (2026-11-28T18:30:57Z)
- (audit adversary) `adversary review by fm-reviewer (research/T-7730-review.md); every MEDIUM and LOW fixed test-first in 9f3d94a422; DeniedLens 15/15 and test_audit_run+test_ideas+test_guard_sampo 142 green` → a Grep or Glob reaching the lane through a second path or its pattern, any state file beyond the embedded audits folder, a credential in other letters, a malformed envelope, and a note naming one more path all now refuse (test_every_path_a_denial_names_is_judged) [tree e6465174bab6] (2026-11-28T18:30:57Z)
- (audit edge) `adversary review by fm-reviewer (research/T-7730-review.md); every MEDIUM and LOW fixed test-first in 9f3d94a422; DeniedLens 15/15 and test_audit_run+test_ideas+test_guard_sampo 142 green` → no path, a cut path, dotdot and links, a relative Glob with no folder, a count above the kept entries all refuse; a Glob staying outside the lane is a review [tree e6465174bab6] (2026-11-28T18:30:57Z)
- (audit intent) `fm-reviewer review research/T-7730-review.md; findings fixed test-first in 9f3d94a422; test_audit_run+test_ideas+test_guard_sampo 142 green` → a reviewer whose only denied reads were embedded audit files or paths outside the lane gives a verdict instead of a void review and a paid retry; a denial that could hide lane code still refuses [tree dc552614e828] (2026-11-28T18:36:50Z)
- (audit adversary) `fm-reviewer adversary pass research/T-7730-review.md; all MEDIUM and LOW fixed test-first in 9f3d94a422` → a Grep or Glob reaching the lane through a second path or its pattern, state beyond the embedded audits folder, a credential in other letters, a malformed envelope, a note naming a lane path all refuse [tree dc552614e828] (2026-11-28T18:36:51Z)
- (audit edge) `DeniedLens 15/15 at 9f3d94a422` → no path, a cut path, dotdot and links, a relative Glob with no folder, a count above the kept entries all refuse; a Glob staying outside the lane is a review [tree dc552614e828] (2026-11-28T18:36:51Z)
## Log
- 2026-11-28T17:43:55Z created
- 2026-11-28T17:44:12Z lane: ~/.claude/foreman.lanes/T-7730 on foreman/T-7730
- 2026-11-28T17:49:07Z focused
- 2026-11-28T17:49:07Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-28T18:03:43Z criterion 1 verify: `python3 plugin/tests/run.py test_audit_run -k Refus` → `python3 plugin/tests/run.py test_audit_run`
- 2026-11-28T18:31:00Z done
- 2026-11-28T18:33:32Z lane pilot: budget: audit would spend about $0.20; today $130.73 of $130.00 is spent; or raise it: fm budget set --day N --because "<why>"
- 2026-11-28T18:46:29Z merged foreman/T-7730 in merge train
- 2026-11-28T18:46:31Z lane removed: ~/.claude/foreman.lanes/T-7730
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-7418 [FIX M, done, 2 steps] Lens reviewers never fail closed on their own denied reads: a denied or tool-less lens reply is a failed run that retries, and the prompt m…
- T-6620 [FIX M, active, 8 steps] Batch: A builder edited a file whose lease ano…; A lane's edits are credited to the sess…; A whole-file lease on cli.py…
- T-5960 [PERFORMANCE M, blocked, 3 steps] Lanes run end to end without the lead: headless builders, the pilot runs review, fix rounds and accept, the lead gets one digest
- decision 2026-11-27: T-7418: the tool-less lens trigger is not built; denials are the trigger
- the similar finished task took 2 steps
## Why not caught
no test ran a reviewer whose only denial was an embedded file outside the lane
## Lessons
- a refusal was judged by its count, not by what was denied; the embed header showed absolute paths the reviewer then Read outside --add-dir, so 191 reviews a day were voided and re-run
## Close fields
CHANGELOG: The reviewer's harmless denials (a Read, Grep or Glob outside the lane, or of the embedded audits folder) no longer void a review, so a lane is not re-reviewed for them (T-7730).
TITLE: Harmless reviewer denials no longer void reviews (T-7730)
LESSON: A refusal check must judge each denial by what was denied, not by the word; a blanket match turns every harmless read-outside into a full re-run.
NUMBERS: none: measured after the daily audit cap resets (denied-again rows and audit USD per lane)
DOCS: none: internal reviewer judgement, no user-facing verb changed
WHY-NOT-CAUGHT: the refusal test only covered a write denial; no test fed a Read denial of an embedded path
