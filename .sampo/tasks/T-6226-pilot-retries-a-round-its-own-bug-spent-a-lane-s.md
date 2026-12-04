---
id: T-6226
type: PERFORMANCE
tier: S
status: done
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-23T06:24:13Z
updated: 2026-11-23T07:28:34Z
asked: derived
builder_model: haiku
base: 4b5df9925cab1ef1b9388aa4b9c3847191c56dc4
base_tree: 6ba1abbfc950d3df61838d29c5d5c6a84ffa9235
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-23T06:24:44Z
plan0_scope: []
pilot_for: 2026-11-23T07:04:49Z
review_tree: e392d81fa8ce
pilot_tip: a6f160236d42762a8f94b102e545acfe6862e3ed
pilot_ok: [intent:a6f160236d42762a8f94b102e545acfe6862e3ed]
changes_asked: lane-pilot
changes_asked_at: 2026-11-23T06:59:17Z
changes_asked_tree: f97cf59e20bb
pilot_done_for: 2026-11-23T07:04:49Z
pilot_done_tip: 90bf0bf08560f04e0464509152a7d669cb8a1c40
pilot_outcome: accepted
builder_returned: 2026-11-23T07:04:49Z
reviewed_tip: 90bf0bf08560f04e0464509152a7d669cb8a1c40
ptier: small
ptier_why: claimed S
accepted_tip: 90bf0bf08560f04e0464509152a7d669cb8a1c40
accepted_at: 1795417591.8
lane_stop: merged 2026-11-23T07:14:53Z
verified: strong
unproven: [docs, meaning, perf-typed]
---
# Pilot retries a round its own bug spent: a lane stamped changes_asked after a fix round…
## Raw request
> Pilot retries a round its own bug spent: a lane stamped changes_asked after a fix round that ended in a pilot-side failure (the fix session made no commit, left bytecode, an exception) stays held after the pilot's fix lands, because _stamped treats the tip as spent; 10 lanes sat this way after T-6194 landed. A stamp records the pilot code it ran under (a hash of lanepilot.py); a tip stamped under other pilot code whose outcome was exception is not spent, so the next sweep retries it once; sampo lane pilot ID --retry clears one lane's stamp; a merge that changes lanepilot.py starts sampo lane pilot --all
## Interpretation
Reading 1 (chosen): the pilot treats a tip as spent once a round stamped it (pilot_tip and the out-of-band aside file read by _stamped). When the round failed because of the pilot's own bug, that stamp strands the lane until its builder commits again: after T-6194 landed, 10 lanes stayed held. The fix: a stamp records the pilot code it ran under, as a short sha256 of lanepilot.py's bytes, written next to the tip in the aside file and in meta pilot_code. _stamped ignores a tip whose stamp came from other pilot code when the last pilot_done outcome for it was exception, so each lane gets one retry per pilot change. `sampo lane pilot ID --retry` clears one lane's stamp by hand and logs it. Reading 2: never stamp on exception. Ruled out: a lane whose fix really failed would then be re-reviewed and re-fixed on every sweep, paying for rounds with no change.
## Assumptions (confidence)
## Acceptance criteria
- [x] a tip stamped under other pilot code whose round ended in exception is retried once by the next pilot run, and one stamped under the same code, or with a plain changes outcome, stays spent; sampo lane pilot ID --retry clears one lane's stamp and logs it — verify with `python3 plugin/tests/run.py test_lanepilot_fix -k StampRetry`
## Non-goals
## Approach (options → choice → why)
1) Use what exists: _stamp_aside and _stamped (lanepilot.py ~1378-1396), mark() in the changes path (~1250) which sets pilot_tip, cli's pilot verb flags, and the existing exception outcome in pilot_done. Add a code digest computed once per process from the module file, plus a --retry flag. Likely outcome: after a pilot fix merges, the next sweep retries every lane held by the old bug, exactly once. Fails if the digest is read per lane on a hot path: compute it once per process. 2) A ledger-driven retry queue. Fails because it adds a second record of the same state. 3) Do less: only --retry by hand. Fails because the lead then runs it on every held lane, which is the chore the user wants gone. Choice 1 (85%): one field on the existing stamp, one flag.
## Risks and rollback
## Execution prompt
## Steps
1. [x] test-first: StampRetry (other-code exception retried once, same code spent, changes outcome spent, --retry clears and logs) red on trunk
2. [x] lanepilot.py: _code_digest() cached once per process; _stamp_aside writes 'tip digest'; mark() sets meta pilot_code; _stamped skips a tip stamped under other code when meta pilot_outcome is exception; cli pilot --retry; docs line
## Resume here
<!-- auto -->
- 2026-11-23T07:01:52Z step 2/2: lanepilot.py: _code_digest() cached once per process; _stamp_aside writes 'tip digest'; mark() sets meta pilot_code; _stamped skips a tip stamped under other code when meta pilot_outcome is exception; cli pilot --retry; docs line
- git: worktree-agent-a7a46bb8812a4e020; 2 uncommitted: plugin/lib/sampo/lanepilot.py, plugin/tests/test_lanepilot_fix.py
- touched since last checkpoint: plugin/lib/sampo/train.py, plugin/lib/sampo/lanepilot.py, plugin/tests/test_lanepilot_fix.py
## Docs impact
docs/map/ops-1.md (the pilot --retry line)
## Verification evidence
- (step 2) `python3 plugin/tests/run.py test_lanepilot_fix -k StampRetry` → ✗ exit 1 · Ran 6 tests in 3.5s (1 jobs, 16 at a time; slowest: StampRetry 3s; cpu 3.1 s) / FAILED (1 classes: test_lanepilot_fix.StampRetry) [ran] [tree 116654a4b903] [world c30dcdb9a4] (2026-11-23T06:25:58Z)
- (step 2) `python3 plugin/tests/run.py test_lanepilot_fix -k StampRetry` → exit 0 · Ran 6 tests in 3.1s (1 jobs, 16 at a time; slowest: StampRetry 2s; cpu 2.9 s) / OK [ran] [tree 4be36824ac0a] [world c30dcdb9a4] (2026-11-23T06:26:11Z)
- (step 2) `python3 plugin/tests/run.py test_lanepilot_fix test_lanepilot test_left_out test_docs` → exit 0 · Ran 486 tests in 54.8s (282 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 13s, LastLineReaders 6s, LanePilot.test_a_hung_verb_is_cut_and_its_children_die_with_it 5s; cpu 277.4 s; waited 39 s of 55 s wall for a slot (72%), 301 s summed over jobs; left free slots to others: a priority run 1 s of 55 s wall) / OK [ran] [tree 1f3607f55d65] [world c30dcdb9a4] (2026-11-23T06:27:12Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 1f3607f55d65] (2026-11-23T06:28:31Z)
- (step 2) `python3 plugin/tests/run.py test_lanepilot_fix -k StampRetry` → exit 0 · Ran 12 tests in 7.1s (1 jobs, 16 at a time; slowest: StampRetry 3s; cpu 6.5 s) / OK [ran] [tree edc5fb15535b] [world c30dcdb9a4] (2026-11-23T06:39:59Z)
- (step 2) `python3 plugin/tests/run.py test_lanepilot test_lanepilot_fix test_lane_land test_left_out test_docs` → exit 0 · Ran 611 tests in 107.8s (389 jobs, 16 at a time; slowest: RestartClose.test_restart_close_a_new_land_queues_every_leftover_after_its_first_train_not_before_it 34s, SummaryCount.test_summary_count_equals_the_trains_lanes_when_merged_open_lanes_were_carried_in 16s, Land.test_ships_after_each_train 14s; cpu 534.9 s; waited 92 s of 108 s wall for a slot (85%), 771 s summed over jobs; left free slots to others: a priority run 2 s of 108 s wall) / OK [ran] [tree edc5fb15535b] [world c30dcdb9a4] (2026-11-23T06:41:50Z)
- (step 2) `python3 plugin/tests/run.py test_lanepilot_fix -k StampRetry` → exit 0 · Ran 14 tests in 25.0s (14 jobs, 16 at a time; slowest: StampRetry.test_the_next_pilot_run_pays_once_for_a_tip_stamped_under_other_code 4s, StampRetry.test_an_out_of_band_stamp_under_other_code_after_an_exception_is_not_spent 1s, StampRetry.test_a_sweep_records_its_own_outcome_on_the_brief 1s; cpu 13.2 s; waited 15 s of 25 s wall for a slot (58%), 112 s summed over jobs) / OK [ran] [tree f97cf59e20bb] [world c30dcdb9a4] (2026-11-23T06:49:30Z)
- (step 2) `python3 plugin/tests/run.py test_lanepilot test_lane_land test_pilotsig` → ✗ exit 1 · Ran 497 tests in 367.0s (410 jobs, 16 at a time; slowest: RestartClose.test_restart_close_a_new_land_queues_every_leftover_after_its_first_train_not_before_it 31s, Land.test_ships_after_each_train 15s, SummaryCount.test_summary_count_equals_the_trains_lanes_when_merged_open_lanes_were_carried_in 13s; cpu 544.0 s; waited 345 s of 367 s wall for a slot (94%), 4621 s summed over jobs; left free slots to others: a priority run 71 s of 367 s wall) / FAILED (1 classes: test_pilotsig.KillGroupPid) [ran] [tree f97cf59e20bb] [world c30dcdb9a4] (2026-11-23T06:55:40Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree f97cf59e20bb] (2026-11-23T06:59:47Z)
- (step 2) `python3 plugin/tests/run.py test_lanepilot_fix -k StampRetry` → ✗ exit 1 · Ran 16 tests in 7.7s (1 jobs, 16 at a time; slowest: StampRetry 4s; cpu 7.0 s) / FAILED (1 classes: test_lanepilot_fix.StampRetry) [ran] [tree 1b3f5d6b160c] [world c30dcdb9a4] (2026-11-23T07:02:34Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot_fix -k StampRetry` → ✗ exit 1 · Ran 16 tests in 5.3s (1 jobs, 16 at a time; slowest: StampRetry 4s; cpu 4.7 s) / FAILED (1 classes: test_lanepilot_fix.StampRetry) [ran] [tree 1b3f5d6b160c] [world c30dcdb9a4] (2026-11-23T07:02:42Z)
- (step 2) `python3 plugin/tests/run.py test_lanepilot_fix -k StampRetry` → exit 0 · Ran 16 tests in 5.6s (1 jobs, 16 at a time; slowest: StampRetry 5s; cpu 4.7 s) / OK [ran] [tree e392d81fa8ce] [world c30dcdb9a4] (2026-11-23T07:02:59Z)
- (step 2) `python3 plugin/tests/run.py test_lanepilot` → exit 0 · Ran 265 tests in 40.3s (168 jobs, 16 at a time; slowest: StampRetry 10s, Exhausted 7s, LoopExits 6s; cpu 239.3 s; waited 25 s of 40 s wall for a slot (62%), 48 s summed over jobs); 84 more green in the cache / OK [ran] [tree e392d81fa8ce] [world c30dcdb9a4] (2026-11-23T07:03:41Z)
- (step 2) `python3 plugin/tests/run.py test_lane_land` → exit 0 · Ran 115 tests in 53.1s (109 jobs, 16 at a time; slowest: RestartClose.test_restart_close_a_new_land_queues_every_leftover_after_its_first_train_not_before_it 31s, SummaryCount.test_summary_count_equals_the_trains_lanes_when_merged_open_lanes_were_carried_in 16s, Land.test_ships_after_each_train 16s; cpu 266.5 s; waited 26 s of 53 s wall for a slot (50%), 60 s summed over jobs); 4 more green in the cache / OK [ran] [tree e392d81fa8ce] [world c30dcdb9a4] (2026-11-23T07:04:35Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree e392d81fa8ce] (2026-11-23T07:06:13Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree e392d81fa8ce] (2026-11-23T07:06:14Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree e392d81fa8ce] (2026-11-23T07:06:28Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot_fix -k StampRetry` → exit 0 · Ran 16 tests in 4.9s (16 jobs, 16 at a time; slowest: StampRetry.test_the_next_pilot_run_pays_once_for_a_tip_stamped_under_other_code 3s, StampRetry.test_a_plain_changes_outcome_under_other_code_stays_spent 1s, StampRetry.test_a_retry_that_crashes_mid_run_is_spent_and_the_next_sweep_does_not_retry 1s; cpu 9.0 s) / OK [ran] [tree a480841d573c] [world c30dcdb9a4] (2026-11-23T07:15:09Z)
- (step 1) `python3 plugin/tests/run.py test_lanepilot_fix -k StampRetry` → exit 0 · Ran 16 tests in 4.9s (16 jobs, 16 at a time; slowest: StampRetry.test_the_next_pilot_run_pays_once_for_a_tip_stamped_under_other_code 3s, StampRetry.test_a_plain_changes_outcome_under_other_code_stays_spent 1s, StampRetry.test_a_retry_that_crashes_mid_run_is_spent_and_the_next_sweep_does_not_retry 1s; cpu 9.0 s) / OK [ran] [tree a480841d573c] [world c30dcdb9a4] (2026-11-23T07:15:09Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 90bf0bf08)` → as recorded before the merge, after lane tip 90bf0bf08 [tree a480841d573c] (2026-11-23T07:15:09Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 90bf0bf08)` → as recorded before the merge, after lane tip 90bf0bf08 [tree a480841d573c] (2026-11-23T07:15:09Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 90bf0bf08)` → as recorded before the merge, after lane tip 90bf0bf08 [tree a480841d573c] (2026-11-23T07:15:09Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 90bf0bf08)` → as recorded before the merge, after lane tip 90bf0bf08 [tree a480841d573c] (2026-11-23T07:15:09Z)
## Log
- 2026-11-23T06:24:13Z created
- 2026-11-23T06:24:32Z set tier=S, type=PERFORMANCE, priority=urgent
- 2026-11-23T06:24:36Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6226.builder.md
- 2026-11-23T06:24:44Z focused
- 2026-11-23T06:24:44Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-23T06:27:25Z close fields from the sampo:fm-builder's report: changelog, lenses
- 2026-11-23T06:27:46Z criterion 1 verify: `python3 plugin/tests/run.py test_lanepilot -k StampRetry` → `python3 plugin/tests/run.py test_lanepilot_fix -k StampRetry`
- 2026-11-23T06:27:47Z steer: criterion 1's verify names test_lanepilot_fix, where StampRetry lives beside the other fix-round tests
- 2026-11-23T06:29:22Z lane pilot: changes needed: intent, adversary after 1 fix round (the fix session made no commit (it changed nothing): I made none of the three fixes. Every Edit call failed with "File is in a directory that is denied by your permission settings". The worktree is under `~/.claude/…`, which the harness
- 2026-11-23T06:42:02Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-23T06:44:33Z lane pilot: changes needed: intent, adversary, edge after 1 fix round (the fix session made no commit (it changed nothing): The three MEDIUM findings on T-6226 are not fixed. Both edits I tried were refused with "File is in a directory that is denied by your permission settings", so no files changed and no test
- 2026-11-23T06:58:50Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-23T07:00:33Z lane pilot: changes needed: adversary, edge after 1 fix round (the fix session made no commit (it changed nothing): I couldn't make either fix. Every edit to `plugin/lib/sampo/lanepilot.py` was refused with "File is in a directory that is denied by your permission settings". I tried the absolute path and then a
- 2026-11-23T07:04:49Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-23T07:14:53Z merged worktree-agent-a7a46bb8812a4e020 in merge train
- 2026-11-23T07:15:26Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-23T07:15:31Z done
- 2026-11-23T07:15:31Z land: close commit pending
- 2026-11-23T07:28:33Z committed 6d9d1f76c (1 file)
- 2026-11-23T07:28:33Z land: close committed
- 2026-11-23T07:28:34Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a7a46bb8812a4e020
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4404 [FIX M, done, 3 steps] FIX: sampo lane accept: a lane whose check was cut off twice at its deadline stays… — lesson: A held verdict is only as good as the code th…
- T-6194 [FIX M, done, 3 steps] Pilot fix rounds never produce a reviewable commit tonight (0 of 9): 4 'made no commit (it changed nothing)' with the fixer's answer discar…
- T-6104 [FIX M, done, 2 steps] Sampo lane recover counts a returned Claude builder as alive: record the agent's stop… — lesson: A process that stays alive after its agent…
- decision 2026-11-13: T-4491 (two lane checks at once by default) is held out of the trains: on 2026-11-12 two concurrent checks under the 8-core cap each ran past their …
## Close fields
CHANGELOG: The pilot retries a lane stamped under an earlier pilot code once, sampo lane pilot ID --retry clears one lane's stamp (a task id only), and a land that changes the pilot's code starts one gated sweep (T-6226)
TITLE: Pilot retries a lane stamped under old pilot code once, and a land that moves the pilot's code runs one sweep (T-6226)
LESSON: A retry must spend itself before its paid run, and a lock nobody takes is no lock: holder and checker name the same file.
NUMBERS: none: a retry path and its guards, no measured metric (StampRetry 16, test_lanepilot 265, test_lane_land 115 tests green)
DOCS: docs/map/ops-1.md (the pilot --retry line)
LENSES: cost: one sha256 of ~60 KB per process, plus at most one extra pilot round per lane per pilot-code change; error: an unreadable aside or a missing `pilot_outcome` keeps the stamp spent (fails closed); races: `pilot_code` and `pilot_outcome` are read from the brief's meta at sweep time, so a concurrent settle can show a stale outcome for one sweep; test: `test_a_tip_stamped_under_other_code_after_an_exception_is_not_spent` fails without the change; input: the aside file is read back as whitespace-split `tip digest`, and a tip is only compared, never used as a path.
## Measurements
none: a retry path and its guards, no measured metric (StampRetry 16, test_lanepilot 265, test_lane_land 115 tests green)
## Lessons
- A retry must spend itself before its paid run, and a lock nobody takes is no lock: holder and checker name the same file.
## Plan gaps
- failed first: step 2 lanepilot.py: _code_digest() cached once per process; _stamp_aside writes 'tip digest'; mark() sets…
## Files touched
- plugin/tests/test_lanepilot_fix.py
- plugin/lib/sampo/lanepilot.py
- plugin/lib/sampo/cli.py
- docs/map/ops-1.md
- plugin/lib/sampo/train.py
