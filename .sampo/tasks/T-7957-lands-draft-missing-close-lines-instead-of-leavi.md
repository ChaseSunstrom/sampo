---
id: T-7957
type: FIX
tier: M
status: done
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-29T08:43:12Z
updated: 2026-11-29T13:18:30Z
asked: derived
base: 3ea8e668a4b208a014516fa9a3b7bd17ab5389e7
base_tree: 10c5d2fe80102371c5353ef21c16c28311a59475
builder_model: haiku
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-29T08:49:28Z
plan0_scope: []
builder_returned: 2026-11-29T09:07:36Z
returned_tip: 602572494e69c6ac78c0ea9011af01930cbb3be9
pilot_for: 2026-11-29T09:07:36Z
review_tree: c2e71b9fa3e7
deferred_to: T-7972
deferred_tree: c2e71b9fa3e7
reviewed_tip: 46ea8aef73fcb3e67904581a97d7a034dc5e57bf
ptier: normal
ptier_why: claimed M; no linked test for plugin/lib/sampo/lanes.py
accepted_tip: 46ea8aef73fcb3e67904581a97d7a034dc5e57bf
accepted_at: 1795943672.1
pilot_outcome: accepted
pilot_reason: 
pilot_done_for: 2026-11-29T09:07:36Z
pilot_done_tip: cbff2048652237ed358f3efd552bc3f572166310
pilot_done_at: 2026-11-29T09:14:33Z
lane_stop: merged 2026-11-29T10:12:37Z
verified: strong
---
# Lands draft missing close lines instead of leaving hand closes (redo of T-7329)
## Raw request
> Lands draft missing close lines instead of leaving hand closes (redo of T-7329)
## Interpretation
Reading 1: the land drafts a merged lane's missing docs, lesson and why-not-caught lines and takes its CHANGELOG line from its 'T-NNNN: subject' commits, so lanes with the facts in their commits close without a hand close (61 hand closes per land before). Reading 2: only builders should write those lines and the land should keep refusing. Reading 1 is chosen: the brief already asks builders and reports still arrive without them; the land refuses only what needs judgement. Redo of T-7329 (dropped only because its criterion 2 had evidence but no verify command); its lane commits 86af0e919d..18679eb8e4 are the work.
## Assumptions (confidence)
## Acceptance criteria
- [x] a merged lane whose builder gave no docs impact, lesson or why-not-caught line gets each drafted, its 'T-NNNN: subject' commit gives the CHANGELOG line, a cached refusal from older code retries at once, and the lane closes in the same land; numbers stay owed — verify with `python3 plugin/tests/run.py test_close_fields_trailer -k CloseFieldsTrailer`
- [x] the land's trailer and empty-lane tests stay green — verify with `python3 plugin/tests/run.py test_close_fields_trailer test_land_empty_lane`
## Non-goals
## Approach (options → choice → why)
1) keep hand closes: fails, the lead sleeps. 2) draft the deterministic fields in train's close from the lane's diff and subjects, Haiku writer only for prose with a deterministic fallback; gates still judge them. 3) template from trailers only: fails when commits carry none. Choice 2: reuses the close gates and keeps the hand close as fallback.
## Risks and rollback
## Execution prompt
## Steps
1. [x] Re-run both criteria on the redo lane (the T-7329 commits) and fix any red, test-first
2. [x] Write the builder report (CHANGELOG, TITLE, LESSON, NUMBERS, DOCS, WHY-NOT-CAUGHT lines as T-7329's)
## Resume here
<!-- auto -->
- 2026-11-29T09:05:05Z steps 2/2 done
- git: worktree-agent-a32e8befa4869e7ad; 0 uncommitted
- touched since last checkpoint: plugin/lib/sampo/train.py, plugin/lib/sampo/lanes.py, plugin/tests/test_close_fields_trailer.py, ANDON.md
## Docs impact
none: the land's own close behaviour; no verb or flag changed; the brief names the leases the builder drops, with no bookkeeping verb
## Verification evidence
- (ac 2) `python3 plugin/tests/run.py test_close_fields_trailer test_land_empty_lane` → ✗ exit 1 · Ran 29 tests in 113.2s (26 jobs, 16 at a time; slowest: CloseFieldsTrailer.test_a_stacked_lane_takes_no_lower_lane_trailers 4s, CloseFieldsTrailer.test_trailers_older_than_the_walk_are_not_read 3s, CloseFieldsTrailer.test_a_close_line_inside_a_fence_is_not_taken 3s; cpu 59.5 s; waited 91 s of 113 s wall for a slot (80%), 437 s summed over jobs) / FAILED (2 classes: test_land_empty_lane.EmptyLane.test_a_lane_fast_forwarded_in_is_landed_not_empty_by_its_commit_naming_the_task, test_close_fields_trailer.ContractAsksForTrailers) [ran] [world c30dcdb9a4] (2026-11-29T08:48:17Z)
- (ac 1) `python3 plugin/tests/run.py test_close_fields_trailer -k CloseFieldsTrailer` → exit 0 · Ran 18 tests in 32.7s (18 jobs, 16 at a time; slowest: CloseFieldsTrailer.test_a_stacked_lane_takes_no_lower_lane_trailers 14s, CloseFieldsTrailer.test_close_reads_lane_trailers 6s, CloseFieldsTrailer.test_a_trailer_of_instructions_is_dropped_and_the_walk_stops_there 5s; cpu 40.3 s; waited 20 s of 33 s wall for a slot (61%), 252 s summed over jobs) / OK [ran] [tree 7eec3d0acb59] [world c30dcdb9a4] (2026-11-29T08:50:37Z)
- (step 1) `python3 plugin/tests/run.py test_close_fields_trailer -k CloseFieldsTrailer` → exit 0 · Ran 18 tests in 32.7s (18 jobs, 16 at a time; slowest: CloseFieldsTrailer.test_a_stacked_lane_takes_no_lower_lane_trailers 14s, CloseFieldsTrailer.test_close_reads_lane_trailers 6s, CloseFieldsTrailer.test_a_trailer_of_instructions_is_dropped_and_the_walk_stops_there 5s; cpu 40.3 s; waited 20 s of 33 s wall for a slot (61%), 252 s summed over jobs) / OK [ran] [tree 7eec3d0acb59] [world c30dcdb9a4] (2026-11-29T08:50:37Z)
- (ac 2) `python3 plugin/tests/run.py test_close_fields_trailer test_land_empty_lane` → ✗ exit 1 · Ran 38 tests in 134.2s (30 jobs, 16 at a time; slowest: CloseFieldsTrailer.test_a_session_trailer_after_the_close_lines_is_no_obstacle 4s, CloseFieldsTrailer.test_an_m_lane_owing_only_draftable_lines_closes_with_drafted_ones 4s, CloseFieldsTrailer.test_a_stacked_lane_takes_no_lower_lane_trailers 4s; cpu 68.6 s; waited 111 s of 134 s wall for a slot (83%), 606 s summed over jobs) / FAILED (1 classes: test_close_fields_trailer.ContractAsksForTrailers) [ran] [tree 7eec3d0acb59] [world c30dcdb9a4] (2026-11-29T08:52:54Z)
- (ac 2) `python3 plugin/tests/run.py test_close_fields_trailer test_land_empty_lane` → exit 0 · Ran 29 tests in 60.2s (28 jobs, 16 at a time; slowest: CloseFieldsTrailer.test_a_stacked_lane_takes_no_lower_lane_trailers 5s, CloseFieldsTrailer.test_a_cached_draftable_refusal_from_older_code_is_retried_at_once 4s, CloseFieldsTrailer.test_an_m_lane_owing_only_draftable_lines_closes_with_drafted_ones 4s; cpu 66.6 s; waited 39 s of 60 s wall for a slot (64%), 344 s summed over jobs); 9 more green in the cache / OK [ran] [tree 4a06a7be542a] [world c30dcdb9a4] (2026-11-29T08:54:33Z)
- (step 2) `python3 plugin/tests/run.py test_close_fields_trailer test_land_empty_lane` → exit 0 · Ran 29 tests in 60.2s (28 jobs, 16 at a time; slowest: CloseFieldsTrailer.test_a_stacked_lane_takes_no_lower_lane_trailers 5s, CloseFieldsTrailer.test_a_cached_draftable_refusal_from_older_code_is_retried_at_once 4s, CloseFieldsTrailer.test_an_m_lane_owing_only_draftable_lines_closes_with_drafted_ones 4s; cpu 66.6 s; waited 39 s of 60 s wall for a slot (64%), 344 s summed over jobs); 9 more green in the cache / OK [ran] [tree 4a06a7be542a] [world c30dcdb9a4] (2026-11-29T08:54:33Z)
- (ac 1) `python3 plugin/tests/run.py test_close_fields_trailer -k CloseFieldsTrailer` → exit 0 · Ran 19 tests in 21.9s (19 jobs, 16 at a time; slowest: CloseFieldsTrailer.test_a_stacked_lane_takes_no_lower_lane_trailers 5s, CloseFieldsTrailer.test_a_cached_draftable_refusal_from_older_code_is_retried_at_once 5s, CloseFieldsTrailer.test_an_m_lane_owing_only_draftable_lines_closes_with_drafted_ones 5s; cpu 35.1 s; waited 18 s of 22 s wall for a slot (82%), 184 s summed over jobs) / OK [ran] [tree 7ff542861677] [world c30dcdb9a4] (2026-11-29T08:55:24Z)
- (ac 2) `python3 plugin/tests/run.py test_close_fields_trailer test_land_empty_lane` → exit 0 · Ran 39 tests in 73.6s (31 jobs, 16 at a time; slowest: CloseFieldsTrailer.test_a_stacked_lane_takes_no_lower_lane_trailers 11s, CloseFieldsTrailer.test_trailers_older_than_the_walk_are_not_read 10s, CloseFieldsTrailer.test_a_newer_trailer_commit_replaces_the_earlier_one 9s; cpu 71.8 s; waited 44 s of 74 s wall for a slot (59%), 374 s summed over jobs) / OK [ran] [tree 617f2fa857bf] [world c30dcdb9a4] (2026-11-29T08:57:53Z)
- (ac 1) `python3 plugin/tests/run.py test_close_fields_trailer -k CloseFieldsTrailer` → exit 0 · Ran 19 tests in 22.4s (19 jobs, 16 at a time; slowest: CloseFieldsTrailer.test_a_cached_draftable_refusal_from_older_code_is_retried_at_once 4s, CloseFieldsTrailer.test_trailers_older_than_the_walk_are_not_read 4s, CloseFieldsTrailer.test_an_m_lane_owing_only_draftable_lines_closes_with_drafted_ones 4s; cpu 34.6 s; waited 18 s of 22 s wall for a slot (82%), 165 s summed over jobs) / OK [ran] [tree 617f2fa857bf] [world c30dcdb9a4] (2026-11-29T09:06:03Z)
- (ac 2) `python3 plugin/tests/run.py test_close_fields_trailer test_land_empty_lane` → exit 0 · Ran 28 tests in 42.9s (28 jobs, 16 at a time; slowest: CloseFieldsTrailer.test_a_cached_draftable_refusal_from_older_code_is_retried_at_once 4s, CloseFieldsTrailer.test_a_stacked_lane_takes_no_lower_lane_trailers 4s, CloseFieldsTrailer.test_an_m_lane_owing_only_draftable_lines_closes_with_drafted_ones 3s; cpu 66.5 s; waited 21 s of 43 s wall for a slot (50%), 173 s summed over jobs); 11 more green in the cache / OK [ran] [tree 617f2fa857bf] [world c30dcdb9a4] (2026-11-29T09:06:47Z)
- (ac 1) `python3 plugin/tests/run.py test_close_fields_trailer -k CloseFieldsTrailer` → exit 0 · Ran 19 tests in 28.3s (19 jobs, 16 at a time; slowest: CloseFieldsTrailer.test_a_stacked_lane_takes_no_lower_lane_trailers 7s, CloseFieldsTrailer.test_a_quoted_close_line_is_not_taken 5s, CloseFieldsTrailer.test_a_fix_commit_without_trailers_keeps_the_earlier_ones 5s; cpu 35.4 s; waited 20 s of 28 s wall for a slot (71%), 192 s summed over jobs) / OK [ran] [tree 617f2fa857bf6ca9f3e2181846fbd5d96eb465bc] [world c30dcdb9a4] (2026-11-29T09:08:22Z)
- (ac 2) `python3 plugin/tests/run.py test_close_fields_trailer test_land_empty_lane` → exit 0 · Ran 0 tests in 14.3s (0 jobs, 16 at a time; slowest: ; cpu 12.6 s); 39 more green in the cache / OK [ran] [tree 617f2fa857bf6ca9f3e2181846fbd5d96eb465bc] [world c30dcdb9a4] (2026-11-29T09:08:22Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 617f2fa857bf] (2026-11-29T09:10:31Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree c2e71b9fa3e7] (2026-11-29T09:14:25Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree c2e71b9fa3e7] (2026-11-29T09:14:25Z)
- (audit edge) `fm audit run (findings deferred to T-7972)` → ok [tree c2e71b9fa3e7] (2026-11-29T09:14:25Z)
- (ac 1) `python3 plugin/tests/run.py test_close_fields_trailer -k CloseFieldsTrailer` → exit 0 · Ran 19 tests in 13.6s (19 jobs, 16 at a time; slowest: CloseFieldsTrailer.test_a_stacked_lane_takes_no_lower_lane_trailers 4s, CloseFieldsTrailer.test_a_cached_draftable_refusal_from_older_code_is_retried_at_once 3s, CloseFieldsTrailer.test_an_m_lane_owing_only_draftable_lines_closes_with_drafted_ones 3s; cpu 36.4 s; waited 10 s of 14 s wall for a slot (70%), 103 s summed over jobs) / OK [ran] [tree f9d71fd9cfe7] [world c30dcdb9a4] (2026-11-29T10:14:54Z)
- (ac 2) `python3 plugin/tests/run.py test_close_fields_trailer test_land_empty_lane` → ✗ exit 1 · Ran 35 tests in 33.4s (29 jobs, 16 at a time; slowest: CloseFieldsTrailer.test_a_stacked_lane_takes_no_lower_lane_trailers 4s, CloseFieldsTrailer.test_a_cached_draftable_refusal_from_older_code_is_retried_at_once 3s, CloseFieldsTrailer.test_an_m_lane_owing_only_draftable_lines_closes_with_drafted_ones 3s; cpu 68.8 s; waited 12 s of 33 s wall for a slot (35%), 114 s summed over jobs); 5 more green in the cache / FAILED (1 classes: test_close_fields_trailer.DraftedCloseLines) [ran] [tree f9d71fd9cfe7] [world c30dcdb9a4] (2026-11-29T10:14:54Z)
- (ac 2) `python3 plugin/tests/run.py test_close_fields_trailer test_land_empty_lane` → exit 0 · Ran 28 tests in 49.0s (28 jobs, 16 at a time; slowest: CloseFieldsTrailer.test_a_stacked_lane_takes_no_lower_lane_trailers 5s, CloseFieldsTrailer.test_trailers_older_than_the_walk_are_not_read 5s, CloseFieldsTrailer.test_an_m_lane_owing_only_draftable_lines_closes_with_drafted_ones 5s; cpu 69.0 s; waited 20 s of 49 s wall for a slot (41%), 194 s summed over jobs); 14 more green in the cache / OK [ran] [tree c7e278fcd0b8] [world c30dcdb9a4] (2026-11-29T11:59:00Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 46ea8aef73)` → as recorded before the merge, after lane tip 46ea8aef73 [tree c7e278fcd0b8] (2026-11-29T11:59:00Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 46ea8aef73)` → as recorded before the merge, after lane tip 46ea8aef73 [tree c7e278fcd0b8] (2026-11-29T11:59:00Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 46ea8aef73)` → as recorded before the merge, after lane tip 46ea8aef73 [tree c7e278fcd0b8] (2026-11-29T11:59:00Z)
## Log
- 2026-11-29T08:43:12Z created
- 2026-11-29T08:43:12Z redo of T-7329: takes over its start point and edited files
- 2026-11-29T08:43:20Z set priority=urgent
- 2026-11-29T08:48:26Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-7957.builder.md
- 2026-11-29T08:49:28Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-a32e8befa4869e7ad: its start point is now this checkout's (was 334865a07); work done in the other is not in this diff
- 2026-11-29T08:49:28Z focused
- 2026-11-29T08:49:28Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-29T08:49:37Z focused
- 2026-11-29T09:07:37Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught, lenses
- 2026-11-29T10:12:37Z merged worktree-agent-a32e8befa4869e7ad in merge train
- 2026-11-29T10:14:54Z land: close refused: T-7957 not finished; failing (recorded):; ac 2: python3 plugin/tests/run.py test_close_fields_trailer test_land_empty_lane → ✗ exit 1 · Ran 35 tests in 33.4s (29 jobs, 16 at a time; slowest: CloseFieldsTrailer.test_a_stacked_lane_takes_no_lower_lane_trailers 4s, CloseFieldsTrailer.test_a_cached_draftable_refusal_from_older_code_is_retried_at_once 3s, CloseFieldsTrailer.test_an_m_lane_owing_only_d… @ 33eec307183a 46ea8aef73 29bd48b1bf6b
- 2026-11-29T11:59:14Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-29T11:59:18Z done
- 2026-11-29T11:59:18Z land: close commit pending
- 2026-11-29T13:18:28Z committed b7a3407036 (1 file)
- 2026-11-29T13:18:29Z land: close committed
- 2026-11-29T13:18:30Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a32e8befa4869e7ad
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-7908 [FIX M, planned, 4 steps] Every land leaves 10+ hand closes for missing --docs/--lesson/--why-not-caught (19 at…
- T-6524 [FEATURE M, done, 3 steps] The land writes its own close paperwork: a reused Haiku writer drafts the CHANGELOG line… — lesson: derive an automated paperwork field…
- T-6187 [FEATURE M, blocked, 2 steps] Hand closes are done by Sampo: a lane the land merged but could not close gets its missing parts filled without the lead (64 of the …
- decision 2026-11-29: [confidence: 3%] T-6745: a dropped lane's unmerged commits count as its own work when it is re-added, so a quiet redo reads 'waits on a merge'
- the similar finished task took 3 steps
## Close fields
CHANGELOG: A land drafts a lane's missing docs, lesson and why-not-caught lines and takes its CHANGELOG line from its commit subjects, and retries a cached refusal for only such lines at once on new code, so a lane whose builder wrote no close lines closes on its own instead of waiting for a hand close (T-7957).
TITLE: Lands draft missing close lines instead of leaving hand closes (T-7957)
LESSON: A close gate that only refuses leaves the same chore for a person every land; when the facts it asks for are in the lane (diff, subjects), draft them and refuse only what needs judgement.
NUMBERS: hand closes per land: 61 before; after is measured by the first land once this is on trunk
DOCS: none: the land's own close behaviour; no verb or flag changed; the brief names the leases the builder drops, with no bookkeeping verb
WHY-NOT-CAUGHT: the close gate was tested only for refusing; no test checked that a lane with the facts in its commits closes without a person, and the T-7957 tests pin the cached retry and the numbers-stay-owed rule
LENSES: cost: one extra `git log` per land with a docs gap, plus at most 2 retries at new code; error: a failed `git log` or an unreadable lane returns no draft, so the gap stays and the close refuses (fails closed); races: the docs list reads the lane's HEAD at close time, not the sha the close was given, and a tree that moves is refused by the close; test: test_an_m_lane_owing_only_draftable_lines_closes_with_drafted_ones fails without the change; input: the refused finish's output and git's file names, which go into argv as one `--docs=` element with no shell, and git-quoted names are dropped
## Measurements
hand closes per land: 61 before; after is measured by the first land once this is on trunk
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Why not caught
the close gate was tested only for refusing; no test checked that a lane with the facts in its commits closes without a person, and the T-7957 tests pin the cached retry and the numbers-stay-owed rule
## Lessons
- A close gate that only refuses leaves the same chore for a person every land; when the facts it asks for are in the lane (diff, subjects), draft them and refuse only what needs judgement.
## Files touched
- plugin/lib/sampo/lanes.py
- plugin/lib/sampo/train.py
- plugin/tests/test_close_fields_trailer.py
- ANDON.md
- plugin/tests/test_lane_land.py
