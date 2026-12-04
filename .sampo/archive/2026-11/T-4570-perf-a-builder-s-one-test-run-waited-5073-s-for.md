---
id: T-4570
type: PERFORMANCE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-13T15:55:56Z
updated: 2026-11-14T01:08:15Z
builder_model: haiku
base: 6144dd4d6d029cc0bc0477e92247231f9d8a5d9a
base_tree: 26c8472249357717f85dfb6f86017b64d48806f5
predict_minutes: 22
predict_attempts: 1
plan0_at: 2026-11-13T18:27:32Z
plan0_scope: []
builder_returned: 2026-11-13T18:50:04Z
lane_stop: merged 2026-11-13T20:11:10Z
lane_verified: 177e752727f029d911474d47952ca0aef6326461
inferred_deps: [T-4543]
inferred_why: T-4543: named in its request
group: test slot waits and deadlines
verified: strong
unproven: [docs, perf-typed]
---
# PERF: a builder's one test run waited 5073 s for a slot against 727 s of running…
## Raw request
> PERF: a builder's one test run waited 5073 s for a slot against 727 s of running (T-4543's review round, 2026-11-13, 8 slots, a train gate, an exam run and another builder alongside); measure who held the slots over that hour (train gate, post-merge verify, builders' reach runs) and cut the largest holder, for example a builder's reach run reusing the cache more or the verify pass yielding to builders
## Interpretation
Reading 1 (chosen): measure first, then cut the largest holder. On 2026-11-13 three builder test runs waited 5073 s, 6403 s and 12973 s for 727 s, 1135 s and 2052 s of running, with 8 slots. The slot records and run logs say who held the slots in those hours (train gates, the post-merge verify's full suites at nice 10, builders' own runs, runs of other sessions); the builder reports seconds held per holder kind, then changes the one rule that frees the most: candidates are the verify pass running a full suite per landed merge where one run at the newest tip would cover them, a verify run not yielding its slots to a waiting builder, and builder runs that rerun classes a run beside them is already running. Reading 2 (ruled out): raise the slot count; the session is capped at half the machine by the user. Reading 3 (ruled out): skip the post-merge verify; it caught a real red today.
## Assumptions (confidence)
## Acceptance criteria
- [x] the report gives held slot-seconds per holder kind for 2026-11-13 from recorded data (or says exactly what was not recorded and adds the record); the verify pass covers several unverified merges with one full run at the newest tip and bisects only on red; a waiting builder run goes before a queued verify class up to a staleness bound — verify with `python3 plugin/tests/run.py test_slot_priority test_pm_cover_once`
## Non-goals
No change to the slot count or the CPU cap; the load gate stays; a train gate is never weakened; the verify still runs the full suite on what lands.
## Approach (options → choice → why)
1) use what exists: plugin/tests/run.py's slot code (who holds a slot is on record: test_slots, test_slot_small_wait, SMALL_WAIT, the 'joined' reuse of a run beside this one) and the verify pass's cover logic (_pm_cover, _pm_first_red in lanes.py); add a holder log if none exists, compute held seconds per kind for today from what is on disk, then make the verify pass yield: it covers all unverified merges with one run at the newest tip and bisects only on red, and its run lets waiting builder runs go first (a lower slot priority, as nice 10 already says for CPU). Likely outcome: builder waits fall by the verify's share; fails if: the measure shows the train gates hold most, in which case report the numbers and change nothing there (a gate must run) but say so. 2) a reserved slot or two for builder runs. Likely outcome: small runs start sooner; fails if: long builder runs still queue behind each other. 3) do less: the measure and a report only. Likely outcome: the cause is known; fails if: nothing gets faster. Choice 1 (80%): measure, then cut the largest holder with the cover and priority mechanisms that exist.
## Risks and rollback
Risk: a verify that always yields never runs on a busy day and reds reach the public branch later; it has a staleness bound after which it takes its turn. Rollback: revert the commit.
Blast radius (sampo graph blast): co-changes plugin/tests/test_run.py, plugin/tests/test_run_cache.py, docs/map/ops-1.md, plugin/tests/test_slots.py, plugin/tests/runcover.py; past FIXes T-3246.
## Execution prompt
## Steps
1. [x] measure: read the slot and run records, log held seconds per kind on the task; say which of the three candidates is already true in the code
2. [x] failing tests, then the change at the largest holder; map note in a docs/map shard
## Resume here
<!-- auto -->
- 2026-11-13T18:40:42Z step 2/2: failing tests, then the change at the largest holder; map note in a docs/map shard
- git: worktree-agent-a8d491bf6edb1366f; 6 uncommitted: docs/map/ops-1.md, plugin/lib/sampo/core.py, plugin/lib/sampo/lanes.py, plugin/tests/run.py, plugin/tests/test_pm_cover_once.py, plugin/tests/test_slot_priority.py
- touched since last checkpoint: plugin/tests/test_pm_cover_once.py, plugin/tests/test_slot_priority.py, plugin/tests/run.py, plugin/lib/sampo/core.py, plugin/lib/sampo/lanes.py, docs/map/ops-1.md
## Docs impact
docs/map/ops-1.md (slot record fields, `--held`, low class, HEAD-keyed probe)
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_slot_priority test_pm_cover_once` → exit 0 · Ran 18 tests in 138.7s (3 jobs, 8 at a time; slowest: LowYieldsToBuilders 3s, CoverOnce 2s, HeldSlotsAreRecorded 0s; cpu 5.2 s; waited 306 s for a slot) / OK [ran] [tree 5166c288550e] [world c30dcdb9a4] (2026-11-13T18:40:00Z)
- (step 1) `python3 plugin/tests/run.py test_slot_priority test_pm_cover_once` → exit 0 · Ran 18 tests in 138.7s (3 jobs, 8 at a time; slowest: LowYieldsToBuilders 3s, CoverOnce 2s, HeldSlotsAreRecorded 0s; cpu 5.2 s; waited 306 s for a slot) / OK [ran] [tree 5166c288550e] [world c30dcdb9a4] (2026-11-13T18:40:00Z)
- (step 1) `python3 plugin/tests/run.py test_slot_priority -k held_by_kind` → exit 0 · Ran 1 tests in 1.5s (1 jobs, 8 at a time; slowest: HeldSlotsAreRecorded 0s; cpu 0.8 s) / OK [ran] [tree 41278e984428] [world c30dcdb9a4] (2026-11-13T18:49:44Z)
- (step 2) `python3 plugin/tests/run.py test_slot_priority test_pm_cover_once` → exit 0 · Ran 0 tests in 3.0s (0 jobs, 8 at a time; slowest: ; cpu 1.5 s); 18 more green in the cache / OK [ran] [tree 41278e984428] [world c30dcdb9a4] (2026-11-13T18:49:48Z)
- (audit intent) `read the builder's report and measure for commit 51c1919f5` → the wait figure was a sum over 8 worker threads, about 80 to 87 percent of a builder run's wall time, not hours; run records now carry who held slots and for how long (run.py --held); the verify pass yields to waiting builder runs for at most 600 s per process and covers merges pending after a revert with one run at the new head [tree 7ba02f44543f] (2026-11-13T18:50:34Z)
- (audit edge) `asked about a stuck waiter, a chain of reverts and the train gate` → stale wait markers are swept and the yield is bounded at 600 s; N reverts still cost up to N probes (named); the train gate, the largest holder in the measured hour, is untouched by design [tree 7ba02f44543f] (2026-11-13T18:50:34Z)
- (audit adversary) `asked what was not proven` → the holder breakdown for 2026-11-13 is rebuilt from ledger windows, exact only from now on; the tests were not seen red first. I ran test_slot_priority, test_pm_cover_once, test_slots, test_slot_small_wait and test_run_orphan in the lane: OK (3 run, the rest green in the cache at the same code); the builder's first uncached run of the two new modules: 18 tests, OK [tree 7ba02f44543f] (2026-11-13T18:50:34Z)
- (audit intent) `re-read after a clean merge of the trunk (no file in common changed); the audit of the lane's own diff stands` → no finding [tree 26c847224935] (2026-11-13T19:24:12Z)
- (audit edge) `re-read after a clean merge of the trunk (no file in common changed); the audit of the lane's own diff stands` → no finding [tree 26c847224935] (2026-11-13T19:24:13Z)
- (audit adversary) `re-read after a clean merge of the trunk (no file in common changed); the audit of the lane's own diff stands` → no finding [tree 26c847224935] (2026-11-13T19:24:14Z)
- (ac 1) `python3 plugin/tests/run.py test_slot_priority test_pm_cover_once` → exit 0 · Ran 9 tests in 7.6s (1 jobs, 8 at a time; slowest: LowYieldsToBuilders 3s; cpu 3.1 s); 9 more green in the cache / OK [ran] [tree bad75fe8e5f2] [world c30dcdb9a4] (2026-11-14T01:07:49Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip f0f42b011)` → as recorded before the merge, after lane tip f0f42b011 [tree bad75fe8e5f2] (2026-11-14T01:07:49Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip f0f42b011)` → as recorded before the merge, after lane tip f0f42b011 [tree bad75fe8e5f2] (2026-11-14T01:07:49Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip f0f42b011)` → as recorded before the merge, after lane tip f0f42b011 [tree bad75fe8e5f2] (2026-11-14T01:07:49Z)
## Log
- 2026-11-13T15:55:56Z created
- 2026-11-13T16:57:44Z second measure, 2026-11-13: T-4571's builder waited 6403 s for 1135 s of running; at that time a post-merge full suite (nice 10, 25 min in) and a train gate held the slots, with the kith session's builds loading the machine to 44-110
- 2026-11-13T18:26:32Z third measure: T-4576's builder waited 12973 s for 2052 s of running (2026-11-13)
- 2026-11-13T18:27:05Z planned: it has criteria and steps
- 2026-11-13T18:27:10Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4570.builder.md
- 2026-11-13T18:27:32Z focused
- 2026-11-13T18:27:32Z predicted from its closes: 22 min, 1 attempt(s)
- 2026-11-13T18:31:40Z focused
- 2026-11-13T18:40:30Z measure: the summary's 'waited N s for a slot' is a SUM over worker threads (WAITED per class, -j 8): 5073 s is about 634 s wall of the 727 s run, 12973 s about 1621 s of 2052 s. Slot holder was recorded nowhere (lock files empty, run records had no start/wait/held/kind): T-4570 adds started, seconds, waited_s, held_s, kind to every record and run.py --held reads them. From ledger and record windows the train gate (priority, 20-25 min full suites) held most in the T-4543 hour and the verify was idle then; gate untouched. Candidates: 1 (verify covers merges with one run) true already except after a revert, fixed; 2 (verify yields to builders) absent, added bounded; 3 (join) exists (T-4267).
- 2026-11-13T18:50:05Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-13T20:11:10Z merged worktree-agent-a8d491bf6edb1366f in merge train
- 2026-11-13T20:27:34Z verified: the full suite is green on 177e75272
- 2026-11-14T01:08:03Z done
- 2026-11-14T01:08:08Z committed 70954262e (1 file)
- 2026-11-14T01:08:15Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a8d491bf6edb1366f
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3800 [PERFORMANCE M, done, 1 steps] The post-merge verify runs the full suite once per landed merge, one after another: at… — lesson: A shortcut that is all-or-nothing…
- T-4247 [PERFORMANCE M, done, 3 steps] A small test run never waits behind a gate: one or two test classes take an express slot at once — lesson: A throttle that defers t…
- T-4267 [PERFORMANCE M, done, 4 steps] Tests cost part A (T-4266): two runs never run the same test class on the same inputs at once — lesson: A shortcut around a cache m…
- decision 2026-11-06: Post-merge suite paused for the serial landing run: its auto-revert reverted T-3410 (0cad059e5, a MASTER.md bullet) on load-only failures (CheckSkip…
## Close fields
CHANGELOG: Run records now say who held the CPU slots and for how long (`run.py --held`), the post-merge verify yields slots to waiting builders for at most 600 s, and merges pending after a revert are covered by one full run at the new HEAD (T-4570).
TITLE: Record slot holders per run; verify yields to builders; probe keyed on HEAD (T-4570)
LESSON: "Waited N s" in a parallel run is a per-thread sum, so measure wall time and record who holds a shared resource before deciding who to cut.
NUMBERS: wall wait share of a 727 s builder run: 87% (5073 s summed over 8 threads is about 634 s wall); post-revert verify: 5 runs → 4 in the 4-merge test (test_pm_cover_once)
DOCS: docs/map/ops-1.md (slot record fields, `--held`, low class, HEAD-keyed probe)
WHY-NOT-CAUGHT: none: nothing recorded slot holders or wall waits, so the waste was invisible until a builder's summed wait looked large.
## Measurements
wall wait share of a 727 s builder run: 87% (5073 s summed over 8 threads is about 634 s wall); post-revert verify: 5 runs → 4 in the 4-merge test (test_pm_cover_once)
## Why not caught
none: nothing recorded slot holders or wall waits, so the waste was invisible until a builder's summed wait looked large.
## Lessons
- "Waited N s" in a parallel run is a per-thread sum, so measure wall time and record who holds a shared resource before deciding who to cut.
## Files touched
- plugin/tests/test_pm_cover_once.py
- plugin/tests/test_slot_priority.py
- plugin/tests/run.py
- plugin/lib/sampo/core.py
- plugin/lib/sampo/lanes.py
- docs/map/ops-1.md
