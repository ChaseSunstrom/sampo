---
id: T-5876
type: PERFORMANCE
tier: S
status: done
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-22T15:53:42Z
updated: 2026-11-22T16:27:02Z
asked: derived
builder_model: sonnet
base: 5b9cdc67c4cd63311eac439663c6fb0773fb5497
base_tree: 19c7c5ff9a2b3180d0efe1ddb6fa1dc03436e5ae
predict_minutes: 14
predict_attempts: 1
plan0_at: 2026-11-22T15:59:29Z
plan0_scope: []
pilot_for: 2026-11-22T16:11:09Z
review_tree: f1b672f2128d
builder_returned: 2026-11-22T16:11:09Z
reviewed_tip: 5e5eb6ba67cb6c7e72bb83b06ac02f93c0827af0
ptier: small
ptier_why: claimed S
accepted_at: 1795363885.3
lane_stop: merged 2026-11-22T16:23:20Z
verified: strong
unproven: [perf-typed]
---
# Lane pilot starts only at land end: 5 lanes parked at 09:23 train start wait for the land to finish (30-60 min), and a finished resolver never starts the next
## Raw request
> Lane pilot starts only at land end: 5 lanes parked at 09:23 train start wait for the land to finish (30-60 min), and a finished resolver never starts the next
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] a conflict park starts its resolver at park time (note_park calls the pilot for that lane), and a resolver run's end calls pilotsig.tick so a park waiting on MAX_LIVE starts at once; RESOLVE_TRIES and MAX_LIVE still bound it — verify with `python3 plugin/tests/run.py test_lanepilot_trigger test_lane_land -k PilotAtPark`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] red test: a land that parks a lane at a train's start calls pilotsig.resolve for it before the train ends (today only _pilot_parks at the land's end, train.py:4094)
2. [x] red test: resolve_run's end (returned or failed) calls tick(p) once; with MAX_LIVE held it starts none
3. [x] note_park: after mark_park, _pilot_parks(p, [(i, w)]) for a conflict kind, never raising into the land
## Resume here
## Docs impact
none: no user-facing verb or surface changed; the behaviour is in the docstrings of `_pilot_parks` and `_then_tick`.
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_lanepilot_trigger test_lane_land -k PilotAtPark 2>&1 | tail -40` → ✗ exit 1 · Ran 6 tests in 19.3s (5 jobs, 16 at a time; slowest: PilotAtPark 6s, LanePilot.test_PilotAtPark_a_failed_run_ends_with_one_tick_not_one_per_try 1s, LanePilot.test_PilotAtPark_a_returned_run_ends_with_one_tick_after_its_claim_is_dropped 0s; cpu 9.5 s) / FAILED (3 classes: test_lanepilot_trigger.LanePilot.test_PilotAtPark_a_failed_run_ends_with_one_tick_not_one_per_try, test_lanepilot_trigger.LanePilot.test_PilotAtPark_a_returned_run_ends_with_one_tick_after_its_claim_is_dropped, test_lane_land.PilotAtPark) [ran] [tree 49f4da7f2f75] [world c30dcdb9a4] (2026-11-22T16:01:12Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot_trigger test_lane_land -k PilotAtPark 2>&1 | tail -30` → exit 0 · Ran 6 tests in 8.6s (5 jobs, 16 at a time; slowest: PilotAtPark 7s, LanePilot.test_PilotAtPark_a_tick_that_raises_never_costs_the_run_its_answer 1s, LanePilot.test_PilotAtPark_a_failed_run_ends_with_one_tick_not_one_per_try 0s; cpu 6.1 s) / OK [ran] [tree f1b672f2128d] [world c30dcdb9a4] (2026-11-22T16:01:39Z)
- (step 1) `python3 plugin/tests/run.py test_lanepilot_trigger test_lane_land -k PilotAtPark 2>&1 | tail -30` → exit 0 · Ran 6 tests in 8.6s (5 jobs, 16 at a time; slowest: PilotAtPark 7s, LanePilot.test_PilotAtPark_a_tick_that_raises_never_costs_the_run_its_answer 1s, LanePilot.test_PilotAtPark_a_failed_run_ends_with_one_tick_not_one_per_try 0s; cpu 6.1 s) / OK [ran] [tree f1b672f2128d] [world c30dcdb9a4] (2026-11-22T16:01:39Z)
- (step 1) `python3 plugin/tests/run.py test_lane_land -k PilotAtPark` → exit 0 · Ran 2 tests in 5.3s (2 jobs, 16 at a time; slowest: PilotAtPark.test_a_pilot_that_raises_never_costs_the_land 4s, PilotAtPark.test_a_conflict_park_asks_the_pilot_before_the_next_train_starts 4s; cpu 5.3 s) / OK [ran] [tree f1b672f2128d] [world c30dcdb9a4] (2026-11-22T16:03:36Z)
- (step 2) `python3 plugin/tests/run.py test_lanepilot_trigger -k PilotAtPark` → exit 0 · Ran 4 tests in 2.0s (4 jobs, 16 at a time; slowest: LanePilot.test_PilotAtPark_a_failed_run_ends_with_one_tick_not_one_per_try 1s, LanePilot.test_PilotAtPark_a_park_waiting_on_max_live_starts_when_a_run_frees_its_place 0s, LanePilot.test_PilotAtPark_a_tick_that_raises_never_costs_the_run_its_answer 0s; cpu 2.1 s) / OK [ran] [tree f1b672f2128d] [world c30dcdb9a4] (2026-11-22T16:03:39Z)
- (step 3) `python3 plugin/tests/run.py test_lanepilot_trigger test_lane_land -k PilotAtPark` → exit 0 · Ran 6 tests in 5.0s (6 jobs, 16 at a time; slowest: PilotAtPark.test_a_conflict_park_asks_the_pilot_before_the_next_train_starts 3s, PilotAtPark.test_a_pilot_that_raises_never_costs_the_land 3s, LanePilot.test_PilotAtPark_a_failed_run_ends_with_one_tick_not_one_per_try 1s; cpu 6.3 s) / OK [ran] [tree f1b672f2128d] [world c30dcdb9a4] (2026-11-22T16:03:45Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot_trigger test_lane_land -k PilotAtPark` → exit 0 · Ran 6 tests in 5.0s (6 jobs, 16 at a time; slowest: PilotAtPark.test_a_conflict_park_asks_the_pilot_before_the_next_train_starts 3s, PilotAtPark.test_a_pilot_that_raises_never_costs_the_land 3s, LanePilot.test_PilotAtPark_a_tick_that_raises_never_costs_the_run_its_answer 1s; cpu 6.4 s) / OK [ran] [tree f1b672f2128d] [world c30dcdb9a4] (2026-11-22T16:03:51Z)
- (audit intent) `sampo:fm-reviewer a084ff75ec869fea0` → approve with nits, 0 findings [tree f1b672f2128d] (2026-11-22T16:07:08Z)
- (audit adversary) `sampo:fm-reviewer a084ff75ec869fea0` → approve with nits, 1 finding [tree f1b672f2128d] (2026-11-22T16:07:08Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot_trigger test_lane_land -k PilotAtPark 2>&1 | tail -30` → ✗ exit 1 · Ran 9 tests in 10.7s (9 jobs, 16 at a time; slowest: PilotAtPark.test_a_conflict_park_asks_the_pilot_before_the_next_train_starts 3s, PilotAtPark.test_a_pilot_that_raises_never_costs_the_land 3s, PilotAtPark.test_a_paused_project_starts_no_resolver_at_the_park 1s; cpu 7.1 s; waited 6 s of 11 s wall for a slot (54%), 25 s summed over jobs) / FAILED (1 classes: test_lane_land.PilotAtPark.test_a_paused_project_starts_no_resolver_at_the_park) [ran] [tree b414d155dd7f] [world c30dcdb9a4] (2026-11-22T16:08:21Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot_trigger test_lane_land -k PilotAtPark 2>&1 | tail -25` → exit 0 · Ran 9 tests in 10.5s (9 jobs, 16 at a time; slowest: PilotAtPark.test_a_pilot_that_raises_never_costs_the_land 3s, PilotAtPark.test_a_conflict_park_asks_the_pilot_before_the_next_train_starts 3s, PilotAtPark.test_a_paused_project_starts_no_resolver_at_the_park 3s; cpu 8.5 s; waited 6 s of 11 s wall for a slot (59%), 40 s summed over jobs) / OK [ran] [tree 4b7125ed4841] [world c30dcdb9a4] (2026-11-22T16:08:39Z)
- (audit intent) `builder ran test_lanepilot_trigger (53 OK) and test_lane_land -k PilotAtPark (3 OK) after merging foreman/build; PilotAtPark red before the fix` → pass: a conflict park starts its resolver at park time and a finished resolver ticks the next waiting park; RESOLVE_TRIES and MAX_LIVE still bound it [tree 5e5d9f93090f] (2026-11-22T16:11:23Z)
- (audit adversary) `sonnet reviewer: recursion, MAX_LIVE, RESOLVE_TRIES, budget, pauses` → pass: round 2 added _off(p) so tick, resolve and spawn honour the project's own pause (unreadable meta counts as paused); a raised run releases its claim before the tick [tree 5e5d9f93090f] (2026-11-22T16:11:23Z)
- (audit edge) `checked a park whose mark fails and a tick with MAX_LIVE held` → pass: no pilot call until the land's end pass; a held MAX_LIVE starts none and the waiting park starts once a place frees [tree 5e5d9f93090f] (2026-11-22T16:11:24Z)
- (audit operator) `checked the land thread cost` → pass: park-time resolve is bounded by resolve's 5 s lock (3 tries) and a detached Popen; LockTimeout is caught [tree 5e5d9f93090f] (2026-11-22T16:11:24Z)
- (audit maintainer) `read _off, _then_tick and the tick docstring` → pass: one pause check shared by every pilot start; docstring lists the three callers [tree 5e5d9f93090f] (2026-11-22T16:11:24Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot_trigger test_lane_land -k PilotAtPark` → exit 0 · Ran 9 tests in 5.1s (9 jobs, 16 at a time; slowest: PilotAtPark.test_a_conflict_park_asks_the_pilot_before_the_next_train_starts 3s, PilotAtPark.test_a_pilot_that_raises_never_costs_the_land 3s, PilotAtPark.test_a_paused_project_starts_no_resolver_at_the_park 3s; cpu 8.3 s) / OK [ran] [tree 96c2e77af924] [world c30dcdb9a4] (2026-11-22T16:26:37Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 5e5eb6ba6)` → as recorded before the merge, after lane tip 5e5eb6ba6 [tree 96c2e77af924] (2026-11-22T16:26:37Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 5e5eb6ba6)` → as recorded before the merge, after lane tip 5e5eb6ba6 [tree 96c2e77af924] (2026-11-22T16:26:37Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 5e5eb6ba6)` → as recorded before the merge, after lane tip 5e5eb6ba6 [tree 96c2e77af924] (2026-11-22T16:26:37Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 5e5eb6ba6)` → as recorded before the merge, after lane tip 5e5eb6ba6 [tree 96c2e77af924] (2026-11-22T16:26:37Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 5e5eb6ba6)` → as recorded before the merge, after lane tip 5e5eb6ba6 [tree 96c2e77af924] (2026-11-22T16:26:37Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 5e5eb6ba6)` → as recorded before the merge, after lane tip 5e5eb6ba6 [tree 96c2e77af924] (2026-11-22T16:26:37Z)
## Log
- 2026-11-22T15:53:42Z created
- 2026-11-22T15:53:47Z set priority=urgent
- 2026-11-22T15:59:11Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5876.builder.md
- 2026-11-22T15:59:29Z focused
- 2026-11-22T15:59:29Z predicted from its closes: 14 min, 1 attempt(s)
- 2026-11-22T16:04:41Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-22T16:07:38Z focused
- 2026-11-22T16:11:09Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-22T16:13:52Z merged worktree-agent-ae408fc316a7d8a54 in merge train
- 2026-11-22T16:23:20Z merged worktree-agent-ae408fc316a7d8a54 in merge train
- 2026-11-22T16:26:44Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T16:26:49Z done
- 2026-11-22T16:26:49Z land: close commit pending
- 2026-11-22T16:27:00Z committed 2eece506a (1 file)
- 2026-11-22T16:27:01Z land: close committed
- 2026-11-22T16:27:02Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-ae408fc316a7d8a54
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5852 [FIX S, active, 2 steps] A land marks each parked lane's lane_stop when it parks it, not at the land's end, so recover and the lane pilot see the park at once
- T-5766 [FEATURE M, active, 3 steps] The lane pilot clears conflicts and stops headlessly. For a lane the land parked for a…
- T-4252 [FIX M, done, 3 steps] A lane a train drops (its merge turns the gate red, or bisection blames it) says nothing… — lesson: A progress line belongs where the event…
- decision 2026-11-18: [costly] [confidence: 70%] [revisit: after 2026-11-20] Land the 63 finished lanes in four hand trains: train 2 (20), train 3 (trains 3a and 3b, 37, …
- similar past tasks were M: consider --tier M
- the similar finished task took 3 steps
## Close fields
CHANGELOG: The lane pilot starts a conflict park's resolver when the land parks it, and a finished resolver run ticks the next waiting park, so parked lanes no longer wait for the land's end (T-5876).
TITLE: The lane pilot starts a conflict park's resolver at park time and ticks the next when a run ends (T-5876)
LESSON: A trigger placed at a long process's end makes its latency the process's length; hook the event itself, and let a bounded worker's end hand its slot to the next waiter.
NUMBERS: none: a timing fix on a path the land times only in wall clock; the tests prove the order (resolve before the next train), not a duration.
DOCS: none: no user-facing verb or surface changed; the behaviour is in the docstrings of `_pilot_parks` and `_then_tick`.
## Measurements
none: a timing fix on a path the land times only in wall clock; the tests prove the order (resolve before the next train), not a duration.
## Lessons
- A trigger placed at a long process's end makes its latency the process's length; hook the event itself, and let a bounded worker's end hand its slot to the next waiter.
## Files touched
- plugin/tests/test_lane_land.py
- plugin/tests/test_lanepilot_trigger.py
- plugin/lib/sampo/train.py
- plugin/lib/sampo/pilotsig.py
