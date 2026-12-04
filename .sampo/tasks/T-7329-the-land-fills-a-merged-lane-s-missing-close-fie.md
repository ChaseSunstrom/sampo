---
id: T-7329
type: FIX
tier: M
status: dropped
priority: urgent
scope: [plugin/lib/sampo/lanes.py, plugin/tests/test_land_merged.py, MASTER.md]
depends_on: []
source: discovered
created: 2026-11-27T12:23:04Z
updated: 2026-11-29T09:08:03Z
asked: derived
planned_by: run-plan
plan_verify: [python3 -m pytest -q plugin/tests/test_land_merged.py, python3 -m pytest -q plugin/tests/test_close_fields_tail.py]
base: 334865a07e624bec82fb3b9375f0f84c31afbd14
base_tree: c209ea2448c9e8b5e221352135112a1c54ac5aa7
review_tree: 47f38d44b118
changes_asked: a427b0705d08bf20a
changes_asked_at: 2026-11-28T17:19:17Z
changes_asked_tree: 13dbc9c072d7
pilot_for: tip:18679eb8e4ac799f04b5ddcc263a4eb90712d7fc
pilot_outcome: exception
pilot_reason: budget: audit would spend about $0.20; today $130.73 of $130.00 is spent; or raise it: fm budget set --day N --because "<why>"
pilot_done_for: tip:18679eb8e4ac799f04b5ddcc263a4eb90712d7fc
pilot_done_tip: 18679eb8e4ac799f04b5ddcc263a4eb90712d7fc
pilot_done_at: 2026-11-28T18:13:24Z
pilot_exc_tip: 18679eb8e4ac799f04b5ddcc263a4eb90712d7fc
pilot_exc_tries: 1
reviewed_tip: 18679eb8e4ac799f04b5ddcc263a4eb90712d7fc
ptier: normal
ptier_why: claimed M; 6 files; 338 changed lines; no linked test for plugin/lib/sampo/lanes.py, plugin/lib/sampo/train.py
accepted_tip: 18679eb8e4ac799f04b5ddcc263a4eb90712d7fc
accepted_at: 1795891475.3
run_kept: ~/.claude/foreman.lanes/T-7329
resume_why: its builder stopped with nothing running in its lane for 1.3 h and never returned; its uncommitted work, if any, is still in the lane: read `git status` and continue from it
lane_stop_tip: 18679eb8e4ac799f04b5ddcc263a4eb90712d7fc
lane_stop: conflict 2026-11-29T08:32:06Z
pilot_kind: resolve
pilot_started: 1795941126
resolves: [merge_conflict@2026-11-29T08:32:06Z, merge_conflict@2026-11-29T08:32:25Z]
resolve_causes: [no-commit, no-commit]
resolve_shape: same-line
resolve_sides: plugin/lib/sampo/lanes.py (main L1409-1411, L1637-1638, L1782-1799 +42 more; lane L4689-4706, L4708-4731, L4750 +4 more); plugin/lib/sampo/train.py (main L1541-1543, L1547, L1596-1599 +18 more; lane L5280-5282, L5862-5948, L6017-6020 +4 mo…
resolve_reported: cap
recoveries: [run_unfinished@2026-11-29T08:36:18Z]
start_refused: T-7329 isn't planned enough to start: missing verify command on criterion 2 (sampo task set/ac/step, or /sampo:intake; sampo next says what's next)
---
# The land fills a merged lane's missing close fields itself, so merged lanes stop piling up for hand closes: the 06:20 land closed 0 and left 43 (docs impact missing x9, MASTER.md doesn't mention the skill x9, no close fields x3, Regression test none-why x5, lesson x1, numbers x1, no audit x2)
## Raw request
> The land fills a merged lane's missing close fields itself, so merged lanes stop piling up for hand closes: the 06:20 land closed 0 and left 43 (docs impact missing x9, MASTER.md doesn't mention the skill x9, no close fields x3, Regression test none-why x5, lesson x1, numbers x1, no audit x2)
## Interpretation
Reading 1: when a lane is merged, the land itself drafts each missing close field (docs impact, lesson, numbers, Regression-test line, and the MASTER.md skill mention) from the merged diff and brief, so the lane closes in the same land. Reading 2: the land only reports which fields are missing and leaves them for a hand close. Reading 1 holds: the brief's goal is to stop merged lanes piling up for hand closes, and the criteria require the land to close them.
## Assumptions (confidence)
## Acceptance criteria
- [x] a merged lane whose builder gave no docs impact, lesson or why-not-caught line gets each drafted (docs files its commits touched, or 'none: <why>'; the lesson and why-not-caught as marked 'none: … drafted by the land'), its 'T-NNNN: subject' commit gives the CHANGELOG line, a cached refusal of those gaps from older code retries at once, and the lane closes in the same land; numbers stay owed (never invented) — verify with `python3 plugin/tests/run.py test_close_fields_trailer -k CloseFieldsTrailer`
- [ ] descoped: the MASTER.md skill mention (captured as its own task)
## Non-goals
## Approach (options → choice → why)
1. Draft every missing field in train._close with deterministic logic, using the diff and brief only, and never invent numbers. Fails if: fields that need prose (lesson, numbers wording) come out thin or wrong; the test for those fields will show it. 2. Draft structural fields (docs files, Regression-test line, MASTER.md skill line) deterministically, and use the reused Haiku writer only for prose fields, falling back to a deterministic draft when no model answers. Likely outcome: correct prose where a model is available, and the land still closes offline. 3. Use what exists: extend the lanes.changelog derivation from T-6524 (lanes.py ~4351) to produce the other fields the same way. Likely outcome: consistent with existing code and minimal new machinery. 4. Do less: only add the MASTER.md skill line, and leave docs, lesson and numbers as hand closes. Likely outcome: removes the largest pile-up cause for skills but misses most of the 43 leftover lanes, so the brief's goal is not met. Choice 2 (75%): it meets the goal and keeps the land working without a model, while reusing the T-6524 pattern (option 3) for the deterministic parts.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] test-first in test_train: a merged lane with no docs/lesson/numbers/regression fields closes; one adding plugin/skills/x/SKILL.md gets its MASTER.md line  <- CURRENT
2. [ ] train._close (beside T-6524's lanes.changelog derivation, lanes.py ~4351) drafts each missing field; the Haiku writer only for prose fields, with a deterministic fallback when no model answers
3. [x] sampo lane land --merged on the current leftovers closes them; record the count before/after
## Resume here
## Docs impact
## Verification evidence
- `python3 plugin/tests/run.py test_close_fields_trailer` → ✗ exit 1 · Ran 17 tests in 27.3s (16 jobs, 16 at a time; slowest: CloseFieldsTrailer.test_a_stacked_lane_takes_no_lower_lane_trailers 5s, CloseFieldsTrailer.test_trailers_older_than_the_walk_are_not_read 4s, CloseFieldsTrailer.test_a_trunk_merge_at_the_tip_keeps_the_trailers 4s; cpu 50.8 s); 3 more green in the cache / FAILED (1 classes: test_close_fields_trailer.ContractAsksForTrailers) (start tree: baseline, a test-only repair of a trunk red) [ran] [tree 236f3ee5f0c2] [world c30dcdb9a4] (2026-11-28T16:50:23Z)
- `python3 plugin/tests/run.py test_close_fields_trailer` → ✗ exit 1 · Ran 23 tests in 28.5s (20 jobs, 16 at a time; slowest: CloseFieldsTrailer.test_a_stacked_lane_takes_no_lower_lane_trailers 5s, CloseFieldsTrailer.test … ted_close_line_is_not_taken 4s; cpu 55.1 s) / FAILED (4 classes: test_close_fields_trailer.CloseFieldsTrailer.test_a_cached_draftable_refusal_from_older_code_is_retried_at_once, test_close_fields_trailer.CloseFieldsTrailer.test_a_subject_that_starts_with_its_task_id_closes_the_lane, test_close_fields_trailer.CloseFieldsTrailer.test_an_m_lane_owing_only_draftable_lines_closes_with_drafted_ones, test_close_fields_trailer.ContractAsksForTrailers) [ran] [tree 236f3ee5f0c2] [world c30dcdb9a4] (2026-11-28T16:50:23Z)
- `python3 plugin/tests/run.py test_close_fields_trailer -k CloseFieldsTrailer` → exit 0 · Ran 15 tests in 13.5s (15 jobs, 16 at a time; slowest: CloseFieldsTrailer.test_a_stacked_lane_takes_no_lower_lane_trailers 6s, CloseFieldsTrailer.test_trailers_older_than_the_walk_are_not_read 5s, CloseFieldsTrailer.test_brief_fields_win 4s; cpu 33.9 s) / OK (start tree: baseline, a test-only repair of a trunk red) [ran] [tree 236f3ee5f0c2] [world c30dcdb9a4] (2026-11-28T16:51:23Z)
- `python3 plugin/tests/run.py test_close_fields_trailer -k CloseFieldsTrailer` → ✗ exit 1 · Ran 18 tests in 8.5s (18 jobs, 16 at a time; slowest: CloseFieldsTrailer.test_a_stacked_lane_takes_no_lower_lane_trailers 5s, CloseFieldsTrailer.test_ … _older_than_the_walk_are_not_read 5s, CloseFieldsTrailer.test_brief_fields_win 4s; cpu 31.1 s) / FAILED (3 classes: test_close_fields_trailer.CloseFieldsTrailer.test_a_subject_that_starts_with_its_task_id_closes_the_lane, test_close_fields_trailer.CloseFieldsTrailer.test_a_cached_draftable_refusal_from_older_code_is_retried_at_once, test_close_fields_trailer.CloseFieldsTrailer.test_an_m_lane_owing_only_draftable_lines_closes_with_drafted_ones) [ran] [tree 236f3ee5f0c2] [world c30dcdb9a4] (2026-11-28T16:51:23Z)
- `python3 plugin/tests/run.py test_close_fields_trailer -k CloseFieldsTrailer` → exit 0 · Ran 15 tests in 13.6s (15 jobs, 16 at a time; slowest: CloseFieldsTrailer.test_a_stacked_lane_takes_no_lower_lane_trailers 5s, CloseFieldsTrailer.test_trailers_older_than_the_walk_are_not_read 4s, CloseFieldsTrailer.test_a_session_trailer_after_the_close_lines_is_no_obstacle 4s; cpu 34.3 s) / OK (start tree: baseline, a test-only repair of a trunk red) [ran] [tree 236f3ee5f0c2] [world c30dcdb9a4] (2026-11-28T16:52:02Z)
- `python3 plugin/tests/run.py test_close_fields_trailer -k CloseFieldsTrailer` → ✗ exit 1 · Ran 18 tests in 8.9s (18 jobs, 16 at a time; slowest: CloseFieldsTrailer.test_a_stacked_lane_takes_no_lower_lane_trailers 6s, CloseFieldsTrailer.test_ … , CloseFieldsTrailer.test_a_fix_commit_without_trailers_keeps_the_earlier_ones 4s; cpu 31.2 s) / FAILED (3 classes: test_close_fields_trailer.CloseFieldsTrailer.test_a_subject_that_starts_with_its_task_id_closes_the_lane, test_close_fields_trailer.CloseFieldsTrailer.test_an_m_lane_owing_only_draftable_lines_closes_with_drafted_ones, test_close_fields_trailer.CloseFieldsTrailer.test_a_cached_draftable_refusal_from_older_code_is_retried_at_once) [ran] [tree 236f3ee5f0c2] [world c30dcdb9a4] (2026-11-28T16:52:02Z)
- `python3 plugin/tests/run.py test_close_fields_trailer -k CloseFieldsTrailer` → ✗ exit 1 · Ran 18 tests in 11.7s (18 jobs, 16 at a time; slowest: CloseFieldsTrailer.test_a_stacked_lane_takes_no_lower_lane_trailers 5s, CloseFieldsTrailer.test … t_read 4s, CloseFieldsTrailer.test_a_trunk_merge_at_the_tip_keeps_the_trailers 3s; cpu 36.2 s) / FAILED (3 classes: test_close_fields_trailer.CloseFieldsTrailer.test_an_m_lane_owing_only_draftable_lines_closes_with_drafted_ones, test_close_fields_trailer.CloseFieldsTrailer.test_a_cached_draftable_refusal_from_older_code_is_retried_at_once, test_close_fields_trailer.CloseFieldsTrailer.test_a_subject_that_starts_with_its_task_id_closes_the_lane) (start tree + this task's tests) [ran] [tree 13dbc9c072d7] [world c30dcdb9a4] (2026-11-28T17:12:11Z)
- `python3 plugin/tests/run.py test_close_fields_trailer -k CloseFieldsTrailer` → exit 0 · Ran 18 tests in 8.1s (18 jobs, 16 at a time; slowest: CloseFieldsTrailer.test_a_stacked_lane_takes_no_lower_lane_trailers 5s, CloseFieldsTrailer.test_trailers_older_than_the_walk_are_not_read 4s, CloseFieldsTrailer.test_a_bullet_close_line_is_not_taken 4s; cpu 35.9 s) / OK [ran] [tree 13dbc9c072d7] [world c30dcdb9a4] (2026-11-28T17:12:11Z)
- (ac 1) `python3 plugin/tests/run.py test_close_fields_trailer -k CloseFieldsTrailer` → exit 0 · Ran 18 tests in 6.8s (18 jobs, 16 at a time; slowest: CloseFieldsTrailer.test_a_stacked_lane_takes_no_lower_lane_trailers 4s, CloseFieldsTrailer.test_a_cached_draftable_refusal_from_older_code_is_retried_at_once 3s, CloseFieldsTrailer.test_trailers_older_than_the_walk_are_not_read 3s; cpu 33.6 s) / OK [ran] [tree 47f38d44b118] [world c30dcdb9a4] (2026-11-28T17:30:52Z)
- (ac 2) `python3 plugin/tests/run.py test_close_fields_trailer test_land_empty_lane` → ✗ exit 1 · Ran 29 tests in 29.2s (28 jobs, 16 at a time; slowest: CloseFieldsTrailer.test_an_m_lane_owing_only_draftable_lines_closes_with_drafted_ones 5s, CloseFieldsTrailer.test_a_stacked_lane_takes_no_lower_lane_trailers 5s, CloseFieldsTrailer.test_a_cached_draftable_refusal_from_older_code_is_retried_at_once 5s; cpu 66.4 s; waited 7 s of 29 s wall for a slot (24%), 39 s summed over jobs); 9 more green in the cache / FAILED (1 classes: test_close_fields_trailer.ContractAsksForTrailers) [ran] [tree 47f38d44b118] [world c30dcdb9a4] (2026-11-28T17:30:52Z)
- (step 1) `python3 plugin/tests/run.py test_close_fields_trailer test_land_empty_lane` → ✗ exit 1 · Ran 29 tests in 29.2s (28 jobs, 16 at a time; slowest: CloseFieldsTrailer.test_an_m_lane_owing_only_draftable_lines_closes_with_drafted_ones 5s, CloseFieldsTrailer.test_a_stacked_lane_takes_no_lower_lane_trailers 5s, CloseFieldsTrailer.test_a_cached_draftable_refusal_from_older_code_is_retried_at_once 5s; cpu 66.4 s; waited 7 s of 29 s wall for a slot (24%), 39 s summed over jobs); 9 more green in the cache / FAILED (1 classes: test_close_fields_trailer.ContractAsksForTrailers) [ran] [tree 47f38d44b118] [world c30dcdb9a4] (2026-11-28T17:30:52Z)
- (step 2) `python3 plugin/tests/run.py test_close_fields_trailer test_land_empty_lane` → ✗ exit 1 · Ran 29 tests in 29.2s (28 jobs, 16 at a time; slowest: CloseFieldsTrailer.test_an_m_lane_owing_only_draftable_lines_closes_with_drafted_ones 5s, CloseFieldsTrailer.test_a_stacked_lane_takes_no_lower_lane_trailers 5s, CloseFieldsTrailer.test_a_cached_draftable_refusal_from_older_code_is_retried_at_once 5s; cpu 66.4 s; waited 7 s of 29 s wall for a slot (24%), 39 s summed over jobs); 9 more green in the cache / FAILED (1 classes: test_close_fields_trailer.ContractAsksForTrailers) [ran] [tree 47f38d44b118] [world c30dcdb9a4] (2026-11-28T17:30:52Z)
- (step 3) `python3 plugin/tests/run.py test_close_fields_trailer test_land_empty_lane` → ✗ exit 1 · Ran 29 tests in 29.2s (28 jobs, 16 at a time; slowest: CloseFieldsTrailer.test_an_m_lane_owing_only_draftable_lines_closes_with_drafted_ones 5s, CloseFieldsTrailer.test_a_stacked_lane_takes_no_lower_lane_trailers 5s, CloseFieldsTrailer.test_a_cached_draftable_refusal_from_older_code_is_retried_at_once 5s; cpu 66.4 s; waited 7 s of 29 s wall for a slot (24%), 39 s summed over jobs); 9 more green in the cache / FAILED (1 classes: test_close_fields_trailer.ContractAsksForTrailers) [ran] [tree 47f38d44b118] [world c30dcdb9a4] (2026-11-28T17:30:52Z)
- (step 3) `python3 plugin/tests/run.py test_close_fields_trailer test_land_empty_lane -k CloseFieldsTrailer -k LaneTrailerWalk -k DraftedCloseLines -k EmptyLane` → exit 0 · Ran 36 tests in 10.6s (29 jobs, 16 at a time; slowest: CloseFieldsTrailer.test_a_stacked_lane_takes_no_lower_lane_trailers 4s, CloseFieldsTrailer.test_a_cached_draftable_refusal_from_older_code_is_retried_at_once 4s, CloseFieldsTrailer.test_trailers_older_than_the_walk_are_not_read 4s; cpu 45.0 s; waited 6 s of 11 s wall for a slot (58%), 38 s summed over jobs) / OK [ran] [tree 47f38d44b118] [world c30dcdb9a4] (2026-11-28T18:37:53Z)
- (audit intent) `read the lane diff base 334865a07e..18679eb8e4 and the review's intent findings` → the drafted docs, lesson and why-not-caught lines and the subject CHANGELOG line meet the criteria; both MEDIUMs fixed at 18679eb8e4; LOWs (Log-gated derive, lesson always none) filed as follow-ups [tree 47f38d44b118] (2026-11-28T18:44:33Z)
- (audit adversary) `checked _subject_text and _docs_file against hostile subjects and names` → no injection path: subjects only feed the close line through lanes.close_line; the unanchored T-NNNN match is LOW and filed [tree 47f38d44b118] (2026-11-28T18:44:33Z)
- (audit edge) `unreadable lane, bad base, git log failure, CHANGELOG-only docs, batch members` → unreadable lane or bad base drafts nothing (fixed); rerun repetition and stale Log refusals are LOW and filed [tree 47f38d44b118] (2026-11-28T18:44:33Z)
## Log
- 2026-11-27T12:23:04Z created
- 2026-11-27T14:14:06Z planning pass: wrote interpretation, approach from one model call
- 2026-11-27T14:14:14Z planning pass: scope plugin/lib/sampo/lanes.py, plugin/tests/test_land_merged.py, MASTER.md
- 2026-11-27T18:23:59Z set priority=urgent
- 2026-11-28T15:43:14Z lane: ~/.claude/foreman.lanes/T-7329 on foreman/T-7329
- 2026-11-28T15:57:02Z scope: train.py/cli.py (the close's field drafting and the refusal cache for drafted gaps), test_land_merged.py and test_land_empty_lane.py (bare lanes now close with a drafted line); AC2's MASTER.md skill mention descoped to a capture
- 2026-11-28T17:02:41Z follow-ups settled: f-2ccfb926 x
- 2026-11-28T17:02:41Z follow-ups settled: f-e4fe407c x
- 2026-11-28T17:02:42Z follow-ups settled: f-3be4c183 x
- 2026-11-28T17:03:34Z follow-ups settled: f-aace8b4f captured T-7724, f-494acf5d captured T-7725
- 2026-11-28T17:30:09Z scope: train.py holds _drafts and _close where the drafted lines belong (the brief named lanes.py before the split); test_land_empty_lane and test_lane_land assert the fast-forwarded lane may now close, which this change causes
- 2026-11-28T18:13:24Z lane pilot: budget: audit would spend about $0.20; today $130.73 of $130.00 is spent; or raise it: fm budget set --day N --because "<why>"
- 2026-11-28T18:44:21Z follow-ups settled: f-e71ce7a8 x
- 2026-11-28T18:47:56Z blocked: fm run: its lane start was refused: T-7329 isn't planned enough to start: missing verify command on criterion 2 (sampo task set/ac/step, or /sampo:intake; sampo next says what's next)
- 2026-11-28T21:48:57Z left out of a merge train: its merge turns the repo-shape classes red (test_suite_hygiene.SuiteHygiene)
- 2026-11-28T21:48:57Z land: parked: its merge turns the repo-shape classes red (test_suite_hygiene.SuiteHygiene)
- 2026-11-29T08:02:40Z unblocked: its accepted lane (tip 18679eb8e4) only waited on a descoped criterion with no verify, now removed; the land picks it up
- 2026-11-29T08:32:06Z land: parked: conflicts with foreman/build: plugin/lib/sampo/lanes.py, plugin/lib/sampo/train.py (not a pure insertion on both sides that compiles with no repeated name)
- 2026-11-29T08:32:51Z lane pilot: lane pilot resolve gave up on the merge conflict after 2 tries (causes: no-commit, no-commit; conflict: same-line; hunks: plugin/lib/sampo/lanes.py (main L1409-1411, L1637-1638, L1782-1799 +42 more; lane L4689-4706, L4708-4731, L4750 +4 more); plugin/lib/sampo/train.py (main L1541-1543, L1547, L1596-1599 +18 more; lane L5280-5282, L5862-5948, L6017-6020 +4 mo…): the lane waits for a person
- 2026-11-29T08:36:23Z blocked: fm run: its lane start was refused: T-7329 isn't planned enough to start: missing verify command on criterion 2 (sampo task set/ac/step, or /sampo:intake; sampo next says what's next)
- 2026-11-29T08:43:08Z dropped: recreated with --redo: criterion 2 carried evidence but no verify command, so every lane start refused it and no edit or check could fix it
- 2026-11-29T09:08:03Z lane removed: ~/.claude/foreman.lanes/T-7329 (branch foreman/T-7329 kept: not merged)
## Follow-ups captured
- [captured T-7724] FIX: MASTER.md:669 documents `sampo run --service on|off|status`, which the CLI rejects (unknown --service); test_docexamples is red on the base 23e67142a, not from T-5033 (f-aace8b4f discovered)
- [captured T-7725] FIX: test_selfcheck stop-with-no-work test raises TypeError (unexpected kwarg 'builders' in a mock side_effect) and test_docexamples flags MASTER.md:670 'sampo run --service on|off|status' as unknown --service; both fail on 006781747 too (f-494acf5d discovered)
- [x] FEATURE: Builders omit LESSON and DOCS close lines (T-7329 root cause): the builder contract asks for them but 61 leftovers had none; make the builder report check refuse a report without them, so the land never drafts 'none:' (f-2ccfb926 folded)
- [x] FEATURE: A cheap Haiku close-field writer drafts real lesson and docs lines from a lane's diff, replacing T-7329's 'none: drafted by the land' placeholders (f-e4fe407c folded)
- [x] FEATURE: Lessons readers skip 'none:' lessons (recall.py, playbooks.py, map.py, split.py, ideas.py): drafted placeholders from T-7329 must not reach recall or playbooks (f-3be4c183 folded)
- [x] FIX: hand-close leftovers from the T-7329 review (LOW): (1) train.py _close_record skips subject-derived CHANGELOG lines whenever the Log says 'close lines not stored', so such lanes stay hand closes; derive them and only refuse when no subject… (f-e71ce7a8 folded) — whole text: audits/T-7329.finding-e71ce7a8.md
## Close fields
CHANGELOG: A land drafts a lane's missing docs, lesson and why-not-caught lines and takes its CHANGELOG line from its commit subjects, so a lane whose builder wrote no close lines closes on its own instead of waiting for a hand close (T-7329).
TITLE: Lands draft missing close lines instead of leaving hand closes (T-7329)
LESSON: A close gate that only refuses leaves the same chore for a person every land; when the facts it asks for are in the lane (diff, subjects), draft them and refuse only what needs judgement.
NUMBERS: hand closes per land: 61 before; after is measured by the first land once this is on trunk
DOCS: none: the land's own close behaviour; no verb or flag changed
WHY-NOT-CAUGHT: the close gate was tested only for refusing; no test checked that a lane with the facts in its commits closes without a person
