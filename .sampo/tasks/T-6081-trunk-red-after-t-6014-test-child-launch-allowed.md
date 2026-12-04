---
id: T-6081
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-23T01:37:00Z
updated: 2026-11-23T02:29:56Z
asked: derived
builder_model: sonnet
base: 62cdc0799fc814ae64ac64a510c25347b8b76ee1
base_tree: e5d9927a520cf3ca9efce4a9cfb538535b5f9de4
predict_minutes: 18
predict_attempts: 1
plan0_at: 2026-11-23T01:37:20Z
plan0_scope: []
builder_returned: 2026-11-23T01:42:01Z
pilot_for: 2026-11-23T01:42:01Z
review_tree: 797acac189c9
reviewed_tip: 1799cb67f00d5b10f582cae5e20a11590fbfab6f
ptier: trivial
ptier_why: tests only
accepted_tip: 1799cb67f00d5b10f582cae5e20a11590fbfab6f
accepted_at: 1795398134.8
pilot_tip: 1799cb67f00d5b10f582cae5e20a11590fbfab6f
pilot_done_for: 2026-11-23T01:42:01Z
pilot_done_tip: 1799cb67f00d5b10f582cae5e20a11590fbfab6f
pilot_outcome: changes
lane_stop: merged 2026-11-23T02:01:20Z
verified: strong
---
# Trunk red after T-6014: test_child_launch ALLOWED names pilotsig.py::_stuck not ::words, and test_lanepilot_trigger Resolve give-up shape reads 'none' not 'failed'
## Raw request
> Trunk red after T-6014: test_child_launch ALLOWED names pilotsig.py::_stuck not ::words, and test_lanepilot_trigger Resolve give-up shape reads 'none' not 'failed'
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] test_child_launch and test_lanepilot_trigger pass on the trunk — verify with `python3 plugin/tests/run.py test_child_launch test_lanepilot_trigger`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] reproduce both on foreman/build, fix the ALLOWED entry and the give-up shape at their cause
## Resume here
## Docs impact
none: test-only fix
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_child_launch test_lanepilot_trigger` → ✗ exit 1 · Ran 109 tests in 52.4s (87 jobs, 16 at a time; slowest: LaunchSites.test_the_lists_hold_no_stale_site_and_every_reason_is_a_sentence 9s, LaunchSites.t … nch_is_routed_through_the_hardened_launcher_or_allowed_with_a_reason 8s, LanePilot.test_a_hung_verb_is_cut_and_its_children_die_with_it 5s; cpu 60.4 s; waited 8 s of 52 s wall for a slot (15%), 60 s summed over jobs) / FAILED (2 classes: test_child_launch.LaunchSites.test_the_lists_hold_no_stale_site_and_every_reason_is_a_sentence, test_child_launch.LaunchSites.test_every_launch_is_routed_through_the_hardened_launcher_or_allowed_with_a_reason) [ran] [tree cbcaa1316835] [world c30dcdb9a4] (2026-11-23T01:38:20Z)
- (ac 1) `python3 plugin/tests/run.py test_child_launch test_lanepilot_trigger` → exit 0 · Ran 33 tests in 25.6s (11 jobs, 16 at a time; slowest: LaunchSites.test_every_launch_is_routed_through_the_hardened_launcher_or_allowed_with_a_reason 8s, LaunchSites.test_the_lists_hold_no_stale_site_and_every_reason_is_a_sentence 8s, PlantedConfig 0s; cpu 32.6 s); 76 more green in the cache / OK [ran] [tree 45e09f1572f0] [world c30dcdb9a4] (2026-11-23T01:38:52Z)
- (step 1) `python3 plugin/tests/run.py test_child_launch test_lanepilot_trigger` → exit 0 · Ran 33 tests in 25.6s (11 jobs, 16 at a time; slowest: LaunchSites.test_every_launch_is_routed_through_the_hardened_launcher_or_allowed_with_a_reason 8s, LaunchSites.test_the_lists_hold_no_stale_site_and_every_reason_is_a_sentence 8s, PlantedConfig 0s; cpu 32.6 s); 76 more green in the cache / OK [ran] [tree 45e09f1572f0] [world c30dcdb9a4] (2026-11-23T01:38:52Z)
- (ac 1) `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_lanepilot_trigger test_child_launch` → exit 0 · Ran 109 tests in 61.8s (87 jobs, 16 at a time; slowest: LaunchSites.test_the_lists_hold_no_stale_site_and_every_reason_is_a_sentence 8s, LaunchSites.test_every_launch_is_routed_through_the_hardened_launcher_or_allowed_with_a_reason 7s, LanePilot.test_a_hung_verb_is_cut_and_its_children_die_with_it 5s; cpu 37.8 s; waited 60 s of 62 s wall for a slot (97%), 640 s summed over jobs; left free slots to others: a priority run 1 s of 62 s wall) / OK [ran] [tree 797acac189c9] [world c30dcdb9a4] (2026-11-23T01:40:47Z)
- (step 1) `python3 plugin/tests/run.py test_child_launch test_lanepilot_trigger` → exit 0 · Ran 76 tests in 31.4s (76 jobs, 16 at a time; slowest: LanePilot.test_a_hung_verb_is_cut_and_its_children_die_with_it 5s, LanePilot.test_Resolve_give_up_names_a_run_cut_at_its_time_limit 1s, LanePilot.test_Resolve_give_up_names_the_conflict_shape_where_it_is_known 1s; cpu 39.1 s; waited 14 s of 31 s wall for a slot (43%), 150 s summed over jobs); 33 more green in the cache / OK [ran] [tree 797acac189c9] [world c30dcdb9a4] (2026-11-23T01:41:21Z)
- (audit intent) `lead read the 8-line test-only diff: ALLOWED key names the nested words() launch-message site; give_up(tip=True) puts the lane on the main checkout's commit` → ok [tree 797acac189c9] (2026-11-23T01:42:13Z)
- (audit edge) `removes the same-second clock race between two init commits; reproduced with FOREMAN_NO_TEST_CACHE=1; both modules green uncached` → ok [tree 797acac189c9] (2026-11-23T01:42:13Z)
- (audit maintainer) `comment says why the lane is reset; no production change` → ok [tree 797acac189c9] (2026-11-23T01:42:13Z)
- (ac 1) `python3 plugin/tests/run.py test_child_launch test_lanepilot_trigger` → exit 0 · Ran 109 tests in 19.7s (87 jobs, 16 at a time; slowest: LaunchSites.test_the_lists_hold_no_stale_site_and_every_reason_is_a_sentence 7s, LaunchSites.test_every_launch_is_routed_through_the_hardened_launcher_or_allowed_with_a_reason 6s, LanePilot.test_a_hung_verb_is_cut_and_its_children_die_with_it 5s; cpu 49.1 s) / OK [ran] [tree 82e56e8f00c3] [world c30dcdb9a4] (2026-11-23T02:02:32Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 1799cb67f)` → as recorded before the merge, after lane tip 1799cb67f [tree 82e56e8f00c3] (2026-11-23T02:02:32Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 1799cb67f)` → as recorded before the merge, after lane tip 1799cb67f [tree 82e56e8f00c3] (2026-11-23T02:02:32Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 1799cb67f)` → as recorded before the merge, after lane tip 1799cb67f [tree 82e56e8f00c3] (2026-11-23T02:02:32Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 1799cb67f)` → as recorded before the merge, after lane tip 1799cb67f [tree 82e56e8f00c3] (2026-11-23T02:02:32Z)
## Log
- 2026-11-23T01:37:00Z created
- 2026-11-23T01:37:10Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6081.builder.md
- 2026-11-23T01:37:20Z focused
- 2026-11-23T01:37:20Z predicted from its closes: 18 min, 1 attempt(s)
- 2026-11-23T01:42:02Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught, lenses
- 2026-11-23T02:01:20Z merged worktree-agent-a25180ee3facfdae5 in merge train
- 2026-11-23T02:02:36Z done
- 2026-11-23T02:02:36Z land: close commit pending
- 2026-11-23T02:29:55Z committed efd88eccd (1 file)
- 2026-11-23T02:29:56Z land: close committed
- 2026-11-23T02:29:56Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a25180ee3facfdae5
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5506 [FIX M, done, 3 steps] Trunk is red in five places, which makes every lane's run noisy and starts bisects:… — lesson: A red trunk class that every builder notices…
- T-5796 [FIX S, active, 1 steps] Trunk shape reds after the night trains: alias shims (fmpulse, fmtargets, fmdeadfeatures, fmpilotsig), unclassified env names (LANE_PILOT…
- T-5960 [PERFORMANCE L, planned, 1 steps] Lanes run end to end without the lead: headless builders, the pilot runs review, fix rounds and accept, the lead gets one digest
- decision 2026-11-18: [costly] [confidence: 75%] [revisit: after 2026-11-19] Train 3 takes 41 lanes with T-4976 (CI red on main) first; T-4938, T-3365, T-3010, T-4968 go …
## Close fields
CHANGELOG: Fixed the trunk-red test_child_launch ALLOWED entry (the launch site is pilotsig.py::words, not ::_stuck) and the clock-dependent give-up shape test, which now puts the lane on the main checkout's commit instead of relying on two init commits made in the same second (T-6081).
TITLE: Trunk red: launch-site ALLOWED entry and a clock-dependent give-up shape test (T-6081)
LESSON: A test that compares commit ids from two repos made separately passes only when both commits land in the same second; make the two share the commit.
NUMBERS: none: test-only fix
DOCS: none: test-only fix
WHY-NOT-CAUGHT: none: the shape test passed whenever its two init commits shared a second, and the launch-site list is checked only by test_child_launch, which T-6014 did not run
LENSES: cost: test-only, two small git calls per give_up(tip=True) x a few tests x ~100 agents; error: fails closed (check=True raises in the test); races: removes the same-second clock race between two init commits; test: test_lanepilot_trigger.LanePilot.test_Resolve_give_up_names_the_conflict_shape_where_it_is_known; input: none, local temp repos only
## Measurements
none: test-only fix
## Why not caught
none: the shape test passed whenever its two init commits shared a second, and the launch-site list is checked only by test_child_launch, which T-6014 did not run
## Lessons
- A test that compares commit ids from two repos made separately passes only when both commits land in the same second; make the two share the commit.
## Files touched
- plugin/tests/test_child_launch.py
- plugin/tests/test_lanepilot_trigger.py
