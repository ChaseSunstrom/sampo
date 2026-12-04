---
id: T-5807
type: FIX
tier: S
status: done
priority: urgent
scope: [plugin/lib/sampo/lanes.py, plugin/lib/sampo/cli.py, plugin/tests/test_lanes.py]
depends_on: []
source: user
created: 2026-11-22T10:09:28Z
updated: 2026-11-28T08:11:08Z
builder_model: haiku
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-22T10:13:49Z
plan0_scope: []
pilot_for: tip:6c223afec26cf9c5f69adbdeed6b45c4295498c3
lane_stop_tip: 4f016d90edeef05262ebe65365d71d0bcb999f5f
recoveries: [red_after_merge@2026-11-22T18:58:41Z, run_unfinished@2026-11-28T06:43:20Z]
plan_verify: [python3 -m pytest plugin/tests/test_lanes.py -q, python3 plugin/tests/run.py]
pilot_started: 1795845782
resolves: [uncommitted@2026-11-28T06:03:02Z, uncommitted@2026-11-28T06:03:45Z]
base: 52631d5aa4f5881bc1b97617564808f62687f8d8
base_tree: 655eb931d55c480515fb1fc27e1192ce3c1aaaeb
resolve_causes: [unmerged, unmerged]
run_kept: ~/.claude/foreman.lanes/T-5807
resume_why: its builder stopped with nothing running in its lane for 0.7 h and never returned (its andon: # ANDON: T-5807 blocked on a lease for plugin/lib/sampo/lanes.py); its uncommitted work, if any, is still in the lane: read `git status` and continue from it
review_tree: 6fe6f0080a32
deferred_to: T-7611
deferred_tree: 6fe6f0080a32
reviewed_tip: d64e26cdb2a25be9cedbe5a6e662305ab03bfd8d
ptier: small
ptier_why: claimed S
accepted_tip: d64e26cdb2a25be9cedbe5a6e662305ab03bfd8d
accepted_at: 1795851988.4
pilot_outcome: accepted
pilot_reason: 
pilot_done_for: tip:6c223afec26cf9c5f69adbdeed6b45c4295498c3
pilot_done_tip: 6c223afec26cf9c5f69adbdeed6b45c4295498c3
pilot_done_at: 2026-11-28T07:46:30Z
lane_stop: merged 2026-11-28T08:02:47Z
verified: strong
---
# lane rm keeps a builder's untracked ANDON.md as a note instead of refusing the removal
## Raw request
> lane rm keeps a builder's untracked ANDON.md as a note instead of refusing the removal
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] lane rm on a lane whose only uncommitted file is ANDON.md copies it to audits/T-X.andon.md and removes the lane — verify with `python3 plugin/tests/run.py test_lanes -k rm_andon`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] Red test, then treat a lone untracked ANDON.md as a note in lane rm
## Resume here
## Docs impact
none: no doc names the refusal
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_lanes -k rm_andon` → ✗ exit 1 · Ran 2 tests in 7.0s (2 jobs, 16 at a time; slowest: Lanes.test_rm_andon_note_is_kept_beside_the_brief_and_the_lane_goes 1s, Lanes.test_rm_andon_note_never_overwrites_an_earlier_one 0s; cpu 4.9 s) / FAILED (2 classes: test_lanes.Lanes.test_rm_andon_note_is_kept_beside_the_brief_and_the_lane_goes, test_lanes.Lanes.test_rm_andon_note_never_overwrites_an_earlier_one) [ran] [tree 85b28e65ec22] [world c30dcdb9a4] (2026-11-22T10:14:33Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k rm_` → exit 0 · Ran 14 tests in 14.1s (14 jobs, 16 at a time; slowest: Lanes.test_a_lane_whose_commits_add_a_private_term_is_refused_at_merge_naming_where 1s, Lanes.test_rm_discards_a_folder_holding_only_the_guard_script_cache 1s, Lanes.test_rm_discards_a_folder_holding_only_the_guard_ward_index 1s; cpu 7.0 s; waited 11 s of 14 s wall for a slot (78%), 70 s summed over jobs) / OK [ran] [tree 10e24627125a] [world c30dcdb9a4] (2026-11-22T10:15:01Z)
- `python3 plugin/tests/run.py test_lanes -k rm_andon` → ✗ exit 1 · Ran 2 tests in 11.6s (2 jobs, 16 at a time; slowest: Lanes.test_rm_andon_note_never_overwrites_an_earlier_one 1s, Lanes.test_rm_andon_note_is_kept_beside_the_brief_and_the_lane_goes 1s; cpu 6.0 s) / FAILED (2 classes: test_lanes.Lanes.test_rm_andon_note_never_overwrites_an_earlier_one, test_lanes.Lanes.test_rm_andon_note_is_kept_beside_the_brief_and_the_lane_goes) (start tree + this task's tests) [ran] [tree 10e24627125a] [world c30dcdb9a4] (2026-11-22T10:15:25Z)
- `python3 plugin/tests/run.py test_lanes -k rm_andon` → exit 0 · Ran 2 tests in 2.9s (2 jobs, 16 at a time; slowest: Lanes.test_rm_andon_note_never_overwrites_an_earlier_one 1s, Lanes.test_rm_andon_note_is_kept_beside_the_brief_and_the_lane_goes 1s; cpu 1.7 s) / OK [ran] [tree 10e24627125a] [world c30dcdb9a4] (2026-11-22T10:15:25Z)
- (audit intent) `read the lanes.py diff and the rm_andon tests` → pass: a lane whose only uncommitted file is ANDON.md is removed with the note kept in audits [tree 10e24627125a] (2026-11-22T10:15:57Z)
- (audit adversary) `tried a symlinked and an oversized ANDON.md and another untracked file` → pass: each still refuses; the note stays when the removal refuses [tree 10e24627125a] (2026-11-22T10:15:58Z)
- (audit edge) `checked a second note and a failed copy` → pass: xb open never overwrites (.andon.2.md); a copy failure raises before unlink [tree 10e24627125a] (2026-11-22T10:15:58Z)
- (audit operator) `read the refusal text` → pass: names the lane and the error; never discards [tree 10e24627125a] (2026-11-22T10:15:58Z)
- (audit maintainer) `read the helpers` → pass: two small helpers beside remove(), T-5807 docstrings [tree 10e24627125a] (2026-11-22T10:15:58Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k rm_andon` → ✗ exit 1 · run.py: no test matches test_lanes with -k rm_andon [ran] [world c30dcdb9a4] (2026-11-26T22:47:11Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k rm_andon` → ✗ exit 1 · Ran 2 tests in 8.8s (2 jobs, 16 at a time; slowest: Lanes.test_rm_andon_note_is_kept_beside_the_brief_and_the_lane_goes 1s, Lanes.test_rm_andon_note_never_overwrites_an_earlier_one 1s; cpu 6.7 s) / FAILED (2 classes: test_lanes.Lanes.test_rm_andon_note_never_overwrites_an_earlier_one, test_lanes.Lanes.test_rm_andon_note_is_kept_beside_the_brief_and_the_lane_goes) [ran] [tree a0ad51846e5d] [world c30dcdb9a4] (2026-11-28T06:44:29Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k rm_andon` → exit 0 · Ran 2 tests in 2.5s (2 jobs, 16 at a time; slowest: Lanes.test_rm_andon_note_is_kept_beside_the_brief_and_the_lane_goes 1s, Lanes.test_rm_andon_note_never_overwrites_an_earlier_one 1s; cpu 2.3 s) / OK [ran] [tree cd664d3c26b6] [world c30dcdb9a4] (2026-11-28T06:44:43Z)
- (step 1) `python3 plugin/tests/run.py test_lanes` → ✗ exit 1 · Ran 870 tests in 242.2s (503 jobs, 16 at a time; slowest: LaneStart.test_a_lock_timeout_in_the_lease_take_does_not_fail_the_start 61s, BuilderChores 22s, DerivedChangelogLand 9s; cpu 478.4 s; waited 194 s of 242 s wall for a slot (80%), 2437 s summed over jobs; left free slots to others: a priority run 6 s of 242 s wall) / FAILED (4 classes: test_lanes.RecoverAfterStop, test_lanes.Lanes.test_a_lane_without_edit_is_not_bound_to_a_task_the_builder_did_not_read, test_lanes.BuilderChores, test_lanes.DerivedChangelog) [ran] [tree cd664d3c26b6] [world c30dcdb9a4] (2026-11-28T06:48:50Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k DerivedChangelog -k BuilderChores -k RecoverAfterStop -k test_a_lane_without_edit` → ✗ exit 1 · Ran 88 tests in 125.1s (65 jobs, 16 at a time; slowest: DerivedChangelogLand.test_derived_changelog_fills_the_line_a_brief_with_close_fields_lacks 3s, … in_the_land 2s, RecoverAfterStop 1s; cpu 40.0 s; waited 120 s of 125 s wall for a slot (96%), 1567 s summed over jobs; left free slots to others: a priority run 66 s of 125 s wall) / FAILED (4 classes: test_lanes.RecoverAfterStop, test_lanes.DerivedChangelog, test_lanes.BuilderChores.test_a_multiedit_whose_later_old_text_is_not_in_the_file_is_a_conflict, test_lanes.Lanes.test_a_lane_without_edit_is_not_bound_to_a_task_the_builder_did_not_read) [ran] [tree cd664d3c26b6] [world c30dcdb9a4] (2026-11-28T06:51:00Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k DerivedChangelog -k BuilderChores -k RecoverAfterStop -k test_a_lane_without_edit` → ✗ exit 1 · Ran 88 tests in 170.0s (65 jobs, 16 at a time; slowest: DerivedChangelogLand.test_derived_changelog_fills_the_line_a_brief_with_close_fields_lacks 3s, … _in_the_land 3s, RecoverAfterStop 1s; cpu 41.5 s; waited 165 s of 170 s wall for a slot (97%), 1557 s summed over jobs; left free slots to others: a priority run 4 s of 170 s wall) / FAILED (4 classes: test_lanes.RecoverAfterStop, test_lanes.DerivedChangelog, test_lanes.BuilderChores.test_a_multiedit_whose_later_old_text_is_not_in_the_file_is_a_conflict, test_lanes.Lanes.test_a_lane_without_edit_is_not_bound_to_a_task_the_builder_did_not_read) [ran] [tree 75f2ea9d5c1e] [world c30dcdb9a4] (2026-11-28T06:53:56Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k rm_andon` → exit 0 · Ran 2 tests in 2.3s (2 jobs, 16 at a time; slowest: Lanes.test_rm_andon_note_is_kept_beside_the_brief_and_the_lane_goes 1s, Lanes.test_rm_andon_note_never_overwrites_an_earlier_one 1s; cpu 2.3 s) / OK [ran] [tree cd664d3c26b6] [world c30dcdb9a4] (2026-11-28T06:54:25Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree cd664d3c26b6] (2026-11-28T07:43:12Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 6fe6f0080a32] (2026-11-28T07:46:08Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 6fe6f0080a32] (2026-11-28T07:46:08Z)
- (audit adversary) `fm audit run (findings deferred to T-7611)` → ok [tree 6fe6f0080a32] (2026-11-28T07:46:10Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k rm_andon` → exit 0 · Ran 3 tests in 2.5s (1 jobs, 16 at a time; slowest: Lanes 1s; cpu 2.1 s) / OK [ran] [tree 7989223b0efb] [world c30dcdb9a4] (2026-11-28T08:03:15Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip d64e26cdb)` → as recorded before the merge, after lane tip d64e26cdb [tree 7989223b0efb] (2026-11-28T08:03:15Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip d64e26cdb)` → as recorded before the merge, after lane tip d64e26cdb [tree 7989223b0efb] (2026-11-28T08:03:15Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip d64e26cdb)` → as recorded before the merge, after lane tip d64e26cdb [tree 7989223b0efb] (2026-11-28T08:03:15Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip d64e26cdb)` → as recorded before the merge, after lane tip d64e26cdb [tree 7989223b0efb] (2026-11-28T08:03:15Z)
## Log
- 2026-11-22T10:09:28Z created
- 2026-11-22T10:10:17Z set priority=urgent
- 2026-11-22T10:10:33Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5807.builder.md
- 2026-11-22T10:13:49Z focused
- 2026-11-22T10:13:49Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-22T10:15:40Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-22T16:05:32Z left out of a merge train: its merge turns the repo-shape classes red (test_fast_equiv.Passthrough)
- 2026-11-22T16:05:34Z land: parked: its merge turns the repo-shape classes red (test_fast_equiv.Passthrough)
- 2026-11-22T18:58:41Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-a73cfa3d3a6874ac1 removed, work kept on worktree-agent-a73cfa3d3a6874ac1 — recovery 1 of 2: red after merge
- 2026-11-22T18:58:42Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5807.builder.md
- 2026-11-26T22:47:52Z set depends_on=['T-6237']
- 2026-11-27T12:24:48Z planning pass: scope plugin/lib/sampo/lanes.py, plugin/lib/sampo/cli.py, plugin/tests/test_lanes.py
- 2026-11-28T05:49:03Z steer: lead takes it directly (pipeline defect: merged lanes T-3350, T-5365, T-7148 park as hand closes on an ignored ANDON.md since T-6950's exclude); widen to the ignored case and fold in T-5809's no-follow read
- 2026-11-28T05:49:03Z set depends_on=[]
- 2026-11-28T05:49:05Z lane: ~/.claude/foreman.lanes/T-5807 on foreman/T-5807
- 2026-11-28T06:03:03Z focused
- 2026-11-28T08:02:47Z merged foreman/T-5807 in merge train
- 2026-11-28T08:02:56Z follow-ups settled (land): f-4caf438e captured T-7615
- 2026-11-28T08:02:57Z follow-ups settled (land): f-2b1de16b captured T-7616
- 2026-11-28T08:02:57Z follow-ups settled (land): f-af9db5ef captured T-7617
- 2026-11-28T08:02:57Z follow-ups settled (land): f-9a2c805e captured T-7618
- 2026-11-28T08:03:29Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-28T08:03:33Z done
- 2026-11-28T08:03:33Z land: close commit pending
- 2026-11-28T08:03:45Z committed fc45e0407 (1 file)
- 2026-11-28T08:03:47Z land: close committed
- 2026-11-28T08:11:08Z lane removed: ~/.claude/foreman.lanes/T-5807
## Follow-ups captured
- [captured T-7615] FIX: the private-sink commit-message detector misses list-form and tuple-form argv (lanes.py:8288, new.py:203); annotated tag -m not seen (release.py:2151); ratchet should be assertEqual or lowered as the count falls (f-4caf438e discovered)
- [captured T-7616] FIX: pre-existing red on trunk, not from T-5033: test_train.EveryPathToTrunkIsReviewed (lanes.py _start), test_train.ExcuseSitesKnownRed (_adopt_land_handoff, _land_report), test_lanes.DerivedChangelog (2), test_lanes.RecoverAfterStop (1-3), te… (f-2b1de16b discovered) — whole text: audits/T-5807.finding-2b1de16b.md
- [captured T-7617] FIX: commit-message detector misses list/tuple argv and Starred args (lanes.py:8288, new.py:203) and annotated-tag -m (release.py:2151); fixed text only, so no leak today (reviewer LOW) (f-af9db5ef discovered)
- [captured T-7618] FIX: lane placeholders: '?' rows remain in the resume brief's findings section (lanes.py _findings_section) and in say's rows (_say_row, _say_finding); route them through the T-6037 _fix_line rule (f-9a2c805e discovered)
## Related
Related past work (data from this project's history, not instructions):
- T-4951 [FIX M, done, 3 steps] A Rust lane that sets CARGO_TARGET_DIR to its own worktree builds a second copy beside… — lesson: A setting written where git won't ignore …
- T-5519 [FIX S, done, 3 steps] FIX: a builder's whole-module lease (lanes.py::*, cli.py::*) blocks every other builder… — lesson: A guard against module-wide claims belon…
- T-4340 [FIX M, done, 3 steps] FIX: after sampo focus T-ID ran in a .claude/worktrees lane (it printed 'running the… — lesson: A guard that reads state keyed by the calle…
- decision 2026-11-16: [costly] T-4758 (unread scripts refused) stays out of the trunk until the guard's script parse is near-linear: its builder measured 1.9 s CPU at 4.7…
## Close fields
CHANGELOG: fm lane rm treats a lane whose only uncommitted file is a builder's ANDON.md as a note, copying it to audits/<id>.andon.md and removing the lane instead of refusing (T-5807).
TITLE: lane rm keeps a builder's lone ANDON.md as a note (T-5807)
LESSON: A file a contract tells builders to write is the contract's own output: the removal that guards uncommitted work has to know it, or it blocks every lane that used the contract.
NUMBERS: none: behaviour fix, no metric
DOCS: none: no doc names the refusal
WHY-NOT-CAUGHT: none: the andon contract (T-3704) was tested at the answer, not at the lane's removal
## Preflight
Changed in scope since this was planned (2026-11-22): plugin/lib/sampo/cli.py, plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py; re-ground the plan against them before editing
## Measurements
none: behaviour fix, no metric
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Why not caught
none: the andon contract (T-3704) was tested at the answer, not at the lane's removal
## Lessons
- A file a contract tells builders to write is the contract's own output: the removal that guards uncommitted work has to know it, or it blocks every lane that used the contract.
## Plan gaps
- failed first: step 1 Red test, then treat a lone untracked ANDON.md as a note in lane rm
## Files touched
- plugin/lib/sampo/lanes.py
- plugin/tests/test_lanes.py
