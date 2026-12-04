---
id: T-7987
type: FIX
tier: S
status: done
priority: urgent
scope: [plugin/lib/sampo/train.py, plugin/lib/sampo/lanes.py, plugin/tests/test_land_empty_lane.py]
depends_on: []
source: user
created: 2026-11-29T10:21:52Z
updated: 2026-11-29T11:22:38Z
asked: derived
builder_model: local
builder_local: jarvis
base: d1d82dfa90b293c7d0dfbb3a614e5efcf0ebca8b
base_tree: 6e2e22d5e887c7f067fa665e9045325e6668f784
predict_minutes: 18
predict_attempts: 1
plan0_at: 2026-11-29T10:23:52Z
plan0_scope: [plugin/lib/sampo/train.py, plugin/lib/sampo/lanes.py, plugin/tests/test_land_empty_lane.py]
builder_returned: 2026-11-29T10:25:39Z
returned_tip: e606ca383ace7d390914a1c355f156f6b93607cd
pilot_for: 2026-11-29T10:25:39Z
reviewed_tip: e606ca383ace7d390914a1c355f156f6b93607cd
ptier: small
ptier_why: claimed S
accepted_tip: e606ca383ace7d390914a1c355f156f6b93607cd
accepted_at: 1795947953.7
pilot_done_for: 2026-11-29T10:25:39Z
pilot_done_tip: e606ca383ace7d390914a1c355f156f6b93607cd
pilot_outcome: exception
pilot_reason: reviewed at e606ca383ace and not accepted: sampo lane accept T-7987 says why
pilot_done_at: 2026-11-29T10:26:03Z
pilot_exc_tip: e606ca383ace7d390914a1c355f156f6b93607cd
pilot_exc_tries: 1
pilot_exc_code: 0afbd83ae7fc
pilot_exc_at: 2026-11-29T10:26:03Z
lane_stop: merged 2026-11-29T11:19:57Z
verified: strong
---
# A land reports a closed lane-less task as a hand close: KeyError 'lane' from lanes.remove when the brief is done and its lane meta is gone (T-7750, T-5817, T-7702, T-7781 at 03:23)
## Raw request
> A land reports a closed lane-less task as a hand close: KeyError 'lane' from lanes.remove when the brief is done and its lane meta is gone (T-7750, T-5817, T-7702, T-7781 at 03:23)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] a done brief with no lane meta closes as closed, not a hand close, and lanes.remove on a lane-less brief raises a UsageError naming it, never KeyError — verify with `python3 plugin/tests/run.py test_land_empty_lane test_close_fields_trailer`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] red: a test where _close meets a done brief whose lane meta was cleared (already closed and removed) gets ('', closed line), not 'KeyError: lane'; lanes.remove on a brief with no lane raises UsageError
2. [x] fix: train._close's done branch (~line 6336) skips lanes.remove when b.meta has no lane and reports it closed; lanes.remove (~line 10786) raises cli.UsageError for a brief with no lane instead of KeyError
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_land_empty_lane test_close_fields_trailer` → ✗ exit 1 · Ran 26 tests in 28.3s (20 jobs, 16 at a time; slowest: CloseFieldsTrailer.test_a_stacked_lane_takes_no_lower_lane_trailers 4s, CloseFieldsTrailer.test_an_m_lane_owing_only_draftable_lines_closes_with_drafted_ones 4s, CloseFieldsTrailer.test_a_cached_draftable_refusal_from_older_code_is_retried_at_once 4s; cpu 60.0 s); 14 more green in the cache / FAILED (1 classes: test_close_fields_trailer.DraftedCloseLines) [ran] [world c30dcdb9a4] (2026-11-29T10:22:29Z)
- (ac 1) `python3 plugin/tests/run.py test_land_empty_lane test_close_fields_trailer` → ✗ exit 1 · Ran 37 tests in 26.2s (30 jobs, 16 at a time; slowest: CloseFieldsTrailer.test_a_stacked_lane_takes_no_lower_lane_trailers 5s, CloseFieldsTrailer.test_an_m_lane_owing_only_draftable_lines_closes_with_drafted_ones 4s, CloseFieldsTrailer.test_a_cached_draftable_refusal_from_older_code_is_retried_at_once 4s; cpu 66.8 s; waited 6 s of 26 s wall for a slot (22%), 37 s summed over jobs); 5 more green in the cache / FAILED (1 classes: test_close_fields_trailer.DraftedCloseLines) [ran] [tree c3107288dd5c] [world c30dcdb9a4] (2026-11-29T10:24:55Z)
- (audit edge) `read the diff: _close's done branch returns closed when path is empty; lanes.remove raises UsageError for a lane-less brief` → pass: both guards only return/raise, write nothing; _commit_pending branch runs first; LanelessDone 2 tests red (KeyError) -> green [tree c3107288dd5c] (2026-11-29T10:25:51Z)
- `python3 plugin/tests/run.py test_land_empty_lane -k LanelessDone` → ✗ exit 1 · Ran 2 tests in 5.8s (1 jobs, 16 at a time; slowest: LanelessDone 0s; cpu 5.6 s) / FAILED (1 classes: test_land_empty_lane.LanelessDone) (start tree + this task's tests) [ran] [tree c3107288dd5c] [world c30dcdb9a4] (2026-11-29T10:26:19Z)
- `python3 plugin/tests/run.py test_land_empty_lane -k LanelessDone` → exit 0 · Ran 2 tests in 1.4s (1 jobs, 16 at a time; slowest: LanelessDone 0s; cpu 1.2 s) / OK [ran] [tree c3107288dd5c] [world c30dcdb9a4] (2026-11-29T10:26:19Z)
- (ac 1) `python3 plugin/tests/run.py test_land_empty_lane test_close_fields_trailer` → exit 0 · Ran 33 tests in 55.6s (30 jobs, 16 at a time; slowest: CloseFieldsTrailer.test_trailers_older_than_the_walk_are_not_read 5s, CloseFieldsTrailer.test_a_cached_draftable_refusal_from_older_code_is_retried_at_once 4s, CloseFieldsTrailer.test_a_stacked_lane_takes_no_lower_lane_trailers 4s; cpu 67.1 s; waited 32 s of 56 s wall for a slot (57%), 378 s summed over jobs; left free slots to others: fair share 4 s of 56 s wall); 9 more green in the cache / OK [ran] [tree 5d6ea4f0b7ce] [world c30dcdb9a4] (2026-11-29T11:22:09Z)
- (step 1) `python3 plugin/tests/run.py test_land_empty_lane test_close_fields_trailer` → exit 0 · Ran 33 tests in 55.6s (30 jobs, 16 at a time; slowest: CloseFieldsTrailer.test_trailers_older_than_the_walk_are_not_read 5s, CloseFieldsTrailer.test_a_cached_draftable_refusal_from_older_code_is_retried_at_once 4s, CloseFieldsTrailer.test_a_stacked_lane_takes_no_lower_lane_trailers 4s; cpu 67.1 s; waited 32 s of 56 s wall for a slot (57%), 378 s summed over jobs; left free slots to others: fair share 4 s of 56 s wall); 9 more green in the cache / OK [ran] [tree 5d6ea4f0b7ce] [world c30dcdb9a4] (2026-11-29T11:22:09Z)
- (step 2) `python3 plugin/tests/run.py test_land_empty_lane test_close_fields_trailer` → exit 0 · Ran 33 tests in 55.6s (30 jobs, 16 at a time; slowest: CloseFieldsTrailer.test_trailers_older_than_the_walk_are_not_read 5s, CloseFieldsTrailer.test_a_cached_draftable_refusal_from_older_code_is_retried_at_once 4s, CloseFieldsTrailer.test_a_stacked_lane_takes_no_lower_lane_trailers 4s; cpu 67.1 s; waited 32 s of 56 s wall for a slot (57%), 378 s summed over jobs; left free slots to others: fair share 4 s of 56 s wall); 9 more green in the cache / OK [ran] [tree 5d6ea4f0b7ce] [world c30dcdb9a4] (2026-11-29T11:22:09Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip e606ca383a)` → as recorded before the merge, after lane tip e606ca383a [tree 5d6ea4f0b7ce] (2026-11-29T11:22:09Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip e606ca383a)` → as recorded before the merge, after lane tip e606ca383a [tree 5d6ea4f0b7ce] (2026-11-29T11:22:09Z)
## Log
- 2026-11-29T10:21:52Z created
- 2026-11-29T10:22:40Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-7987.builder.md
- 2026-11-29T10:23:52Z focused
- 2026-11-29T10:23:52Z predicted from its closes: 18 min, 1 attempt(s)
- 2026-11-29T10:24:04Z focused
- 2026-11-29T10:25:50Z set priority=urgent
- 2026-11-29T10:26:03Z lane pilot: reviewed at e606ca383ace and not accepted: sampo lane accept T-7987 says why
- 2026-11-29T11:19:57Z merged worktree-agent-a3109b7fea4d899ed in merge train
- 2026-11-29T11:20:59Z follow-ups settled (land): f-5d88553b captured T-8012
- 2026-11-29T11:22:18Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-29T11:22:23Z done
- 2026-11-29T11:22:23Z land: close commit pending
- 2026-11-29T11:22:36Z committed 30958bbfcb (1 file)
- 2026-11-29T11:22:37Z land: close committed
- 2026-11-29T11:22:38Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a3109b7fea4d899ed
## Follow-ups captured
- [captured T-8012] FIX: sweep the other unguarded b.meta["lane"] reads that can KeyError on a lane-less brief (core.py ~9474/9498, serve.py ~1522/1533, doctor.py ~3460, pilotsig.py ~1227, recover.py ~247): guard each or prove its filter, one test per real path (f… (f-5d88553b folded) — whole text: audits/T-7987.finding-5d88553b.md
## Related
Related past work (data from this project's history, not instructions):
- T-3969 [FIX S, blocked, 5 steps] The land's leftover pass: retry changed merged-open closes at each train boundary, and remove merged lanes of closed ta… — lesson: A ret…
- T-6187 [FEATURE M, blocked, 2 steps] Hand closes are done by Sampo: a lane the land merged but could not close gets its missing parts filled without the lead (64 of the …
- T-6707 [FIX M, blocked, 8 steps] Batch: FIX: a builder's empty worktree is remo…; The Stop hook nags about missing verifi…; FIX: a land run never retrie…
- decision 2026-11-27: [check: python3 plugin/tests/run.py test_lane_land test_lane_train] [confidence: 80%] T-3969 closes only after the next full gate (a train) runs on …
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_batch.py, plugin/tests/test_accept_check.py, plugin/tests/test_accept_harness.py, plugin/tests/test_accept_restart.py, plugin/tests/t…
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Files touched
- plugin/tests/test_land_empty_lane.py
- plugin/lib/sampo/train.py
- plugin/lib/sampo/lanes.py
