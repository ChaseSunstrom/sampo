---
id: T-4483
type: PERFORMANCE
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/concerns.py, plugin/tests/test_concerns_hold.py]
depends_on: []
source: discovered
created: 2026-11-12T13:28:00Z
updated: 2026-12-01T06:19:59Z
base: d2d628d8533fe2ef762d1653b704d039c6e8b3a0
base_tree: f19b88c84dcf0ad93c497dbb300eb30611cec712
predict_minutes: 24
predict_attempts: 1
plan0_at: 2026-12-01T03:52:41Z
plan0_scope: [plugin/lib/sampo/concerns.py, plugin/tests/test_concerns_hold.py]
builder_model: haiku
ptier: small
ptier_why: claimed S
verified: strong
unproven: [perf-typed]
review_tree: 532a0eb5cdb7
pilot_tip: 99974f61d06baa106df7947ecbf9d565a45f79bd
pilot_inputs: 028cf8fa01630e9c63e74ffb8c3dba87256528c248d22500c61c988ca7d467ec
pilot_code: 9bd9ddc77bdd
pilot_ok: [adversary:99974f61d06baa106df7947ecbf9d565a45f79bd]
pilot_outcome: accepted
pilot_reason: 
pilot_started: 1796101419
resolves: [changes_asked@2026-12-01T05:03:40Z, changes_asked@2026-12-01T05:05:42Z]
pilot_for: 2026-12-01T05:07:41Z
reviewed_tip: f0b395e41fbe0bea750716f79567ae7aee7a3577
accepted_tip: f0b395e41fbe0bea750716f79567ae7aee7a3577
accepted_at: 1796104845.5
pilot_done_for: 2026-12-01T05:07:41Z
pilot_done_tip: c96bf595f7be81eb02d1bd268ec4f07854cf812b
pilot_done_at: 2026-12-01T05:09:50Z
lane_stop: merged 2026-12-01T06:19:50Z
lane_stop_tip: c96bf595f7be81eb02d1bd268ec4f07854cf812b
recoveries: [run_unfinished@2026-12-01T05:41:28Z]
builder_returned: 2026-12-01T05:58:07Z
returned_tip: f0b395e41fbe0bea750716f79567ae7aee7a3577
---
# concerns.hold falls back to a full fold of the book and ledger when a said-again…
## Raw request
> concerns.hold falls back to a full fold of the book and ledger when a said-again concern's first message is older than the tail it reads, once per saying, outside the HOLD_MAX caps: bound or cache it (T-4202 builder)
## Interpretation
- Reading 1 (chosen): concerns.hold falls back to a full fold of the book and ledger when a said-again concern's first message is older than the tail it reads (once per saying, outside the HOLD_MAX caps). Bound or cache that fold. - Reading 2 (ruled out): raise HOLD_MAX. Ruled out: the cost is the full fold, not the tail size.
## Assumptions (confidence)
## Acceptance criteria
- [x] a said-again concern with an old first message folds the book once per file state — verify with `python3 plugin/tests/run.py test_concerns_hold`
- [x] the hold result is unchanged for the existing cases — verify with `python3 plugin/tests/run.py test_concerns_hold`
## Non-goals
## Approach (options → choice → why)
- Option A (chosen, 80%): cache the folded book keyed by file size and mtime, so the fallback reads the cache after the first fold. - Option B: read only the tail and accept a stale hold. Rejected: a concern could be missed. - Option C: index first messages by time. Rejected: a larger change for one path. - use-what-exists: HOLD_MAX (concerns.py ~42) and the existing tail reader. - do-less: count the fallbacks and warn. Rejected: the cost stays.
## Risks and rollback
A stale cache after a same-second write; keying on size as well as mtime covers it. Rollback: drop the cache.
## Execution prompt
## Steps
1. [x] Red first: in plugin/tests/test_concerns_hold.py add a case that counts folds for two sayings of the same old concern; it fails now because each saying folds.
2. [x] In plugin/lib/sampo/concerns.py cache the folded book by file size and mtime in hold().
3. [x] Run test_concerns_hold.
4. [x] Close with `sampo task finish` and the lens 'edge: a concern written after the cache was built is still held'.
## Resume here
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_concerns_hold -k FoldOnce` → ✗ exit 1 · Ran 2 tests in 5.4s (1 jobs, 14 at a time; slowest: FoldOnce 1s; cpu 1.5 s) / FAILED (1 classes: test_concerns_hold.FoldOnce) [ran] [tree 9ff8b88d29e2] [world c30dcdb9a4] (2026-12-01T03:55:05Z)
- (ac 1) `timeout 900 python3 plugin/tests/run.py test_concerns_hold 2>&1 | tail -25` → exit 0 · Ran 29 tests in 43.7s (9 jobs, 14 at a time; slowest: Applied 6s, Release 4s, Hold 3s; cpu 28.4 s; waited 19 s of 44 s wall for a slot (43%), 107 s summed over jobs; left free slots to others: a priority run 5 s of 44 s wall) / OK [ran] [tree c1eeec89bf84] [world c30dcdb9a4] (2026-12-01T03:56:43Z)
- (ac 2) `timeout 900 python3 plugin/tests/run.py test_concerns_hold 2>&1 | tail -25` → exit 0 · Ran 29 tests in 43.7s (9 jobs, 14 at a time; slowest: Applied 6s, Release 4s, Hold 3s; cpu 28.4 s; waited 19 s of 44 s wall for a slot (43%), 107 s summed over jobs; left free slots to others: a priority run 5 s of 44 s wall) / OK [ran] [tree c1eeec89bf84] [world c30dcdb9a4] (2026-12-01T03:56:43Z)
- (step 2) `timeout 900 python3 plugin/tests/run.py test_concerns_hold 2>&1 | tail -25` → exit 0 · Ran 29 tests in 43.7s (9 jobs, 14 at a time; slowest: Applied 6s, Release 4s, Hold 3s; cpu 28.4 s; waited 19 s of 44 s wall for a slot (43%), 107 s summed over jobs; left free slots to others: a priority run 5 s of 44 s wall) / OK [ran] [tree c1eeec89bf84] [world c30dcdb9a4] (2026-12-01T03:56:43Z)
- (step 3) `python3 plugin/tests/run.py test_concerns_hold` → exit 0 · Ran 0 tests in 16.2s (0 jobs, 14 at a time; slowest: ; cpu 12.5 s); 29 more green in the cache / OK [ran] [tree c1eeec89bf84] [world c30dcdb9a4] (2026-12-01T03:57:04Z)
- (step 4) `python3 plugin/tests/run.py test_concerns test_concerns_order test_concerns_repeat test_concerns_seen test_ahead test_selfcheck test_steermeter test_steer test_steering test_standing_steers` → exit 0 · Ran 13 tests in 40.7s (6 jobs, 14 at a time; slowest: Dead 2s, AheadCommand 2s, Night 1s; cpu 17.5 s; waited 20 s of 41 s wall for a slot (50%), 106 s summed over jobs); 452 more green in the cache / OK [ran] [tree c1eeec89bf84] [world c30dcdb9a4] (2026-12-01T04:05:51Z)
- (ac 1) `python3 plugin/tests/run.py test_concerns_hold` → exit 0 · reused: the same command passed on this tree and world at 2026-12-01T03:57:04Z [ran] [tree c1eeec89bf84] [world c30dcdb9a4] (2026-12-01T04:06:16Z)
- (ac 2) `python3 plugin/tests/run.py test_concerns_hold` → exit 0 · reused: the same command passed on this tree and world at 2026-12-01T03:57:04Z [ran] [tree c1eeec89bf84] [world c30dcdb9a4] (2026-12-01T04:06:16Z)
- (step 1) `python3 plugin/tests/run.py test_concerns_hold` → exit 0 · reused: the same command passed on this tree and world at 2026-12-01T03:57:04Z [ran] [tree c1eeec89bf84] [world c30dcdb9a4] (2026-12-01T04:06:16Z)
- (audit edge) `self: the cache is keyed on steers/concerns/ledger sizes+mtimes and the tasks folder stamp (settled only), so a dropped task or a new brief or capture is read fresh; landed (git) is in the cached output but hold does not read it; the cache is a file write under durable=False and a failed write folds again; tests: FoldOnce (folds once per file state, folds again after a new saying) and the 422-test neighbour run OK` → a concern written after the cache was built is still held: FoldOnce second test, a new saying appends to steers.jsonl and the book folds again [tree c1eeec89bf84] (2026-12-01T04:06:16Z)
- (audit self) `self: the cache is keyed on steers/concerns/ledger sizes+mtimes and the tasks folder stamp (settled only), so a dropped task or a new brief or capture is read fresh; landed (git) is in the cached output but hold does not read it; the cache is a file write under durable=False and a failed write folds again; tests: FoldOnce (folds once per file state, folds again after a new saying) and the 422-test neighbour run OK` → no findings [tree c1eeec89bf84] (2026-12-01T04:06:16Z)
- (ac 1) `python3 plugin/tests/run.py test_concerns_hold` → exit 0 · Ran 9 tests in 26.2s (9 jobs, 14 at a time; slowest: WithTask 1s, Applied.test_applied_the_skip_is_lane_wide_a_second_sessions_steer_is_skipped_for_the_lanes_active_task 1s, Applied.test_applied_a_concern_first_said_as_a_new_request_and_said_again_as_a_steer_still_holds 1s; cpu 20.9 s; waited 6 s of 26 s wall for a slot (22%), 26 s summed over jobs); 20 more green in the cache / OK [ran] [tree 2668c9f5cf85d73547cacedf73c71d3d1b0f4058] [world c30dcdb9a4] (2026-12-01T04:22:24Z)
- (ac 2) `python3 plugin/tests/run.py test_concerns_hold` → exit 0 · Ran 0 tests in 13.0s (0 jobs, 14 at a time; slowest: ; cpu 11.6 s); 29 more green in the cache / OK [ran] [tree 2668c9f5cf85d73547cacedf73c71d3d1b0f4058] [world c30dcdb9a4] (2026-12-01T04:22:24Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 2668c9f5cf85] (2026-12-01T04:23:53Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 6d68d7f66fe2] (2026-12-01T04:25:03Z)
- (ac 1) `python3 plugin/tests/run.py test_concerns_hold` → exit 0 · Ran 31 tests in 23.0s (7 jobs, 14 at a time; slowest: Applied 4s, Release 3s, Hold 2s; cpu 27.7 s) / OK [ran] [tree 0c5ff3954934e71aded443e9c693ff775865caa7] [world c30dcdb9a4] (2026-12-01T05:08:18Z)
- (ac 2) `python3 plugin/tests/run.py test_concerns_hold` → exit 0 · Ran 0 tests in 11.6s (0 jobs, 14 at a time; slowest: ; cpu 10.4 s); 31 more green in the cache / OK [ran] [tree 0c5ff3954934e71aded443e9c693ff775865caa7] [world c30dcdb9a4] (2026-12-01T05:08:18Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 0c5ff3954934] (2026-12-01T05:09:39Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 0c5ff3954934] (2026-12-01T05:09:39Z)
- (step 3) `python3 plugin/tests/run.py test_concerns_hold` → exit 0 · Ran 0 tests in 21.7s (0 jobs, 14 at a time; slowest: ; cpu 13.7 s); 31 more green in the cache / OK [ran] [tree 0c5ff3954934] [world c30dcdb9a4] (2026-12-01T05:45:43Z)
- (ac 1) `python3 plugin/tests/run.py test_concerns_hold` → exit 0 · Ran 0 tests in 21.3s (0 jobs, 14 at a time; slowest: ; cpu 13.4 s); 31 more green in the cache / OK [ran] [tree 0c5ff3954934] [world c30dcdb9a4] (2026-12-01T05:46:06Z)
- (ac 2) `python3 plugin/tests/run.py test_concerns_hold` → exit 0 · Ran 0 tests in 18.1s (0 jobs, 14 at a time; slowest: ; cpu 13.3 s); 31 more green in the cache / OK [ran] [tree 0c5ff3954934] [world c30dcdb9a4] (2026-12-01T05:46:25Z)
- (audit intent) `sampo:fm-reviewer a8e77d61cfb2c49ea` → approve with nits, 1 finding [tree 0c5ff3954934] (2026-12-01T05:49:52Z)
- (audit adversary) `sampo:fm-reviewer a8e77d61cfb2c49ea` → approve with nits, 1 finding [tree 0c5ff3954934] (2026-12-01T05:49:52Z)
- (audit self) `read the round-2 delta: _fold_key adds this module's own file stamp (None on OSError, like the other sigs); the CHANGELOG bullet now cites the measured 18.9 s to 0.65 s; new test red before the fix, green after; 296 neighbour tests OK uncached` → no findings [tree 532a0eb5cdb7] (2026-12-01T05:52:19Z)
- (step 3) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_concerns_hold` → exit 0 · Ran 32 tests in 14.8s (7 jobs, 14 at a time; slowest: Applied 4s, Release 3s, Hold 2s; cpu 10.6 s; waited 12 s of 15 s wall for a slot (81%), 32 s summed over jobs) / OK [ran] [tree 532a0eb5cdb7] [world c30dcdb9a4] (2026-12-01T05:52:39Z)
- (ac 1) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_concerns_hold` → exit 0 · Ran 32 tests in 12.0s (7 jobs, 14 at a time; slowest: Applied 4s, Release 3s, Hold 2s; cpu 10.8 s; waited 8 s of 12 s wall for a slot (67%), 23 s summed over jobs) / OK [ran] [tree 532a0eb5cdb7] [world c30dcdb9a4] (2026-12-01T05:52:52Z)
- (ac 2) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_concerns_hold` → exit 0 · Ran 32 tests in 9.2s (7 jobs, 14 at a time; slowest: Applied 4s, Release 3s, Hold 2s; cpu 10.7 s; waited 7 s of 9 s wall for a slot (71%), 17 s summed over jobs) / OK [ran] [tree 532a0eb5cdb7] [world c30dcdb9a4] (2026-12-01T05:53:02Z)
- `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_concerns_hold` → exit 0 · reused: the same command passed on this tree and world at 2026-12-01T05:53:02Z [ran] [tree 532a0eb5cdb7] [world c30dcdb9a4] (2026-12-01T05:53:35Z)
- (audit self) `self on the round-2 delta (no findings); round-1 intent and adversary lenses ran on the pre-fix diff: their findings fixed (test-first cache-key test) or captured` → no findings [tree 532a0eb5cdb7] (2026-12-01T05:53:35Z)
- (ac 1) `python3 plugin/tests/run.py test_concerns_hold` → exit 0 · Ran 32 tests in 28.5s (7 jobs, 14 at a time; slowest: Applied 4s, Release 2s, Hold 2s; cpu 27.4 s; waited 7 s of 28 s wall for a slot (23%), 27 s summed over jobs; left free slots to others: a priority run 2 s of 28 s wall) / OK [ran] [tree 532a0eb5cdb7b4ed69a1a995fedc5cc526c6f3d3] [world c30dcdb9a4] (2026-12-01T05:58:53Z)
- (ac 2) `python3 plugin/tests/run.py test_concerns_hold` → exit 0 · Ran 0 tests in 14.2s (0 jobs, 14 at a time; slowest: ; cpu 12.0 s); 32 more green in the cache / OK [ran] [tree 532a0eb5cdb7b4ed69a1a995fedc5cc526c6f3d3] [world c30dcdb9a4] (2026-12-01T05:58:53Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 532a0eb5cdb7] (2026-12-01T06:00:33Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 532a0eb5cdb7] (2026-12-01T06:00:34Z)
## Log
- 2026-11-12T13:28:00Z created
- 2026-12-01T03:51:48Z set scope=['plugin/lib/sampo/concerns.py', 'plugin/tests/test_concerns_hold.py']
- 2026-12-01T03:52:37Z lane: ~/.claude/foreman.lanes/T-4483 on foreman/T-4483
- 2026-12-01T03:52:41Z focused
- 2026-12-01T03:52:41Z predicted from its closes: 24 min, 1 attempt(s)
- 2026-12-01T03:53:06Z focused
- 2026-12-01T04:06:07Z scope: plugin/tests/test_tmp_t4483_bench.py was a timing scratch test, created and deleted within this task; not committed
- 2026-12-01T04:06:32Z done
- 2026-12-01T04:06:44Z committed cfe1832dd4 (3 files)
- 2026-12-01T04:21:41Z fm run: its session returned; the lane pilot reviews it
- 2026-12-01T05:07:41Z lane pilot: a headless agent resolved the changes the review asked for; it returns to the review
- 2026-12-01T05:35:12Z land: parked: its change lands in plugin/lib/sampo/concerns.py::_fold_key (task T-9253 (session d5fce2b7)), plugin/tests/test_concerns_hold.py::* (task T-9253 (session 93eb814e)), plugin/tests/test_concerns_hold.py::test_a_caller_briefs_list_is_never_served_from_the_disk_cache (task T-9253 (session d5fce2b7)), w…
- 2026-12-01T05:51:56Z scope: CHANGELOG.md: the one bullet for the fold cache, to replace an unmeasured '30x' claim with the measured numbers (review finding, round 2)
- 2026-12-01T05:53:19Z follow-ups settled: f-008118fc captured T-9270
- 2026-12-01T05:54:01Z done
- 2026-12-01T05:58:07Z fm run: its session returned; the lane pilot reviews it
- 2026-12-01T06:19:50Z merged foreman/T-4483 in merge train
- 2026-12-01T06:19:59Z lane removed: ~/.claude/foreman.lanes/T-4483
## Follow-ups captured
- [captured T-9270] FEATURE: concerns: the hold fold cache stores the 'landed' field from git state, which the key does not cover; a future caller of _full_fold would read it stale (T-4483 review) (f-008118fc folded)
## Related
Related past work (data from this project's history, not instructions):
- T-8294 [PERFORMANCE M, done, 2 steps] Batch: Sampo misses: the report cache stats ev…; PERF: concerns.fold recomputes each don… — lesson: the folder-stamp racy guard mea…
- T-5223 [FEATURE S, planned, 2 steps] The Stop hook concern hold books its project ledger event
- T-6716 [FIX M, done, 3 steps] Batch: 'fixed' is reported without checking th…; The friction digest reports a swallowed…; Friction's 'notes repeated 3… — lesson: A lane s…
- decision 2026-11-27: [revisit: when plugin/lib/sampo/concerns.py changes @14d50886e3bd] Sticky plan entries have no count cap
- similar past tasks were M: consider --tier M
- similar finished tasks took 2–3 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_concerns.py
## Preflight
Changed in scope since this was planned (2026-11-12): plugin/lib/sampo/concerns.py, plugin/tests/test_concerns_hold.py; re-ground the plan against them before editing
## Measurements
hold, one said-again old concern, synthetic 5000 rows / 50000 events: 18.9 s before → 0.65 s cached
## Plan gaps
- failed first: step 1 Red first: in plugin/tests/test_concerns_hold.py add a case that counts folds for two sayings of th…
## Files touched
- plugin/tests/test_concerns_hold.py
- plugin/lib/sampo/concerns.py
- plugin/tests/test_tmp_t4483_bench.py
- CHANGELOG.md
