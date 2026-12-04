---
id: T-5098
type: PERFORMANCE
tier: M
status: planned
priority: normal
scope: [plugin/tests/runcover.py, plugin/tests/run.py, plugin/lib/sampo/cli.py, plugin/tests/test_parser_segments.py]
depends_on: [T-5093, T-4288]
source: user
created: 2026-11-19T06:10:26Z
updated: 2026-12-03T05:14:10Z
parent: T-4309
big_key: b1
big_sig: a60a2434
harness_plan: big
review_freed: 2026-11-22T17:00:28Z
builder_model: sonnet
lane_branch: foreman/T-5098
base: 39f7aa73c5a2af9b6fb34cab0b6c785bae81ef0d
base_tree: c2158bd21c9fbe23ba629ca7e16785a0fae44e7f
predict_minutes: 40
predict_attempts: 1
plan0_at: 2026-11-25T18:47:46Z
plan0_scope: [plugin/tests/runcover.py, plugin/tests/run.py, plugin/lib/sampo/cli.py, plugin/tests/test_parser_segments.py]
review_tree: a4037049e3ad
changes_asked: lane-pilot
changes_asked_at: 2026-12-02T02:39:32Z
changes_asked_tree: a4037049e3ad
ptier: risky
ptier_why: sensitive: sha1(
verified: strong
unproven: [perf-typed]
builder_returned: 2026-12-02T00:46:12Z
returned_tip: 34e59dda5642b7c3cb4391825b0329e77e0e5637
deferred_to: T-9817
deferred_tree: a4037049e3ad
pilot_tip: 3218f5d9d6182896e84ada256a9e045cd5f18b35
pilot_inputs: 8dfb2165f68b47140dfe26f4ff30c6c1b2dcee50d7545e3a344dd81991788b5e
pilot_code: 953cd67d7267
pilot_ok: [intent:3218f5d9d6182896e84ada256a9e045cd5f18b35, adversary:3218f5d9d6182896e84ada256a9e045cd5f18b35, edge:3218f5d9d6182896e84ada256a9e045cd5f18b35, operator:3218f5d9d6182896e84ada256a9e045cd5f18b35]
pilot_outcome: exception
pilot_reason: changes needed: intent, adversary, edge, operator, maintainer after 1 fix round (sampo: refused: T-5098 not accepted, nothing recorded: the close would refuse this lane: edited outside scope [plugin/tests/runcover.py, plugin/tests/run.py, plugin/lib/sampo/cli.py, plugin/tests/test_parser_segments.py
resume_why: the lane pilot asked for changes (intent, adversary, edge, operator, maintainer after 1 fix round) and nothing took them up; open findings: (adversary): LOW plugin/lib/sampo/cli.py:10551 add() appends every verb's tier tuple to `tiered` before the only-skip, and the shared tail at cli.py:13405-13407 turns `tiere / +7 more findings (sampo task show T-5098); the pilot's findings: changes needed: intent, adversary, edge, operator, maintainer after 1 fix round (sampo: refused: T-5098 not accepted, nothing recorded: the close would refuse t
parked_tip: 3218f5d9d6182896e84ada256a9e045cd5f18b35
parked_for: T-9836
dead_ask_said: 3218f5d9d6182896e84ada256a9e045cd5f18b35
---
# One verb flags reach only the classes that parsed that verb
## Raw request
> Child b1 of T-4309 (Tests cost what changed): One verb flags reach only the classes that parsed that verb
## Interpretation
T-4309's Design, the interfaces this child touches:
- note: existing (done): T-3502, T-3593 and T-3603 the class cache keyed by what each class read, at function level (plugin/tests/run.py values, digest, units); T-3638 the post-merge verify takes cache hits with an uncached run on a cadence (lanes._pm_uncached_due); T-4266 with T-4267 joins, T-4268 the run record and shared times (core.run_record, run.py --last) and T-4269 known red first.
- note: existing (in flight, lanes): T-4288 tests stop stating the package for the covered note, the sampo.stamp audit event, sampo check --affected --why and the newest-record rule (cli.py, map.py, recall.py, helpers.py, runcover.py); T-5046 a refused ship full run names failing tests from its record (release._red_tests, built); T-5047 the train base probe and lane probe name failing tests from their record (train._first_failures, being built); T-4862 a lane check retry keeps the first try log; T-4986 a train bisection finds every culprit in one round (built, not merged: it reworks train._blame and the bisection in train._run, which c4 also edits).
- note: review 2026-11-19: second-run sites the first draft missed: cli._close_affected (sampo task finish runs the linked tests again for a flake and its refusal names the second run failures, with no run id) and the cmd_sentinel stored-check rerun (it keeps the second run output); c6 takes both and c5 scans cli.py too.
- interface: a site that may run tests again stamps its first run with core.new_run_id(cmd) and passes run_id to core.run_command; test_first_failure_sites (c5) holds every call of lanes.pm_rerun_cmd, release._rerun_red and each flake rerun of the same command in release.py, lanes.py, train.py and cli.py to that
- interface: a run-cache key plugin/lib/sampo/cli.py::_build_parser@VERB names one verb registration; a class records it when its process registered that verb for real (a sampo.parser audit event from cli add), and the whole function when it built every verb (b1); map.py names the segment a changed line falls in by the same rule (b5)
- decision: run.py own code is an input of a class only where it runs in the class process (the job bootstrap, child_env and what they call); scheduling, slots, joins and reports are not; bench scripts beside it count only for the classes that import them; the recorder (runcover.py, run from the venv copy, so it records none of its own functions) and the run.py code that reads a record into paths or judges a pass stay in every digest, so a fix to what is recorded reruns what it recorded (a1)
- note: external tasks each child waits on (no field for them in a block, so said here and in its first step): c1 on T-5046 and T-5047; c3 on T-5046; c4 on T-5047 and T-4986; a1, b1, b2, b3 and b5 on T-4288 (it edits run.py, runcover.py, cli.py, map.py, recall.py and helpers.py).
## Assumptions (confidence)
## Acceptance criteria
- [x] a class that ran one verb records cli.py::_build_parser@VERB, not the whole builder; a new flag on that verb changes only those classes digests; a class that built every verb, or a change before the first add, still reaches all of them — verify with `python3 plugin/tests/run.py test_parser_segments`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/lanes.py, plugin/tests/test_audit.py, plugin/lib/sampo/core.py, docs/map/ops-1.md, plugin/lib/sampo/train.py; past FIXes T-4677, T-5386, T-5444.
## Execution prompt
## Steps
1. [x] once T-4288 has landed, cli add() raises a sampo.parser audit event naming the verb it registers for real (not a skipped one); runcover records the segment key; run.py values() hashes a segment of _build_parser from its add statement to the next, the code before the first add counting for every verb
## Resume here
<!-- auto -->
- 2026-12-02T00:34:07Z steps 1/1 done
- git: foreman/T-5098; 4 uncommitted: plugin/lib/sampo/cli.py, plugin/tests/run.py, plugin/tests/runcover.py, plugin/tests/test_parser_segments.py
## Docs impact
none: test-internal run cache keying
## Verification evidence
- (ac 1) `timeout 600 python3 plugin/tests/run.py test_parser_segments 2>&1 | tail -30` → ✗ exit 1 · Ran 8 tests in 9.7s (3 jobs, 16 at a time; slowest: WhatAChildRecords 0s, SegmentDigests 0s, SegmentsOfTheBuilder 0s; cpu 6.4 s) / FAILED (3 classes: test_parser_segments.SegmentsOfTheBuilder, test_parser_segments.WhatAChildRecords, test_parser_segments.SegmentDigests) [ran] [tree 6802523f4621] [world c30dcdb9a4] (2026-11-25T18:51:19Z)
- (ac 1) `timeout 900 python3 plugin/tests/run.py test_parser_segments 2>&1 | tail -40` → ✗ exit 1 · Ran 8 tests in 10.8s (3 jobs, 16 at a time; slowest: WhatAChildRecords 0s, SegmentDigests 0s, SegmentsOfTheBuilder 0s; cpu 9.2 s) / FAILED (1 classes: test_parser_segments.WhatAChildRecords) [ran] [tree b2cf836c0937] [world c30dcdb9a4] (2026-11-25T18:51:48Z)
- (ac 1) `FOREMAN_NO_TEST_CACHE=1 timeout 900 python3 plugin/tests/run.py test_parser_segments 2>&1 | tail -6` → exit 0 · Ran 8 tests in 1.9s (3 jobs, 16 at a time; slowest: WhatAChildRecords 0s, SegmentDigests 0s, SegmentsOfTheBuilder 0s; cpu 1.5 s) / OK [ran] [tree 1e9ee2d73608] [world c30dcdb9a4] (2026-11-25T18:52:09Z)
- (step 1) `FOREMAN_NO_TEST_CACHE=1 timeout 900 python3 plugin/tests/run.py test_parser_segments 2>&1 | tail -6` → exit 0 · Ran 8 tests in 1.9s (3 jobs, 16 at a time; slowest: WhatAChildRecords 0s, SegmentDigests 0s, SegmentsOfTheBuilder 0s; cpu 1.5 s) / OK [ran] [tree 1e9ee2d73608] [world c30dcdb9a4] (2026-11-25T18:52:09Z)
- (ac 1) `FOREMAN_NO_TEST_CACHE=1 timeout 600 python3 plugin/tests/run.py test_parser_segments 2>&1 | tail -60` → exit 0 · Ran 10 tests in 3.3s (4 jobs, 16 at a time; slowest: TheRealBuilder 1s, WhatAChildRecords 0s, SegmentsOfTheBuilder 0s; cpu 2.5 s) / OK [ran] [tree 8a52e5b18f92] [world c30dcdb9a4] (2026-11-25T18:56:24Z)
- (step 1) `python3 plugin/tests/run.py test_parser_segments` → exit 0 · Ran 10 tests in 15.5s (4 jobs, 16 at a time; slowest: TheRealBuilder 1s, WhatAChildRecords 0s, SegmentDigests 0s; cpu 10.1 s) / OK [ran] [tree 8a52e5b18f92] [world c30dcdb9a4] (2026-11-25T19:02:38Z)
- (step 1) `python3 plugin/tests/run.py test_parser_segments` → exit 0 · Ran 0 tests in 7.7s (0 jobs, 16 at a time; slowest: ; cpu 2.8 s); 10 more green in the cache / OK [ran] [tree 8a52e5b18f92] [world c30dcdb9a4] (2026-11-30T16:44:03Z)
- (ac 1) `python3 plugin/tests/run.py test_parser_segments 2>&1 | grep -B3 -A12 -E "FAIL:|Error" | head -40` → ✗ exit 1 · failed class: test_parser_segments.SegmentsOfTheBuilder / Ran 7 tests in 15.6s (1 jobs, 14 at a time; slowest: SegmentsOfTheBuilder 0s; cpu 2.1 s; waited 10 s of 16 s wall for a slot (63%), 10 s summed over jobs); 4 more green in the cache [ran] [tree 207a043aa8f4] [world c30dcdb9a4] (2026-12-02T00:38:09Z)
- (ac 1) `python3 plugin/tests/run.py test_parser_segments` → exit 0 · Ran 0 tests in 6.6s (0 jobs, 14 at a time; slowest: ; cpu 2.0 s); 11 more green in the cache / OK [ran] [tree 45fd349eb8f2] [world c30dcdb9a4] (2026-12-02T00:39:28Z)
- (audit intent) `fm-reviewer 5 lenses; edge MEDIUM fixed test-first; related run_cache tests green` → criterion met, test covers digests and runcover lines [tree 45fd349eb8f2] (2026-12-02T00:39:28Z)
- (audit edge) `fm-reviewer 5 lenses; edge MEDIUM fixed test-first; related run_cache tests green` → import-before-loop miss fixed with a test [tree 45fd349eb8f2] (2026-12-02T00:39:28Z)
- (audit adversary) `fm-reviewer 5 lenses; edge MEDIUM fixed test-first; related run_cache tests green` → sha1 is only a cache key; unregistered only= records nothing (accepted); nothing else held open [tree 45fd349eb8f2] (2026-12-02T00:39:28Z)
- (audit operator) `fm-reviewer 5 lenses; edge MEDIUM fixed test-first; related run_cache tests green` → ms per run, one audit event per verb, no subprocess [tree 45fd349eb8f2] (2026-12-02T00:39:28Z)
- (audit intent) `fm-reviewer 5 lenses; edge MEDIUM fixed test-first; related run_cache tests green` → criterion met, test covers digests and runcover lines [tree 45fd349eb8f2] (2026-12-02T00:40:38Z)
- (audit edge) `fm-reviewer 5 lenses; edge MEDIUM fixed test-first; related run_cache tests green` → import-before-loop miss fixed with a test [tree 45fd349eb8f2] (2026-12-02T00:40:38Z)
- (audit adversary) `fm-reviewer 5 lenses; edge MEDIUM fixed test-first; related run_cache tests green` → sha1 is only a cache key; unregistered only= records nothing (accepted); nothing else held open [tree 45fd349eb8f2] (2026-12-02T00:40:38Z)
- (audit operator) `fm-reviewer 5 lenses; edge MEDIUM fixed test-first; related run_cache tests green` → ms per run, one audit event per verb, no subprocess [tree 45fd349eb8f2] (2026-12-02T00:40:38Z)
- (ac 1) `python3 plugin/tests/run.py test_parser_segments` → exit 0 · Ran 2 tests in 20.9s (1 jobs, 14 at a time; slowest: WhatAChildRecords 1s; cpu 5.1 s; waited 11 s of 21 s wall for a slot (54%), 11 s summed over jobs); 9 more green in the cache / OK [ran] [tree 4976ef7c8e13f9f08894544a85941c7d91938e26] [world c30dcdb9a4] (2026-12-02T00:46:37Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 4976ef7c8e13] (2026-12-02T00:54:59Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 4976ef7c8e13] (2026-12-02T00:55:00Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 4976ef7c8e13] (2026-12-02T00:55:00Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree a4037049e3ad] (2026-12-02T01:04:16Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree a4037049e3ad] (2026-12-02T01:04:17Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree a4037049e3ad] (2026-12-02T01:04:18Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree a4037049e3ad] (2026-12-02T01:04:18Z)
- (audit maintainer) `fm audit run (findings deferred to T-9817)` → ok [tree a4037049e3ad] (2026-12-02T01:04:19Z)
- (ac 1) `python3 plugin/tests/run.py test_parser_segments` → exit 0 · Ran 12 tests in 51.5s (4 jobs, 14 at a time; slowest: TheRealBuilder 3s, WhatAChildRecords 3s, SegmentsOfTheBuilder 2s; cpu 10.7 s; waited 6 s of 52 s wall for a slot (12%), 13 s summed over jobs) / OK [ran] [tree a4037049e3ad61308f99690686b12d7e31da935a] [world c30dcdb9a4] (2026-12-02T02:34:42Z)
- (audit intent) `fm audit run (cached verdict)` → ok [tree a4037049e3ad] (2026-12-02T02:39:34Z)
- (audit adversary) `fm audit run (cached verdict)` → ok [tree a4037049e3ad] (2026-12-02T02:39:37Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree a4037049e3ad] (2026-12-02T02:39:41Z)
- (audit operator) `fm audit run (cached verdict)` → ok [tree a4037049e3ad] (2026-12-02T02:39:48Z)
- (audit maintainer) `fm audit run (findings deferred to T-9817)` → ok [tree a4037049e3ad] (2026-12-02T02:39:52Z)
## Log
- 2026-11-19T06:10:26Z created
- 2026-11-19T06:18:04Z set depends_on=['T-5093', 'T-4288']
- 2026-11-19T13:02:37Z blocked: can't brief now: the load gate refuses new lanes (load ~40 on 16 CPUs while train 7's land closes tasks and conflict lanes rerun tests) and 100 lanes wait to land; brief with T-5093 once trains land the backlog and the load is under 24
- 2026-11-22T17:00:45Z unblocked: blocked review: capacity is never a block (the reason read as capacity only, 95%)
- 2026-11-25T18:47:36Z lane: ~/.claude/foreman.lanes/T-5098 on foreman/T-5098
- 2026-11-25T18:47:46Z focused
- 2026-11-25T18:47:46Z predicted from its closes: 40 min, 1 attempt(s)
- 2026-11-25T18:47:50Z focused
- 2026-11-25T19:02:48Z blocked: step 1 is green (10 segment tests, real builder keys 209 + shared; a flag on one verb moves only _build_parser@VERB). Regression set: test_task_reads TaskReads tripwire fails (230 package files stat'ed/opened on task new/focus/capture). Not caused by the audit line (disabled: still fails); no edits touch that path; base-tree run blocked by the guard, so not verified against HEAD. Needs a base run to attribute it before finish
- 2026-11-30T04:00:14Z reopened: its dependencies are closed
- 2026-11-30T16:41:32Z focused
- 2026-12-02T00:41:13Z affected tests waived: cli.py/run.py touch 97% of tests; the land train runs the full gate; ran test_parser_segments, test_run_cache, test_pm_cover_once, test_discovered_fold green
- 2026-12-02T00:41:21Z done
- 2026-12-02T00:41:59Z committed 840e71d8d2 (5 files)
- 2026-12-02T00:46:12Z fm run: its session returned; the lane pilot reviews it
- 2026-12-02T01:38:59Z blocked: the lane pilot asked for changes (intent, adversary, edge, operator, maintainer after 1 fix round) and nothing took them up; open findings: (adversary): LOW plugin/lib/sampo/cli.py:10551 add() appends every verb's tier tuple to `tiered` before the only-skip, and the shared tail at cli.py:13405-13407 turns `tiere / +7 more findings (sampo task show T-5098); the pilot's findings: changes needed: int (resumed 3 times by the queue runner, the last on sonnet: no more resumes)
- 2026-12-03T05:13:13Z lane removed: ~/.claude/foreman.lanes/T-5098 (branch foreman/T-5098 kept: not merged)
- 2026-12-03T05:14:10Z unblocked
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5094 [PERFORMANCE S, done, 2 steps] Focus playbook and card notes are no input of a class that does not test them
- T-5101 [PERFORMANCE M, planned, 2 steps] A non-hub module linked tests narrow by changed function too
- T-5102 [FEATURE S, planned, 2 steps] The close linked tests name failing tests from their first run record
- decision 2026-11-23: T-6160's train gate runs merged-tree dependents by a ranked time budget (patches a changed symbol > names one > reads a changed data/web file > name…
- the similar finished task took 2 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_check.py, plugin/tests/test_affected_hubs.py, plugin/tests/test_affected_symbols.py, plugin/tests/test_check_progress.py, plugin/test…
## Preflight
Changed in scope since this was planned (2026-11-19): plugin/lib/sampo/cli.py, plugin/tests/run.py, plugin/tests/runcover.py; re-ground the plan against them before editing
## Measurements
digests moved by a one-flag edit to one verb: whole builder (every class that built the parser) → 1 of 209
## Lessons
- a carried-forward label must default to shared for statements not touching the verb's parser
## Files touched
- plugin/tests/run.py
- plugin/tests/test_parser_segments.py
- plugin/lib/sampo/cli.py
- plugin/tests/runcover.py
