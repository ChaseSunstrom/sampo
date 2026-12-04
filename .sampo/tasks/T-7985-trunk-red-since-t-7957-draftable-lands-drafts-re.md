---
id: T-7985
type: FIX
tier: S
status: done
priority: urgent
scope: [plugin/lib/sampo/train.py, plugin/tests/test_close_fields_trailer.py]
depends_on: []
source: user
created: 2026-11-29T10:17:55Z
updated: 2026-11-29T10:53:53Z
asked: derived
builder_model: local
builder_local: jarvis
base: 5512f1aacd9893bfc6c568cca3fd18e8f61ff8a2
base_tree: b25f1d0add472a1cdd2e6bcabd7ed06454846704
predict_minutes: 18
predict_attempts: 1
plan0_at: 2026-11-29T10:21:58Z
plan0_scope: [plugin/lib/sampo/train.py, plugin/tests/test_close_fields_trailer.py]
builder_returned: 2026-11-29T10:23:40Z
returned_tip: a00e7491e478564fe163db8119408342db52a353
pilot_for: 2026-11-29T10:23:40Z
reviewed_tip: a00e7491e478564fe163db8119408342db52a353
ptier: small
ptier_why: claimed S
review_tree: a6a1bd398629
accepted_tip: a00e7491e478564fe163db8119408342db52a353
accepted_at: 1795947903.7
pilot_outcome: accepted
pilot_reason: 
pilot_done_for: 2026-11-29T10:23:40Z
pilot_done_tip: 22b4c49e356f1e22910a5b458da72177dcfcd33b
pilot_done_at: 2026-11-29T10:25:04Z
lane_stop: merged 2026-11-29T10:52:24Z
verified: strong
---
# Trunk red since T-7957: _draftable/_lands_drafts refuse a numbered gap ('1. docs impact missing…'), test_close_fields_trailer.DraftedCloseLines fails
## Raw request
> Trunk red since T-7957: _draftable/_lands_drafts refuse a numbered gap ('1. docs impact missing…'), test_close_fields_trailer.DraftedCloseLines fails
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] test_close_fields_trailer and test_land_empty_lane pass — verify with `python3 plugin/tests/run.py test_close_fields_trailer test_land_empty_lane`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] red: run test_close_fields_trailer on the start tree (DraftedCloseLines fails: _lands_drafts('1. docs impact missing: …') is False)
2. [x] fix: _draftable and _lands_drafts strip a leading list number ('1. ') before matching, so a gap from the close's numbered refusal text and one from _close_gaps both count; the docs check reads the stripped gap
## Resume here
## Docs impact
none: not stated by the builder
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_close_fields_trailer test_land_empty_lane` → ✗ exit 1 · Ran 7 tests in 18.2s (1 jobs, 16 at a time; slowest: DraftedCloseLines 0s; cpu 17.2 s); 33 more green in the cache / FAILED (1 classes: test_close_fields_trailer.DraftedCloseLines) [ran] [world c30dcdb9a4] (2026-11-29T10:18:19Z)
- (ac 1) `python3 plugin/tests/run.py test_close_fields_trailer test_land_empty_lane` → exit 0 · Ran 28 tests in 26.8s (28 jobs, 16 at a time; slowest: CloseFieldsTrailer.test_a_stacked_lane_takes_no_lower_lane_trailers 5s, CloseFieldsTrailer.test_trailers_older_than_the_walk_are_not_read 4s, CloseFieldsTrailer.test_a_cached_draftable_refusal_from_older_code_is_retried_at_once 4s; cpu 65.0 s; waited 7 s of 27 s wall for a slot (26%), 48 s summed over jobs); 12 more green in the cache / OK [ran] [tree a6a1bd398629c29918280df3a6330d0968dd4336] [world c30dcdb9a4] (2026-11-29T10:24:09Z)
- (audit edge) `read the diff: _gap_text strips one leading list number after squeezing whitespace; _draftable and _lands_drafts both use it` → pass: numbered and unnumbered gaps draft alike; an unmatched gap still refuses (fails closed); DraftedCloseLines red->green shown [tree a6a1bd398629] (2026-11-29T10:24:40Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree a6a1bd398629] (2026-11-29T10:24:58Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree a6a1bd398629] (2026-11-29T10:24:59Z)
- (ac 1) `python3 plugin/tests/run.py test_close_fields_trailer test_land_empty_lane` → exit 0 · Ran 28 tests in 40.5s (28 jobs, 16 at a time; slowest: CloseFieldsTrailer.test_a_stacked_lane_takes_no_lower_lane_trailers 8s, CloseFieldsTrailer.test_an_m_lane_owing_only_draftable_lines_closes_with_drafted_ones 7s, CloseFieldsTrailer.test_trailers_older_than_the_walk_are_not_read 6s; cpu 67.8 s; waited 10 s of 41 s wall for a slot (24%), 87 s summed over jobs); 12 more green in the cache / OK [ran] [tree 614299b92dde] [world c30dcdb9a4] (2026-11-29T10:53:24Z)
- (step 1) `python3 plugin/tests/run.py test_close_fields_trailer test_land_empty_lane` → exit 0 · Ran 28 tests in 40.5s (28 jobs, 16 at a time; slowest: CloseFieldsTrailer.test_a_stacked_lane_takes_no_lower_lane_trailers 8s, CloseFieldsTrailer.test_an_m_lane_owing_only_draftable_lines_closes_with_drafted_ones 7s, CloseFieldsTrailer.test_trailers_older_than_the_walk_are_not_read 6s; cpu 67.8 s; waited 10 s of 41 s wall for a slot (24%), 87 s summed over jobs); 12 more green in the cache / OK [ran] [tree 614299b92dde] [world c30dcdb9a4] (2026-11-29T10:53:24Z)
- (step 2) `python3 plugin/tests/run.py test_close_fields_trailer test_land_empty_lane` → exit 0 · Ran 28 tests in 40.5s (28 jobs, 16 at a time; slowest: CloseFieldsTrailer.test_a_stacked_lane_takes_no_lower_lane_trailers 8s, CloseFieldsTrailer.test_an_m_lane_owing_only_draftable_lines_closes_with_drafted_ones 7s, CloseFieldsTrailer.test_trailers_older_than_the_walk_are_not_read 6s; cpu 67.8 s; waited 10 s of 41 s wall for a slot (24%), 87 s summed over jobs); 12 more green in the cache / OK [ran] [tree 614299b92dde] [world c30dcdb9a4] (2026-11-29T10:53:24Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip a00e7491e4)` → as recorded before the merge, after lane tip a00e7491e4 [tree 614299b92dde] (2026-11-29T10:53:24Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip a00e7491e4)` → as recorded before the merge, after lane tip a00e7491e4 [tree 614299b92dde] (2026-11-29T10:53:24Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip a00e7491e4)` → as recorded before the merge, after lane tip a00e7491e4 [tree 614299b92dde] (2026-11-29T10:53:24Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip a00e7491e4)` → as recorded before the merge, after lane tip a00e7491e4 [tree 614299b92dde] (2026-11-29T10:53:24Z)
## Log
- 2026-11-29T10:17:55Z created
- 2026-11-29T10:17:59Z set priority=urgent
- 2026-11-29T10:18:28Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-7985.builder.md
- 2026-11-29T10:21:58Z focused
- 2026-11-29T10:21:58Z predicted from its closes: 18 min, 1 attempt(s)
- 2026-11-29T10:22:05Z focused
- 2026-11-29T10:52:24Z merged worktree-agent-a82a4791475571731 in merge train
- 2026-11-29T10:53:31Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-29T10:53:35Z done
- 2026-11-29T10:53:35Z land: close commit pending
- 2026-11-29T10:53:51Z committed d1d82dfa90 (1 file)
- 2026-11-29T10:53:53Z land: close committed
- 2026-11-29T10:53:53Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a82a4791475571731
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- research T-7329-review: Verdict: changes needed.** The core path works as the criteria describe. Two drafted "none" claims are wrong for common inputs, so the close reco…
- T-3339 [FEATURE M, blocked, 2 steps] Landscape scan: weekly, four fixed tracks (what users want or miss; models, APIs and MCP servers; Codex/Cursor/Gemini CLI/opencode/A…
- T-5715 [PERFORMANCE M, blocked, 3 steps] Close and accept audits read the process tier
- decision 2026-11-27: T-3353: commit the foreman/build merge into this lane; keep the 3 test_lanes classes red (RecoverAfterStop, DerivedChangelog, Lanes.test_a_lane_with…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_batch.py, plugin/tests/test_accept_check.py, plugin/tests/test_accept_harness.py, plugin/tests/test_accept_restart.py, plugin/tests/t…
## Measurements
none: not measured by the builder
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Lessons
- none: not stated by the builder
## Files touched
- plugin/tests/test_close_fields_trailer.py
- plugin/lib/sampo/train.py
