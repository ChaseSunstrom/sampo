**Verdict: approve with nits.** None of the findings below blocks the merge. I did not run `python3 plugin/tests/run.py test_train_ship_order`, so I read the criterion as met from the code and tests only.

## lens: edge
- MEDIUM — plugin/lib/sampo/train.py:1163,1880 (flag set only after `train()` returns; pending records written at 1068) — Before the change `pm_record(spawn=True)` started the verify inside `_run`. Now `owed` is set only after `train()` returns. If lines 1069-1072 raise (for example a full disk), or the land process is hard-killed during `close(got["merged"])` or `announce_skills` (which take minutes), the `finally: start_verify` never fires with `owed` true. Pending records are left with no runner and no visible sign. `pm_after_train` spawns only for red records, and `cli._pm_covers` counts a young pending record as covered, so the sentinel's own full run is held off too. — Fix: in `start_verify`, spawn whenever `lanes.pm_records(p)` holds a pending record, not only when `owed[0]` is set. Optionally also set `verify_owed` from `train()`'s exception path. — confidence: high for the code path, medium for how often it happens.
- MEDIUM — plugin/lib/sampo/lanes.py:3371 — `ship_yield` is checked only before each suite run, and a suite run already under way is never interrupted. In a multi-train land, ship 1 ends, the verify's long suite run starts, and train 2's `ship(False)` then competes with it. That recreates the original starvation for later trains, softened only by the one retry. The criterion is met for the first ship, not for later ones. — Fix: yield between per-class chunks, or have a ship request pause the live suite run. If you accept it, say so in the `ship_yield` docstring. — confidence: high.
- LOW — plugin/lib/sampo/release.py:573 (`_cut_only`) with plugin/tests/run.py:2039-2041,2515 — A class killed for "still running at the run's deadline" is counted as "not run". A hung test therefore looks like a slot starve, gets one retry, and the refusal says "no test failed" and blames slots. It is never pushed unless it passes on the retry, which is a flake pass and not a missed failure. — Fix: exclude output containing "still running at the run's deadline" from `_cut_only`, or word the message neutrally. — confidence: medium.
- LOW — plugin/lib/sampo/release.py:647-666 (`_claim_alive`) and train.py `_ship_alive` — With no start ticks (a host with no /proc), a reused pid or zombie reads as alive until the age cap, so `ship_yield` can wait on a dead ship. The wait is bounded by `cap` (7200 s) and by the shared `patience`. On Linux, with ticks recorded, I could not reproduce it. — Fix: none needed, but note the limit. — confidence: low.

## lens: adversary
ok. In the retry path, exit 124 means run.py found no failed class, so every class that ran was green. Retrying only the not-run classes therefore cannot hide a real failure. A `FAIL:`, `ERROR:`, `FAILED (` or `failed class:` line, or a red beside "not run" lines, is never treated as a cut. A retry that fails goes through `_rerun_red` and is refused. If `pm_rerun_cmd` returns an empty string, the code falls back to the full command. I found no path that pushes unverified work.

## lens: operator
ok. The poll interval is 5 s and cheap. The verify waits up to 7200 s while a ship runs. A retry adds at most one 900 s run plus a `wait_for_load`. The ship never waits on the verify, so there is no deadlock.

## Acceptance criteria
- **Verify waits for the ship, a time-cut ship is retried once, a real failed class is refused and not retried:** met by code reading. The tests cover the ordering, the retry, the second cut, a real failure or red beside "not run", and `_ship_end` naming no red. Not verified by execution.

## Implicit decisions
- Marker and claim liveness is judged by pid plus start ticks.
- Poll interval of 5 s.
- Wait cap equal to the ship's limit (7200 s), shared across one `pm_run` pass.
- Exactly one retry, rerunning only the not-run classes via `pm_rerun_cmd`, with a full-command fallback.
- `defer_verify` is always true for `_land` and `lane train`.
- `owed` is a one-item list passed by reference.
- `SLOTS_CUT` is a string protocol between release.py and `train._ship_end`.
- A hung class killed at the deadline is treated like an unstarted one.
- A CHANGELOG line and a docs/map entry were added.

## Not checked
- The test run itself.
- The full suite.
- The CHANGELOG and docs/map text beyond the diff.
- `_ship_child` marker clearing past about line 1509.
- The brief's "verify=False" security flag: a false positive, since it is the `defer_verify` name and not TLS.

**Noticed:**
- Nothing starts a runner for pending-only post-merge records except `pm_spawn`, so there is no periodic recovery sweep. This is worth its own task.
- A second `pm_spawn` per train may start a redundant runner, though `_pm_claim` already coordinates them.
