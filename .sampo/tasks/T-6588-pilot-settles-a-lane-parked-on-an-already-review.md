---
id: T-6588
type: FIX
tier: M
status: done
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-26T01:42:49Z
updated: 2026-11-26T03:34:59Z
asked: derived
batched_in: T-6764
builder_model: haiku
base: 946b45b3323f8f5969463f659b60f963acf4c3a3
base_tree: dcbd3f3725b3fb413288a9632e94bdfe6d9f7e7c
predict_minutes: 30
predict_attempts: 1
plan0_at: 2026-11-26T03:00:59Z
plan0_scope: []
pilot_for: 2026-11-26T03:19:58Z
review_tree: 5db72b5014bc
pilot_outcome: accepted
pilot_done_for: 2026-11-26T03:19:58Z
pilot_done_tip: 7ef3299ffe4d0f14bf2a21d69b35873da8e7c57f
builder_returned: 2026-11-26T03:19:58Z
reviewed_tip: 7ef3299ffe4d0f14bf2a21d69b35873da8e7c57f
ptier: normal
ptier_why: claimed M; 4 files; 214 changed lines; no linked test for plugin/lib/sampo/auditrun.py, plugin/lib/sampo/core.py, plugin/lib/sampo/lanepilot.py
accepted_tip: 7ef3299ffe4d0f14bf2a21d69b35873da8e7c57f
accepted_at: 1795663447.1
lane_stop: merged 2026-11-26T03:34:14Z
verified: strong
---
# Pilot settles a lane parked on an already-reviewed tip from its last round's findings
## Raw request
> Pilot settles a lane parked on an already-reviewed tip from its last round's findings
## Interpretation
Reading 1: a lane parked on a stamped tip (its fix rounds spent, review asked for changes) settles on its next pilot: all remaining findings MEDIUM/LOW are deferred to one follow-up and the lane is accepted, no new review run. Reading 2: re-review every parked lane from scratch; ruled out, it spends a review per lane (26 lanes) for findings already known.
## Assumptions (confidence)
## Acceptance criteria
- [x] a lane whose fix rounds are spent and whose stamped tip's last findings are all MEDIUM/LOW is accepted on its next pilot with one deferred follow-up, with no new review run; a HIGH among them keeps it parked — verify with `python3 plugin/tests/run.py test_lanepilot -k Parked`
## Non-goals
## Approach (options → choice → why)
1) In lanepilot.gate's _stamped branch (~line 406), read the last round's findings for that tip and, when deferrable() holds, call _defer_rest and accept. Likely outcome: the 26 parked lanes settle on one pilot pass each. 2) A one-off sweep verb that accepts every parked lane. Fails if: it skips the HIGH check, or lanes parked later stay parked. 3) Use what exists: reuse T-6576's deferrable()/_defer_rest unchanged, only reach them from the stamped branch. Likely outcome: smallest diff. 4) Do less: a message telling the lead to accept by hand. Fails if: the lead stays the bottleneck, which is the bug. Choice 3 (85%): reach the existing deferrable()/_defer_rest from the stamped branch; a HIGH keeps the lane parked; the sensitive rule is unchanged.
## Risks and rollback
## Execution prompt
## Steps
1. [x] Red test Parked in test_lanepilot (DeferAfterCap style): stamped tip with only MEDIUM/LOW findings is accepted, a HIGH keeps it parked
2. [x] In lanepilot.gate's _stamped branch call _defer_rest and accept when deferrable() holds
## Resume here
<!-- auto -->
- 2026-11-26T03:13:53Z steps 2/2 done
- git: worktree-agent-a059780342a404abf; 2 uncommitted: plugin/lib/sampo/lanepilot.py, plugin/tests/test_lanepilot.py
- touched since last checkpoint: plugin/lib/sampo/lanepilot.py, plugin/tests/test_lanepilot.py
## Docs impact
none: internal pilot behaviour, map line unchanged
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_lanepilot -k Parked` → ✗ exit 1 · Ran 3 tests in 7.0s (1 jobs, 16 at a time; slowest: Parked 2s; cpu 6.4 s) / FAILED (1 classes: test_lanepilot.Parked) [ran] [tree 8b43bb14505e] [world c30dcdb9a4] (2026-11-26T03:03:41Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot -k Parked` → exit 0 · Ran 3 tests in 6.3s (1 jobs, 16 at a time; slowest: Parked 5s; cpu 3.4 s) / OK [ran] [tree ee120ec5d64c] [world c30dcdb9a4] (2026-11-26T03:04:02Z)
- (step 1) `python3 plugin/tests/run.py test_lanepilot -k Parked` → exit 0 · Ran 3 tests in 6.3s (1 jobs, 16 at a time; slowest: Parked 5s; cpu 3.4 s) / OK [ran] [tree ee120ec5d64c] [world c30dcdb9a4] (2026-11-26T03:04:02Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot -k Parked` → exit 0 · Ran 3 tests in 4.4s (1 jobs, 16 at a time; slowest: Parked 3s; cpu 3.3 s) / OK [ran] [tree ee120ec5d64c] [world c30dcdb9a4] (2026-11-26T03:06:13Z)
- (step 2) `python3 plugin/tests/run.py test_lanepilot -k Parked` → exit 0 · Ran 3 tests in 4.4s (1 jobs, 16 at a time; slowest: Parked 3s; cpu 3.3 s) / OK [ran] [tree ee120ec5d64c] [world c30dcdb9a4] (2026-11-26T03:06:13Z)
- `python3 plugin/tests/run.py test_lanepilot -k Parked` → ✗ exit 1 · Ran 3 tests in 13.0s (1 jobs, 16 at a time; slowest: Parked 3s; cpu 7.7 s) / FAILED (1 classes: test_lanepilot.Parked) (start tree + this task's tests) [ran] [tree ee120ec5d64c] [world c30dcdb9a4] (2026-11-26T03:08:58Z)
- `python3 plugin/tests/run.py test_lanepilot -k Parked` → exit 0 · Ran 3 tests in 4.9s (1 jobs, 16 at a time; slowest: Parked 3s; cpu 3.5 s) / OK [ran] [tree ee120ec5d64c] [world c30dcdb9a4] (2026-11-26T03:08:58Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot -k Parked` → ✗ exit 1 · Ran 8 tests in 17.3s (1 jobs, 16 at a time; slowest: Parked 6s; cpu 6.4 s) / FAILED (1 classes: test_lanepilot.Parked) [ran] [tree f55648f5ec0e] [world c30dcdb9a4] (2026-11-26T03:11:24Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot -k Parked` → ✗ exit 1 · Ran 8 tests in 16.2s (1 jobs, 16 at a time; slowest: Parked 7s; cpu 6.3 s) / FAILED (1 classes: test_lanepilot.Parked) [ran] [tree 4e4869609fb0] [world c30dcdb9a4] (2026-11-26T03:11:56Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot -k Parked` → exit 0 · Ran 8 tests in 9.6s (1 jobs, 16 at a time; slowest: Parked 6s; cpu 6.1 s) / OK [ran] [tree 0c289cabc593] [world c30dcdb9a4] (2026-11-26T03:12:18Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree ee120ec5d64c] (2026-11-26T03:12:43Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot -k Parked` → ✗ exit 1 · Ran 12 tests in 3.0s (12 jobs, 16 at a time; slowest: Parked.test_the_sweep_settles_a_settleable_parked_lane 1s, Parked.test_a_medium_past_the_logged_ … _after_the_park_keeps_it_parked 1s; cpu 11.7 s) / FAILED (4 classes: test_lanepilot.Parked.test_a_changes_request_from_another_source_logged_after_the_park_keeps_it_parked, test_lanepilot.Parked.test_a_changes_request_from_another_source_stamped_on_the_brief_keeps_it_parked, test_lanepilot.Parked.test_a_high_past_the_logged_finding_cap_keeps_the_lane_parked, test_lanepilot.Parked.test_a_medium_past_the_logged_finding_cap_keeps_the_lane_parked) [ran] [tree 60fb03ceb6f6] [world c30dcdb9a4] (2026-11-26T03:15:33Z)
- (ac 1) `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_lanepilot -k Parked` → exit 0 · Ran 12 tests in 12.9s (12 jobs, 16 at a time; slowest: Parked.test_the_sweep_settles_a_settleable_parked_lane 2s, Parked.test_a_stamped_tip_with_only_medium_findings_settles_with_no_review 2s, Parked.test_the_sweep_still_skips_a_parked_lane_with_a_high_finding 1s; cpu 12.8 s; waited 10 s of 13 s wall for a slot (77%), 61 s summed over jobs) / OK [ran] [tree 5db72b5014bc] [world c30dcdb9a4] (2026-11-26T03:16:14Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 5db72b5014bc] (2026-11-26T03:23:09Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 5db72b5014bc] (2026-11-26T03:23:09Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 5db72b5014bc] (2026-11-26T03:23:09Z)
- (audit adversary) `fm-reviewer (sonnet) tried spoofed who, odd severities, lens mismatch, sensitive rule, tip race, tree match` → no HIGH; cap and source fixes hold; 2 MEDIUM 3 LOW deferred to follow-up [tree 5db72b5014bc] (2026-11-26T03:24:04Z)
- (audit intent) `lead checked the sweep settles stamped lanes and plan() wording against the brief` → met with tests (Parked 12 OK) [tree 5db72b5014bc] (2026-11-26T03:24:04Z)
- (audit edge) `builder: cap hit, foreign changes_asked, HIGH among findings` → each keeps the lane parked, tests red before green after [tree 5db72b5014bc] (2026-11-26T03:24:05Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot -k Parked` → exit 0 · Ran 12 tests in 4.3s (12 jobs, 16 at a time; slowest: Parked.test_a_stamped_tip_with_only_medium_findings_settles_with_no_review 2s, Parked.test_the_sweep_settles_a_settleable_parked_lane 2s, Parked.test_an_edit_after_the_stamp_keeps_the_lane_parked 1s; cpu 13.7 s) / OK [ran] [tree 113005c6145b] [world c30dcdb9a4] (2026-11-26T03:34:35Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 7ef3299ff)` → as recorded before the merge, after lane tip 7ef3299ff [tree 113005c6145b] (2026-11-26T03:34:35Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 7ef3299ff)` → as recorded before the merge, after lane tip 7ef3299ff [tree 113005c6145b] (2026-11-26T03:34:35Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 7ef3299ff)` → as recorded before the merge, after lane tip 7ef3299ff [tree 113005c6145b] (2026-11-26T03:34:35Z)
## Log
- 2026-11-26T01:42:49Z created
- 2026-11-26T01:51:05Z batched into T-6764
- 2026-11-26T02:55:19Z set priority=urgent
- 2026-11-26T02:55:51Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6588.builder.md
- 2026-11-26T03:00:59Z focused
- 2026-11-26T03:00:59Z predicted from its closes: 30 min, 1 attempt(s)
- 2026-11-26T03:01:57Z focused
- 2026-11-26T03:12:43Z lane pilot: tip moved during review (lane was at 80794f719471, now 80794f719471); nothing accepted, rerun the pilot
- 2026-11-26T03:19:59Z close fields from the sampo:fm-builder's report: changelog, lesson, why_not_caught, lenses
- 2026-11-26T03:34:14Z merged worktree-agent-a059780342a404abf in merge train
- 2026-11-26T03:34:43Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-26T03:34:47Z done
- 2026-11-26T03:34:47Z land: close commit pending
- 2026-11-26T03:34:57Z committed 6f09e4c13 (1 file)
- 2026-11-26T03:34:58Z land: close committed
- 2026-11-26T03:34:59Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a059780342a404abf
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6843 [FEATURE M, planned, 8 steps] Batch: Test gap in the lane pilot: no test dri…; Pilot findings are checked before a pai…; A pilot that ends 'not await…
- T-6226 [PERFORMANCE S, done, 2 steps] Pilot retries a round its own bug spent: a lane stamped changes_asked after a fix round… — lesson: A retry must spend itself before…
- T-5960 [PERFORMANCE M, active, 3 steps] Lanes run end to end without the lead: headless builders, the pilot runs review, fix rounds and accept, the lead gets one digest
- decision 2026-11-25: [revisit: after 2026-11-27] Lanes past 3 review rounds whose open findings are MEDIUM edge cases (no HIGH, no security hole) are accepted and their …
- the similar finished task took 2 steps
## Close fields
CHANGELOG: Pilot settles a lane parked on its own changes request when its findings are MEDIUM or LOW, and fails closed on a full finding log or on another source's changes request (T-6588)
LESSON: a log that caps its own lines cannot show what the cut hid, so a settle that reads it must fail closed at the cap
WHY-NOT-CAUGHT: the stub emitted two findings, so no test reached the 20-line cap or a foreign changes_asked; the adversary review found both
LENSES: adversary cap and foreign-source fixes verified, no HIGH path; 2 MEDIUM + 3 LOW deferred to a SECURITY follow-up
DOCS: none: internal pilot behaviour, map line unchanged
NUMBERS: test_lanepilot 439 OK, Parked 12 OK
## Measurements
test_lanepilot 439 OK, Parked 12 OK
## Why not caught
the stub emitted two findings, so no test reached the 20-line cap or a foreign changes_asked; the adversary review found both
## Lessons
- a log that caps its own lines cannot show what the cut hid, so a settle that reads it must fail closed at the cap
## Files touched
- plugin/tests/test_lanepilot.py
- plugin/lib/sampo/lanepilot.py
- plugin/lib/sampo/core.py
- plugin/lib/sampo/auditrun.py
