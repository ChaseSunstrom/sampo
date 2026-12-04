---
id: T-5826
type: PERFORMANCE
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/train.py, plugin/tests/test_train.py, plugin/tests/test_lane_train.py]
depends_on: []
source: user
created: 2026-11-22T11:40:13Z
updated: 2026-11-28T08:36:42Z
asked: derived
plan_verify: [python3 -m pytest -q plugin/tests/test_train.py, python3 -m pytest -q plugin/tests/test_train_flaky.py plugin/tests/test_train_trunk_moved.py]
base: fc45e0407c15bceab3fed6ebe5b0367423661730
base_tree: 86ed1ea8455787d0c656908bd2a3110283506183
predict_minutes: 25
predict_attempts: 1
plan0_at: 2026-11-28T07:43:43Z
plan0_scope: [plugin/lib/sampo/train.py, plugin/tests/test_train.py]
builder_model: haiku
ptier: small
ptier_why: claimed S
verified: ok
unproven: [perf-typed]
builder_returned: 2026-11-28T07:55:14Z
returned_tip: 0a0d8bc1d66cf0c0255d45722ff398cb57de0f15
pilot_for: 2026-11-28T07:55:14Z
review_tree: a106e69b3fdd
reviewed_tip: 0a0d8bc1d66cf0c0255d45722ff398cb57de0f15
accepted_tip: 0a0d8bc1d66cf0c0255d45722ff398cb57de0f15
accepted_at: 1795854594.1
pilot_outcome: accepted
pilot_reason: 
pilot_done_for: 2026-11-28T07:55:14Z
pilot_done_tip: 0a0d8bc1d66cf0c0255d45722ff398cb57de0f15
pilot_done_at: 2026-11-28T08:29:54Z
lane_stop: merged 2026-11-28T08:36:40Z
---
# Train's preflight _probe unions pure-insertion test-file clashes with main too
## Raw request
> Train's preflight _probe unions pure-insertion test-file clashes with main too
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] a lane appending a test class that clashes with main by insertion only is not parked by _probe — verify with `python3 plugin/tests/run.py test_lane_train -k probe_insertion`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] reuse T-5824's _insertion_union in train.py _probe
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_lane_train -k probe_insertion 2>&1 | tail -15` → ✗ exit 1 · FAILED (1 classes: test_lane_train.Train) / ✗ exit 1 (2.4 s; last 15 of 15 lines) [ran] [tree 979fa6505bbd] [world c30dcdb9a4] (2026-11-28T07:48:06Z)
- (step 1) `python3 plugin/tests/run.py test_lane_train -k probe_insertion` → exit 0 · Ran 1 tests in 1.9s (1 jobs, 16 at a time; slowest: Train 1s; cpu 1.7 s) / OK [ran] [tree 927fa32585c1] [world c30dcdb9a4] (2026-11-28T07:48:35Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_train -k probe_insertion` → exit 0 · reused: the same command passed on this tree and world at 2026-11-28T07:48:35Z [ran] [tree 927fa32585c1] [world c30dcdb9a4] (2026-11-28T07:52:18Z)
- (audit self) `self: the criterion's module runs OK; mutation (test files dropped from _PY_FILE) reds both new tests; the 4 test_lane_train and 3 test_train failures also red on base 793e38abe (pre-existing, not this diff); no train.py change since _probe reaches _insertion_union via _clash (T-5824)` → no findings [tree 927fa32585c1] (2026-11-28T07:52:18Z)
- `python3 plugin/tests/run.py test_lane_train -k probe_insertion` → exit 0 · reused: the same command passed on this tree and world at 2026-11-28T07:52:18Z [ran] [tree 927fa32585c1] [world c30dcdb9a4] (2026-11-28T07:52:34Z)
- (audit self) `self: criterion module OK; mutation (test files dropped from _PY_FILE) reds both new tests; the 7 red classes also red on base 793e38abe (pre-existing, not this diff); _probe already reaches _insertion_union via _clash (T-5824), so no train.py change` → no findings [tree 927fa32585c1] (2026-11-28T07:52:34Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_train -k probe_insertion` → exit 0 · Ran 1 tests in 2.4s (1 jobs, 16 at a time; slowest: Train 1s; cpu 1.9 s) / OK [ran] [tree a106e69b3fdd0a2ddeee12a958c87f2b3b9370b8] [world c30dcdb9a4] (2026-11-28T07:55:18Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree a106e69b3fdd] (2026-11-28T08:29:51Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree a106e69b3fdd] (2026-11-28T08:29:51Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree a106e69b3fdd] (2026-11-28T08:29:51Z)
## Log
- 2026-11-22T11:40:13Z created
- 2026-11-27T12:25:04Z planning pass: scope plugin/lib/sampo/train.py, plugin/tests/test_train.py
- 2026-11-28T07:43:41Z lane: ~/.claude/foreman.lanes/T-5826 on foreman/T-5826
- 2026-11-28T07:43:43Z focused
- 2026-11-28T07:43:43Z predicted from its closes: 25 min, 1 attempt(s)
- 2026-11-28T07:48:32Z set scope=['plugin/lib/sampo/train.py', 'plugin/tests/test_train.py', 'plugin/tests/test_lane_train.py']
- 2026-11-28T07:48:32Z scope: test_lane_train.py added — the criterion's own verify command runs that module (T-5824's union tests live there)
- 2026-11-28T07:48:32Z finding: _probe already reaches _insertion_union via _refused_clash -> _clash (T-5824); a test-file pure insertion clash with main is not refused. Step 1's reuse is therefore in place; the change is two regression tests. Mutation (test files out of _PY_FILE) turns both red.
- 2026-11-28T07:52:42Z affected tests waived: diff is test-only (test_lane_train.py); the affected set is 44 files, ~48 min over the 1500 s close limit; test_lane_train and test_train were run in full: their only reds (7 classes) also fail on bas
- 2026-11-28T07:52:50Z done
- 2026-11-28T07:53:01Z committed b4998693b (2 files)
- 2026-11-28T07:55:14Z fm run: its session returned; the lane pilot reviews it
- 2026-11-28T08:36:40Z merged foreman/T-5826 in merge train
- 2026-11-28T08:36:42Z lane removed: ~/.claude/foreman.lanes/T-5826
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5859 [PERFORMANCE M, blocked, 3 steps] A land resolves small merge conflicts in the train with a local model instead of parking the lane
- T-5995 [FIX S, done, 1 steps] Trunk red: test_suite_hygiene.DeadFunctions: train._map_only left dead by T-5937 — lesson: When a wider check replaces a helper's only call…
- T-5824 [PERFORMANCE M, done, 3 steps] A train resolves pure-insertion conflicts in test files itself (both sides only added lines at one spot): keep both, let the gate v…
- decision 2026-11-18: [costly] [confidence: 75%] [revisit: after 2026-11-19] Train 3 takes 41 lanes with T-4976 (CI red on main) first; T-4938, T-3365, T-3010, T-4968 go …
- similar finished tasks took 1–3 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_batch.py, plugin/tests/test_accept_check.py, plugin/tests/test_accept_harness.py, plugin/tests/test_accept_restart.py, plugin/tests/t…
## Preflight
Changed in scope since this was planned (2026-11-22): plugin/lib/sampo/train.py, plugin/tests/test_train.py; re-ground the plan against them before editing
## Measurements
test-file pure-insertion clashes refused by _probe: 0 → 0 (already unioned; regression tests added)
## Files touched
- plugin/tests/test_lane_train.py
- plugin/lib/sampo/train.py
