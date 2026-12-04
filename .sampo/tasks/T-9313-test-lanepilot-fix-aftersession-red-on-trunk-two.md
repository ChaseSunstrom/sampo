---
id: T-9313
type: FIX
tier: S
status: done
priority: urgent
scope: [plugin/tests/test_lanepilot_fix.py]
depends_on: []
source: discovered
created: 2026-12-01T07:51:22Z
updated: 2026-12-01T23:20:06Z
asked: derived
base: 7a6611c5272fd900dd6991e88048ae668f1629cf
base_tree: 915defda0c63ae2bfd888c2b579834689624d9fb
predict_minutes: 16
predict_attempts: 1
plan0_at: 2026-12-01T22:58:09Z
plan0_scope: [plugin/tests/test_lanepilot_fix.py]
builder_model: haiku
ptier: trivial
ptier_why: tests only
verified: strong
unproven: [meaning]
builder_returned: 2026-12-01T23:07:34Z
returned_tip: 90638e6c26ce6c6a310d69fb42c8bf57590ffb50
review_tree: 3c9325832682
reviewed_tip: 90638e6c26ce6c6a310d69fb42c8bf57590ffb50
accepted_tip: 90638e6c26ce6c6a310d69fb42c8bf57590ffb50
accepted_at: 1796166546.3
pilot_outcome: accepted
pilot_reason: 
lane_stop: merged 2026-12-01T23:20:01Z
---
# test_lanepilot_fix.AfterSession red on trunk: two andon-note tests get outcome…
## Raw request
> test_lanepilot_fix.AfterSession red on trunk: two andon-note tests get outcome 'exception' where 'accepted' is expected; blocks T-6576 and T-7740 closes
## Interpretation
Reading 1 (chosen): the two andon tests in AfterSession expect outcome 'accepted', but the close gate added by eec04aa307 (T-9061 review round 1, train.py _close_refusals ~7934) now refuses a lane that has an open ANDON.md, and the run's reason names that gate ('an open andon in the lane's ANDON.md: # ANDON: ...'). The tests predate the gate (0c637694b0, T-8849, and eec04aa307 reversed the comment 'An open andon is no close refusal'), so the tests are stale. Reading 2 (ruled out): the andon reader or the lane pilot is broken and the gate fires by mistake. Ruled out: the gate reads the same ANDON.md the fixer wrote, so the open question is real.
## Assumptions (confidence)
## Acceptance criteria
- [x] the two andon tests in AfterSession pass with the T-9061 close gate in place, and the other AfterSession tests still pass — verify with `python3 plugin/tests/run.py test_lanepilot_fix -k AfterSession`
## Non-goals
## Approach (options → choice → why)
Option 1: use what exists: keep the gate and update the two andon tests to expect outcome 'exception' with the reason the gate already gives (an open andon in the lane's ANDON.md), then confirm each test's other assertions (round commit, note kept, andon_first) still hold; likely outcome: both tests pass with train.py unchanged. Option 2: change the code: remove the T-9061 round-1 gap from train._close_refusals (~7934) and go back to the earlier rule that an open andon is no close refusal; likely outcome: both tests pass unchanged; fails if: a lane with an open question can be accepted and merged, the case the T-9061 review blocked. Option 3: do less: mark the two andon tests as skip with a reason citing eec04aa307; likely outcome: the class is green; fails if: the andon round behaviour goes untested. Choice 1 (80%): the gate is the later reviewed decision and an open question should block a close, so only the two tests change.
## Risks and rollback
A later change that drops the andon gap would fail these tests by design; the test docstring should say the gate is T-9061's decision. The symlink and nested-note tests (~1165-1190) use the same gate and must keep passing unchanged.
## Execution prompt
## Steps
1. [x] Red first: run test_lanepilot_fix -k AfterSession alone on the start tree (two andon tests get outcome 'exception'); sampo task prove
2. [x] In plugin/tests/test_lanepilot_fix.py (AfterSession, ~1141-1163): expect outcome 'exception' and a reason naming the open ANDON.md; keep the assertions that the fix round commits, the note stays in the lane, and andon_first reads it
3. [x] Do not change plugin/lib/sampo/train.py; leave the symlink and nested-note tests as they are
4. [x] Run the class; it passes
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_lanepilot_fix -k AfterSession` → ✗ exit 1 · Ran 12 tests in 48.4s (12 jobs, 14 at a time; slowest: AfterSession.test_an_andon_note_the_fix_session_writes_stays_on_the_board_and_the_round_commits … ote_already_there_that_the_fix_session_edits_is_kept_too 4s, AfterSession.test_an_andon_md_below_the_root_is_still_refused 3s; cpu 25.0 s; waited 26 s of 48 s wall for a slot (54%), 199 s summed over jobs) / FAILED (2 classes: test_lanepilot_fix.AfterSession.test_an_andon_note_already_there_that_the_fix_session_edits_is_kept_too, test_lanepilot_fix.AfterSession.test_an_andon_note_the_fix_session_writes_stays_on_the_board_and_the_round_commits) [ran] [world c30dcdb9a4] (2026-12-01T16:33:41Z)
- (step 1) `python3 plugin/tests/run.py test_lanepilot_fix -k AfterSession` → ✗ exit 1 · Ran 12 tests in 23.0s (12 jobs, 14 at a time; slowest: AfterSession.test_an_andon_note_already_there_that_the_fix_session_edits_is_kept_too 3s, AfterS … he_board_and_the_round_commits 3s, AfterSession.test_an_untracked_symlink_the_session_creates_is_refused_wherever_it_points 2s; cpu 18.7 s; waited 13 s of 23 s wall for a slot (57%), 82 s summed over jobs) / FAILED (2 classes: test_lanepilot_fix.AfterSession.test_an_andon_note_already_there_that_the_fix_session_edits_is_kept_too, test_lanepilot_fix.AfterSession.test_an_andon_note_the_fix_session_writes_stays_on_the_board_and_the_round_commits) [ran] [tree a99c5676c418] [world c30dcdb9a4] (2026-12-01T22:59:38Z)
- (step 2) `git diff --stat` → exit 0 · plugin/tests/test_lanepilot_fix.py | 7 +++++-- / 1 file changed, 5 insertions(+), 2 deletions(-) [ran] [tree 608120a01cc7] [world c30dcdb9a4] (2026-12-01T22:59:48Z)
- (step 3) `git diff d3e0002913 -- plugin/lib/sampo/train.py | wc -l` → exit 0 · 0 [ran] [tree 608120a01cc7] [world c30dcdb9a4] (2026-12-01T23:00:05Z)
- (step 4) `python3 plugin/tests/run.py test_lanepilot_fix -k AfterSession` → exit 0 · Ran 12 tests in 12.9s (12 jobs, 14 at a time; slowest: AfterSession.test_an_andon_note_the_fix_session_writes_stays_on_the_board_and_the_round_commits 3s, AfterSession.test_an_andon_note_already_there_that_the_fix_session_edits_is_kept_too 3s, AfterSession.test_an_edit_to_a_file_that_was_already_git_ignored_is_refused 2s; cpu 18.3 s; waited 10 s of 13 s wall for a slot (76%), 59 s summed over jobs) / OK [ran] [tree 608120a01cc7] [world c30dcdb9a4] (2026-12-01T23:00:19Z)
- `python3 plugin/tests/run.py test_lanepilot_fix -k AfterSession` → ✗ exit 1 · Ran 12 tests in 35.3s (12 jobs, 14 at a time; slowest: AfterSession.test_an_andon_note_the_fix_session_writes_stays_on_the_board_and_the_round_commits … _already_there_that_the_fix_session_edits_is_kept_too 3s, AfterSession.test_an_andon_md_that_is_a_symlink_is_still_refused 2s; cpu 24.0 s; waited 18 s of 35 s wall for a slot (52%), 105 s summed over jobs) / FAILED (2 classes: test_lanepilot_fix.AfterSession.test_an_andon_note_the_fix_session_writes_stays_on_the_board_and_the_round_commits, test_lanepilot_fix.AfterSession.test_an_andon_note_already_there_that_the_fix_session_edits_is_kept_too) (start tree: baseline, a test-only repair of a trunk red) [ran] [tree 608120a01cc7] [world c30dcdb9a4] (2026-12-01T23:01:28Z)
- `python3 plugin/tests/run.py test_lanepilot_fix -k AfterSession` → exit 0 · Ran 12 tests in 23.8s (12 jobs, 14 at a time; slowest: AfterSession.test_an_andon_note_the_fix_session_writes_stays_on_the_board_and_the_round_commits 3s, AfterSession.test_an_andon_note_already_there_that_the_fix_session_edits_is_kept_too 3s, AfterSession.test_an_andon_md_below_the_root_is_still_refused 2s; cpu 18.7 s; waited 20 s of 24 s wall for a slot (84%), 121 s summed over jobs) / OK [ran] [tree 608120a01cc7] [world c30dcdb9a4] (2026-12-01T23:01:28Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot_fix -k AfterSession` → exit 0 · reused: the same command passed on this tree and world at 2026-12-01T23:01:28Z [ran] [tree 608120a01cc7] [world c30dcdb9a4] (2026-12-01T23:01:49Z)
- (audit self) `self: diff is two test expectations (outcome exception + ANDON.md reason, T-9061 close gate) plus comments; train.py untouched (0 diff lines); no auth/crypto/exec/deserialization; AfterSession 12/12 OK` → no findings [tree 608120a01cc7] (2026-12-01T23:01:49Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot_fix -k AfterSession` → exit 0 · Ran 12 tests in 17.2s (12 jobs, 14 at a time; slowest: AfterSession.test_an_andon_note_already_there_that_the_fix_session_edits_is_kept_too 3s, AfterSession.test_an_andon_note_the_fix_session_writes_stays_on_the_board_and_the_round_commits 3s, AfterSession.test_an_untracked_symlink_the_session_creates_is_refused_wherever_it_points 2s; cpu 18.1 s; waited 14 s of 17 s wall for a slot (80%), 81 s summed over jobs) / OK [ran] [tree 3c9325832682df6924a145a33deb1115207928d4] [world c30dcdb9a4] (2026-12-01T23:07:55Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 3c9325832682] (2026-12-01T23:08:58Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 3c9325832682] (2026-12-01T23:08:59Z)
## Log
- 2026-12-01T07:51:22Z created
- 2026-12-01T07:55:29Z set scope=['plugin/tests/test_lanepilot_fix.py']
- 2026-12-01T22:58:07Z lane: ~/.claude/foreman.lanes/T-9313 on foreman/T-9313
- 2026-12-01T22:58:09Z focused
- 2026-12-01T22:58:09Z predicted from its closes: 16 min, 1 attempt(s)
- 2026-12-01T22:58:27Z focused
- 2026-12-01T23:07:05Z done
- 2026-12-01T23:07:16Z committed 950dce5900 (2 files)
- 2026-12-01T23:07:34Z fm run: its session returned; the lane pilot reviews it
- 2026-12-01T23:20:01Z merged foreman/T-9313 in merge train
- 2026-12-01T23:20:06Z lane removed: ~/.claude/foreman.lanes/T-9313
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-9049 [FIX M, blocked, 9 steps] Bottlenecks round 2: union-file leases, merged-not-done closes, L briefs, andon brief check, trunk-red auto-fixer, ando… — lesson: A rat…
- T-8299 [PERFORMANCE M, active, 7 steps] Batch: PERF: a lane's audits are voided by a m…; Hidden automations: every chore Sampo d…; A task closed inside its lan… — lesson…
- T-8419 [FIX M, done, 3 steps] Batch: Lanes past RECOVERIES_MAX or blocked ge…; train.EXCEPTION_TRIES dead-ends a lane …; A verify command that matche… — lesson: Full tes…
- decision 2026-12-01: T-9140: after merging foreman/build, keep trunk's T-9061 rule (open andon = close refusal); the lane's 3 AfterSession andon tests now expect a commi…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx
## Plan gaps
- failed first: step 1 Red first: run test_lanepilot_fix -k AfterSession alone on the start tree (two andon tests get outc…
## Files touched
- plugin/tests/test_lanepilot_fix.py
