**Verdict: changes needed.** Both acceptance criteria look met by reading, but nothing was run (no shell). The land default flip at train.py:6045 changes behaviour for every land and is not in the brief, so it needs a decision before merge.

## lens: intent
- MEDIUM — plugin/lib/sampo/train.py:6045 — default `FOREMAN_LAND_SHIP_WAIT_S` changed 1800→0, so every land now reports "ship still running" instead of waiting for its own ship. The brief asked only for ShipNoWait green. The test needed it because the sleep side effect raises, and a 1800 default would error. Fix: keep 1800 and pin the env in ShipNoWait with `mock.patch.dict(os.environ, {"FOREMAN_LAND_SHIP_WAIT_S": "0"})` (test_train.py:2817), or confirm the behaviour change with the user and say so in the commit. Confidence: high. Siblings: train.py:3391 (in-line ship, still 1800).
- MEDIUM — plugin/tests/test_lanes.py:8112, 8119 (and assertIn at ~8122) — SpeedStanding fixtures moved from brief_merged to brief_return. The assertion strength is unchanged, but the AC asks for a fix in speed_blocks, not a test edit. The edit is plausible: lane_speed_flags reads only LANE_OWN_STAGES (train.py:3067, 3072). Fix: say so in the commit and add a case asserting brief_merged gives no lane flag. Confidence: high. Siblings: none found.

## lens: adversary
- LOW — plugin/lib/sampo/lanes.py:3327 — SPEED_SUITE misses `full = 2`, `full: Optional[bool] = True`, `"full": 2` and `"full": "yes"`. Repro: a train.py diff with `+    run(full = 2)` gives `speed_blocks` → `[], []`. Fix: match any literal that is not False/0/None, or check the AST. Confidence: plausible. Siblings: none found (the repo grep was truncated, so not complete).
- MEDIUM — plugin/lib/sampo/lanes.py:3499 — any added child-process line in lanes.py blocks as a "builder's start" stall, even in a function only `lane land` calls. Repro: a lanes.py diff adding `subprocess.run(["git","status"])` in such a function blocks with "a builder's start waits on it". Blocking is what the brief asked for, but the message is wrong. Fix: narrow to start-reachable functions or reword. Confidence: plausible. Siblings: none.
- LOW — plugin/tests/test_train.py:2817 — ShipNoWait reads the ambient env. If `FOREMAN_LAND_SHIP_WAIT_S` is set above 0 (run.py:106 lists the switch), the raising sleep fires and the test fails. Fix: pin the env as above. Confidence: plausible. Siblings: test_train.py:2840 sets its own env (fine).

Destructive sinks: the 10 sinks (louhi.py:2857–4332, verifier.py:214) sit outside every changed hunk, so they are pre-existing. Their targets were not read, so they are not cleared here (see Not checked).

## lens: edge
- LOW — plugin/lib/sampo/train.py:6045 — `FOREMAN_LAND_SHIP_WAIT_S="nan"` or `"inf"` makes `_ship_wait` (train.py:4006) never time out while a ship lives. `"abc"` raises ValueError in cmd_land. Pre-existing, but the default now hides it. Fix: parse and require a finite number, else 0. Confidence: confirmed by reading. Siblings: train.py:3391.

## lens: performance
- NUMBERS: none. The brief has no measurement. The change removes up to 1800 s of wall-clock per land whose ship still runs (train.py:6045). `speed_blocks` adds one regex search per added lanes.py line (lanes.py:3499), which is negligible. No per-hook cost.

## Acceptance criteria
- ShipNoWait green (`test_train -k ShipNoWait`): not verifiable without running. By reading, `_ship_wait(p, 0)` returns False before any sleep (train.py:4006–4009), and cmd_land returns "ship still running" (train.py:6056).
- SpeedStanding green via speed_blocks (`test_lanes -k SpeedStanding`): not verifiable without running. The two named cases now block in speed_blocks (lanes.py:3327, 3499). The fixture rename is the open point above.

## Implicit decisions
- The land never waits for its own ship by default (train.py:6045).
- Any child process in lanes.py off the hook path blocks accept (lanes.py:3499).
- SPEED_SUITE treats only True, 1 and bool() as the full suite (lanes.py:3327).
- The env name is FOREMAN_, mirrored from SAMPO_ (train.py:6045 and its comment).

## Not checked
- No test run; no git.
- louhi.py and verifier.py sinks: targets not read.
- Land tests that expect the ship result without setting `SAMPO_LAND_SHIP_WAIT_S` (test_land_ship.py and others).
- train.py:3391 in-line ship path.
- Full test hunks outside those listed.

**Noticed:**
- test_lanes.py:8349–8353 replaces `self.git("branch")` with a subprocess call. Not requested.
- The context file's "Functions changed" lists fmguard, cli, core, hooks and smith, but the 5-file diff does not touch them.
- train.py:3391 still defaults to 1800 for the in-line ship.
