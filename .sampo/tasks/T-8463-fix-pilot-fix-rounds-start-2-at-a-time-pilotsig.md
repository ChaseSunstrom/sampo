---
id: T-8463
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-29T23:31:36Z
updated: 2026-11-30T03:32:33Z
asked: derived
builder_model: haiku
base: 02125930595c0c2fbbcc3c3df9fa04e8702f43f7
base_tree: 3637de06aeb9b112ae389784a80ef2c2268dcd34
predict_minutes: 14
predict_attempts: 1
plan0_at: 2026-11-29T23:36:13Z
plan0_scope: []
builder_returned: 2026-11-29T23:40:14Z
returned_tip: b0a7d0e650e2e0409df64bf0c47f10a56bf2d833
pilot_for: 2026-11-29T23:40:14Z
reviewed_tip: b0a7d0e650e2e0409df64bf0c47f10a56bf2d833
ptier: small
ptier_why: claimed S
accepted_tip: b0a7d0e650e2e0409df64bf0c47f10a56bf2d833
accepted_at: 1795995795.3
review_tree: c3292abd52f8
pilot_outcome: accepted
pilot_reason: 
pilot_done_for: 2026-11-29T23:40:14Z
pilot_done_tip: 27c1cb65854f657d7d0201834dabffedbd5d93ab
pilot_done_at: 2026-11-29T23:43:16Z
lane_stop: merged 2026-11-30T03:29:38Z
verified: strong
---
# FIX: pilot fix rounds start 2 at a time (pilotsig.MAX_LIVE = 2): 8 conflicted and 2 parked lanes wait in line while 30 lanes sit accepted; raise to 6, still held by BUDGET_STOP
## Raw request
> FIX: pilot fix rounds start 2 at a time (pilotsig.MAX_LIVE = 2): 8 conflicted and 2 parked lanes wait in line while 30 lanes sit accepted; raise to 6, still held by BUDGET_STOP
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] pilotsig.MAX_LIVE is 6 and a seventh resolver start waits quietly while six run — verify with `python3 -m unittest plugin.tests.test_lanepilot_trigger`
- [x] Existing pilot behaviour holds — verify with `python3 -m unittest plugin.tests.test_lanepilot_trigger plugin.tests.test_pilotsig`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] Write a failing test in plugin/tests/test_lanepilot_trigger.py: with five resolvers held, a sixth lane's tick starts (today it waits at 2)
2. [x] Set MAX_LIVE = 6 in plugin/lib/sampo/pilotsig.py, update its comment and the module docstring's count; keep the existing MAX_LIVE-patched tests as they are
3. [x] Run the criteria green; add the CHANGELOG line
## Resume here
## Docs impact
none: pilot internals; the MAX_LIVE comment carries it
## Verification evidence
- (audit intent) `read the whole diff 6f55c5dc8d..27c1cb6585: one constant in pilotsig.py and a boundary test` → MAX_LIVE 6 is the only behaviour change; budget_high (80 percent) and the claim lock still gate every start, per-run 60 turns and 5 USD unchanged [tree c3292abd52f8] (2026-11-29T23:40:44Z)
- (audit edge) `read the new test and the pinned old test` → five held starts the sixth, six held starts none; the old two-run test is pinned with MAX_LIVE 2 so the cap logic stays covered [tree c3292abd52f8] (2026-11-29T23:40:44Z)
- (ac 1) `python3 -m unittest plugin.tests.test_lanepilot_trigger` → exit 0 · Ran 0 tests in 18.1s (0 jobs, 16 at a time; slowest: ; cpu 13.5 s); 96 more green in the cache / OK [ran] [tree c3292abd52f891e5b87b1f750b910fe6abeaee8c] [world c30dcdb9a4] (2026-11-29T23:41:21Z)
- (ac 2) `python3 -m unittest plugin.tests.test_lanepilot_trigger plugin.tests.test_pilotsig` → exit 0 · Ran 23 tests in 45.0s (23 jobs, 16 at a time; slowest: HeadlessEdit.test_no_lane_named_refuses_every_write_even_inside_the_lane 10s, HeadlessEdit.test_the_run_is_confined_from_the_trunk_checkout_as_its_cwd 4s, HeadlessEdit.test_the_run_is_confined_from_a_nested_git_repo_it_made_under_the_lane 3s; cpu 37.4 s; waited 15 s of 45 s wall for a slot (33%), 141 s summed over jobs); 128 more green in the cache / OK [ran] [tree c3292abd52f891e5b87b1f750b910fe6abeaee8c] [world c30dcdb9a4] (2026-11-29T23:41:21Z)
- `python3 -m unittest plugin.tests.test_lanepilot_trigger.LanePilot.test_PilotAtPark_six_resolvers_run_and_a_seventh_waits` → ✗ exit 1 · Ran 1 tests in 21.4s (1 jobs, 16 at a time; slowest: LanePilot 0s; cpu 19.2 s) / FAILED (1 classes: test_lanepilot_trigger.LanePilot) (start tree + this task's tests) [ran] [tree c3292abd52f8] [world c30dcdb9a4] (2026-11-29T23:41:40Z)
- `python3 -m unittest plugin.tests.test_lanepilot_trigger.LanePilot.test_PilotAtPark_six_resolvers_run_and_a_seventh_waits` → exit 0 · Ran 0 tests in 13.9s (0 jobs, 16 at a time; slowest: ; cpu 12.9 s); 77 more green in the cache / OK [ran] [tree c3292abd52f8] [world c30dcdb9a4] (2026-11-29T23:41:40Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree c3292abd52f8] (2026-11-29T23:43:11Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree c3292abd52f8] (2026-11-29T23:43:11Z)
- (ac 1) `python3 -m unittest plugin.tests.test_lanepilot_trigger` → exit 0 · Ran 96 tests in 64.8s (4 jobs, 16 at a time; slowest: LanePilot 37s, ChangesAskedRelay 5s, ClosedUnmerged 4s; cpu 35.9 s) / OK [ran] [tree aaa320e8bd56] [world c30dcdb9a4] (2026-11-30T03:32:02Z)
- (ac 2) `python3 -m unittest plugin.tests.test_lanepilot_trigger plugin.tests.test_pilotsig` → exit 0 · Ran 55 tests in 32.3s (47 jobs, 16 at a time; slowest: HeadlessEdit.test_no_lane_named_refuses_every_write_even_inside_the_lane 6s, HeadlessEdit.test_the_run_is_confined_from_the_trunk_checkout_as_its_cwd 2s, HeadlessEdit.test_the_run_is_confined_from_a_nested_git_repo_it_made_under_the_lane 2s; cpu 43.9 s; left free slots to others: fair share 2 s of 32 s wall); 96 more green in the cache / OK [ran] [tree aaa320e8bd56] [world c30dcdb9a4] (2026-11-30T03:32:02Z)
- (step 1) `python3 -m unittest plugin.tests.test_lanepilot_trigger` → exit 0 · Ran 96 tests in 64.8s (4 jobs, 16 at a time; slowest: LanePilot 37s, ChangesAskedRelay 5s, ClosedUnmerged 4s; cpu 35.9 s) / OK [ran] [tree aaa320e8bd56] [world c30dcdb9a4] (2026-11-30T03:32:02Z)
- (step 2) `python3 -m unittest plugin.tests.test_lanepilot_trigger` → exit 0 · Ran 96 tests in 64.8s (4 jobs, 16 at a time; slowest: LanePilot 37s, ChangesAskedRelay 5s, ClosedUnmerged 4s; cpu 35.9 s) / OK [ran] [tree aaa320e8bd56] [world c30dcdb9a4] (2026-11-30T03:32:02Z)
- (step 3) `python3 -m unittest plugin.tests.test_lanepilot_trigger` → exit 0 · Ran 96 tests in 64.8s (4 jobs, 16 at a time; slowest: LanePilot 37s, ChangesAskedRelay 5s, ClosedUnmerged 4s; cpu 35.9 s) / OK [ran] [tree aaa320e8bd56] [world c30dcdb9a4] (2026-11-30T03:32:02Z)
- `fm prove --infra` → exit 0 · pass     research/formal/run.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree aaa320e8bd56] [world c30dcdb9a4] (2026-11-30T03:32:02Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip b0a7d0e650)` → as recorded before the merge, after lane tip b0a7d0e650 [tree aaa320e8bd56] (2026-11-30T03:32:02Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip b0a7d0e650)` → as recorded before the merge, after lane tip b0a7d0e650 [tree aaa320e8bd56] (2026-11-30T03:32:02Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip b0a7d0e650)` → as recorded before the merge, after lane tip b0a7d0e650 [tree aaa320e8bd56] (2026-11-30T03:32:02Z)
## Log
- 2026-11-29T23:31:36Z created
- 2026-11-29T23:35:14Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-8463.builder.md
- 2026-11-29T23:36:13Z focused
- 2026-11-29T23:36:13Z predicted from its closes: 14 min, 1 attempt(s)
- 2026-11-29T23:36:25Z focused
- 2026-11-30T03:29:38Z merged worktree-agent-ab1bc5aee81e89375 in merge train
- 2026-11-30T03:32:11Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-30T03:32:17Z done
- 2026-11-30T03:32:17Z land: close commit pending
- 2026-11-30T03:32:31Z committed cf3fd0a180 (1 file)
- 2026-11-30T03:32:33Z land: close committed
- 2026-11-30T03:32:33Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-ab1bc5aee81e89375
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5960 [PERFORMANCE M, active, 3 steps] Lanes run end to end without the lead: headless builders, the pilot runs review, fix rounds and accept, the lead gets one digest
- T-6764 [FIX M, blocked, 8 steps] Batch: A land that parks a lane records only l…; Lane checks end 'cut off twice' under s…; Sampo check --affected ends …
- T-7310 [FIX M, planned, 3 steps] Review-held lanes resume their builder: keyed on changes_asked, own budget, uncommitted work taken in
- decision 2026-11-27: T-4013: a --first lane held for review says held: <reason>, not the catch-all; a lane whose tip moved past a conflict still waits for a review of th…
## Close fields
CHANGELOG: The lane pilot runs up to 6 headless conflict resolvers at once instead of 2, so conflicted lanes stop queueing behind each other while accepted lanes wait to land.
TITLE: Lane pilot runs up to 6 conflict resolvers at once (T-8463)
LESSON: a concurrency cap chosen when lanes were few must be revisited as the lane count grows; pin the new edge in a test (six run, a seventh waits)
NUMBERS: resolver runs alive at once 2 -> 6; at filing, conflicted lanes waited on 2 slots while 30 accepted lanes sat (to be measured again after landing); per-run limits unchanged (60 turns, 5 USD)
DOCS: none: pilot internals; the MAX_LIVE comment carries it
WHY-NOT-CAUGHT: none: a tuning limit, not a defect; the old test pinned 2 as intended and now pins it explicitly
## Measurements
resolver runs alive at once 2 -> 6; at filing, conflicted lanes waited on 2 slots while 30 accepted lanes sat (to be measured again after landing); per-run limits unchanged (60 turns, 5 USD)
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Why not caught
none: a tuning limit, not a defect; the old test pinned 2 as intended and now pins it explicitly
## Lessons
- a concurrency cap chosen when lanes were few must be revisited as the lane count grows; pin the new edge in a test (six run, a seventh waits)
## Files touched
- plugin/tests/test_lanepilot_trigger.py
- plugin/lib/sampo/pilotsig.py
