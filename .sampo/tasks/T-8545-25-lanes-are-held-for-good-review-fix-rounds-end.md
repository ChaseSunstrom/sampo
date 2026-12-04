---
id: T-8545
type: FIX
tier: S
status: done
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-30T03:29:31Z
updated: 2026-12-03T18:00:52Z
asked: derived
base: f75fb3c2628a9b7c239e3c445dc5cbdb061f2bd8
base_tree: b8765664ac54c8e0ff3a6dfb4acca76d47741d0f
reviewed_tip: ceee6814a9b09fdc9dd5800a71dd4c33a6952a4e
ptier: small
ptier_why: claimed S
accepted_tip: ceee6814a9b09fdc9dd5800a71dd4c33a6952a4e
accepted_at: 1796010389.3
run_kept: ~/.claude/foreman.lanes/T-8545
resume_why: its builder stopped with nothing running in its lane for 0.6 h and never returned; its uncommitted work, if any, is still in the lane: read `git status` and continue from it
recoveries: [run_unfinished@2026-11-30T04:19:38Z]
lane_stop: merged 2026-11-30T04:21:07Z
verified: strong
unproven: [meaning]
---
# 25 lanes are held for good: review fix rounds end with no commit (the fixer says it…
## Raw request
> FIX: 25 lanes are held for good: review fix rounds end with no commit (the fixer says it cannot read the task's audit brief and asks for a grant, e.g. T-6841; others stop at 60 turns), the pilot records exception, and after 3 tries at one tip train.py _review_ask never asks again. Fixers get the brief text in their prompt; a no-commit end counts as a failed fix round, not an exception; a held lane gets a way out (T-7619, T-5379, T-3935: pilot_exc_tries 3, code f763ae50c11c)
## Interpretation
The lane pilot's headless fix runs (pilotsig._headless: review changes, stopped lane, merge conflict) are told to Read state/projects/<p>/audits/T-N.builder.md, but they only get --add-dir <lane>; the brief is outside, so the run cannot read it, asks for a grant nobody can give, ends with no commit, and after 3 exception outcomes at one tip the lane is held for good (25 lanes). The fix: the prompt names a copy of the brief inside the lane's git-ignored .fm-scratch/briefs folder, which the run can read.
## Assumptions (confidence)
## Acceptance criteria
- [x] each headless fix prompt (changes asked, stopped lane, conflict) names a brief path inside the lane, the copy holds the brief's text, and the lane's git status stays clean — verify with `python3 plugin/tests/run.py test_lanepilot_trigger -k BriefInLane`
- [x] the pilot tests stay green — verify with `python3 plugin/tests/run.py test_lanepilot_trigger test_pilotsig`
## Non-goals
## Approach (options → choice → why)
Options: (1) inline the brief text in the prompt: briefs reach 3 MB, past the 128 KB argument cap; (2) --add-dir the whole audits folder as lanepilot's fix session does: opens every task's briefs to the run and still depends on the guard's confine rules; (3) copy the one brief (and the conflict brief) into <lane>/.fm-scratch/briefs via core._scratch_folder (no link followed) and core._keep_scratch_out_of_git, and name that copy. Choice 3 (85%): one file, inside the folder the run already owns, ignored by git, works in both permission modes. The pilot's try count is per code digest, so the held lanes are retried once this lands.
## Risks and rollback
## Execution prompt
## Steps
1. [x] add pilotsig._lane_brief(p, tid, lane, kind) copying the audit brief into the lane's .fm-scratch/briefs and use it at the three prompt sites, with a test first
## Resume here
## Docs impact
## Verification evidence
- `python3 plugin/tests/run.py test_lanepilot_trigger -k BriefInLane` → ✗ exit 1 · run.py: no test matches test_lanepilot_trigger with -k BriefInLane (start tree: baseline, a test-only repair of a trunk red) [ran] [tree 100f5d68b118] [world c30dcdb9a4] (2026-11-30T03:43:34Z)
- `python3 plugin/tests/run.py test_lanepilot_trigger -k BriefInLane` → ✗ exit 1 · Ran 12 tests in 13.2s (1 jobs, 16 at a time; slowest: BriefInLane 2s; cpu 7.8 s) / FAILED (1 classes: test_lanepilot_trigger.BriefInLane) [ran] [tree 100f5d68b118] [world c30dcdb9a4] (2026-11-30T03:43:34Z)
- `python3 plugin/tests/run.py test_lanepilot_trigger -k BriefInLane` → ✗ exit 1 · Ran 5 tests in 10.3s (1 jobs, 16 at a time; slowest: BriefInLane 1s; cpu 7.0 s) / FAILED (1 classes: test_lanepilot_trigger.BriefInLane) (start tree + this task's tests) [ran] [tree 0bea8d21eb7f] [world c30dcdb9a4] (2026-11-30T03:45:52Z)
- `python3 plugin/tests/run.py test_lanepilot_trigger -k BriefInLane` → exit 0 · Ran 5 tests in 2.2s (1 jobs, 16 at a time; slowest: BriefInLane 1s; cpu 1.8 s) / OK [ran] [tree 0bea8d21eb7f] [world c30dcdb9a4] (2026-11-30T03:45:52Z)
- (step 1) `python3 plugin/tests/run.py test_lanepilot_trigger test_pilotsig` → exit 0 · Ran 1 tests in 16.1s (1 jobs, 16 at a time; slowest: SweepExceptionBound 1s; cpu 14.7 s); 155 more green in the cache / OK [ran] [tree 0bea8d21eb7f] [world c30dcdb9a4] (2026-11-30T03:46:09Z)
- (audit edge) `read the diff: _lane_brief lstat's .fm-scratch and briefs (a link raises ScratchLinked, caught as OSError), write_atomic renames over any planted file link instead of following it, a missing brief keeps the audit path; tests cover fresh copy, stopped lane, conflict pair, linked scratch, missing brief` → no findings; 143 pilot tests green [tree 0bea8d21eb7f] (2026-11-30T03:46:26Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot_trigger -k BriefInLane` → exit 0 · Ran 5 tests in 2.0s (1 jobs, 16 at a time; slowest: BriefInLane 1s; cpu 1.7 s) / OK [ran] [tree 355ee5e091cb] [world c30dcdb9a4] (2026-11-30T04:22:45Z)
- (ac 2) `python3 plugin/tests/run.py test_lanepilot_trigger test_pilotsig` → exit 0 · Ran 124 tests in 71.8s (104 jobs, 16 at a time; slowest: HeadlessEdit.test_no_lane_named_refuses_every_write_even_inside_the_lane 18s, LanePilot.test_a_hung_verb_is_cut_and_its_children_die_with_it 6s, HeadlessEdit.test_the_run_is_confined_from_the_trunk_checkout_as_its_cwd 5s; cpu 70.9 s; waited 15 s of 72 s wall for a slot (21%), 113 s summed over jobs; left free slots to others: fair share 7 s of 72 s wall); 32 more green in the cache / OK [ran] [tree 355ee5e091cb] [world c30dcdb9a4] (2026-11-30T04:22:45Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip ceee6814a9)` → as recorded before the merge, after lane tip ceee6814a9 [tree 355ee5e091cb] (2026-11-30T04:22:45Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip ceee6814a9)` → as recorded before the merge, after lane tip ceee6814a9 [tree 355ee5e091cb] (2026-11-30T04:22:45Z)
## Log
- 2026-11-30T03:29:31Z created
- 2026-11-30T03:40:14Z set tier=S
- 2026-11-30T03:40:46Z lane: ~/.claude/foreman.lanes/T-8545 on foreman/T-8545
- 2026-11-30T04:21:07Z merged foreman/T-8545 in merge train
- 2026-11-30T04:22:58Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-30T04:23:08Z done
- 2026-11-30T04:23:08Z land: close commit pending
- 2026-11-30T04:23:31Z committed 33af694c83 (1 file)
- 2026-11-30T04:23:33Z land: close committed
- 2026-11-30T19:23:51Z lane removed: ~/.claude/foreman.lanes/T-8545
- 2026-12-03T18:00:52Z includes T-9707: 25 lanes are held for good: their review fix rounds end with no commit (the fixer says…
## Follow-ups captured
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Files touched
- plugin/lib/sampo/pilotsig.py
- plugin/tests/test_lanepilot_trigger.py
