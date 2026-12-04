**Verdict:** approve with nits. I read the code and tests but had no Bash tool, so none of the tests were run.

## lens: intent
- LOW — plugin/agents/fm-builder.md:30 — the wanted "builder brief ends with that run" is not done. The builder is still forbidden to run `check --affected`, and the main thread runs it at accept. The change only holds the lane at land time. Confirm this is the intended design, or add a closing "accept runs it" line to the brief. — medium

## lens: adversary
- LOW — plugin/lib/sampo/train.py:2712 and lanes.py:773 — a hand `sampo lane train IDS` and `sampo lane merge` still take an unchecked lane, so the hold lives in `land` only. The new test_lanes.py test pins this. Capture the follow-up. — high

## lens: edge
- MEDIUM (PLAUSIBLE) — train.py:2039-2083 — `sort` and `recheck` drop a lane but leave its id in `seen`, and it is in neither `ready` nor `parked`.
  - Failing path: a lane is held at the land's start, then its accept or hand check turns it green mid-land, and `_queue` records it in `first_ids`.
  - What happens: `late` is empty because the id is in `seen`, and `front` is empty because it is not in `ready`. The land prints "--first T: not a finished lane waiting…" and the lane waits for the next land. This contradicts the held line's "it joins the land when its check is green".
  - Fix: re-run `sort` on a `jump` id that is in `seen` but not in `ready` or `parked`, or keep a held set that `first_ids` re-admits. The earlier `_check_hold` holds had the same gap, and this change widens it. — medium

## lens: operator
- LOW — train.py:2712 — the held line says "run sampo lane accept {id}" but accept requires `--audit LENS HOW RESULT` (train.py:3117). A bare accept raises UsageError. Name `--audit` in the line, or lead with the hand check. — high
- LOW — train.py:2685 (`_check_hold`'s cut_off branch) — the cut-off line gives the hand command but no `--timeout` hint, and a foreground Bash run is capped at about 10 minutes. Accept does not restart a `cut_off` or `red` check at the same tip. The hand `--hold` run is the only way back to green. — medium
- Cost: `recheck` is a few git calls per ready lane per batch, which is negligible against minutes of gate time.

## lens: maintainer
- LOW — train.py:1928 (`_stale_affected`) — it now only reaches lanes whose green check postdates stale evidence, so it is nearly dead. Consider removing it. — low
- The new `_unchecked` and `recheck` have no type hints, which matches the rest of the file.

## Your four questions
- **(a)** The cut-off line says what to run. A passing hand `--hold` run clears both holds at the same tip, so it turns green.
- **(b)** Lanes with a clean full run or a green check at the tip pass `_unchecked` and land without a new check.
- **(c)** `recheck` runs only at the top of the loop, before `train()`, so it cannot drop a lane mid-merge. An empty `ready` breaks normally and the ship and close still run.
- **(d)** `close_landed`, `_close` and `land_merged` never call the holds, so the batch-close path is not blocked.

## Pre-audit items
- test_accept_check.py and test_lane_accept_audit.py: the `checked=False` override in each is needed so accept's tests start with no run on record. That serves the `LandCase` default change.
- docs/map/files-lib-4.md: the new `_unchecked` entry serves the same step.
- test_lanes.py: only one test was added, and it is fine.

## Acceptance criteria
- **AC1:** the test reproducing the path is present and reads correctly. The task-log ledger evidence for train 1115k is not verifiable from the code.
- **AC2:** met in code and tests. A lane with no run, a builder-only run, a failing run or an older run is held with its own reason, and a full passing run at the tip lands. The tests were not run.

## Implicit decisions
- Only a green check at the tip or a `_clean_run` passes. A green check at an older tip counts as unchecked.
- A dropped lane is neither parked nor stop-marked, so it rejoins the next land.
- `_check_hold`'s message wins over `_unchecked`'s through the `or` order.
- `recheck` is skipped before the first train. A missing brief is kept in `ready`.
- `LandCase.lane` defaults to `checked=True`.

## Not checked
- I ran no tests.
- Seven modules that import `LandCase` were not run: test_land_merged, test_land_ship, test_land_refused_active, test_train_machine_first, test_land_empty_lane, test_close_fields_tail and test_train_beside_focus.
- Ledger evidence for train 1115k.

**Noticed:** guard hand `sampo lane train` and `sampo lane merge` with the same hold; add a test that an accept finishing mid-land re-admits a held lane.
