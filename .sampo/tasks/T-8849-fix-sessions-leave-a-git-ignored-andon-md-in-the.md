---
id: T-8849
type: FEATURE
tier: M
status: done
priority: urgent
scope: [plugin/lib/sampo/lanepilot.py, plugin/tests/test_lanepilot_fix.py, CHANGELOG.md]
depends_on: []
source: discovered
created: 2026-11-30T14:32:50Z
updated: 2026-11-30T19:23:56Z
asked: derived
base: dc2b5e1edc8ee21134cc504d0eedb2c9e0c14ac0
base_tree: c8313dcc42e378ee3d2be02acc661700fc4f3f52
reviewed_tip: 0c637694b06c28e92813729b6d92ddc1ba855fff
ptier: small
ptier_why: M, 3 file(s), 65 changed lines, linked tests
accepted_tip: 0c637694b06c28e92813729b6d92ddc1ba855fff
accepted_at: 1796050569.7
lane_stop: merged 2026-11-30T15:23:38Z
verified: strong
unproven: [meaning]
---
# Fix sessions leave a git-ignored ANDON.md in the lane; the review reads it and asks for…
## Raw request
> Fix sessions leave a git-ignored ANDON.md in the lane; the review reads it and asks for changes on intent (T-6650, T-5704 kept as lane pilot exceptions 2026-11-30)
## Interpretation
Reading 1 (taken): the fix session's ANDON.md is Sampo's own note (git-ignored via SCRATCH_EXCLUDES), so the round should set it aside as the lane already does with _keep_andon and commit; any other new or edited ignored file is still refused. 19 of about 45 changes-needed pilot exceptions on 2026-11-30 are this refusal. Reading 2 (ruled out): stop the fix session writing ANDON.md at all; ruled out because the note is the fixer's way to stop the line, and losing it hides a real andon from the operator.
## Assumptions (confidence)
## Acceptance criteria
- [x] a fix session that writes or edits the root ANDON.md commits its round and the note stays in the lane, never committed; a linked or nested one and any other new or edited ignored file are still refused — verify with `python3 plugin/tests/run.py test_lanepilot_fix -k AfterSession`
## Non-goals
## Approach (options → choice → why)
1) Keep the note inside _commit_fix: it takes the project; a new or edited root ANDON.md that _andon_note accepts is moved to audits/<id>.andon.md by lanes._keep_andon, dropped from the ignored comparison and logged; the round commits. Likely outcome: the 19 ANDON exceptions become committed rounds; fails if the note is hard-linked or oversized, which stays refused. 2) Use what exists: call lanes._keep_andon on the lane in pilot() just before _commit_fix, with no change inside _commit_fix. Fails if an ANDON.md already sat in the ign0 snapshot from the builder: it then reads as removed, and another caller of _commit_fix keeps refusing. 3) Do less: do nothing and leave these lanes to hand recovery. Likely outcome: 19 lanes a day keep waiting on a person. 4) Allow-list ANDON.md in the comparison without moving it. Fails because the note stays in the lane and the next review still reads it. Choice 1 (80%): it reuses _keep_andon and _andon_note, handles both a new and an edited note, and keeps every other refusal.
## Risks and rollback
## Execution prompt
## Steps
1. [x] red test: stub mode andon writes ANDON.md in the fix session; the round commits and the note is kept
2. [x] _commit_fix sets a root ANDON.md aside via lanes._keep_andon before the ignored-file check; pilot passes p
3. [x] CHANGELOG line
## Resume here
## Docs impact
## Verification evidence
- `python3 plugin/tests/run.py test_lanepilot_fix -k AfterSession` → ✗ exit 1 · Ran 12 tests in 14.6s (12 jobs, 16 at a time; slowest: AfterSession.test_an_andon_note_already_there_that_the_fix_session_edits_is_kept_too 1s, AfterS … ession_creates_is_refused_wherever_it_points 1s, AfterSession.test_an_edit_to_a_file_that_was_already_git_ignored_is_refused 1s; cpu 21.8 s; waited 6 s of 15 s wall for a slot (44%), 43 s summed over jobs) / FAILED (2 classes: test_lanepilot_fix.AfterSession.test_an_andon_note_the_fix_session_writes_stays_on_the_board_and_the_round_commits, test_lanepilot_fix.AfterSession.test_an_andon_note_already_there_that_the_fix_session_edits_is_kept_too) (start tree + this task's tests) [ran] [tree 6e6091e1e166] [world c30dcdb9a4] (2026-11-30T14:55:58Z)
- `python3 plugin/tests/run.py test_lanepilot_fix -k AfterSession` → exit 0 · Ran 12 tests in 9.3s (12 jobs, 16 at a time; slowest: AfterSession.test_an_andon_note_already_there_that_the_fix_session_edits_is_kept_too 2s, AfterSession.test_an_andon_note_the_fix_session_writes_stays_on_the_board_and_the_round_commits 2s, AfterSession.test_a_new_git_ignored_file_is_refused_it_would_be_read_but_never_committed 1s; cpu 18.1 s; waited 7 s of 9 s wall for a slot (70%), 35 s summed over jobs) / OK · ran in lane ../foreman.lanes/T-8849 [ran] [tree 6e6091e1e166] [world c30dcdb9a4] (2026-11-30T14:55:58Z)
- (audit adversary) `read the _commit_fix change against each way a fix session could misuse the exemption: a symlinked ANDON.md (refused by _andon_note's islink and by the test), an oversized one (_ANDON_MAX), a hard-linked one (_hardlinked runs first), one in a nested ignored folder (key is not the root name; tested), and any other new or edited ignored file (unchanged path, existing tests green); the note can't reach git (SCRATCH_EXCLUDES) and builders already leave root notes the review sees, so no new input reaches it` → no findings: only a real root note is exempt; 171 test_lanepilot_fix tests green, prove red then green [tree 6e6091e1e166] (2026-11-30T14:56:07Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot_fix -k AfterSession` → exit 0 · Ran 12 tests in 6.3s (12 jobs, 16 at a time; slowest: AfterSession.test_an_andon_note_the_fix_session_writes_stays_on_the_board_and_the_round_commits 4s, AfterSession.test_an_andon_note_already_there_that_the_fix_session_edits_is_kept_too 4s, AfterSession.test_an_andon_md_that_is_a_symlink_is_still_refused 3s; cpu 18.9 s) / OK [ran] [tree 3c4656d9b4ee] [world c30dcdb9a4] (2026-11-30T15:24:52Z)
- (step 1) `python3 plugin/tests/run.py test_lanepilot_fix -k AfterSession` → exit 0 · Ran 12 tests in 6.3s (12 jobs, 16 at a time; slowest: AfterSession.test_an_andon_note_the_fix_session_writes_stays_on_the_board_and_the_round_commits 4s, AfterSession.test_an_andon_note_already_there_that_the_fix_session_edits_is_kept_too 4s, AfterSession.test_an_andon_md_that_is_a_symlink_is_still_refused 3s; cpu 18.9 s) / OK [ran] [tree 3c4656d9b4ee] [world c30dcdb9a4] (2026-11-30T15:24:52Z)
- (step 2) `python3 plugin/tests/run.py test_lanepilot_fix -k AfterSession` → exit 0 · Ran 12 tests in 6.3s (12 jobs, 16 at a time; slowest: AfterSession.test_an_andon_note_the_fix_session_writes_stays_on_the_board_and_the_round_commits 4s, AfterSession.test_an_andon_note_already_there_that_the_fix_session_edits_is_kept_too 4s, AfterSession.test_an_andon_md_that_is_a_symlink_is_still_refused 3s; cpu 18.9 s) / OK [ran] [tree 3c4656d9b4ee] [world c30dcdb9a4] (2026-11-30T15:24:52Z)
- (step 3) `python3 plugin/tests/run.py test_lanepilot_fix -k AfterSession` → exit 0 · Ran 12 tests in 6.3s (12 jobs, 16 at a time; slowest: AfterSession.test_an_andon_note_the_fix_session_writes_stays_on_the_board_and_the_round_commits 4s, AfterSession.test_an_andon_note_already_there_that_the_fix_session_edits_is_kept_too 4s, AfterSession.test_an_andon_md_that_is_a_symlink_is_still_refused 3s; cpu 18.9 s) / OK [ran] [tree 3c4656d9b4ee] [world c30dcdb9a4] (2026-11-30T15:24:52Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 0c637694b0)` → as recorded before the merge, after lane tip 0c637694b0 [tree 3c4656d9b4ee] (2026-11-30T15:24:52Z)
## Log
- 2026-11-30T14:32:50Z created
- 2026-11-30T14:46:22Z set scope=['plugin/lib/sampo/lanepilot.py', 'plugin/tests/test_lanepilot_fix.py', 'CHANGELOG.md']
- 2026-11-30T14:47:28Z lane: ~/.claude/foreman.lanes/T-8849 on foreman/T-8849
- 2026-11-30T14:55:24Z steer: keep the fixer's root ANDON.md in place (choice 4) rather than moving it to audits/: the board, sampo next and the andon alarm read the lane's own note; _commit_fix drops a root ANDON.md that lanes._andon_note accepts from the ignored comparison; links, oversized, nested and other ignored files still refused
- 2026-11-30T15:23:38Z merged foreman/T-8849 in merge train
- 2026-11-30T15:24:37Z steps settled (land): step 1 took criterion 1's run (python3 plugin/tests/run.py test_lanepilot_fix -k AfterSess…)
- 2026-11-30T15:24:37Z steps settled (land): step 2 took criterion 1's run (python3 plugin/tests/run.py test_lanepilot_fix -k AfterSess…)
- 2026-11-30T15:24:37Z steps settled (land): step 3 took criterion 1's run (python3 plugin/tests/run.py test_lanepilot_fix -k AfterSess…)
- 2026-11-30T15:24:57Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-30T15:25:03Z done
- 2026-11-30T15:25:03Z land: close commit pending
- 2026-11-30T15:44:21Z land: close committed
- 2026-11-30T19:23:56Z lane removed: ~/.claude/foreman.lanes/T-8849
## Follow-ups captured
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Files touched
- CHANGELOG.md
- plugin/lib/sampo/lanepilot.py
- plugin/tests/test_lanepilot_fix.py
