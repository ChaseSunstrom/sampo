**Verdict:** changes needed. The tests were not run and the code was read only. No CRITICAL or HIGH finding. The MEDIUM findings are ways a broken lane can now land, or a lane can still be dropped for a class that is red without it.

## lens: adversary / edge
- MEDIUM — train.py:649-673 (with cli.py:5734) — A lane whose new test pollutes shared state makes class X fail in the full gate and pass alone, so it is called "flaky". `confirm` reuses the cached alone-pass, so no full rerun happens. The lane lands, X goes into flakes.json, and `_known_flaky` hides the baseline-red alarm. — Rerun the whole gate once on the merged tree before landing a lane that was only flaky-cleared. Alternatively, record a flake only after a green on a different tree. — medium
- MEDIUM — train.py:676-683 — The base probe runs only for weak (map-link) blame, at `hi == 1`, and in the precheck. A second lane dropped via rule (a) or (c) for a class already in `dropped.values()` is never compared with the base. A class red on the base still drops lane after lane when blame is strong, which is the incident. — Probe the base before any drop whose class is already in `dropped`. — medium
- MEDIUM — train.py:655-657 — After `FLAKY_ROUNDS` (3) a flake is judged as before, which is the original bug: a whole-gate bisect drops a lane for a class that passed alone. In the mixed case the real names are discarded too. — Keep `names` past the cap. Stop the train with "flaky, cap reached" instead of dropping. — medium
- LOW — train.py:593-603 — The `hi == 1` base probe raises "red on the base" for any non-zero exit (timeout 124, a crash) with `classes=[]`, and nothing is put back. A probe that times out under load reads as red. — Require `row.get("failing")`. Otherwise raise a distinct "base probe inconclusive" error. — medium
- LOW — train.py:694 (with 603-610) — A bisect-dropped lane's `dropped` entry is the whole failing set. A lane with real failure A, when the base is red on B, is logged "put back … not this lane's". — For a bisect drop, record only the classes that failed alone. — medium
- LOW — train.py:662-665 — The note says "recorded in flakes.json" even when `_note_flaky` finds no FAIL ids. That is the case for a timeout-killed class or a fixture failure, the commonest load flake. — Say "recorded" only when ids is non-empty. — high

## lens: maintainer / operator
- LOW — core.py:834, run.py:216-218 — The deny-list is hand-copied twice. It misses FM_POSTMERGE_CMD and FM_POSTMERGE_RERUN (lanes.py:2573, 2638, 2655), which change pm and lane test verdicts like FM_STALL_CACHE_S did. — Generate one list, or scrub every FM_* name except an allow-list (FM_RUN_DEADLINE, FM_TEST_TIMES). — medium
- LOW — train.py:1622 — The walrus in the comprehension condition is recomputed per item, and `dropped` is unbound if `os.environ` is empty. — Compute `dropped` before the comprehension. — high
- LOW — train.py:1616-1629 — Only the detached land is scrubbed. A foreground `FM_STALL_CACHE_S=0 sampo lane land` and the ship spawn (train.py:983) pass the override on. Only run.py's `child_env` covers them, and a gate not run through run.py would still inherit it. — Scrub in `_run`'s gate env too. — low

## Acceptance criteria
1. Flaky-alone not dropped, real break dropped: not verifiable here (the tests were not run). Code path met, with the caveat in the first finding.
2. Red on base stops the train and lanes go back: partly met. The base is probed only in the paths above, and put-back is only a log line and an event.
3. No inherited FM_STALL_* in test classes, and the detached land says so: met for the listed names. It is not met for FM_POSTMERGE_*. The land.log line is written before the Popen.
4. Train and land suites stay green: not verifiable here.

Verified safe: "alone" runs on the merged scratch HEAD, so lane-to-lane interaction counts as real. A class not in `_LISTED` makes `_alone` return None, so a timeout or cut class is never called flaky. The flaky rounds are bounded, so there is no infinite loop.

Tests that likely pass on the old code (not run): `test_a_class_that_fails_alone_too_is_no_flake`, `test_a_class_red_only_with_a_lane_in_is_that_lanes_and_the_base_is_probed_once`, `test_a_detached_land_with_no_override_says_nothing`.

## Implicit decisions
- `FLAKY_ROUNDS` is 3.
- The env deny-list is prefix-based and hand-copied.
- FM_RUN_DEADLINE and FM_TEST_TIMES are kept.
- Flake recording reuses `note_flakes`, so it hides baseline-red captures.
- Put-back is a log line and an event only.

## Not checked
No test run. `lane land`'s handling of a PolicyError from `_run`. The pm paths.

**Noticed:**
- plugin/tests/test_lane_land.py:27 sets FM_STALL_CACHE_S in-process, the same leak pattern.
- plugin/tests/run.py: `not _env(NO_JOIN)` truthiness nit (outside this diff).
- core.py, run.py and docs/map/files-lib-4.md are named by no plan step, though they serve criterion 3.
