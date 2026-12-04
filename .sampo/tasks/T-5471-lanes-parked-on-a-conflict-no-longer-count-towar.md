---
id: T-5471
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-21T21:25:09Z
updated: 2026-11-21T21:29:07Z
base: f8b25661859ed0c0d79586310d95a420180ff818
base_tree: f34f28b449795cd19a856b773078512fe7eb847e
predict_minutes: 30
predict_attempts: 1
plan0_at: 2026-11-21T21:25:12Z
plan0_scope: []
verified: strong
unproven: [red]
---
# Lanes parked on a conflict no longer count toward the unmerged and land-backlog caps that refuse a new brief, so their own rebuilds and other work can start
## Raw request
> Lanes parked on a conflict no longer count toward the unmerged and land-backlog caps that refuse a new brief, so their own rebuilds and other work can start
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] two finished lanes parked on a conflict at their tips leave a brief free under UNMERGED_MAX=2, and unparked ones still refuse — verify with `python3 plugin/tests/run.py test_lanes.Lanes -k parked`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] test: parked finished lanes don't hold the unmerged cap
2. [x] lanes.builder_brief: count only finished lanes that are not parked (lanes.parked) toward both caps
## Resume here
<!-- auto -->
- 2026-11-21T21:27:00Z step 1/2: test: parked finished lanes don't hold the unmerged cap
- git: foreman/build; 2 uncommitted: plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py
- touched since last checkpoint: plugin/tests/test_lanes.py, plugin/lib/sampo/lanes.py
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_lanes.Lanes.test_lanes_parked_on_a_conflict_hold_neither_cap_so_rebuilds_can_start` → ✗ exit 1 · Ran 1 tests in 10.8s (1 jobs, 16 at a time; slowest: Lanes 1s; cpu 7.0 s) / FAILED (1 classes: test_lanes.Lanes) [ran] [tree 12a1f5f992bb] [world c30dcdb9a4] (2026-11-21T21:25:43Z)
- `python3 plugin/tests/run.py test_lanes.Lanes.test_lanes_parked_on_a_conflict_hold_neither_cap_so_rebuilds_can_start` → ✗ exit 1 · Ran 1 tests in 16.5s (1 jobs, 16 at a time; slowest: Lanes 1s; cpu 11.4 s) / FAILED (1 classes: test_lanes.Lanes) (start tree + this task's tests) [ran] [tree 77ceeee9d61f] [world c30dcdb9a4] (2026-11-21T21:28:14Z)
- `python3 plugin/tests/run.py test_lanes.Lanes.test_lanes_parked_on_a_conflict_hold_neither_cap_so_rebuilds_can_start` → exit 0 · Ran 0 tests in 8.5s (0 jobs, 16 at a time; slowest: ; cpu 6.3 s); 89 more green in the cache / OK [ran] [tree 77ceeee9d61f] [world c30dcdb9a4] (2026-11-21T21:28:14Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes.Lanes -k parked` → exit 0 · Ran 1 tests in 2.7s (1 jobs, 16 at a time; slowest: Lanes 1s; cpu 1.6 s) / OK [ran] [tree 77ceeee9d61f] [world c30dcdb9a4] (2026-11-21T21:28:27Z)
- (step 2) `python3 plugin/tests/run.py test_lanes.Lanes -k parked` → exit 0 · Ran 1 tests in 2.7s (1 jobs, 16 at a time; slowest: Lanes 1s; cpu 1.6 s) / OK [ran] [tree 77ceeee9d61f] [world c30dcdb9a4] (2026-11-21T21:28:27Z)
- (audit intent) `read the diff: builder_brief filters lanes.parked lanes out of the waiting list after _slots, before both backlog caps; out (the full list) is untouched; test_lanes 280 green` → the parked lanes that blocked 35 rebuilds no longer count; unparked finished lanes still refuse (the test's first half) [tree 77ceeee9d61f] (2026-11-21T21:28:27Z)
- (audit edge) `read the diff: builder_brief filters lanes.parked lanes out of the waiting list after _slots, before both backlog caps; out (the full list) is untouched; test_lanes 280 green` → a lane parked and then given a new commit is no longer parked (lanes.parked compares lane_stop_tip to HEAD) and counts again; a brief missing from briefs counts as waiting [tree 77ceeee9d61f] (2026-11-21T21:28:27Z)
- (audit self) `read the diff: builder_brief filters lanes.parked lanes out of the waiting list after _slots, before both backlog caps; out (the full list) is untouched; test_lanes 280 green` → no findings [tree 77ceeee9d61f] (2026-11-21T21:28:27Z)
- (audit intent) `read the diff: builder_brief filters lanes.parked lanes out of the waiting list after _slots, before both backlog caps; out (the full list) is untouched; test_lanes 280 green` → the parked lanes that blocked 35 rebuilds no longer count; unparked finished lanes still refuse (the test's first half) [tree 77ceeee9d61f] (2026-11-21T21:28:50Z)
- (audit edge) `read the diff: builder_brief filters lanes.parked lanes out of the waiting list after _slots, before both backlog caps; out (the full list) is untouched; test_lanes 280 green` → a lane parked and then given a new commit is no longer parked (lanes.parked compares lane_stop_tip to HEAD) and counts again; a brief missing from briefs counts as waiting [tree 77ceeee9d61f] (2026-11-21T21:28:50Z)
- (audit self) `read the diff: builder_brief filters lanes.parked lanes out of the waiting list after _slots, before both backlog caps; out (the full list) is untouched; test_lanes 280 green` → no findings [tree 77ceeee9d61f] (2026-11-21T21:28:50Z)
## Log
- 2026-11-21T21:25:09Z created
- 2026-11-21T21:25:12Z focused
- 2026-11-21T21:25:12Z predicted from its closes: 30 min, 1 attempt(s)
- 2026-11-21T21:28:54Z affected tests waived: test_lanes (280 tests, the module that owns builder_brief and every cap test) ran green this turn; the behind verify runs the full suite on the merged head
- 2026-11-21T21:28:58Z done
- 2026-11-21T21:29:07Z committed f9c789bf5 (2 files)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3135 [FIX S, done, 2 steps] The builder cap counts builders still working, not finished lanes waiting on a merge; unmerged finished lanes get their own larger cap, so …
- T-4375 [FEATURE M, done, 3 steps] FEATURE: a lane that conflicts with main only in docs/map/*.md is not parked by the… — lesson: A conflict gate has more than one door (…
- T-4349 [FEATURE M, active, 4 steps] FEATURE: sampo lane sync ID [--onto BRANCH]: a finished lane that conflicts with main…
- decision 2026-11-19: [revisited: still holds: train 5 (42 lanes) gated for 6 h at load 26-60 and is merging; train 6 is three trains of 18, 21 and 26 lanes, infra first …
- similar finished tasks took 2–3 steps
## Why not caught
none: the caps were written before parked lanes could pile up; live landing (T-5444) made parks the main backlog
## Plan gaps
- failed first: step 1 test: parked finished lanes don't hold the unmerged cap
## Files touched
- plugin/tests/test_lanes.py
- plugin/lib/sampo/lanes.py
