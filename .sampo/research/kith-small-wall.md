# kith small-task wall time after T-5411 (T-5441)

Source: kith ledger (~/.claude/foreman/state/projects/kith-f1978b/ledger.jsonl), read only. Probes: ~/.cache/claude-ops/t5441/kith_small_post_t5411.py (S timings) and land_metrics.py (audit→merge, trains, land-cap blocks).

## The requested window does not exist in the ledger
- Tasks done on or after 2026-11-24: **0** (S or M). The last task_done in kith is 2026-11-22; the only later events (2026-11-25) are tidy and init. kith has been held since the 11-22 reset, so no medians can be taken from 11-24 onward.
- So the four medians below use the first window that has data: closes on or after 2026-11-21 20:06 UTC (T-5411's own close). That is about 1.5 days of closes, not three.

## Results (closes since 2026-11-21 20:06 UTC, 66 tasks: S 20, M 30, untiered 16)

| Measure | Median | n | p75 | Before (request) | Direction |
|---|---|---|---|---|---|
| S lane: builder returned → done | 10.7 h | 4 | 15.0 h | 1.4 h | slower, n too small to trust |
| S audit → merge | 0.91 h | 3 | 2.98 h | 1.2 h | faster, n too small to trust |
| M audit → merge | 1.34 h | 18 | 1.96 h | 1.9 h | faster |
| Blocked on land cap | 15 of 66 done (23%) | 66 | - | 37 of 130 (28%) | fewer, definition of "before" unverified |

One-lane merges vs trains in the same window: 7 one-lane merges, 48 in trains (a train = two or more lane_merge events in the same second; crude proxy). No "before" figure was given for this measure. For reference, the whole ledger has 163 one-lane and 181 in trains.

Reference, whole ledger (all closes since 2026-01-01): S builder returned → done 1.6 h (n 34); S audit → merge 1.34 h (n 21); M audit → merge 2.02 h (n 112).

## Caveats
- Small samples. The S medians rest on 3 and 4 tasks; treat them as unknown, not as a verdict on T-5411.
- Untiered tasks (16) are excluded from the tier rows. Tasks without a lane_merge (main-thread work) are excluded from audit → merge.
- The "before" values are the ones in the request, taken as given; their basis was not re-checked.
- Land-cap count matches "cap" or "land" in a task_block reason.
