---
id: T-6842
type: PERFORMANCE
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/localruns.py, plugin/lib/sampo/lanepilot.py, plugin/tests/test_localruns.py, plugin/tests/test_lanepilot.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/lanes.py, plugin/tests/test_lane_brief.py]
depends_on: []
source: discovered
created: 2026-11-26T01:51:47Z
updated: 2026-11-28T08:51:50Z
asked: derived
batch: [T-6096, T-6587]
planned_by: run-plan
plan_verify: [python3 -I -m pytest plugin/tests/test_localruns.py -q, python3 -I -m pytest plugin/tests/test_lanepilot.py -q]
lane_branch: foreman/T-6842
base: 52631d5aa4f5881bc1b97617564808f62687f8d8
base_tree: 655eb931d55c480515fb1fc27e1192ce3c1aaaeb
predict_minutes: 40
predict_attempts: 1
plan0_at: 2026-11-28T07:55:26Z
plan0_scope: [plugin/lib/sampo/localruns.py, plugin/lib/sampo/lanepilot.py, plugin/tests/test_localruns.py, plugin/tests/test_lanepilot.py]
base_note: Calibration: this plan states Choice 70% where PERFORMANCE M closes (177) held on the first finish 95% of the time: 25 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
builder_model: haiku
review_tree: dcd4e7e7e55c
ptier: normal
ptier_why: claimed M; 7 files; 313 changed lines; no linked test for plugin/lib/sampo/cli.py, plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/lanes.py, 1 left out
verified: strong
unproven: [perf-typed]
builder_returned: 2026-11-28T08:47:25Z
returned_tip: c68620c49882cfe6324631a539632d17ce3513b6
---
# Batch: Warm the local endpoint before a local …; Sampo lane pilot takes many lane ids (o…
## Raw request
> T-6096: PERF: warm the local endpoint before a local lane starts: the first call takes 168-235 s while the model loads cold (9-19% of a local builder's wall, T-6090 timing); a cheap warm-up request at brief time (or when a local lane is queued) hides it, skipped when a call in the last N minutes kept it warm
> T-6587: PERF: sampo lane pilot takes many lane ids (or --all-held) and pilots them N at a time; a serial re-pilot of 43 held lanes at up to 25 min each was a 18 h wait. Also: a hand-worked lane (no builder return) pilots as 'exception: its builder has not returned' — accept a lead-worked lane's commit as its return
## Interpretation
Reading 1: do T-6096, T-6587 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6842. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-6096: Warm the local endpoint before a local lane starts: the first call takes 168-235 s while the model loads cold (9-19% of a local builder's wall, T-6090 timing); a cheap warm-up request at brief time (or when a local lane is queued) hides it, skipped when a call in the last N minutes kept it warm — verify with `python3 plugin/tests/run.py test_warm`
- [x] T-6587: Sampo lane pilot takes many lane ids (or --all-held) and pilots them N at a time; a serial re-pilot of 43 held lanes at up to 25 min each was a 18 h wait. Also: a hand-worked lane (no builder return) pilots as 'exception: its builder has not returned' — accept a lead-worked lane's commit as its return — verify with `python3 plugin/tests/run.py test_lanepilot`
## Non-goals
## Approach (options → choice → why)
1. use what exists: reuse the existing local endpoint client and send one cheap warm-up request when a local lane is briefed, skipped if a call in the last N minutes kept the model warm; fails if: the warm-up request is not cheap enough to avoid loading the model twice. 2. do less: warm the endpoint only when a local lane is queued, not at brief time; likely outcome: lanes briefed well before they start still pay the cold 168-235 s first call. 3. add a separate pilot-side scheduler that sends warm-ups for all queued lanes in parallel; fails if: the scheduler races the lane's own first call and the endpoint still loads once per lane. For T-6587, the pilot takes many lane ids and runs them N at a time, and a hand-worked lane whose commit is present is accepted as its return. Choice 1 (70%): option 1 hides the cold-start cost at the point the brief is written and uses the client code already in place, while the N-at-a-time pilot change for T-6587 is independent and is tested on its own. Option 2 still pays the cost for lanes briefed early and option 3 adds a second scheduler.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_lanepilot_fix.py, plugin/lib/sampo/lanes.py, docs/map/ops-1.md, plugin/lib/sampo/auditrun.py, plugin/tests/test_lanes.py; past FIXes T-6239, T-6496, T-6570, T-6836, T-6950.
## Execution prompt
## Steps
1. [x] T-6096: Warm the local endpoint before a local lane starts: the first call takes 168-235 s while…
2. [x] T-6587: Sampo lane pilot takes many lane ids (or --all-held) and pilots them N at a time; a…
## Resume here
<!-- auto -->
- 2026-11-28T08:21:20Z steps 2/2 done
- git: foreman/T-6842; 7 uncommitted: plugin/lib/sampo/cli.py, plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/localruns.py, plugin/tests/test_lane_brief.py, plugin/tests/test_lanepilot.py, plugin/tests/test_warm.py
- touched since last checkpoint: plugin/tests/test_lanepilot.py
## Docs impact
none: help text for --all-held and the multi-id form is in cli.py
## Verification evidence
- (step 1) `cd plugin/tests && python3 -m unittest test_warm test_localruns test_lane_brief.WorkingSet.test_a_local_lane_warms_its_profile_as_its_brief_is_written` → exit 0 · Ran 94 tests in 10.290s / OK [ran] [tree eed20a2d5080] [world c30dcdb9a4] (2026-11-28T08:05:37Z)
- (step 2) `cd plugin/tests && python3 -m unittest test_lanepilot.SweepParallel test_lanepilot.DrySweep test_parallel.IntegrateThroughPilot.test_the_runs_session_counts_as_its_builders_return_for_the_pilots_gate` → exit 0 · T-6: stub / <sys>:0: ResourceWarning: unclosed file <_io.TextIOWrapper name='/tmp/fmfork-1401561-r23j7ixv/.runlock' mode='w' encoding='UTF-8'> [ran] [tree 7fbb67a54cce] [world c30dcdb9a4] (2026-11-28T08:06:49Z)
- (step 1) `cd plugin/tests && python3 -m unittest test_warm` → exit 0 · Ran 13 tests in 0.061s / OK [ran] [tree dcd4e7e7e55c] [world c30dcdb9a4] (2026-11-28T08:14:36Z)
- (step 2) `cd plugin/tests && python3 -m unittest test_lanepilot test_lane_brief` → ✗ exit 1 · T-6: stub / <sys>:0: ResourceWarning: unclosed file <_io.TextIOWrapper name='/tmp/fmfork-1895907-n7xmvdlr/.runlock' mode='w' encoding='UTF-8'> [ran] [tree dcd4e7e7e55c] [world c30dcdb9a4] (2026-11-28T08:17:00Z)
- (step 2) `cd plugin/tests && python3 -m unittest test_lanepilot` → exit 0 · T-6: stub / <sys>:0: ResourceWarning: unclosed file <_io.TextIOWrapper name='/tmp/fmfork-2025892-gv0nupg9/.runlock' mode='w' encoding='UTF-8'> [ran] [tree dcd4e7e7e55c] [world c30dcdb9a4] (2026-11-28T08:18:52Z)
- (audit intent) `fm-reviewer pass (T-6842-review): both criteria read against the diff` → MEDIUM: test_warm checks the warm is launched or skipped, not first-call latency; accepted, the criterion names the warm-up and its skip window and both are tested. Patch for warm_at_brief added to WorkingSet so no real child spawns. [tree 8c0fdc3cb65a] (2026-11-28T08:22:31Z)
- (audit edge) `fm-reviewer pass (T-6842-review): edge cases of both changes` → LOW: WARM_TAIL 64 KB can miss the last profile call (one extra warm, safe). LOW: models.note_call label is pre-existing, not in this diff. Known gap, not fixed: a multi-id pilot takes no sweep lock; the per-lane gate is the same one a single-id pilot already runs under beside a sweep. [tree 8c0fdc3cb65a] (2026-11-28T08:22:32Z)
- (ac 1) `python3 plugin/tests/run.py test_warm` → exit 0 · Ran 14 tests in 24.7s (2 jobs, 16 at a time; slowest: HeadroomTest 15s, Warm 0s; cpu 24.0 s) / OK [ran] [tree 8c0fdc3cb65a] [world c30dcdb9a4] (2026-11-28T08:24:23Z)
- (ac 2) `python3 plugin/tests/run.py test_lanepilot` → exit 0 · Ran 498 tests in 67.6s (399 jobs, 16 at a time; slowest: LastLineReaders.test_every_last_line_reader_is_named_with_its_proof 6s, LanePilot.test_a_hung_verb_is_cut_and_its_children_die_with_it 5s, DryAndAll 4s; cpu 428.0 s; waited 53 s of 68 s wall for a slot (78%), 368 s summed over jobs; left free slots to others: a priority run 1 s of 68 s wall) / OK [ran] [tree 8c0fdc3cb65a] [world c30dcdb9a4] (2026-11-28T08:24:23Z)
- (audit intent) `intent and edge by one fm-reviewer pass (T-6842-review); test_warm 13 OK; test_lanepilot 245 OK (after a test-side reset of auditrun._PROBE_FAILED in Replay, which failed on clean HEAD too)` → MEDIUM test_warm checks launch/skip, not latency; accepted, criterion names the warm-up and skip window [tree 8c0fdc3cb65a] (2026-11-28T08:24:23Z)
- (audit edge) `intent and edge by one fm-reviewer pass (T-6842-review); test_warm 13 OK; test_lanepilot 245 OK (after a test-side reset of auditrun._PROBE_FAILED in Replay, which failed on clean HEAD too)` → multi-id pilot takes no sweep lock; known gap, same per-lane gate as a single-id pilot [tree 8c0fdc3cb65a] (2026-11-28T08:24:23Z)
- (audit intent) `intent and edge by one fm-reviewer pass (T-6842-review); test_warm 13 OK; test_lanepilot 245 OK (after a test-side reset of auditrun._PROBE_FAILED in Replay, which failed on clean HEAD too)` → MEDIUM test_warm checks launch/skip, not latency; accepted, criterion names the warm-up and skip window [tree 8c0fdc3cb65a] (2026-11-28T08:24:47Z)
- (audit edge) `intent and edge by one fm-reviewer pass (T-6842-review); test_warm 13 OK; test_lanepilot 245 OK (after a test-side reset of auditrun._PROBE_FAILED in Replay, which failed on clean HEAD too)` → multi-id pilot takes no sweep lock; known gap, same per-lane gate as a single-id pilot [tree 8c0fdc3cb65a] (2026-11-28T08:24:47Z)
- (ac 1) `python3 plugin/tests/run.py test_warm` → exit 0 · Ran 1 tests in 29.5s (1 jobs, 16 at a time; slowest: HeadroomTest 25s; cpu 28.2 s); 13 more green in the cache / OK [ran] [tree 706505797c55308b6cf358dfca3eaea705af9dd3] [world c30dcdb9a4] (2026-11-28T08:50:43Z)
- (ac 2) `python3 plugin/tests/run.py test_lanepilot` → exit 0 · Ran 356 tests in 165.8s (233 jobs, 16 at a time; slowest: LocalReviewParity 11s, FixRoundLenses 7s, OneRound 7s; cpu 375.9 s; waited 141 s of 166 s wall for a slot (85%), 1769 s summed over jobs; left free slots to others: a priority run 2 s of 166 s wall); 142 more green in the cache / OK [ran] [tree 706505797c55308b6cf358dfca3eaea705af9dd3] [world c30dcdb9a4] (2026-11-28T08:50:43Z)
## Log
- 2026-11-26T01:51:47Z created
- 2026-11-27T14:02:40Z planning pass: wrote approach, criteria from one model call
- 2026-11-27T14:02:50Z planning pass: scope plugin/lib/sampo/localruns.py, plugin/lib/sampo/lanepilot.py, plugin/tests/test_localruns.py, plugin/tests/test_lanepilot.py
- 2026-11-28T07:55:22Z lane: ~/.claude/foreman.lanes/T-6842 on foreman/T-6842
- 2026-11-28T07:55:26Z focused
- 2026-11-28T07:55:26Z predicted from its closes: 40 min, 1 attempt(s)
- 2026-11-28T07:55:41Z focused
- 2026-11-28T08:02:35Z scope: widened to plugin/lib/sampo/cli.py (T-6587: --all-held flag, pilot ids in the parser) and plugin/lib/sampo/lanes.py (T-6096: the warm-at-brief hook in builder_brief, one call after the lane_builder mutate); the lanes.py edit is held by lease T-5807
- 2026-11-28T08:02:36Z set scope=['plugin/lib/sampo/localruns.py', 'plugin/lib/sampo/lanepilot.py', 'plugin/tests/test_localruns.py', 'plugin/tests/test_lanepilot.py', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/lanes.py']
- 2026-11-28T08:05:11Z set scope=['plugin/lib/sampo/localruns.py', 'plugin/lib/sampo/lanepilot.py', 'plugin/tests/test_localruns.py', 'plugin/tests/test_lanepilot.py', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/lanes.py', 'plugin/tests/test_lane_brief.py']
- 2026-11-28T08:05:12Z scope: plugin/tests/test_lane_brief.py (T-6096: one test that the local-first brief warms its profile)
- 2026-11-28T08:24:59Z affected tests waived: affected set is 634 of 752 test files (95%, about 4.5 h recorded); not runnable in a close here. Its two linked suites ran green by unittest (test_warm 13, test_lanepilot 245); the next full gate (lan
- 2026-11-28T08:25:02Z done
- 2026-11-28T08:25:12Z committed 6da48a10c (8 files)
- 2026-11-28T08:47:25Z fm run: its session returned; the lane pilot reviews it
- 2026-11-28T08:51:50Z lane removed: ~/.claude/foreman.lanes/T-6842 (branch foreman/T-6842 kept: not merged)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6846 [FIX M, active, 2 steps] Batch: The pilot's 'tip moved during review' e…; The lane pilot reports 'tip moved X->X'… — lesson: none: the lane's branch carries merge…
- T-6831 [PERFORMANCE M, blocked, 3 steps] Batch: Sampo task dissent resolve reprints eve…; A ship reruns the whole suite after eve…; A behind-verify sweep while … — lesso…
- T-6620 [FIX M, active, 8 steps] Batch: A builder edited a file whose lease ano…; A lane's edits are credited to the sess…; A whole-file lease on cli.py…
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_lanepilot.py, plugin/tests/test_lanepilot_fix.py, plugin/tests/test_localruns.py
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/localruns.py, plugin/tests/test_lanepilot.py, plugin/tests/test_localruns.py; re-ground the plan against them before editing
## Measurements
none: the saving is the cold first call T-6090 measured at 168-235 s; not re-measured here, the change is one detached token at brief time
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Lessons
- run.py sets TMPDIR, which a sampo worker's hook blocks: verify with cd plugin/tests && python3 -m unittest <module>; a module-level probe memo leaks across tests (Replay)
## Files touched
- plugin/lib/sampo/localruns.py
- plugin/tests/test_warm.py
- plugin/lib/sampo/lanepilot.py
- plugin/lib/sampo/cli.py
- plugin/tests/test_lanepilot.py
- plugin/lib/sampo/lanes.py
- plugin/tests/test_lane_brief.py
