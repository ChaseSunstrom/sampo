---
id: T-5854
type: CLEAN
tier: S
status: done
priority: urgent
scope: [plugin/tests/test_lane_land.py]
depends_on: []
source: discovered
created: 2026-11-22T14:02:35Z
updated: 2026-11-25T19:45:18Z
asked: derived
builder_model: sonnet
base: b522e91d67e8397b16b0fc42ca5d9733626781d5
base_tree: 7c86cbe986dfcce436fc9aaa4803a4527edc3448
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-22T14:03:00Z
plan0_scope: [plugin/tests/test_lane_land.py]
builder_returned: 2026-11-22T14:04:40Z
pilot_for: 2026-11-22T14:04:40Z
reviewed_tip: 9e1c1e661b444fe326c2cf6e1a75d55d69e1abe7
accepted_at: 1795356372.1
lane_stop: merged 2026-11-22T19:08:28Z
ptier: trivial
ptier_why: tests only
verified: strong
---
# Trunk red: CloseFields test still lists fm-fixer and fm-resolver as non-recording agents; T-5681 made them editing agents whose close fields are stored
## Raw request
> Trunk red: CloseFields test still lists fm-fixer and fm-resolver as non-recording agents; T-5681 made them editing agents whose close fields are stored
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] CloseFields passes and asserts fm-fixer's and fm-resolver's trailing lines are recorded for an open lane with commits — verify with `python3 plugin/tests/run.py test_lane_land -k CloseFields`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] Move sampo:fm-fixer and sampo:fm-resolver out of the non-recording list in test_only_a_building_agents_trailing_lines_for_an_open_lane_with_commits_are_recorded into a positive assertion (core.EDITING_AGENTS), so the list follows the constant
## Resume here
## Docs impact
none: a test-only fix
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_lane_land -k CloseFields` → exit 0 · Ran 8 tests in 2.4s (8 jobs, 16 at a time; slowest: CloseFields.test_a_changelog_field_of_none_adds_no_line 2s, CloseFields.test_the_close_reads_the_fields_and_adds_its_own_changelog_line_once 1s, CloseFields.test_every_editing_agents_trailing_lines_are_recorded_for_an_open_lane_with_commits 1s; cpu 5.5 s) / OK [ran] [tree 9102ea9361ab] [world c30dcdb9a4] (2026-11-22T14:03:22Z)
- (step 1) `python3 plugin/tests/run.py test_lane_land -k CloseFields` → exit 0 · Ran 8 tests in 2.4s (8 jobs, 16 at a time; slowest: CloseFields.test_a_changelog_field_of_none_adds_no_line 2s, CloseFields.test_the_close_reads_the_fields_and_adds_its_own_changelog_line_once 1s, CloseFields.test_every_editing_agents_trailing_lines_are_recorded_for_an_open_lane_with_commits 1s; cpu 5.5 s) / OK [ran] [tree 9102ea9361ab] [world c30dcdb9a4] (2026-11-22T14:03:22Z)
- (step 1) `python3 plugin/tests/run.py test_lane_land -k CloseFields` → exit 0 · Ran 8 tests in 2.3s (8 jobs, 16 at a time; slowest: CloseFields.test_a_changelog_field_of_none_adds_no_line 1s, CloseFields.test_the_close_reads_the_fields_and_adds_its_own_changelog_line_once 1s, CloseFields.test_every_editing_agents_trailing_lines_are_recorded_for_an_open_lane_with_commits 1s; cpu 5.3 s) / OK [ran] [tree 8476d3f303f4] [world c30dcdb9a4] (2026-11-22T14:04:04Z)
- `python3 plugin/tests/run.py test_lane_land -k CloseFields` → exit 0 · Ran 8 tests in 5.1s (8 jobs, 16 at a time; slowest: CloseFields.test_a_changelog_field_of_none_adds_no_line 2s, CloseFields.test_the_close_reads_the_fields_and_adds_its_own_changelog_line_once 1s, CloseFields.test_every_editing_agents_trailing_lines_are_recorded_for_an_open_lane_with_commits 1s; cpu 8.2 s) / OK (start tree + this task's tests) [ran] [tree 8476d3f303f4] [world c30dcdb9a4] (2026-11-22T14:04:12Z)
- `python3 plugin/tests/run.py test_lane_land -k CloseFields` → exit 0 · Ran 8 tests in 2.4s (8 jobs, 16 at a time; slowest: CloseFields.test_a_changelog_field_of_none_adds_no_line 2s, CloseFields.test_the_close_reads_the_fields_and_adds_its_own_changelog_line_once 1s, CloseFields.test_every_editing_agents_trailing_lines_are_recorded_for_an_open_lane_with_commits 1s; cpu 5.3 s) / OK [ran] [tree 8476d3f303f4] [world c30dcdb9a4] (2026-11-22T14:04:12Z)
- (audit intent) `read the 12-line test diff; test_lane_land 83 OK, -k CloseFields 8 OK` → pass: fm-fixer and fm-resolver leave the non-recording list; a new test loops core.EDITING_AGENTS and its namespaced spellings and asserts each records [tree 8476d3f303f4] (2026-11-22T14:06:10Z)
- (audit adversary) `checked that a stale record can't pass the next spelling` → pass: Close fields cleared and asserted empty between spellings [tree 8476d3f303f4] (2026-11-22T14:06:10Z)
- (audit edge) `checked a test-only red (no production change)` → pass: prove refuses as expected (passes without the change); the trunk test was stale, the code right since T-5681 [tree 8476d3f303f4] (2026-11-22T14:06:10Z)
- (audit operator) `checked run cost` → pass: about 1 s added [tree 8476d3f303f4] (2026-11-22T14:06:10Z)
- (audit maintainer) `read CloseFields` → pass: the list follows the constant, so the next editing agent cannot stale it [tree 8476d3f303f4] (2026-11-22T14:06:10Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_land -k CloseFields` → exit 0 · Ran 8 tests in 4.4s (8 jobs, 16 at a time; slowest: CloseFields.test_a_changelog_field_of_none_adds_no_line 2s, CloseFields.test_every_editing_agents_trailing_lines_are_recorded_for_an_open_lane_with_commits 1s, CloseFields.test_only_a_building_agents_trailing_lines_for_an_open_lane_with_commits_are_recorded 1s; cpu 6.6 s; left free slots to others: fair share 2 s of 4 s wall) / OK [ran] [tree 077e529494d6] [world c30dcdb9a4] (2026-11-25T19:44:51Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 9e1c1e661)` → as recorded before the merge, after lane tip 9e1c1e661 [tree 077e529494d6] (2026-11-25T19:44:51Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 9e1c1e661)` → as recorded before the merge, after lane tip 9e1c1e661 [tree 077e529494d6] (2026-11-25T19:44:51Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 9e1c1e661)` → as recorded before the merge, after lane tip 9e1c1e661 [tree 077e529494d6] (2026-11-25T19:44:51Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 9e1c1e661)` → as recorded before the merge, after lane tip 9e1c1e661 [tree 077e529494d6] (2026-11-25T19:44:51Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 9e1c1e661)` → as recorded before the merge, after lane tip 9e1c1e661 [tree 077e529494d6] (2026-11-25T19:44:51Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 9e1c1e661)` → as recorded before the merge, after lane tip 9e1c1e661 [tree 077e529494d6] (2026-11-25T19:44:51Z)
## Log
- 2026-11-22T14:02:35Z created
- 2026-11-22T14:02:47Z set priority=urgent
- 2026-11-22T14:02:50Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5854.builder.md
- 2026-11-22T14:03:00Z focused
- 2026-11-22T14:03:00Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-22T14:04:40Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught, lenses
- 2026-11-22T14:06:50Z set type=CLEAN
- 2026-11-22T19:08:28Z merged worktree-agent-a5f92559f1de86573 in merge train
- 2026-11-22T19:13:34Z land: close refused: T-5854 not finished, nothing ran: 1 thing missing; no behaviour lock: a CLEAN change needs the tests run before its first edit (sampo check --evidence T-5854 --step 1; in a lane, the bounded form: add --lock), or sampo task set T-5854 --section "Behaviour lock" --text "none: <why>"; its lane is kept @ 035f01cec6f8 9e1c1e661 87bce364e083
- 2026-11-22T20:28:01Z land: close refused: T-5854 not finished, nothing ran: 1 thing missing; no behaviour lock: a CLEAN change needs the tests run before its first edit (sampo check --evidence T-5854 --step 1; in a lane, the bounded form: add --lock), or sampo task set T-5854 --section "Behaviour lock" --text "none: <why>"; its lane is kept @ 035f01cec6f8 9e1c1e661 43dedc7f8b7d
- 2026-11-22T21:19:41Z land: close refused: T-5854 not finished, nothing ran: 1 thing missing; no behaviour lock: a CLEAN change needs the tests run before its first edit (sampo check --evidence T-5854 --step 1; in a lane, the bounded form: add --lock), or sampo task set T-5854 --section "Behaviour lock" --text "none: <why>"; its lane is kept @ 035f01cec6f8 9e1c1e661 1b55ee0c5f21
- 2026-11-22T22:05:21Z land: close refused: T-5854 not finished, nothing ran: 1 thing missing; no behaviour lock: a CLEAN change needs the tests run before its first edit (sampo check --evidence T-5854 --step 1; in a lane, the bounded form: add --lock), or sampo task set T-5854 --section "Behaviour lock" --text "none: <why>"; its lane is kept @ 035f01cec6f8 9e1c1e661 539f36767e4f
- 2026-11-22T23:28:04Z land: close refused: T-5854 not finished, nothing ran: 1 thing missing; no behaviour lock: a CLEAN change needs the tests run before its first edit (sampo check --evidence T-5854 --step 1; in a lane, the bounded form: add --lock), or sampo task set T-5854 --section "Behaviour lock" --text "none: <why>"; its lane is kept @ 035f01cec6f8 9e1c1e661 eb68c6d14cee
- 2026-11-23T02:50:39Z land: close refused: T-5854 not finished, nothing ran: 1 thing missing; no behaviour lock: a CLEAN change needs the tests run before its first edit (sampo check --evidence T-5854 --step 1; in a lane, the bounded form: add --lock), or sampo task set T-5854 --section "Behaviour lock" --text "none: <why>"; its lane is kept @ 035f01cec6f8 9e1c1e661 24364bcbfdc4
- 2026-11-25T07:10:56Z land: close refused: T-5854 not finished, nothing ran: 2 things missing; T-5854: the newest full sampo check on this tree failed (fm doctor): fix it and run sampo check again before closing; no behaviour lock: a CLEAN change needs the tests run before its first edit (sampo check --evidence T-5854 --step 1; in a lane, the bounded form: add --lock), or sampo task set T-5854 --section "Behaviour lock" --text "none: <why… @ 035f01cec6f8 9e1c1e661 0c49e6061781
- 2026-11-25T07:44:14Z land: close refused: T-5854 not finished, nothing ran: 1 thing missing; no behaviour lock: a CLEAN change needs the tests run before its first edit (sampo check --evidence T-5854 --step 1; in a lane, the bounded form: add --lock), or sampo task set T-5854 --section "Behaviour lock" --text "none: <why>"; its lane is kept @ 035f01cec6f8 9e1c1e661 6bd95acfcbe2
- 2026-11-25T09:15:14Z land: close refused: T-5854 not finished, nothing ran: 1 thing missing; no behaviour lock: a CLEAN change needs the tests run before its first edit (sampo check --evidence T-5854 --step 1; in a lane, the bounded form: add --lock), or sampo task set T-5854 --section "Behaviour lock" --text "none: <why>"; its lane is kept @ 035f01cec6f8 9e1c1e661 db5c60376a6e
- 2026-11-25T10:16:40Z land: close refused: T-5854 not finished, nothing ran: 1 thing missing; no behaviour lock: a CLEAN change needs the tests run before its first edit (sampo check --evidence T-5854 --step 1; in a lane, the bounded form: add --lock), or sampo task set T-5854 --section "Behaviour lock" --text "none: <why>"; its lane is kept @ 035f01cec6f8 9e1c1e661 bfd6e0494c38
- 2026-11-25T12:39:40Z land: close refused: T-5854 not finished, nothing ran: 1 thing missing; no behaviour lock: a CLEAN change needs the tests run before its first edit (sampo check --evidence T-5854 --step 1; in a lane, the bounded form: add --lock), or sampo task set T-5854 --section "Behaviour lock" --text "none: <why>"; its lane is kept @ 035f01cec6f8 9e1c1e661 74d7f6e7e626
- 2026-11-25T15:26:58Z land: close refused: T-5854 not finished, nothing ran: 1 thing missing; no behaviour lock: a CLEAN change needs the tests run before its first edit (sampo check --evidence T-5854 --step 1; in a lane, the bounded form: add --lock), or sampo task set T-5854 --section "Behaviour lock" --text "none: <why>"; its lane is kept @ 035f01cec6f8 9e1c1e661 484eab598f2e
- 2026-11-25T19:44:55Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-25T19:45:02Z done
- 2026-11-25T19:45:02Z land: close commit pending
- 2026-11-25T19:45:15Z committed 607ed9c0f (1 file)
- 2026-11-25T19:45:18Z land: close committed
- 2026-11-25T19:45:18Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a5f92559f1de86573
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5822 [FIX S, active, 2 steps] Trunk red: test_board_verbs release check fails: doctor's file map reports 'listed but…
- T-5774 [FIX S, active, 2 steps] Trunk red after the 02:00 train: (1)…
- T-5681 [PERFORMANCE M, active, 4 steps] Lean fixer and resolver agent types (sampo:fm-fixer, sampo:fm-resolver) replace the…
- decision 2026-11-18: [costly] [confidence: 75%] [revisit: after 2026-11-19] Train 3 takes 41 lanes with T-4976 (CI red on main) first; T-4938, T-3365, T-3010, T-4968 go …
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx
## Close fields
CHANGELOG: The CloseFields test now asserts fm-fixer and fm-resolver trailing lines are recorded, following core.EDITING_AGENTS instead of listing them as non-recording (T-5854).
TITLE: CloseFields follows EDITING_AGENTS (T-5854)
LESSON: a test that lists agents by hand goes stale when a constant changes; derive the list from the constant.
NUMBERS: none: a test-only fix
DOCS: none: a test-only fix
WHY-NOT-CAUGHT: none: T-5681 changed the constant and the hand-written list in the test was not checked against it.
LENSES: cost: test-only, about 1 s per run; error: a failed clear fails the new test, so it fails closed; races: none; test: test_every_editing_agents_trailing_lines_are_recorded_for_an_open_lane_with_commits; input: none
## Measurements
none: a test-only fix
## Why not caught
none: T-5681 changed the constant and the hand-written list in the test was not checked against it.
## Lessons
- a test that lists agents by hand goes stale when a constant changes; derive the list from the constant.
## Files touched
- plugin/tests/test_lane_land.py
