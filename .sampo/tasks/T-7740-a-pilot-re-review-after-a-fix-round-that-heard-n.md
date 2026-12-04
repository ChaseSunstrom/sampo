---
id: T-7740
type: FIX
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/pilotsig.py, plugin/tests/test_lanepilot_fix.py, plugin/tests/test_lanepilot_trigger.py]
depends_on: []
source: user
created: 2026-11-28T19:06:03Z
updated: 2026-12-02T10:00:03Z
asked: derived
base: 3844b4de3d34b38ef7420fa710c8b8602740703b
base_tree: dabc5ef59526afc4ac6971e4a9e9dd8886688a16
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-28T19:06:34Z
plan0_scope: []
review_tree: 41ac11e97ea6
pilot_for: tip:7d440f09c632045cd30905cbc382462184149811
pilot_reason: 
pilot_done_at: 2026-12-02T08:41:43Z
pilot_exc_tip: b755b46bcb8427065ac828ddbf05ff516d4d1676
pilot_exc_tries: 1
deferred_to: T-9971
deferred_tree: 41ac11e97ea6
reviewed_tip: 7d440f09c632045cd30905cbc382462184149811
ptier: normal
ptier_why: claimed M; 7 files; 356 changed lines; no linked test for plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/pilotsig.py, plugin/lib/sampo/train.py
accepted_tip: 7d440f09c632045cd30905cbc382462184149811
accepted_at: 1796200918.5
pilot_outcome: accepted
pilot_done_for: tip:7d440f09c632045cd30905cbc382462184149811
pilot_done_tip: 7d440f09c632045cd30905cbc382462184149811
recoveries: [run_unfinished@2026-11-29T00:15:46Z, run_unfinished@2026-12-02T07:56:39Z]
plan_verify: [python3 -m pytest plugin/tests/test_lanepilot_fix.py -q, python3 -m pytest plugin/tests/test_lanepilot_trigger.py -q, python3 -m pytest plugin/tests/test_lanepilot.py -q]
builder_model: haiku
verified: strong
lane_stop: merged 2026-12-02T09:59:41Z
lane_stop_tip: 39c7433004c7532201d7f47e1c44b8e09d7cb834
resume_model: sonnet
builder_returned: 2026-12-02T08:45:39Z
returned_tip: 7d440f09c632045cd30905cbc382462184149811
---
# A pilot re-review after a fix round that heard no changes-needed verdict (a refused, unparsed or no-verdict lens, or a tip that moved) stamps the lane and strands it as changes_asked
## Raw request
> A pilot re-review after a fix round that heard no changes-needed verdict (a refused, unparsed or no-verdict lens, or a tip that moved) stamps the lane and strands it as changes_asked
## Interpretation
Reading 1 (the bug as stated): after a paid fix round, a re-review that heard no 'changes needed' (a refused Read, a busy run, an unparsed reply, no verdict) or a tip that moved during review is handed back stamped with changes_asked, so the gate waits for a builder commit that never comes and pilotsig asks a findings-less fix round. Seen on T-7678 (no red heard) and T-6626/T-7231 (never read at tip). Reading 2 (ruled out): undo T-5707 and never stamp after a fix; ruled out because a red re-review or a refused accept after a paid fix must still stop a second paid fix on the same tip (T-5707, T-7144). Cites T-5707, T-7144, T-7667 (a no-commit fix round leaves changes_asked), T-6846 (tip-moved wording), T-6966 (exception tries per tip).
## Assumptions (confidence)
## Acceptance criteria
- [x] a no-verdict or moved-tip re-review after a fix leaves no stamp and no pilot changes_asked; a red re-review still stamps — verify with `python3 plugin/tests/run.py test_lanepilot_fix`
- [x] a sweep counts an exception at its tip; _awaiting leaves a tip in its cooldown or at the try limit at this pilot code; a moved tip, other code or --retry sweeps it again — verify with `python3 plugin/tests/run.py test_lanepilot -k SweepExceptionBound`
## Non-goals
## Approach (options → choice → why)
1) Stamp only when a lens said changes needed; on a no-verdict exit after fixes, unstamp this tip (brief pilot_tip/pilot_code, aside file, a lane-pilot changes_asked) and return an exception; on a moved tip, return an exception without stamping. likely outcome: lanes re-reviewed next sweep; spend bounded by _prior_rounds (no 2nd fix), pilot_exc_tries per tip and cached clean lenses. 2) use what exists: sampo lane pilot ID --retry on each stranded lane by hand. fails if: the class recurs on every refused re-review (3 lanes so far), a chore not a fix. 3) do less: only the moved-tip branch. fails if: T-7678's refused re-review class stays. 4) Settle-time repair in pilotsig: clear changes_asked when no pilot_lens red exists at the tip. fails if: two writers decide one stamp; the ledger read sits on a hot path. Choice 1 (85%): fixes the cause at the single site that writes the stamp, keeps T-5707's bound.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_lanepilot.py, CHANGELOG.md, plugin/lib/sampo/train.py, plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py; past FIXes T-5899, T-6188, T-6239, T-6496, T-6570.
## Execution prompt
## Steps
1. [x] tests red first
2. [x] lanepilot: unstamp when no red was heard, no stamp on a moved tip
3. [x] run test_lanepilot_fix and sampo check --affected
4. [x] sweep exception bound: tests red first (SweepExceptionBound), then the sweep counts its exceptions per tip and pilot code, _awaiting skips a tip in its cooldown or at EXCEPTION_TRIES, --retry clears the count, pilotsig's settle counts per pilot code
## Resume here
<!-- auto -->
- 2026-12-02T07:20:32Z steps 4/4 done
- git: foreman/T-7740; 0 uncommitted
- touched since last checkpoint: plugin/tests/test_lanepilot_trigger.py
- ruled out: `python3 plugin/tests/run.py test_lanepilot -k SweepExceptionBound` ×3 on step 3, failing the same way
## Docs impact
docs/map/ops-1.md:93 describes --retry as clearing the stamp only; it now clears the exception count too (EXC_KEYS); that one-line edit is pending for the lead (not made here: the main checkout is off limits).
## Verification evidence
- `python3 plugin/tests/run.py test_lanepilot_fix -k LoopExits -k SpentRounds` → exit 0 · Ran 6 tests in 8.3s (6 jobs, 16 at a time; slowest: SpentRounds.test_a_round_logged_before_the_builders_return_is_an_earlier_builders_and_does_not_count 2s, LoopExits.test_an_accept_that_refused_after_a_fix_is_stamped 2s, LoopExits.test_a_tip_that_moved_during_the_re_review_after_a_fix_is_stamped 2s; cpu 15.1 s) / OK (start tree: baseline, a test-only repair of a trunk red) [ran] [tree 05f46c232529] [world c30dcdb9a4] (2026-11-28T19:14:01Z)
- `python3 plugin/tests/run.py test_lanepilot_fix -k LoopExits -k SpentRounds` → ✗ exit 1 · Ran 11 tests in 7.2s (11 jobs, 16 at a time; slowest: SpentRounds.test_a_round_logged_before_the_builders_return_is_an_earlier_builders_and_does_not_c … t_a_later_pilot_whose_re_review_heard_no_verdict_strands_nothing, test_lanepilot_fix.LoopExits.test_a_changes_asked_another_source_made_is_kept, test_lanepilot_fix.LoopExits.test_a_re_review_that_gave_no_verdict_after_a_fix_is_not_stamped, test_lanepilot_fix.LoopExits.test_a_re_review_whose_read_was_refused_after_a_fix_is_not_stamped, test_lanepilot_fix.LoopExits.test_a_stale_pilot_changes_asked_goes_when_a_re_review_hears_no_changes, +1 more) [ran] [tree 05f46c232529] [world c30dcdb9a4] (2026-11-28T19:14:01Z)
- `python3 plugin/tests/run.py test_lanepilot_fix -k LoopExits -k SpentRounds` → exit 0 · Ran 6 tests in 7.1s (6 jobs, 16 at a time; slowest: SpentRounds.test_a_round_logged_before_the_builders_return_is_an_earlier_builders_and_does_not_count 2s, LoopExits.test_an_accept_that_refused_after_a_fix_is_stamped 2s, LoopExits.test_a_tip_that_moved_during_the_re_review_after_a_fix_is_stamped 2s; cpu 13.8 s) / OK (start tree: baseline, a test-only repair of a trunk red) [ran] [tree 05f46c232529] [world c30dcdb9a4] (2026-11-28T19:14:26Z)
- `python3 plugin/tests/run.py test_lanepilot_fix -k LoopExits -k SpentRounds` → ✗ exit 1 · Ran 11 tests in 3.5s (11 jobs, 16 at a time; slowest: SpentRounds.test_a_round_logged_before_the_builders_return_is_an_earlier_builders_and_does_not_c … a_re_review_that_gave_no_verdict_after_a_fix_is_not_stamped, test_lanepilot_fix.LoopExits.test_a_re_review_whose_read_was_refused_after_a_fix_is_not_stamped, test_lanepilot_fix.LoopExits.test_a_tip_that_moved_during_the_re_review_after_a_fix_is_not_stamped, test_lanepilot_fix.LoopExits.test_a_changes_asked_another_source_made_is_kept, test_lanepilot_fix.LoopExits.test_a_stale_pilot_changes_asked_goes_when_a_re_review_hears_no_changes, +1 more) [ran] [tree 05f46c232529] [world c30dcdb9a4] (2026-11-28T19:14:26Z)
- `python3 plugin/tests/run.py test_lanepilot_fix -k LoopExits -k SpentRounds` → ✗ exit 1 · Ran 11 tests in 7.5s (11 jobs, 16 at a time; slowest: SpentRounds.test_a_round_logged_before_the_builders_return_is_an_earlier_builders_and_does_not_c … a_tip_that_moved_during_the_re_review_after_a_fix_is_not_stamped, test_lanepilot_fix.LoopExits.test_a_re_review_that_gave_no_verdict_after_a_fix_is_not_stamped, test_lanepilot_fix.LoopExits.test_a_re_review_whose_read_was_refused_after_a_fix_is_not_stamped, test_lanepilot_fix.LoopExits.test_a_changes_asked_another_source_made_is_kept, test_lanepilot_fix.LoopExits.test_a_stale_pilot_changes_asked_goes_when_a_re_review_hears_no_changes, +1 more) (start tree + this task's tests) [ran] [tree 6d50574f715d] [world c30dcdb9a4] (2026-11-28T19:20:49Z)
- `python3 plugin/tests/run.py test_lanepilot_fix -k LoopExits -k SpentRounds` → exit 0 · Ran 11 tests in 4.1s (11 jobs, 16 at a time; slowest: LoopExits.test_a_tip_that_moved_during_the_re_review_after_a_fix_is_not_stamped 3s, LoopExits.test_a_re_review_whose_read_was_refused_after_a_fix_is_not_stamped 3s, LoopExits.test_a_re_review_that_gave_no_verdict_after_a_fix_is_not_stamped 3s; cpu 20.5 s) / OK [ran] [tree 6d50574f715d] [world c30dcdb9a4] (2026-11-28T19:20:49Z)
- (step 4) `python3 plugin/tests/run.py test_lanepilot -k SweepExceptionBound` → ✗ exit 1 · Ran 10 tests in 3.5s (1 jobs, 16 at a time; slowest: SweepExceptionBound 2s; cpu 2.9 s) / FAILED (1 classes: test_lanepilot.SweepExceptionBound) [ran] [tree 8b4b1e4bbc55] [world c30dcdb9a4] [rewound] (2026-11-28T19:29:37Z)
- `python3 plugin/tests/run.py test_lanepilot -k SweepExceptionBound` → ✗ exit 1 · Ran 10 tests in 7.9s (1 jobs, 16 at a time; slowest: SweepExceptionBound 2s; cpu 7.0 s) / FAILED (1 classes: test_lanepilot.SweepExceptionBound) (start tree + this task's tests) [ran] [tree 74cd40eeb465] [world c30dcdb9a4] (2026-11-28T19:30:42Z)
- `python3 plugin/tests/run.py test_lanepilot -k SweepExceptionBound` → ✗ exit 1 · Ran 10 tests in 3.5s (1 jobs, 16 at a time; slowest: SweepExceptionBound 2s; cpu 2.9 s) / FAILED (1 classes: test_lanepilot.SweepExceptionBound) [ran] [tree 74cd40eeb465] [world c30dcdb9a4] (2026-11-28T19:30:42Z)
- (step 4) `python3 plugin/tests/run.py test_lanepilot -k SweepExceptionBound` → ✗ exit 1 · Ran 10 tests in 3.9s (1 jobs, 16 at a time; slowest: SweepExceptionBound 3s; cpu 3.1 s) / FAILED (1 classes: test_lanepilot.SweepExceptionBound) [ran] [tree 74cd40eeb465] [world c30dcdb9a4] [rewound] (2026-11-28T19:31:58Z)
- `python3 plugin/tests/run.py test_lanepilot -k SweepExceptionBound` → ✗ exit 1 · Ran 10 tests in 15.5s (1 jobs, 16 at a time; slowest: SweepExceptionBound 4s; cpu 9.2 s) / FAILED (1 classes: test_lanepilot.SweepExceptionBound) (start tree + this task's tests) [ran] [tree 9554ad842487] [world c30dcdb9a4] (2026-11-28T19:32:59Z)
- `python3 plugin/tests/run.py test_lanepilot -k SweepExceptionBound` → exit 0 · Ran 10 tests in 5.3s (1 jobs, 16 at a time; slowest: SweepExceptionBound 4s; cpu 3.8 s) / OK [ran] [tree 9554ad842487] [world c30dcdb9a4] (2026-11-28T19:32:59Z)
- (step 4) `python3 plugin/tests/run.py test_lanepilot test_pilotsig test_lanepilot_fix test_lane_train` → ✗ exit 1 · Ran 784 tests in 131.3s (597 jobs, 16 at a time; slowest: Train.test_probes_run_three_at_once_and_leave_out_what_a_serial_run_does 10s, LastLineReader … low_up_of_a_lane_merged_before_the_blamed_one, test_lane_train.Train.test_map_union_follow_up, test_lane_train.Train.test_live_shape_an_affected_class_red_only_on_the_merged_tree_culls_its_lane_and_a_class_red_on_the_base_blames_none, test_lane_train.Train.test_live_shape_a_whole_tree_scan_class_red_only_on_the_merged_tree_culls_its_lane_and_trunk_never_gets_it, test_lane_train.Train.test_map_rewrite_on_both_sides_keeps_both_lines_and_says_so) [ran] [tree 9554ad842487] [world c30dcdb9a4] [rewound] (2026-11-28T19:35:28Z)
- (step 4) `python3 plugin/tests/run.py test_lanepilot test_pilotsig test_lanepilot_fix` → exit 0 · Ran 0 tests in 10.6s (0 jobs, 16 at a time; slowest: ; cpu 9.7 s); 567 more green in the cache / OK [ran] [tree 9554ad842487] [world c30dcdb9a4] [rewound] (2026-11-28T19:36:59Z)
- (step 1) `python3 plugin/tests/run.py test_lanepilot_fix test_lanepilot` → exit 0 · Ran 0 tests in 8.5s (0 jobs, 16 at a time; slowest: ; cpu 7.8 s); 515 more green in the cache / OK [ran] [tree 9554ad842487] [world c30dcdb9a4] [rewound] (2026-11-28T19:37:39Z)
- (step 2) `python3 plugin/tests/run.py test_lanepilot_fix test_lanepilot test_pilotsig` → exit 0 · Ran 0 tests in 9.5s (0 jobs, 16 at a time; slowest: ; cpu 8.8 s); 567 more green in the cache / OK [ran] [tree 9554ad842487] [world c30dcdb9a4] [rewound] (2026-11-28T19:37:49Z)
- (step 3) `python3 plugin/tests/run.py test_lanes -k test_a_lock_timeout_in_the_lease_take` → exit 0 · Ran 1 tests in 62.6s (1 jobs, 16 at a time; slowest: LaneStart 61s; cpu 2.1 s) / OK [ran] [tree 9554ad842487] [world c30dcdb9a4] [rewound] (2026-11-28T19:52:50Z)
- (step 3) `python3 plugin/tests/run.py test_lanepilot -k SweepExceptionBound test_pilotsig -k test_C_` → ✗ exit 1 · Ran 23 tests in 5.8s (2 jobs, 16 at a time; slowest: SweepExceptionBound 4s, StallRoot 1s; cpu 5.2 s) / FAILED (2 classes: test_lanepilot.SweepExceptionBound, test_pilotsig.StallRoot) · ran in lane ../foreman.lanes/T-7740 [ran] [tree 929af34408b4] [world c30dcdb9a4] [rewound] (2026-11-28T20:02:18Z)
- (step 3) `python3 plugin/tests/run.py test_lanepilot -k SweepExceptionBound` → ✗ exit 1 · Ran 13 tests in 4.8s (1 jobs, 16 at a time; slowest: SweepExceptionBound 4s; cpu 3.8 s) / FAILED (1 classes: test_lanepilot.SweepExceptionBound) · ran in lane ../foreman.lanes/T-7740 [ran] [tree 929af34408b4] [world c30dcdb9a4] [rewound] (2026-11-28T20:02:38Z)
- (step 3) `python3 plugin/tests/run.py test_lanepilot -k SweepExceptionBound` → ✗ exit 1 · Ran 13 tests in 5.0s (1 jobs, 16 at a time; slowest: SweepExceptionBound 3s; cpu 4.0 s) / FAILED (1 classes: test_lanepilot.SweepExceptionBound) · ran in lane ../foreman.lanes/T-7740 [ran] [tree 929af34408b4] [world c30dcdb9a4] [rewound] (2026-11-28T20:02:56Z)
- (step 3) `python3 plugin/tests/run.py test_lanepilot -k SweepExceptionBound` → ✗ exit 1 · Ran 13 tests in 4.4s (1 jobs, 16 at a time; slowest: SweepExceptionBound 3s; cpu 3.6 s) / FAILED (1 classes: test_lanepilot.SweepExceptionBound) · ran in lane ../foreman.lanes/T-7740 [ran] [tree 929af34408b4] [world c30dcdb9a4] [rewound] (2026-11-28T20:03:12Z)
- (step 3) `python3 plugin/tests/run.py test_lanepilot -k SweepExceptionBound test_pilotsig -k test_C_ test_lane_train -k test_C_` → exit 0 · Ran 26 tests in 4.3s (3 jobs, 16 at a time; slowest: SweepExceptionBound 3s, StallRoot 1s, StallRoot 0s; cpu 4.8 s) / OK · ran in lane ../foreman.lanes/T-7740 [ran] [tree 422675d219ca] [world c30dcdb9a4] [rewound] (2026-11-28T20:05:18Z)
- (step 3) `python3 plugin/tests/run.py test_lanepilot test_pilotsig` → exit 0 · Ran 553 tests in 85.2s (407 jobs, 16 at a time; slowest: LastLineReaders 8s, HeadlessEdit.test_no_lane_named_refuses_every_write_even_inside_the_lane 7s, LanePilot.test_a_hung_verb_is_cut_and_its_children_die_with_it 5s; cpu 468.7 s; waited 67 s of 85 s wall for a slot (78%), 467 s summed over jobs); 18 more green in the cache / OK · ran in lane ../foreman.lanes/T-7740 [ran] [tree 422675d219ca] [world c30dcdb9a4] [rewound] (2026-11-28T20:06:55Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 422675d219ca] (2026-11-28T21:51:34Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 422675d219ca] (2026-11-28T21:51:34Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 494769dce569] (2026-11-28T21:53:41Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 494769dce569] (2026-11-28T21:53:42Z)
- (audit edge) `fm audit run (findings deferred to T-7759)` → ok [tree 494769dce569] (2026-11-28T21:53:44Z)
- (audit intent) `read the merged lanepilot.py diff (_unstamp, the no-verdict and moved-tip branches, _note_exception, _exception_wait, _awaiting, _sweep's dedupe) against the steer: a no-verdict or moved-tip re-review after a fix leaves no stamp and no changes_asked; a red re-review still stamps via _hand_back` → pass: both branches match the acceptance text; the sweep counts exceptions per tip and code the way the settle and the land do [tree 1a93bd215ca8] (2026-11-29T02:41:47Z)
- (audit edge) `checked: a busy lock in _unstamp leaves both stamps and logs pilot_unstamp_busy; a lane run twice in one sweep counts its exception once (seen set, at[tid] = last tip); a stamp ahead of the clock is no wait; a count under other pilot code does not bound; _awaiting skips a lane whose branch tip is unreadable` → pass: each case has a named test in test_lanepilot_fix or SweepExceptionBound; no case falls through [tree 1a93bd215ca8] (2026-11-29T02:41:48Z)
- (step 1) `python3 plugin/tests/run.py test_lanepilot_fix` → exit 0 · Ran 164 tests in 445.9s (80 jobs, 16 at a time; slowest: StampRetry 9s, OneRound 9s, Hardened 8s; cpu 210.2 s; waited 417 s of 446 s wall for a slot (93%), 6123 s summed over jobs; left free slots to others: a priority run 49 s of 446 s wall); 2 more green in the cache / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] [rewound] (2026-11-29T02:49:18Z)
- (step 4) `python3 plugin/tests/run.py test_lanepilot -k SweepExceptionBound` → exit 0 · Ran 13 tests in 6.3s (1 jobs, 16 at a time; slowest: SweepExceptionBound 5s; cpu 4.2 s) / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] [rewound] (2026-11-29T02:49:26Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot_fix` → exit 0 · Ran 12 tests in 29.4s (5 jobs, 16 at a time; slowest: WalkAndLinks 3s, SafeRecords.test_a_pilot_fix_event_that_cannot_be_written_does_not_crash_the_pilot 3s, SafeRecords.test_a_pilot_fix_event_met_by_a_busy_lock_through_every_try_is_written_later 3s; cpu 28.7 s; waited 8 s of 29 s wall for a slot (28%), 14 s summed over jobs; left free slots to others: a priority run 3 s of 29 s wall); 154 more green in the cache / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:49:57Z)
- (ac 2) `python3 plugin/tests/run.py test_lanepilot -k SweepExceptionBound` → exit 0 · Ran 13 tests in 5.7s (1 jobs, 16 at a time; slowest: SweepExceptionBound 4s; cpu 4.1 s) / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:50:05Z)
- (step 2) `python3 plugin/tests/run.py test_lanepilot_fix -k AsideStamp` → exit 0 · Ran 2 tests in 9.6s (1 jobs, 16 at a time; slowest: AsideStamp 3s; cpu 4.3 s) / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] [rewound] (2026-11-29T02:50:32Z)
- `python3 plugin/tests/run.py test_lanepilot -k SweepExceptionBound` → ✗ exit 1 · Ran 13 tests in 15.2s (1 jobs, 16 at a time; slowest: SweepExceptionBound 4s; cpu 9.3 s) / FAILED (1 classes: test_lanepilot.SweepExceptionBound) (start tree + this task's tests) [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:51:03Z)
- `python3 plugin/tests/run.py test_lanepilot -k SweepExceptionBound` → exit 0 · Ran 13 tests in 5.8s (1 jobs, 16 at a time; slowest: SweepExceptionBound 4s; cpu 4.2 s) / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:51:03Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot_fix` → ✗ exit 1 · Ran 20 tests in 31.5s (20 jobs, 14 at a time; slowest: Argv.test_a_claude_that_refuses_the_agent_is_run_again_with_the_plain_argv 4s, Argv.test_the_se … 3s, Argv.test_edit_and_write_are_scoped_to_the_lane_and_the_git_dirs_and_home_claude_are_denied 3s; cpu 55.2 s; waited 6 s of 32 s wall for a slot (20%), 44 s summed over jobs); 151 more green in the cache / FAILED (2 classes: test_lanepilot_fix.AfterSession.test_an_andon_note_already_there_that_the_fix_session_edits_is_kept_too, test_lanepilot_fix.AfterSession.test_an_andon_note_the_fix_session_writes_stays_on_the_board_and_the_round_commits) [ran] [tree 65396b14bba0] [world c30dcdb9a4] (2026-12-01T07:50:16Z)
- (step 1) `python3 plugin/tests/run.py test_lanepilot_fix -k LoopExits -k SpentRounds` → exit 0 · Ran 11 tests in 18.2s (11 jobs, 14 at a time; slowest: LoopExits.test_a_tip_that_moved_during_the_re_review_after_a_fix_is_not_stamped 4s, LoopExits.test_a_re_review_that_gave_no_verdict_after_a_fix_is_not_stamped 4s, SpentRounds.test_a_round_logged_before_the_builders_return_is_an_earlier_builders_and_does_not_count 3s; cpu 22.8 s; waited 13 s of 18 s wall for a slot (71%), 61 s summed over jobs) / OK [ran] [tree cc0f3cbe625d] [world c30dcdb9a4] (2026-12-02T07:09:59Z)
- (step 2) `python3 plugin/tests/run.py test_lanepilot -k SweepExceptionBound` → exit 0 · Ran 14 tests in 8.2s (14 jobs, 14 at a time; slowest: SweepExceptionBound.test_a_sweep_counts_an_exception_its_child_answered_at_the_tip 1s, SweepExceptionBound.test_a_sweep_counts_a_child_that_crashed_at_the_tip 1s, SweepExceptionBound.test_a_moved_tip_is_swept 1s; cpu 8.0 s; waited 6 s of 8 s wall for a slot (68%), 39 s summed over jobs) / OK [ran] [tree cc0f3cbe625d] [world c30dcdb9a4] (2026-12-02T07:10:08Z)
- (step 3) `python3 -m pytest plugin/tests/test_lanepilot_fix.py plugin/tests/test_lanepilot_trigger.py plugin/tests/test_lanepilot.py -q` → exit 0 · ...........................................                              [100%] / 590 passed, 29 subtests passed in 475.04s (0:07:55) [ran] [tree cc0f3cbe625d] [world c30dcdb9a4] (2026-12-02T07:18:05Z)
- (step 4) `python3 plugin/tests/run.py test_lanepilot -k SweepExceptionBound` → exit 0 · Ran 14 tests in 7.5s (14 jobs, 14 at a time; slowest: SweepExceptionBound.test_a_sweep_counts_an_exception_its_child_answered_at_the_tip 1s, SweepExceptionBound.test_a_sweep_counts_a_child_that_crashed_at_the_tip 1s, SweepExceptionBound.test_a_dead_end_sweep_files_its_findings_into_the_fix_task 1s; cpu 7.8 s) / OK [ran] [tree cc0f3cbe625d] [world c30dcdb9a4] (2026-12-02T07:18:14Z)
- (audit adversary) `sampo:fm-reviewer a77806f1bd9cd1c68` → approve with nits, 0 findings [tree cc0f3cbe625d] (2026-12-02T07:21:16Z)
- (audit edge) `sampo:fm-reviewer a77806f1bd9cd1c68` → approve with nits, 1 finding [tree cc0f3cbe625d] (2026-12-02T07:21:16Z)
- (audit intent) `fm-reviewer pass on the audit brief (test-only diff)` → approve with nits; the trigger-file pin serves the planning verify (red at base from T-6966), no production change; LOW: AC does not name the lock-busy exception (lanepilot.py:2338-2343), noted not changed [tree cc0f3cbe625d] (2026-12-02T07:21:29Z)
- (audit adversary) `fm-reviewer pass on the audit brief (test-only diff)` → no HIGH or MEDIUM; destructive sinks in pilotsig and ahead checked (killsafe refuses Mock/None/0/1/-1 pids); residual pid reuse not a finding [tree cc0f3cbe625d] (2026-12-02T07:21:30Z)
- (audit edge) `fm-reviewer pass on the audit brief (test-only diff)` → LOW: setUp pin fixes lane_tip to c*40 for every LanePilot test (RelayCase pins the same way); the module-run test uses a real branch; noted not changed [tree cc0f3cbe625d] (2026-12-02T07:21:30Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot_fix` → exit 0 · Ran 171 tests in 194.7s (156 jobs, 14 at a time; slowest: WalkAndLinks 5s, AsideStamp 5s, FixModelEscalation.test_two_failed_haiku_fix_runs_are_followed_by_one_on_sonnet_that_fixes_the_lane 4s; cpu 241.7 s; waited 172 s of 195 s wall for a slot (88%), 2049 s summed over jobs; left free slots to others: a priority run 26 s of 195 s wall); 2 more green in the cache / OK [ran] [tree cc0f3cbe625d] [world c30dcdb9a4] (2026-12-02T07:25:07Z)
- (ac 2) `python3 plugin/tests/run.py test_lanepilot -k SweepExceptionBound` → exit 0 · reused: the same command passed on this tree and world at 2026-12-02T07:18:14Z [ran] [tree cc0f3cbe625d] [world c30dcdb9a4] (2026-12-02T07:25:07Z)
- (audit intent) `fm-reviewer pass on the audit brief: approve with nits, no HIGH or MEDIUM; test_lanepilot_fix 173 green; test_lanepilot 288 green; test_lanepilot_trigger 129 green after the fixture pin; SweepExceptionBound 14 green` → approve with nits (trigger pin serves the planning verify; lock-busy exception not named in the AC) [tree cc0f3cbe625d] (2026-12-02T07:25:07Z)
- (audit adversary) `fm-reviewer pass on the audit brief: approve with nits, no HIGH or MEDIUM; test_lanepilot_fix 173 green; test_lanepilot 288 green; test_lanepilot_trigger 129 green after the fixture pin; SweepExceptionBound 14 green` → no HIGH or MEDIUM (destructive sinks checked; pid guards hold) [tree cc0f3cbe625d] (2026-12-02T07:25:07Z)
- (audit edge) `fm-reviewer pass on the audit brief: approve with nits, no HIGH or MEDIUM; test_lanepilot_fix 173 green; test_lanepilot 288 green; test_lanepilot_trigger 129 green after the fixture pin; SweepExceptionBound 14 green` → LOW only (fixture pin fixes lane_tip for every LanePilot test; RelayCase pins the same way) [tree cc0f3cbe625d] (2026-12-02T07:25:07Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot_fix` → exit 0 · Ran 109 tests in 120.1s (165 jobs, 14 at a time; slowest: LoopExits.test_a_tip_that_moved_during_the_re_review_after_a_fix_is_not_stamped 4s, FixInCla … off 4s, LoopExits.test_a_re_review_whose_read_was_refused_after_a_fix_is_not_stamped 4s; cpu 173.8 s; waited 98 s of 120 s wall for a slot (82%), 1163 s summed over jobs; left free slots to others: a priority run 12 s of 120 s wall); 2 more green in the cache; joined 16 classes from a run beside this one (test_lanepilot_fix.AsideStamp, test_lanepilot_fix.Busy, test_lanepilot_fix.DeclinedPastTheFindingCap, +13 more: 62 of this run's tests) / OK [ran] [tree 0f1865a8359c79c25ca4b305a201e38cab954e91] [world c30dcdb9a4] (2026-12-02T07:29:46Z)
- (ac 2) `python3 plugin/tests/run.py test_lanepilot -k SweepExceptionBound` → exit 0 · Ran 14 tests in 2.6s (14 jobs, 14 at a time; slowest: SweepExceptionBound.test_a_sweep_counts_a_child_that_crashed_at_the_tip 1s, SweepExceptionBound.test_a_sweep_counts_an_exception_its_child_answered_at_the_tip 1s, SweepExceptionBound.test_a_stamp_ahead_of_the_clock_is_no_wait 1s; cpu 7.7 s) / OK [ran] [tree 0f1865a8359c79c25ca4b305a201e38cab954e91] [world c30dcdb9a4] (2026-12-02T07:29:46Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot_fix` → exit 0 · Ran 62 tests in 101.0s (165 jobs, 14 at a time; slowest: OneRound.test_a_fix_round_on_a_done_lane_commits_the_session_edits 6s, OneRound.test_the_fix_ … _data_and_the_brief_path 5s, AsideStamp.test_the_sweep_selection_skips_a_lane_stamped_out_of_band 5s; cpu 87.6 s; waited 73 s of 101 s wall for a slot (73%), 887 s summed over jobs; left free slots to others: a priority run 6 s of 101 s wall); 2 more green in the cache; joined 20 classes from a run beside this one (test_lanepilot_fix.AfterSession, test_lanepilot_fix.Argv, test_lanepilot_fix.ConfigParity, +17 more: 109 of this run's tests) / OK [ran] [tree 0f1865a8359c79c25ca4b305a201e38cab954e91] [world c30dcdb9a4] (2026-12-02T07:29:48Z)
- (ac 2) `python3 plugin/tests/run.py test_lanepilot -k SweepExceptionBound` → exit 0 · Ran 14 tests in 2.8s (14 jobs, 14 at a time; slowest: SweepExceptionBound.test_a_sweep_counts_a_child_that_crashed_at_the_tip 1s, SweepExceptionBound.test_a_sweep_counts_an_exception_its_child_answered_at_the_tip 1s, SweepExceptionBound.test_a_moved_tip_is_swept 1s; cpu 7.6 s) / OK [ran] [tree 0f1865a8359c79c25ca4b305a201e38cab954e91] [world c30dcdb9a4] (2026-12-02T07:29:48Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 0f1865a8359c] (2026-12-02T07:30:47Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 0f1865a8359c] (2026-12-02T07:30:47Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 0f1865a8359c] (2026-12-02T07:32:19Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 0f1865a8359c] (2026-12-02T07:32:20Z)
- (audit intent) `fm audit run (findings deferred to T-9942)` → ok [tree c1600762deda] (2026-12-02T07:33:17Z)
- (audit adversary) `fm audit run (findings deferred to T-9942)` → ok [tree c1600762deda] (2026-12-02T07:33:18Z)
- (audit edge) `fm audit run (findings deferred to T-9942)` → ok [tree c1600762deda] (2026-12-02T07:33:18Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot_fix` → exit 0 · Ran 173 tests in 85.9s (158 jobs, 14 at a time; slowest: WalkAndLinks 7s, OtherBranches 7s, OneRound.test_the_fix_session_is_sent_the_blocking_findings_as_data_and_the_brief_path 6s; cpu 248.8 s; waited 58 s of 86 s wall for a slot (68%), 406 s summed over jobs) / OK [ran] [tree c1600762deda4335b5621b4bdc041337b21bf465] [world c30dcdb9a4] (2026-12-02T07:34:37Z)
- (ac 2) `python3 plugin/tests/run.py test_lanepilot -k SweepExceptionBound` → exit 0 · Ran 15 tests in 3.1s (15 jobs, 14 at a time; slowest: SweepExceptionBound.test_a_sweep_counts_an_exception_its_child_answered_at_the_tip 1s, SweepExceptionBound.test_a_sweep_counts_a_child_that_crashed_at_the_tip 1s, SweepExceptionBound.test_a_count_met_by_a_busy_lock_is_still_written 1s; cpu 8.2 s) / OK [ran] [tree c1600762deda4335b5621b4bdc041337b21bf465] [world c30dcdb9a4] (2026-12-02T07:34:37Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 144295c35a70] (2026-12-02T08:16:34Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 144295c35a70] (2026-12-02T08:16:35Z)
- (audit intent) `fm audit run (findings deferred to T-9952)` → ok [tree 144295c35a70] (2026-12-02T08:16:36Z)
- (step 2) `python3 -m pytest plugin/tests/test_lanepilot_fix.py -q` → exit 0 · .............................                                            [100%] / 173 passed in 223.31s (0:03:43) [ran] [tree 391a9e2f51f3] [world c30dcdb9a4] (2026-12-02T08:25:12Z)
- (step 2) `python3 -m pytest plugin/tests/test_lanepilot_trigger.py -q` → exit 0 · ................................................................  [100%] / 129 passed, 14 subtests passed in 31.28s [ran] [tree 391a9e2f51f3] [world c30dcdb9a4] (2026-12-02T08:25:45Z)
- (step 2) `python3 -m pytest plugin/tests/test_lanepilot.py -q` → exit 0 · ......................                                                   [100%] / 295 passed, 15 subtests passed in 301.74s (0:05:01) [ran] [tree 391a9e2f51f3] [world c30dcdb9a4] (2026-12-02T08:30:50Z)
- (step 2) `python3 -m pytest plugin/tests/test_lanepilot_fix.py -q` → exit 0 · .....................................                                    [100%] / 181 passed in 326.37s (0:05:26) [ran] [tree 41ac11e97ea6] [world c30dcdb9a4] (2026-12-02T08:36:56Z)
- (step 2) `python3 -m pytest plugin/tests/test_lanepilot_trigger.py -q` → exit 0 · ................................................................  [100%] / 129 passed, 14 subtests passed in 41.20s [ran] [tree 41ac11e97ea6] [world c30dcdb9a4] (2026-12-02T08:37:41Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 41ac11e97ea6] (2026-12-02T08:41:05Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 41ac11e97ea6] (2026-12-02T08:41:06Z)
- (audit edge) `fm audit run (findings deferred to T-9971)` → ok [tree 41ac11e97ea6] (2026-12-02T08:41:07Z)
- (audit intent) `fm audit run (cached verdict)` → ok [tree 41ac11e97ea6] (2026-12-02T08:41:34Z)
- (audit adversary) `fm audit run (findings deferred to T-9971)` → ok [tree 41ac11e97ea6] (2026-12-02T08:41:36Z)
- (audit edge) `fm audit run (findings deferred to T-9971)` → ok [tree 41ac11e97ea6] (2026-12-02T08:41:37Z)
- (step 2) `python3 -m pytest plugin/tests/test_lanepilot.py -q` → exit 0 · ......................                                                   [100%] / 295 passed, 15 subtests passed in 302.44s (0:05:02) [ran] [tree 41ac11e97ea6] [world c30dcdb9a4] (2026-12-02T08:42:49Z)
- (audit intent) `tests: test_lanepilot_fix 181 passed, test_lanepilot_trigger 129 passed, test_lanepilot 295 passed on the trunk tip 7d440f09c6 (red LaneBusyHooks git-hook test fixed with exist_ok)` → the lane's delta makes a fix round that heard no changes-needed verdict stamp nothing and the sweep count an exception at its tip; the criteria's tests pass on the merged tree [tree 41ac11e97ea6] (2026-12-02T08:43:45Z)
- (audit adversary) `tests: test_lanepilot_fix 181 passed, test_lanepilot_trigger 129 passed, test_lanepilot 295 passed on the trunk tip 7d440f09c6 (red LaneBusyHooks git-hook test fixed with exist_ok)` → the interrupt handler in _sweep re-raises after recording rows; a LockTimeout from _record_rows could replace the SystemExit: captured as T-9972, not fixed here [tree 41ac11e97ea6] (2026-12-02T08:43:45Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot_fix` → exit 0 · Ran 181 tests in 1275.8s (180 jobs, 14 at a time; slowest: LowOnly 6s, FixInClaudeFolder.test_a_fix_round_starts_its_session_with_claude_bench_off 5s, LoopExits.test_a_tip_that_moved_during_the_re_review_after_a_fix_is_not_stamped 5s; cpu 301.0 s; waited 1250 s of 1276 s wall for a slot (98%), 15771 s summed over jobs; left free slots to others: a priority run 33 s of 1276 s wall) / OK [ran] [tree 41ac11e97ea64cd30c3dddaf9789cd1b89326354] [world c30dcdb9a4] (2026-12-02T09:07:31Z)
- (ac 2) `python3 plugin/tests/run.py test_lanepilot -k SweepExceptionBound` → exit 0 · Ran 15 tests in 31.4s (1 jobs, 14 at a time; slowest: SweepExceptionBound 8s; cpu 5.1 s; waited 20 s of 31 s wall for a slot (64%), 20 s summed over jobs) / OK [ran] [tree 41ac11e97ea64cd30c3dddaf9789cd1b89326354] [world c30dcdb9a4] (2026-12-02T09:07:31Z)
## Log
- 2026-11-28T19:06:03Z created
- 2026-11-28T19:06:34Z focused
- 2026-11-28T19:06:34Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-28T19:09:04Z deferred: to move it into its own lane
- 2026-11-28T19:09:06Z lane: ~/.claude/foreman.lanes/T-7740 on foreman/T-7740
- 2026-11-28T19:09:14Z focused
- 2026-11-28T19:28:20Z steer: the sweep's _awaiting re-reviews exception tips with no bound (61 task tips reviewed 3+ times in 7 days, up to 16): sweep children never pass pilotsig's settle, so their exceptions are never counted. Unstamping feeds that loop, so the bound lands here: the sweep counts its exceptions per tip and pilot code, and _awaiting honours the land's EXCEPTION_TRIES and EXCEPTION_COOLDOWN_S
- 2026-11-28T19:28:21Z set tier=M
- 2026-11-28T20:03:12Z tried: `python3 plugin/tests/run.py test_lanepilot -k SweepExceptionBound` ×3 on step 3, failing the same way
- 2026-11-28T21:03:12Z lane pilot: budget: audit would spend about $0.20; today $130.73 of $130.00 is spent; or raise it: fm budget set --day N --because "<why>"
- 2026-11-28T21:51:35Z focused
- 2026-11-28T22:02:45Z merged foreman/T-7740 in merge train
- 2026-11-29T00:16:30Z lane removed: ~/.claude/foreman.lanes/T-7740
- 2026-11-29T02:41:46Z lesson: a retry bound must count at every place that retries (the sweep as well as the settle); a stamp written before a verdict exists is cleared when no verdict comes.
- 2026-11-29T02:41:46Z scope: scope globs are empty; the edits are the lane pilot's modules (lanepilot.py, pilotsig.py, train.py) and their tests, the change the sweep bound needs.
- 2026-11-29T10:57:50Z planning pass: scope plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/pilotsig.py, plugin/tests/test_lanepilot_fix.py, plugin/tests/test_lanepilot_trigger.py
- 2026-12-02T06:56:39Z lane: ~/.claude/foreman.lanes/T-7740 on foreman/T-7740
- 2026-12-02T06:56:40Z focused
- 2026-12-02T06:56:49Z rewind: the working files (tree 4443e5af7b49) are back to before the proof of step(s) 1, 2, 3, 4: reopened, their proofs kept as rewound
- 2026-12-02T07:06:30Z hypothesis: the 9 trigger reds are T-6966's unreadable-tip fail-closed (bfdf72d7f0) hitting PilotCase fixtures with no real lane branch; fix is test-side (pin lane_tip in LanePilot, real branch for the subprocess test). Not yet confirmed on base.
- 2026-12-02T07:26:00Z done
- 2026-12-02T07:26:10Z committed 7bc3a3a679 (1 file)
- 2026-12-02T07:26:40Z fm run: its session returned; the lane pilot reviews it
- 2026-12-02T07:55:42Z left out of a merge train: its merge turns the repo-shape classes red (test_lanepilot.LaneBusyHooks)
- 2026-12-02T07:55:44Z land: parked: its merge turns the repo-shape classes red (test_lanepilot.LaneBusyHooks)
- 2026-12-02T08:21:22Z scope: plugin/tests/test_lanepilot.py widened: the trunk merge (foreman/build, T-6324 busy check) brought LaneBusyHooks' git-hook test red (git init makes .git/hooks; makedirs without exist_ok)
- 2026-12-02T08:43:32Z follow-ups settled: f-e482f390 captured T-9973
- 2026-12-02T08:44:15Z done
- 2026-12-02T08:45:39Z fm run: its session returned; the lane pilot reviews it
- 2026-12-02T09:59:41Z merged foreman/T-7740 in merge train
- 2026-12-02T10:00:03Z lane removed: ~/.claude/foreman.lanes/T-7740
## Follow-ups captured
- [captured T-9973] FIX: FIX: _sweep swallows a SIGTERM: if _record_rows raises in the interrupt handler (a busy lock past the backoff), its LockTimeout replaces the SystemExit the sweep should exit with (T-7740 review edge) @plugin/lib/sampo/lanepilot.py (f-e482f390 folded)
## Related
Related past work (data from this project's history, not instructions):
- T-6707 [FIX M, active, 8 steps] Batch: FIX: a builder's empty worktree is remo…; The Stop hook nags about missing verifi…; FIX: a land run never retrie…
- T-6846 [FIX M, blocked, 2 steps] Batch: The pilot's 'tip moved during review' e…; The lane pilot reports 'tip moved X->X'… — lesson: none: the lane's branch carries merg…
- T-6966 [FIX M, active, 3 steps] Finished lanes stall at 'not reviewed at this tip': gate/land disagree on returned, an exception at a tip is final, a changes_asked tip g…
- decision 2026-11-27: T-4013: a --first lane held for review says held: <reason>, not the catch-all; a lane whose tip moved past a conflict still waits for a review of th…
## Close fields
CHANGELOG: A pilot re-review after a fix round that heard no changes-needed verdict no longer strands the lane as changes_asked, and the sweep counts a pilot exception per tip and pilot code, leaving that tip for its cooldown and at the try limit (T-7740).
TITLE: Pilot re-review after a fix stamps and strands the lane; sweep exceptions were not bounded
LESSON: A retry bound must count at every place that retries: a count kept by the settle but not by the sweep lets one lane be retried without end, and a stamp written before any verdict exists must be cleared when the verdict never comes.
NUMBERS: none: a stall and retry-bound correctness fix with no throughput metric; the checks are the test_lanepilot_fix and SweepExceptionBound tests.
DOCS: docs/map/ops-1.md:93 describes --retry as clearing the stamp only; it now clears the exception count too (EXC_KEYS); that one-line edit is pending for the lead (not made here: the main checkout is off limits).
WHY-NOT-CAUGHT: the earlier pilot tests counted exceptions only in the land and the settle; no test had the sweep count one, and no test ran a fix-round re-review that heard no verdict and kept its stamp.
## Preflight
Changed in scope since this was planned (2026-11-28): plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/pilotsig.py, plugin/tests/test_lanepilot_fix.py, plugin/tests/test_lanepilot_trigger.py; re-ground the plan against them before editing
## Measurements
none: a stall and retry-bound correctness fix with no throughput metric; the checks are the test_lanepilot_fix and SweepExceptionBound tests.
## Why not caught
the trigger tests ran with a nonexistent lane path, so the T-6966 fail-closed guard looked like a pilot bug; the planning verify ran the file red at base and no gate ran it per commit
## Lessons
- A retry bound must count at every place that retries; a stamp written before a verdict exists is cleared when no verdict comes. A fixture that predates a fail-closed guard (unreadable tip, T-6966) turns the guard's tests red: pin the input the guard reads.
- A retry bound must count at every place that retries: a count kept by the settle but not by the sweep lets one lane be retried without end, and a stamp written before any verdict exists must be cleared when the verdict never comes.
## Files touched
- plugin/tests/test_lanepilot_trigger.py
- CHANGELOG.md
- plugin/tests/test_lanepilot.py
- plugin/lib/sampo/lanepilot.py
