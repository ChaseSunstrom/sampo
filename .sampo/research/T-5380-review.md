**Verdict: approve with nits.** I found no correctness hole in the marking path. The real issues are performance: two leaders pick the same peers, and the batch's 900 s wall equals the quoted per-lane run time. I could not run any tests (read-only, no shell), so the acceptance commands are unrun.

## Per-lens results
- **intent:** I read the diff against both criteria. The early return at `train.py:3935` and the tip-guarded marks (`train.py:3598`) meet both. Nothing is missing or extra apart from the doc line.
- **adversary:** I walked three races: a moved tip, a peer that took a slot mid-batch, and a solo mark. None marks a lane green wrongly or strands it.
  - Every mark is re-read inside the `cli.mutate` lock and needs `check_state == running`, `check_tip == t` and `_lane_tip == t` (`train.py:3598`).
  - A peer that took a slot is skipped by the `queued="shape"` guard (`train.py:3600`). In the window between the flock and `started()`, the peer's `_shape_stage` re-reads `check_shape` and returns green (`train.py:3935`), so that is benign.
  - A conflicting peer is aborted and left out of `merged` (`train.py:512-520`).
  - `check_shape_solo` is only compared as `!= tip` (`train.py:3870`, `3937`). It never blocks the lane's own stage, and a new tip or `lanes.py:4209` makes it inert.
- **edge:**
  - **Scratch-tree leak:** A SIGTERM to the leader mid-batch skips the `finally`, so the scratch tree is left for the sweeper.
  - **Peers already merged:** Peers whose own stage is under way are not marked. The same goes for peers whose tip moved.
- **operator:** The per-leader cost is small: one `load_briefs` plus one `git rev-parse` per queued lane. Findings 1 and 2 are the cost-at-scale problems. The diff records no before/after measurement, only stubbed tests.
- **maintainer:** The tests assert behaviour and cover red, cut, conflict, moved tip, peer-took-slot, cap and solo. They miss concurrent leaders (finding 1).

## Findings
- MEDIUM — `plugin/lib/sampo/train.py:3859-3872`. `_shape_peers` reserves nothing, so a second leader batches the same peers as a running one.
  - **Scenario:** With 3 slots, leader A is mid-batch on lanes 1-7. Leader B takes a slot and `_shape_peers` returns the same lowest 7, because nothing marks lanes 1-7 as claimed until A finishes. B and C duplicate A's 15-minute run. That clears about 10 lanes per round instead of 24.
  - **Fix:** At batch start, mark members with a live lead claim (lead id and pid) and skip them in `_shape_peers`.
  - **Basis:** Code path; not run.
- MEDIUM — `train.py:3820,3909-3915`. The batch uses the same 900 s `SHAPE_WALL_S` as one lane, and the task quotes about 15 minutes per run. `train.py:3086` already says a stage near the wall is cut.
  - **Scenario:** A cut batch marks all 8 lanes solo and returns False. The leader then runs its own stage, holding its slot for up to 900 s more.
  - **Fix:** Give the batch a larger wall, or measure it and record the numbers.
  - **Basis:** Plausible, not measured.
- LOW — `train.py:3698,3935`. A cleared peer keeps `check_queued=shape` and still polls for a slot. `_check_turn` has no early exit, and slot draws are random.
  - **Effect:** Its long check starts late, so the pipeline between the shape pool and the turn pool is lost.
  - **Fix:** Let `_check_turn` take an `until` predicate.
- LOW — `plugin/lib/sampo/core.py:2383`. The new `sampo-shape-` prefix is missing from `CARGO_THROWAWAY_PREFIXES`.
  - **Scenario:** In a Rust project that also has `plugin/tests/run.py`, each batch run gets a fresh per-path cargo lane folder. Sampo's own repo is unaffected.
  - **Fix:** Add the prefix and extend the tests that list prefixes (`plugin/tests/test_cargo_lanes.py:299`, `plugin/tests/test_scratch_root.py:87`).
- LOW — `train.py:3859-3925`, `3099`. `_shape_peers` and `_shape_batch_once` copy `_batch_peers` and `_batch_once`. The `BATCH_MAX` comment still says T-4528 only. The `sampo lane accept:` prefix at `train.py:3889` is wrong in a check child.

## Acceptance criteria
- **Batch (criterion 1):** met by code reading. The mark requires the unchanged tip, a red or cut batch marks nothing green, and a conflicting lane is left out. Tests exist, but I did not run them.
- **Cleared lane (criterion 2):** met by code reading, at `train.py:3935` and `3700`. I did not run it.

## Implicit decisions
- Green rests on the merged tree at the trunk HEAD, not on each lane's own tree.
- `BATCH_MAX` (8) is shared with T-4528.
- A red or cut batch is not bisected, so one bad lane forfeits batching for 7 others.
- The first leaders may see no peers yet.
- No new setting.

## Not checked
- `docs/map/files-lib-6.md` size against `MAP_FILE_BYTES`.
- The test run.
- Real timings.

**Noticed:** none
