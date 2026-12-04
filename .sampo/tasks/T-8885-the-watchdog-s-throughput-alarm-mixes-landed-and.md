---
id: T-8885
type: FIX
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/watchdog.py, plugin/tests/test_watchdog.py]
depends_on: []
source: user
created: 2026-11-30T16:16:45Z
updated: 2026-11-30T19:23:57Z
asked: verbatim
base: 2da332f03226f3dabf3baadd88f3dd939047951a
base_tree: ed317f39124c4dd158fcb9e87c6e2193b95268b5
predict_minutes: 32
predict_attempts: 1
plan0_at: 2026-11-30T17:14:20Z
plan0_scope: [plugin/lib/sampo/watchdog.py, plugin/tests/test_watchdog.py]
builder_model: haiku
review_tree: 23edcb334665
changes_asked: a7edb38064646b7a6
changes_asked_at: 2026-11-30T17:24:22Z
changes_asked_tree: aabb4420e893
ptier: normal
ptier_why: claimed M; 141 changed lines
verified: strong
pilot_for: tip:999d13038d4e76f6789a4277f4a48fff8ea60fb6
reviewed_tip: bc93b1e44b836378578ef2bbb661a139654a24d8
accepted_tip: bc93b1e44b836378578ef2bbb661a139654a24d8
accepted_at: 1796061750.5
pilot_outcome: accepted
pilot_reason: 
pilot_done_for: tip:999d13038d4e76f6789a4277f4a48fff8ea60fb6
pilot_done_tip: 999d13038d4e76f6789a4277f4a48fff8ea60fb6
pilot_done_at: 2026-11-30T18:02:32Z
builder_returned: 2026-11-30T18:26:53Z
returned_tip: bc93b1e44b836378578ef2bbb661a139654a24d8
lane_stop: merged 2026-11-30T18:59:35Z
---
# The watchdog's throughput alarm mixes landed and never-landed lanes and names no cause
## Raw request
> FIX: The watchdog's throughput alarm mixes landed and never-landed lanes and names no cause
> CONTEXT: The user, 2026-11-30: "you've said probably 30x the fixes that are landing are going to solve the throughput problem, but they never do". Measured over 7 days for T-8877: returned lanes that land take a median 1.2 h from builder done to trunk; the land is busy only 39% of the time with a median of 1 lane per train, so the land is not the constraint. 69 of 108 returned lanes have not landed, and most have no owner. Earlier fixes sped up the land, which was already idle.
> CONTEXT: watchdog.py tick() (around line 326) reports builder done to on trunk with open lanes censored at now (median 59 h, p90 190 h) while landed lanes take a median 1.2 h; the alarm does not say which lanes have no owner or why. Report the landed-only median and p90 beside it, and count owner-less returned lanes by cause (dormant after a resume, left out of a train, changes asked with no fixer, blocked, ANDON) with their ids.
> DONE-WHEN: the alarm text carries the landed-only numbers and the per-cause counts with ids :: python3 plugin/tests/run.py test_watchdog -k ownerless
## Interpretation
Reading 1 (chosen): the watchdog's throughput alarm keeps its censored number (open lanes counted at now) and adds the landed-only median and p90 beside it, plus a count of owner-less returned lanes by cause with their ids, so the alarm says where the time goes. Reading 2 (ruled out): replace the censored number with the landed-only one. It would hide the unlanded lanes, which are the real jam.
## Assumptions (confidence)
## Acceptance criteria
- [x] The throughput alarm carries the landed-only numbers and the per-cause counts of owner-less lanes with ids — verify with `python3 plugin/tests/run.py test_watchdog -k ownerless`
## Non-goals
## Approach (options → choice → why)
1) use what exists: compute the landed-only numbers from the same ledger rows tick() already reads — likely outcome: two numbers added in about 20 lines. 2) do less: only the landed-only numbers — fails if: the alarm still names no cause, which is the second half of the ask. 3) both, with a small cause function from each lane's last ledger event (resume_park then idle, left out of a train, pilot_changes with no fixer, blocked, ANDON), at most 4 ids per cause — likely outcome: the alarm becomes a fix list, about 60 lines plus a test. Choice 3 (70%): the per-cause counts are what make the alarm actionable.
## Risks and rollback
Blast radius (sampo graph blast): co-changes docs/map/files-lib-4.md, plugin/lib/sampo/scorecard.py, MASTER.md, plugin/lib/fmwatchdog.py, plugin/lib/sampo/night.py; past FIXes T-6725.
## Execution prompt
## Steps
1. [x] Red: test_watchdog ownerless (a ledger with landed lanes plus dormant, left-out and changes-asked lanes; the alarm names the landed-only median and p90 and each cause's count with ids)
2. [x] watchdog.py tick(): landed-only numbers beside the censored ones; owner-less lanes counted by cause from each lane's last ledger event, at most 4 ids per cause
3. [x] Green: the test, then test_watchdog whole
## Resume here
<!-- auto -->
- 2026-11-30T17:26:54Z step 1/3: Red: test_watchdog ownerless (a ledger with landed lanes plus dormant, left-out and changes-asked lanes; the alarm names the landed-only median and p90 and each cause's count with ids)
- git: foreman/T-8885; 3 uncommitted: docs/map/files-lib-4.md, plugin/lib/sampo/watchdog.py, plugin/tests/test_watchdog.py
- touched since last checkpoint: docs/map/files-lib-4.md, plugin/lib/sampo/watchdog.py, plugin/tests/test_watchdog.py
## Docs impact
docs/map/files-lib-4.md: fmwatchdog entry names landed_n/landed_median_h/landed_p90_h/stuck_ids and ownerless(...) with OWNERLESS_IDS
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_watchdog -k ownerless` → ✗ exit 1 · Ran 3 tests in 3.9s (2 jobs, 16 at a time; slowest: Ticks 0s, Ownerless 0s; cpu 1.8 s) / FAILED (2 classes: test_watchdog.Ticks, test_watchdog.Ownerless) [ran] [tree aa451fb18021] [world c30dcdb9a4] (2026-11-30T17:18:35Z)
- (step 2) `python3 plugin/tests/run.py test_watchdog -k ownerless` → exit 0 · Ran 3 tests in 2.4s (2 jobs, 16 at a time; slowest: Ticks 0s, Ownerless 0s; cpu 1.6 s) / OK [ran] [tree a80589f3f95d] [world c30dcdb9a4] (2026-11-30T17:19:20Z)
- (step 3) `python3 plugin/tests/run.py test_watchdog` → exit 0 · Ran 63 tests in 56.3s (10 jobs, 16 at a time; slowest: Ticks 2s, Census 1s, Gauges 0s; cpu 15.6 s; waited 39 s of 56 s wall for a slot (69%), 156 s summed over jobs; left free slots to others: a priority run 2 s of 56 s wall) / OK [ran] [tree 8cfa14065232] [world c30dcdb9a4] (2026-11-30T17:21:12Z)
- `python3 plugin/tests/run.py test_watchdog -k ownerless` → ✗ exit 1 · Ran 3 tests in 27.8s (2 jobs, 16 at a time; slowest: Ticks 0s, Ownerless 0s; cpu 7.1 s; waited 19 s of 28 s wall for a slot (68%), 21 s summed over jobs) / FAILED (2 classes: test_watchdog.Ticks, test_watchdog.Ownerless) (start tree + this task's tests) [ran] [tree 8cfa14065232] [world c30dcdb9a4] (2026-11-30T17:22:14Z)
- `python3 plugin/tests/run.py test_watchdog -k ownerless` → exit 0 · Ran 3 tests in 2.6s (2 jobs, 16 at a time; slowest: Ticks 0s, Ownerless 0s; cpu 1.6 s) / OK [ran] [tree 8cfa14065232] [world c30dcdb9a4] (2026-11-30T17:22:14Z)
- (step 2) `python3 plugin/tests/run.py test_watchdog -k ownerless` → exit 0 · Ran 4 tests in 3.9s (2 jobs, 16 at a time; slowest: Ticks 0s, Ownerless 0s; cpu 1.7 s) / OK [ran] [tree 07508c3118f5] [world c30dcdb9a4] (2026-11-30T17:27:35Z)
- (step 3) `python3 plugin/tests/run.py test_watchdog` → exit 0 · Ran 0 tests in 9.5s (0 jobs, 16 at a time; slowest: ; cpu 5.9 s); 64 more green in the cache / OK [ran] [tree 07508c3118f5] [world c30dcdb9a4] (2026-11-30T17:27:47Z)
- (ac 1) `python3 plugin/tests/run.py test_watchdog -k ownerless` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T17:27:35Z [ran] [tree 07508c3118f5] [world c30dcdb9a4] (2026-11-30T17:28:22Z)
- (audit intent) `red→green: test_watchdog -k ownerless fails on the start tree and passes now; full test_watchdog module 64 OK; fm-reviewer pass (intent, edge, adversary) — 4 findings verified and addressed or decided (see decisions.md)` → landed-only numbers and per-cause owner-less ids with ids ride the regressed note and state; left-out-of-a-train cause not implemented (lane_train_red carries only a count) [tree 07508c3118f5] (2026-11-30T17:28:22Z)
- (audit edge) `red→green: test_watchdog -k ownerless fails on the start tree and passes now; full test_watchdog module 64 OK; fm-reviewer pass (intent, edge, adversary) — 4 findings verified and addressed or decided (see decisions.md)` → unknown-host builders now get other_host, not dormant; ids kept in state, capped at 4 per cause in the note [tree 07508c3118f5] (2026-11-30T17:28:22Z)
- (audit adversary) `red→green: test_watchdog -k ownerless fails on the start tree and passes now; full test_watchdog module 64 OK; fm-reviewer pass (intent, edge, adversary) — 4 findings verified and addressed or decided (see decisions.md)` → ok, no findings [tree 07508c3118f5] (2026-11-30T17:28:22Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 41cf39115d6e] (2026-11-30T18:00:18Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 41cf39115d6e] (2026-11-30T18:00:19Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 23edcb334665] (2026-11-30T18:02:20Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 23edcb334665] (2026-11-30T18:02:21Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 23edcb334665] (2026-11-30T18:02:23Z)
- (ac 1) `python3 plugin/tests/run.py test_watchdog -k ownerless` → exit 0 · Ran 4 tests in 8.1s (2 jobs, 16 at a time; slowest: Ticks 0s, Ownerless 0s; cpu 7.2 s) / OK [ran] [tree 23edcb334665a1de4ce4f7c54ef6b7cd575d405a] [world c30dcdb9a4] (2026-11-30T18:27:04Z)
## Log
- 2026-11-30T16:16:45Z created
- 2026-11-30T16:28:47Z set scope=['plugin/lib/sampo/watchdog.py', 'plugin/tests/test_watchdog.py']
- 2026-11-30T17:14:17Z lane: ~/.claude/foreman.lanes/T-8885 on foreman/T-8885
- 2026-11-30T17:14:20Z focused
- 2026-11-30T17:14:20Z predicted from its closes: 32 min, 1 attempt(s)
- 2026-11-30T17:22:27Z scope: docs/map/files-lib-4.md, the watchdog's map entry, names the new fields and ownerless() (its docs impact)
- 2026-11-30T17:28:55Z done
- 2026-11-30T17:29:16Z committed 999d13038d (4 files)
- 2026-11-30T18:26:53Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T18:59:35Z merged foreman/T-8885 in merge train
- 2026-11-30T19:23:57Z lane removed: ~/.claude/foreman.lanes/T-8885
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-8697 [FIX L, active, 3 steps] Returned-and-stuck lanes: record why builders stop, measure the backlog honestly — lesson: A read cap that ends the start search must not…
- T-8882 [FIX M, planned, 3 steps] Dormant lanes: a resumed lane session that commits a fix and stops is never re-reviewed,…
- T-8299 [PERFORMANCE M, active, 7 steps] Batch: PERF: a lane's audits are voided by a m…; Hidden automations: every chore Sampo d…; A task closed inside its lan… — lesson…
- decision 2026-11-30: Recommendation: build the merge-throughput items first (T-8895 shortest-first, T-8897 AIMD width, T-8898 flaky retry, T-8899 batch cap, T-8896 pass-…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_watchdog.py
## Why not caught
the watchdog tests covered the median and the regressed flag but not the split between landed and owner-less lanes
## Lessons
- A throughput alarm must say which lanes are stuck and why; a mixed censored number alone hides a stall
## Plan gaps
- failed first: step 1 Red: test_watchdog ownerless (a ledger with landed lanes plus dormant, left-out and changes-asked l…
## Files touched
- plugin/tests/test_watchdog.py
- plugin/lib/sampo/watchdog.py
- docs/map/files-lib-4.md
