---
id: T-6165
type: FEATURE
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-23T04:16:19Z
updated: 2026-11-23T05:44:03Z
asked: derived
builder_model: haiku
base: c449cc42efd25a7c8f32bd1ba0cc6b4edc460538
base_tree: 9a1b803c4b5b2efe89b2ec74d93eff5ebd115ead
predict_minutes: 10
predict_attempts: 1
plan0_at: 2026-11-23T04:35:30Z
plan0_scope: []
pilot_for: 2026-11-23T04:44:21Z
pilot_done_for: 2026-11-23T04:44:21Z
pilot_done_tip: 9bb2c9a4727a21af69f014e07d1450169a4435e5
pilot_outcome: exception
builder_returned: 2026-11-23T04:44:21Z
review_tree: 3ef099912973
reviewed_tip: 9bb2c9a4727a21af69f014e07d1450169a4435e5
ptier: small
ptier_why: claimed S
accepted_tip: 9bb2c9a4727a21af69f014e07d1450169a4435e5
accepted_at: 1795411774.4
lane_stop: merged 2026-11-23T05:43:20Z
verified: strong
---
# Reviewer effort gets a quality gate too: a review class at lowered effort whose lanes later get more follow-up fixes or trunk reds than that class's earlier lanes goes back up one level
## Raw request
> Reviewer effort gets a quality gate too: a review class at lowered effort whose lanes later get more follow-up fixes or trunk reds than that class's earlier lanes goes back up one level
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] a stub class of 20 low-effort reviews with a higher follow-up rate than its earlier reviews lifts its reviewer effort one level, logged once — verify with `python3 plugin/tests/run.py test_lanepilot -k ReviewEffortGate`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] test-first: ReviewEffortGate red
2. [x] lanepilot: escape rate per review class from follow-ups and trunk-red blames, lift rule reusing lanes.effort_gate
## Resume here
## Docs impact
none: the gate is not wired into the pilot yet, so no user-facing behaviour changed
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_lanepilot -k ReviewEffortGate` → ✗ exit 1 · Ran 3 tests in 9.1s (1 jobs, 16 at a time; slowest: ReviewEffortGate 0s; cpu 5.0 s) / FAILED (1 classes: test_lanepilot.ReviewEffortGate) [ran] [tree 729dab04dcc5] [world c30dcdb9a4] (2026-11-23T04:36:13Z)
- (step 1) `python3 plugin/tests/run.py test_lanepilot -k ReviewEffortGate` → ✗ exit 1 · Ran 3 tests in 1.9s (1 jobs, 16 at a time; slowest: ReviewEffortGate 0s; cpu 1.2 s) / FAILED (1 classes: test_lanepilot.ReviewEffortGate) [ran] [tree 729dab04dcc5] [world c30dcdb9a4] (2026-11-23T04:36:24Z)
- (step 2) `python3 plugin/tests/run.py test_lanepilot -k ReviewEffortGate` → exit 0 · Ran 3 tests in 1.7s (1 jobs, 16 at a time; slowest: ReviewEffortGate 0s; cpu 1.3 s) / OK [ran] [tree 48f1dbcb51d0] [world c30dcdb9a4] (2026-11-23T04:36:31Z)
- (step 2) `python3 plugin/tests/run.py test_lanepilot -k ReviewEffortGate` → ✗ exit 1 · Ran 7 tests in 3.1s (2 jobs, 16 at a time; slowest: ReviewEffortGateRun 2s, ReviewEffortGate 0s; cpu 2.5 s) / FAILED (2 classes: test_lanepilot.ReviewEffortGate, test_lanepilot.ReviewEffortGateRun) [ran] [tree b3bd54c1ce9a] [world c30dcdb9a4] (2026-11-23T04:39:07Z)
- (step 2) `python3 plugin/tests/run.py test_lanepilot -k ReviewEffortGate` → exit 0 · Ran 7 tests in 3.9s (2 jobs, 16 at a time; slowest: ReviewEffortGateRun 2s, ReviewEffortGate 0s; cpu 2.7 s) / OK [ran] [tree 3ef099912973] [world c30dcdb9a4] (2026-11-23T04:39:40Z)
- (step 2) `python3 plugin/tests/run.py test_lanepilot` → exit 0 · Ran 303 tests in 215.0s (244 jobs, 16 at a time; slowest: FixRoundLenses 7s, LastLineReaders.test_every_last_line_reader_is_named_with_its_proof 6s, LoopExits 6s; cpu 253.5 s; waited 194 s of 215 s wall for a slot (90%), 2607 s summed over jobs; left free slots to others: a priority run 48 s of 215 s wall) / OK [ran] [tree 3ef099912973] [world c30dcdb9a4] (2026-11-23T04:43:19Z)
- (step 2) `python3 plugin/tests/run.py test_left_out test_docs` → exit 0 · Ran 147 tests in 61.1s (54 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 17s, DocsProof 4s, Fences.test_the_documented_runnable_fences_run_green_in_a_temp_home 3s; cpu 47.3 s; waited 18 s of 61 s wall for a slot (29%), 209 s summed over jobs; left free slots to others: a priority run 1 s of 61 s wall) / OK [ran] [tree 3ef099912973] [world c30dcdb9a4] (2026-11-23T04:43:46Z)
- (step 2) `python3 plugin/tests/run.py test_lanepilot` → exit 0 · Ran 0 tests in 19.3s (0 jobs, 16 at a time; slowest: ; cpu 12.9 s); 303 more green in the cache / OK [ran] [tree 3ef099912973] [world c30dcdb9a4] (2026-11-23T04:44:10Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 3ef099912973] (2026-11-23T05:29:27Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 3ef099912973] (2026-11-23T05:29:28Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot -k ReviewEffortGate` → exit 0 · Ran 7 tests in 3.3s (2 jobs, 16 at a time; slowest: ReviewEffortGateRun 2s, ReviewEffortGate 0s; cpu 2.5 s) / OK [ran] [tree 924f8e786e05] [world c30dcdb9a4] (2026-11-23T05:43:39Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 9bb2c9a47)` → as recorded before the merge, after lane tip 9bb2c9a47 [tree 924f8e786e05] (2026-11-23T05:43:39Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 9bb2c9a47)` → as recorded before the merge, after lane tip 9bb2c9a47 [tree 924f8e786e05] (2026-11-23T05:43:39Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 9bb2c9a47)` → as recorded before the merge, after lane tip 9bb2c9a47 [tree 924f8e786e05] (2026-11-23T05:43:39Z)
## Log
- 2026-11-23T04:16:19Z created
- 2026-11-23T04:34:32Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6165.builder.md
- 2026-11-23T04:35:30Z focused
- 2026-11-23T04:35:30Z predicted from its closes: 10 min, 1 attempt(s)
- 2026-11-23T04:37:43Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-23T04:37:44Z lane pilot: a git attributes file names a driver: .gitattributes sets merge=sampo-map, which the git config defines (git would run it in the pilot's own calls)
- 2026-11-23T04:44:21Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-23T04:44:24Z lane pilot: a git attributes file names a driver: .gitattributes sets merge=sampo-map, which the git config defines (git would run it in the pilot's own calls)
- 2026-11-23T05:43:20Z merged worktree-agent-a08979d162dec2437 in merge train
- 2026-11-23T05:43:44Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-23T05:43:50Z done
- 2026-11-23T05:43:50Z land: close commit pending
- 2026-11-23T05:44:02Z committed cb7453f72 (1 file)
- 2026-11-23T05:44:03Z land: close committed
- 2026-11-23T05:44:03Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a08979d162dec2437
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6124 [FEATURE M, done, 3 steps] Effort follows the step, not the agent. Builders and reviewers launch at a lower… — lesson: Pick a model's effort from the step's size …
- T-5791 [FIX M, done, 4 steps] Live landing's behind verify stops silently: 133 merge records pending since 02:21 with no lane verify running, so tonight's trunk reds (T-…
- T-6025 [SECURITY M, done, 3 steps] big close review gate follow-up to T-5968: a child with no lane_cut falls back to its brief base (fail open: base may sit below hand c…
- decision 2026-11-18: [costly] [confidence: 70%] [revisit: after 2026-11-20] Land the 63 finished lanes in four hand trains: train 2 (20), train 3 (trains 3a and 3b, 37, …
## Close fields
CHANGELOG: Reviewer effort is lifted one level for a review class whose low-effort reviews escape more often than its earlier reviews (T-6165)
TITLE: Reviewer effort gets an escape gate (T-6165)
LESSON: A gate that lowers effort needs the same revert rule as the one that reads its outcomes, or the two drift apart; reuse the builder gate's function.
NUMBERS: ReviewEffortGate run: 1.7 s for 3 tests (before: not present)
DOCS: none: the gate is not wired into the pilot yet, so no user-facing behaviour changed
## Measurements
ReviewEffortGate run: 1.7 s for 3 tests (before: not present)
## Lessons
- A gate that lowers effort needs the same revert rule as the one that reads its outcomes, or the two drift apart; reuse the builder gate's function.
## Plan gaps
- failed first: step 1 test-first: ReviewEffortGate red
## Files touched
- plugin/tests/test_lanepilot.py
- plugin/lib/sampo/lanepilot.py
