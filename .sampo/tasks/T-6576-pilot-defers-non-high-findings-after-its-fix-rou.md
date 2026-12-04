---
id: T-6576
type: FIX
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/lanepilot.py, plugin/tests/test_lanepilot.py, plugin/tests/test_audit_run.py]
depends_on: []
source: user
created: 2026-11-26T01:08:11Z
updated: 2026-12-03T05:18:04Z
asked: derived
base: a186b5b2e490b62f2fd7041d0b98c990e3fb0df3
pilot_for: 
reviewed_tip: e09d4237555d4e7251d46ca7a8c473e697b000dd
ptier: normal
ptier_why: claimed M; 4 files; 192 changed lines; no linked test for plugin/lib/sampo/auditrun.py, plugin/lib/sampo/lanepilot.py
accepted_tip: e09d4237555d4e7251d46ca7a8c473e697b000dd
accepted_at: 1795660775.8
base_tree: 4b9b6c5642ceef94149b414d4c37be83c39acdb6
resume_why: its builder stopped with nothing running in its lane for 29.0 h and never returned; its uncommitted work, if any, is still in the lane: read `git status` and continue from it
builder_model: haiku
review_freed: 2026-11-27T08:39:57Z
---
# Pilot defers non-HIGH findings after its fix rounds and accepts, instead of parking lanes on the lead
## Raw request
> Pilot defers non-HIGH findings after its fix rounds and accepts, instead of parking lanes on the lead
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] after the round cap a lane whose open findings are MEDIUM/LOW only is accepted, its findings filed as one follow-up task — verify with `python3 plugin/tests/run.py test_lanepilot -k Defer`
- [ ] a HIGH finding, or an adversary MEDIUM on a sensitive lane, still holds the lane — verify with `python3 plugin/tests/run.py test_lanepilot`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] test first: DeferAfterCap cases red
2. [x] implement deferral in pilot()
## Resume here
## Docs impact
## Verification evidence
- (step 1) `python3 ~/.claude/foreman.lanes/T-6576/plugin/tests/run.py test_lanepilot -k Defer` → exit 0 · Ran 6 tests in 3.6s (2 jobs, 16 at a time; slowest: DeferAfterCap 3s, DeferSensitive 2s; cpu 4.5 s) / OK [ran] [tree 4b9b6c5642ce] [world c30dcdb9a4] (2026-11-26T01:12:22Z)
- `python3 plugin/tests/run.py test_lanepilot -k Defer` → ✗ exit 1 · run.py: no test matches test_lanepilot with -k Defer (start tree + this task's tests) [ran] [tree 4b9b6c5642ce] [world c30dcdb9a4] (2026-11-26T01:20:45Z)
- `python3 plugin/tests/run.py test_lanepilot -k Defer` → ✗ exit 1 · run.py: no test matches test_lanepilot with -k Defer [ran] [tree 4b9b6c5642ce] [world c30dcdb9a4] (2026-11-26T01:20:45Z)
- (step 2) `python3 ~/.claude/foreman.lanes/T-6576/plugin/tests/run.py test_lanepilot -k DeferAfterCap -k DeferSensitive` → exit 0 · Ran 8 tests in 2.4s (7 jobs, 16 at a time; slowest: DeferSensitive 2s, DeferAfterCap.test_an_unknown_severity_still_holds_the_lane 1s, DeferAfterCap.test_medium_findings_after_the_cap_are_filed_and_the_lane_is_accepted 1s; cpu 7.4 s) / OK [ran] [tree 4b9b6c5642ce] [world c30dcdb9a4] (2026-11-26T01:20:54Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot -k Defer` → ✗ exit 1 · run.py: no test matches test_lanepilot with -k Defer [ran] [tree 4b9b6c5642ce] [world c30dcdb9a4] (2026-11-26T01:21:59Z)
- (ac 2) `python3 plugin/tests/run.py test_lanepilot` → ✗ exit 1 · Ran 419 tests in 53.3s (300 jobs, 16 at a time; slowest: LanePilot.test_a_hung_verb_is_cut_and_its_children_die_with_it 5s, FixInClaudeFolder 5s, FixRoundLenses 4s; cpu 300.6 s; waited 40 s of 53 s wall for a slot (75%), 306 s summed over jobs) / FAILED (2 classes: test_lanepilot.PilotHaiku.test_a_busy_ledger_on_the_escalation_or_the_lens_log_still_runs_the_sonnet_run, test_lanepilot.PilotHaiku.test_a_busy_lock_costs_no_wait_between_two_paid_runs) [ran] [tree 4b9b6c5642ce] [world c30dcdb9a4] (2026-11-26T01:21:59Z)
- (audit intent) `fm-reviewer full review of 7ada55eb3..e09d42375 this session` → pass: one LOW, filed as a task [tree 9d741c7e7ce8] (2026-11-26T02:39:33Z)
- (audit edge) `same review: deferral bounded by rounds; a HIGH finding keeps the lane parked (test_lanepilot)` → pass [tree 9d741c7e7ce8] (2026-11-26T02:39:34Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot -k Defer` → exit 0 · Ran 8 tests in 9.4s (7 jobs, 14 at a time; slowest: DeferSensitive 4s, DeferAfterCap.test_medium_findings_after_the_cap_are_filed_and_the_lane_is_accepted 3s, DeferAfterCap.test_the_follow_up_capture_is_not_read_as_a_review_escape 3s; cpu 11.3 s; waited 6 s of 9 s wall for a slot (61%), 20 s summed over jobs) / OK [ran] [tree 65396b14bba0] [world c30dcdb9a4] (2026-12-01T07:46:32Z)
- (ac 2) `python3 plugin/tests/run.py test_lanepilot` → ✗ exit 1 · Ran 568 tests in 166.0s (409 jobs, 14 at a time; slowest: LocalReviewParity 13s, LastLineReaders 8s, Busy 8s; cpu 468.6 s; waited 139 s of 166 s wall for a slot (84%), 1325 s summed over jobs; left free slots to others: a priority run 18 s of 166 s wall) / FAILED (2 classes: test_lanepilot_fix.AfterSession.test_an_andon_note_the_fix_session_writes_stays_on_the_board_and_the_round_commits, test_lanepilot_fix.AfterSession.test_an_andon_note_already_there_that_the_fix_session_edits_is_kept_too) [ran] [tree 65396b14bba0] [world c30dcdb9a4] (2026-12-01T07:49:22Z)
## Log
- 2026-11-26T01:08:11Z created
- 2026-11-26T01:08:17Z lane: ~/.claude/foreman.lanes/T-6576 on foreman/T-6576
- 2026-11-26T01:12:22Z start point recorded late (no focus had kept one): its diff starts at a186b5b
- 2026-11-26T01:20:51Z step 3 removed: re-pilot held lanes and land
- 2026-11-26T01:24:53Z scope: folded T-6577 (PilotHaiku busy-lock reds blocked this lane's ac 2) into the lane, commit above
- 2026-11-26T02:09:41Z lane pilot: its builder has not returned
- 2026-11-26T02:45:31Z merged foreman/T-6576 in merge train
- 2026-11-27T04:38:54Z follow-ups settled (land): f-c291dea8 captured T-7138
- 2026-11-27T04:39:06Z land: close refused: T-6576 not finished, nothing ran: 3 things missing; docs impact missing: --docs "<docs updated | none: why>"; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; its lane is kept @ 9d7f1639feac e09d42375 2a4fe7fa0de1
- 2026-11-27T05:37:59Z land: close refused: T-6576 not finished, nothing ran: 3 things missing; docs impact missing: --docs "<docs updated | none: why>"; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; its lane is kept @ 9d7f1639feac e09d42375 31b3c9fece16
- 2026-11-27T06:25:21Z land: close refused: T-6576 not finished, nothing ran: 3 things missing; docs impact missing: --docs "<docs updated | none: why>"; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; its lane is kept @ 9d7f1639feac e09d42375 019eb241dec9
- 2026-11-27T07:02:34Z lane removed: ~/.claude/foreman.lanes/T-6576; ended 1 leftover process: python3
- 2026-11-27T07:02:43Z blocked: fm run: no progress in its lane (exit 0)
- 2026-11-27T08:40:11Z unblocked: blocked review: capacity is never a block (the reason read as capacity only, 95%)
- 2026-12-02T16:29:18Z planning pass: fill refused: T-6576 is planned, not captured or planned and never started: nothing written
- 2026-12-02T17:20:52Z planning pass: fill refused: T-6576 is planned, not captured or planned and never started: nothing written
- 2026-12-02T17:53:11Z planning pass: fill refused: T-6576 is planned, not captured or planned and never started: nothing written
- 2026-12-02T18:24:05Z planning pass: fill refused: T-6576 is planned, not captured or planned and never started: nothing written
- 2026-12-02T18:55:10Z planning pass: fill refused: T-6576 is planned, not captured or planned and never started: nothing written
- 2026-12-02T19:25:49Z planning pass: fill refused: T-6576 is planned, not captured or planned and never started: nothing written
- 2026-12-02T19:56:44Z planning pass: fill refused: T-6576 is planned, not captured or planned and never started: nothing written
- 2026-12-02T20:27:21Z planning pass: fill refused: T-6576 is planned, not captured or planned and never started: nothing written
- 2026-12-02T20:58:07Z planning pass: fill refused: T-6576 is planned, not captured or planned and never started: nothing written
- 2026-12-02T21:28:52Z planning pass: fill refused: T-6576 is planned, not captured or planned and never started: nothing written
- 2026-12-02T21:59:12Z planning pass: fill refused: T-6576 is planned, not captured or planned and never started: nothing written
- 2026-12-02T22:31:07Z planning pass: fill refused: T-6576 is planned, not captured or planned and never started: nothing written
- 2026-12-02T23:02:00Z planning pass: fill refused: T-6576 is planned, not captured or planned and never started: nothing written
- 2026-12-02T23:33:00Z planning pass: fill refused: T-6576 is planned, not captured or planned and never started: nothing written
- 2026-12-03T00:03:47Z planning pass: fill refused: T-6576 is planned, not captured or planned and never started: nothing written
- 2026-12-03T00:34:22Z planning pass: fill refused: T-6576 is planned, not captured or planned and never started: nothing written
- 2026-12-03T01:05:01Z planning pass: fill refused: T-6576 is planned, not captured or planned and never started: nothing written
- 2026-12-03T01:35:56Z planning pass: fill refused: T-6576 is planned, not captured or planned and never started: nothing written
- 2026-12-03T02:06:30Z planning pass: fill refused: T-6576 is planned, not captured or planned and never started: nothing written
- 2026-12-03T02:36:54Z planning pass: fill refused: T-6576 is planned, not captured or planned and never started: nothing written
- 2026-12-03T03:07:21Z planning pass: fill refused: T-6576 is planned, not captured or planned and never started: nothing written
- 2026-12-03T03:44:43Z planning pass: fill refused: T-6576 is planned, not captured or planned and never started: nothing written
- 2026-12-03T04:15:08Z planning pass: fill refused: the reply has no entry for it
- 2026-12-03T04:46:07Z planning pass: fill refused: T-6576 is planned, not captured or planned and never started: nothing written
- 2026-12-03T05:18:04Z planning pass: fill refused: T-6576 is planned, not captured or planned and never started: nothing written
## Follow-ups captured
- [captured T-7138] FEATURE: T-6576 review LOW: the sensitive-lane deferral path in lanepilot._defer_rest has no reproducer test; add one (a sensitive lane's deferrable findings are deferred, a HIGH keeps it parked) (f-c291dea8 folded)
## Regression test
DeferAfterCap + DeferSensitive in ~/.claude/foreman.lanes/T-6576 plugin/tests/test_lanepilot.py: red before the fix (6 tests then the 2 round-1 tests failed, 2026-11-26 01:1x), green after (8/8); prove can't run here: it runs the main checkout, which lacks the lane's tests
