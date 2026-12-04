---
id: T-8848
type: FEATURE
tier: M
status: done
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-30T14:32:48Z
updated: 2026-12-03T05:23:21Z
asked: derived
base: cf3e79618ab20b8626c38939343e62e6405e23af
base_tree: e80888cd6be227f1f47d730a88f2ee0a7034fa3a
reviewed_tip: e30b725fa0864b798dee8562d69d4df7922ed25c
ptier: normal
ptier_why: claimed M; 9 files; 158 changed lines; no linked test for plugin/lib/sampo/core.py, plugin/lib/sampo/draft.py, plugin/lib/sampo/drill.py, 4 left out
accepted_tip: e30b725fa0864b798dee8562d69d4df7922ed25c
accepted_at: 1796089308.2
lane_stop: merged 2026-12-01T03:20:24Z
lane_stop_tip: 2e17b13c910cf80bdd1d29095d99391f19440abc
recoveries: [run_unfinished@2026-11-30T16:40:06Z, run_unfinished@2026-11-30T21:21:49Z, run_unfinished@2026-12-01T01:09:39Z]
predict_minutes: 35
predict_attempts: 1
plan0_at: 2026-11-30T22:07:58Z
plan0_scope: []
builder_model: sonnet
verified: strong
unproven: [meaning]
review_tree: 42a594edb0c0
deferred_to: T-9180
deferred_tree: 42a594edb0c0
pilot_outcome: accepted
pilot_reason: 
pilot_started: 1796083558
resolves: [merge_conflict@2026-12-01T00:05:59Z, merge_conflict@2026-12-01T00:08:54Z]
resolve_causes: [unmerged, unmerged]
resolve_shape: same-line
resolve_sides: plugin/tests/test_serve.py (main L678-679; lane L678-679)
resolve_reported: cap
pilot_for: tip:e30b725fa0864b798dee8562d69d4df7922ed25c
builder_returned: 2026-12-01T01:34:32Z
returned_tip: e30b725fa0864b798dee8562d69d4df7922ed25c
pilot_done_for: tip:e30b725fa0864b798dee8562d69d4df7922ed25c
pilot_done_tip: e30b725fa0864b798dee8562d69d4df7922ed25c
pilot_done_at: 2026-12-01T01:41:49Z
---
# Runner slots sit idle: 'fm run: 1 slot(s) free, none filled; queue: 110 no scope, 76…
## Raw request
> Runner slots sit idle: 'fm run: 1 slot(s) free, none filled; queue: 110 no scope, 76 deps open, 56 waits behind the queue's head, 51 plan gap' while each planning pass scopes only 1-3 tasks (run.log 2026-11-30); the queue of 331 never becomes startable, so builders idle all night
## Interpretation
Reading 1 (taken): the runner's start gates read a task's dependencies four different ways (serve._open_dep treats a missing dep as met, while _batch, _plan_group and _held_back require it to be a known closed task; inferred guesses from fm relate hold a task while the guessed task is merely queued or blocked), so 198 of about 330 queued tasks look held and each planning pass scopes only 1-3 tasks; one rule for every gate frees the queue while explicit dependencies still hold. Reading 2 (ruled out): planning passes are too small, so widen _plan_group's pick; ruled out because the pick is already filtered by the same deps gate, so a wider pick finds the same few tasks.
## Assumptions (confidence)
## Acceptance criteria
- [x] a queued or blocked inferred dep no longer holds a task from the runner's batch, planning group or lane start; an active one does; an archived or missing explicit dep is met; an open explicit dep holds; an urgent task ignores inferred deps — verify with `python3 plugin/tests/run.py test_relate -k OpenDeps`
- [x] the runner, lane start and planning suites stay green — verify with `python3 plugin/tests/run.py test_serve test_lanes test_relate`
## Non-goals
## Approach (options → choice → why)
1) Drop inferred deps from every start gate. Likely outcome: most held tasks free, but a task that builds on an in-flight lane's guessed base starts against stale code. 2) Use what exists: make _batch, _plan_group and _held_back call serve._open_dep, which already treats a missing dep as met. Fails because lanes.py, draft, drill and night keep their own copies and inferred guesses on queued tasks still hold 90 tasks. 3) Do less: run fm relate --prune to drop stale inferred edges. Likely outcome: edges regrow on the next relate pass and the gates stay inconsistent. 4) One helper c.open_deps(b, by_id) read by every start gate: an explicit dep holds while it is a known task not done or dropped; a missing or archived one is met; an inferred one holds only while that task is active or verifying; none for an urgent task. Likely outcome: the probe's 198 held fall to about 108 and every gate agrees; fails if a caller passes a lane view instead of every brief, which the change checks at each site. Choice 4 (80%): one rule removes the drift between gates, keeps explicit order, and the runner's file gates already keep real clashes apart.
## Risks and rollback
## Execution prompt
## Steps
1. [x] red tests: class OpenDeps in test_relate.py over c.open_deps, serve._batch, serve._plan_group and serve._held_back
2. [x] c.open_deps in core.py; every start gate (serve 428, 861, 884, 1472, 1538; lanes 6325, 6376; draft, drill, night) reads it with every brief
3. [x] CHANGELOG line
## Resume here
<!-- auto -->
- 2026-11-30T22:46:05Z step 3/3: CHANGELOG line
- git: foreman/T-8848; 0 uncommitted
- touched since last checkpoint: plugin/tests/test_draft_verify.py
## Docs impact
none: internal to the runner's start gates; the CHANGELOG line is in 01122989
## Verification evidence
- `python3 plugin/tests/run.py test_relate -k OpenDeps` → ✗ exit 1 · Ran 5 tests in 7.7s (1 jobs, 16 at a time; slowest: OpenDeps 1s; cpu 7.2 s) / FAILED (1 classes: test_relate.OpenDeps) (start tree + this task's tests) [ran] [tree 0468815857ba] [world c30dcdb9a4] (2026-11-30T15:17:11Z)
- `python3 plugin/tests/run.py test_relate -k OpenDeps` → exit 0 · Ran 5 tests in 2.6s (1 jobs, 16 at a time; slowest: OpenDeps 1s; cpu 2.2 s) / OK · ran in lane ../foreman.lanes/T-8848 [ran] [tree 0468815857ba] [world c30dcdb9a4] (2026-11-30T15:17:11Z)
- (audit edge) `ran the 10 affected suites on the lane (1831 tests); read each open_deps caller for an urgent task, a closed dep, an unknown id and a dep in the same pick` → green except test_serve.PlanGate and test_draft_verify, both red on trunk alone (checked); urgent ignores inferred deps; a pick never takes a task beside its dep [tree 0468815857ba] (2026-11-30T15:17:36Z)
- (audit intent) `compared the diff with the brief: inferred deps held 198 of 327 queued tasks while their deps sat idle` → an inferred dep now holds only while its task is active or verifying or its lane is unmerged; explicit deps unchanged; 140 held [tree 0468815857ba] (2026-11-30T15:17:36Z)
- (step 1) `python3 plugin/tests/run.py test_relate -k OpenDeps` → exit 0 · Ran 5 tests in 3.5s (1 jobs, 14 at a time; slowest: OpenDeps 2s; cpu 2.3 s) / OK [ran] [tree 8ee173adbf11] [world c30dcdb9a4] (2026-11-30T22:38:43Z)
- (ac 1) `python3 plugin/tests/run.py test_relate -k OpenDeps` → exit 0 · Ran 5 tests in 3.8s (1 jobs, 14 at a time; slowest: OpenDeps 2s; cpu 2.3 s) / OK [ran] [tree 8ee173adbf11] [world c30dcdb9a4] (2026-11-30T22:38:52Z)
- (step 2) `python3 plugin/tests/run.py test_serve test_lanes test_relate` → exit 0 · Ran 11 tests in 49.6s (10 jobs, 14 at a time; slowest: Land 8s, Recall 2s, Served 1s; cpu 39.2 s; waited 16 s of 50 s wall for a slot (32%), 47 s summed over jobs); 1242 more green in the cache / OK [ran] [tree 8ee173adbf11] [world c30dcdb9a4] (2026-11-30T22:45:04Z)
- (ac 2) `python3 plugin/tests/run.py test_serve test_lanes test_relate` → exit 0 · Ran 11 tests in 42.7s (10 jobs, 14 at a time; slowest: Land 9s, Recall 2s, Served 1s; cpu 38.9 s; waited 10 s of 43 s wall for a slot (23%), 31 s summed over jobs); 1242 more green in the cache / OK [ran] [tree 8ee173adbf11] [world c30dcdb9a4] (2026-11-30T22:45:48Z)
- (step 3) `grep -q 'T-8848' CHANGELOG.md && echo changelog-line-present` → exit 0 · changelog-line-present [ran] [tree 8ee173adbf11] [world c30dcdb9a4] (2026-11-30T22:46:42Z)
- (ac 1) `python3 plugin/tests/run.py test_relate -k OpenDeps` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T22:38:52Z [ran] [tree 8ee173adbf11] [world c30dcdb9a4] (2026-11-30T22:46:50Z)
- (ac 2) `python3 plugin/tests/run.py test_serve test_lanes test_relate` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T22:45:48Z [ran] [tree 8ee173adbf11] [world c30dcdb9a4] (2026-11-30T22:46:50Z)
- (audit intent) `re-read the test-only commit 65ec016b69: PlanGate now asserts the one fill call the T-8108 review kept (5845db9c37 removed the retry); test_draft_verify imports helpers before sampo, as the other test modules do; no production code changed since 01122989` → an inferred dep holds only while its task is worked or its lane is unmerged; the parked red_after_merge classes are green on this tree (764 + 1242 tests OK) [tree 8ee173adbf11] (2026-11-30T22:46:50Z)
- (audit edge) `re-read the test-only commit 65ec016b69: PlanGate now asserts the one fill call the T-8108 review kept (5845db9c37 removed the retry); test_draft_verify imports helpers before sampo, as the other test modules do; no production code changed since 01122989` → test_draft_verify passes alone and in the batch; PlanGate passes with its fill count at 1 [tree 8ee173adbf11] (2026-11-30T22:46:50Z)
- (ac 1) `python3 plugin/tests/run.py test_relate -k OpenDeps` → exit 0 · Ran 5 tests in 3.7s (1 jobs, 14 at a time; slowest: OpenDeps 2s; cpu 2.2 s) / OK [ran] [tree 8ee173adbf11e9edfeebf1789ceac3c7c456faca] [world c30dcdb9a4] (2026-11-30T23:44:25Z)
- (ac 2) `python3 plugin/tests/run.py test_serve test_lanes test_relate` → exit 0 · Ran 1217 tests in 734.3s (896 jobs, 14 at a time; slowest: Land 12s, LaneRecovery.test_a_returned_or_merged_lane_is_never_called_stalled 9s, RunRoute.test_a_probe_session_is_marked_and_runs_one_model_down 9s; cpu 727.3 s; waited 688 s of 734 s wall for a slot (94%), 8717 s summed over jobs; left free slots to others: a priority run 71 s of 734 s wall); 36 more green in the cache / OK [ran] [tree 8ee173adbf11e9edfeebf1789ceac3c7c456faca] [world c30dcdb9a4] (2026-11-30T23:44:25Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 8ee173adbf11] (2026-11-30T23:48:42Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 8ee173adbf11] (2026-11-30T23:48:43Z)
- (audit intent) `fm audit run (findings deferred to T-9132)` → ok [tree bc29a722cbcf] (2026-11-30T23:54:16Z)
- (audit adversary) `fm audit run (findings deferred to T-9132)` → ok [tree bc29a722cbcf] (2026-11-30T23:54:16Z)
- (audit edge) `fm audit run (findings deferred to T-9132)` → ok [tree bc29a722cbcf] (2026-11-30T23:54:16Z)
- (audit operator) `fm audit run (findings deferred to T-9132)` → ok [tree bc29a722cbcf] (2026-11-30T23:54:17Z)
- (audit maintainer) `fm audit run (findings deferred to T-9132)` → ok [tree bc29a722cbcf] (2026-11-30T23:54:17Z)
- `cd plugin && python3 -m unittest -q tests.test_serve tests.test_relate tests.test_draft_verify` → exit 0 · OK / <sys>:0: ResourceWarning: unclosed file <_io.TextIOWrapper name='/tmp/fmfork-2410987-kootfs7g/.runlock' mode='w' encoding='UTF-8'> [ran] [tree acad94c2b45d] [world c30dcdb9a4] (2026-12-01T01:15:58Z)
- (audit intent) `Re-read the merge of foreman/build (a839afdf9a): only conflict was test_serve's PlanGate fills()==1 assertion message, same-line; both sides assert the same single fill call, kept both messages; no code change since the round-1 review` → lane behaviour unchanged by the merge; inferred-dependency hold (01122989ab) and review fixes intact, test_relate/test_serve/test_draft_verify green [tree acad94c2b45d] (2026-12-01T01:15:58Z)
- (audit edge) `Re-read the merge of foreman/build (a839afdf9a): only conflict was test_serve's PlanGate fills()==1 assertion message, same-line; both sides assert the same single fill call, kept both messages; no code change since the round-1 review` → conflict resolution touched only an assertion message string; the asserted count (1) is identical on both sides, so no expectation drifted [tree acad94c2b45d] (2026-12-01T01:15:58Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 42a594edb0c0] (2026-12-01T01:41:38Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 42a594edb0c0] (2026-12-01T01:41:39Z)
- (audit intent) `fm audit run (findings deferred to T-9180)` → ok [tree 42a594edb0c0] (2026-12-01T01:41:40Z)
- (audit adversary) `fm audit run (findings deferred to T-9180)` → ok [tree 42a594edb0c0] (2026-12-01T01:41:41Z)
- (audit maintainer) `fm audit run (findings deferred to T-9180)` → ok [tree 42a594edb0c0] (2026-12-01T01:41:41Z)
- (ac 1) `python3 plugin/tests/run.py test_relate -k OpenDeps` → exit 0 · Ran 7 tests in 26.5s (1 jobs, 14 at a time; slowest: OpenDeps 4s; cpu 3.0 s; waited 20 s of 27 s wall for a slot (76%), 20 s summed over jobs) / OK [ran] [tree 42a594edb0c0c4dfef5f204d1a69f3af21f2e498] [world c30dcdb9a4] (2026-12-01T01:43:32Z)
- (ac 2) `python3 plugin/tests/run.py test_serve test_lanes test_relate` → exit 0 · Ran 1149 tests in 509.9s (785 jobs, 14 at a time; slowest: Land 17s, RunRoute.test_a_probe_session_is_marked_and_runs_one_model_down 11s, Review 10s; cpu 730.5 s; waited 458 s of 510 s wall for a slot (90%), 5357 s summed over jobs; left free slots to others: a priority run 141 s of 510 s wall); 108 more green in the cache / OK [ran] [tree 42a594edb0c0c4dfef5f204d1a69f3af21f2e498] [world c30dcdb9a4] (2026-12-01T01:43:32Z)
## Log
- 2026-11-30T14:32:48Z created
- 2026-11-30T14:59:58Z lane: ~/.claude/foreman.lanes/T-8848 on foreman/T-8848
- 2026-11-30T15:07:37Z steer: rule D: an explicit dep holds while known and open (a missing one is met); an inferred dep holds only while its task is active/verifying or has an unmerged builder lane; urgent ignores inferred; _batch never picks a task beside its dep in the same pick. Probe: held 198 -> 140 of 327 queued
- 2026-11-30T15:44:18Z land: parked: its change lands in plugin/lib/sampo/night.py::jobs (task T-6814 (session f090b9be)), which another lane's builder leases: wait for that lane to land or return, then the train takes it
- 2026-11-30T22:07:58Z focused
- 2026-11-30T22:07:58Z predicted from its closes: 35 min, 1 attempt(s)
- 2026-11-30T22:47:19Z done
- 2026-11-30T23:32:04Z fm run: its session returned; the lane pilot reviews it
- 2026-12-01T00:05:58Z land: parked: conflicts with foreman/build: plugin/tests/test_serve.py (not a pure insertion on both sides that compiles with no repeated name)
- 2026-12-01T00:09:51Z lane pilot: lane pilot resolve gave up on the merge conflict after 2 tries (causes: unmerged, unmerged; conflict: same-line; hunks: plugin/tests/test_serve.py (main L678-679; lane L678-679)): the lane waits for a person
- 2026-12-01T01:16:23Z done
- 2026-12-01T01:34:32Z fm run: its session returned; the lane pilot reviews it
- 2026-12-01T03:20:24Z merged foreman/T-8848 in merge train
- 2026-12-03T05:23:21Z lane removed: ~/.claude/foreman.lanes/T-8848
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-7608 [FIX M, done, 7 steps] Runner plan fill: L tasks' Risks gap fillable, and every refused fill entry logged with its reason — lesson: An all-or-nothing pass must na…
- T-8883 [FIX M, planned, 5 steps] Runner slots idle because the queue isn't runnable: loud fill failures, fill ahead, skip plan-gap tasks in the scope group, finish work …
- T-7119 [FIX M, done, 4 steps] The queue runner fills 2 of 16 slots (2026-11-26 22:03: '3 slots free, none filled; 240… — lesson: A trigger gated on the queue head starve…
- decision 2026-11-30: T-9048: scopeless planned tasks are logged and counted, the 53 eligible ones are not yet explained
- similar finished tasks took 4–7 steps
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Lessons
- A test expectation must move with the review decision that changed the code: 5845db9c37 removed the fill retry and left PlanGate asserting 2 calls, so trunk ran red and every train parked
## Files touched
- .trunkcheck/plugin/lib/sampo/serve.py
- plugin/lib/sampo/serve.py
- plugin/tests/test_serve.py
- plugin/tests/test_draft_verify.py
- plugin/lib/sampo/core.py
- plugin/lib/sampo/draft.py
- plugin/lib/sampo/drill.py
- plugin/lib/sampo/eco.py
- plugin/lib/sampo/night.py
- plugin/tests/test_relate.py
