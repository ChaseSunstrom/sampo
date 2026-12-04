**Verdict: approve with nits, for the cargo change only.** I could not run the tests (no shell tool, and the brief is read-only). The branch diff also carries other tasks' merged commits (UI, design, CHANGELOG), which I did not review.

## lens: intent
- LOW — plugin/lib/sampo/core.py:2418-2419 — Once the folder is over cap/2, the holder deletes the whole folder, warm third-party crates included. The T-4984 sweep beside it deliberately keeps those warm ("stays warm instead of being removed whole", lanes.py:11173-11174). With the default cap, a 21 GB folder of warm deps is wiped at the next run's start, forcing a cold build. This is what the acceptance asks for, but the trade-off is undocumented and untested (test_cargo_lanes.py:527-540 uses a single 40 KB file). Fix: state the trade-off in the docstring and add a warm-deps case to that test. Confidence high. Siblings: lanes.py:11173-11174.

## lens: maintainer
- LOW — plugin/lib/sampo/core.py:3227-3228 — The throwaway `CARGO_INCREMENTAL=0` rule is set twice: in cargo_lane_env (core.py:3001-3002) and here. Every test in test_cargo_lanes.py:488-496 uses a linked worktree, which cargo_lane_env already covers, so deleting these two lines fails no test. Only a caller-set gate folder on a non-linked root reaches them, and nothing tests that. Fix: add that test, or keep one setter. Confidence high. Siblings: core.py:3001-3002.
- LOW — plugin/lib/sampo/core.py:2375-2419 — trim_gate re-walks incremental folders and re-sizes the gate, duplicating lanes.py:11149-11168 (`_gate_stale`) and `_cache_tree`, under the same lock, with a different rule (wipe all incremental vs. shed only those unused for an hour). Two policies on one folder will drift. Fix: reuse the lanes.py helpers. Confidence high. Siblings: lanes.py:11164, core.py:2411-2413.

## lens: operator
- LOW — plugin/lib/sampo/core.py:2416 and 2419 — The `rmtree` calls have no deadline, and they run before `_run_bash` starts its timeout clock (core.py:3231-3232). The first run after this change can spend an unbounded time removing about 26 GB inline, while the caller's `timeout` does not cover it. GATE_SIZE_S bounds only the sizing walk. Fix: move the trim under the same deadline, or count it inside the run's timeout. Confidence medium (reading only, no timing). Siblings: core.py:2419.
- Lead, not a finding (no before/after numbers in the brief): `_tree_bytes` (core.py:2417) walks the whole gate on every lock-holding run. A walk past GATE_SIZE_S returns None and the folder is silently left unbounded (core.py:2418). Measure both on a kith-sized folder.

## lens: adversary (Destructive sinks cleared, cargo folder only)
- core.py:2416 — cleared. Paths come from scandir of the gate. Links are skipped at 2409, 2415. `gate` is "" or a non-directory → returns at 2404.
- core.py:2419 — cleared. Reaches here only when basename is `gate` and `cargo_owned` passes (core.py:3223). A link gate returns at 2404. `rmtree` does not follow links inside. Residual: a symlinked parent of the gate path passes the normpath check, so the user's own link can redirect the wipe. Not repo-reachable.
- The other ~500 sink lines in the context file were not cleared (not reviewed).
- No adversary findings.

## lens: edge
- Accepted residual (documented at core.py:2336-2337): a killed holder frees the lock while its cargo child runs. The next holder can now wipe the whole folder under that build (core.py:2419). Not a new finding.

## lens: design
- Not applicable to the cargo change; no UI files were reviewed.

## Acceptance criteria
- Throwaway `CARGO_INCREMENTAL=0`, lane unchanged: met by code (core.py:3001-3002, 3227-3228; test at test_cargo_lanes.py:488-496). Tests not run.
- Holder trims incremental, empties over cap/2, private folder and link untouched: met by code (core.py:2394-2419, holder gate at 3230). Tests at test_cargo_lanes.py:507-540 exist. Tests not run.
- Cargo lane and gate tests green: not verifiable from code (not run).

## Implicit decisions
- With env=None, the whole shell env counts as "caller set", so a shell-wide `CARGO_INCREMENTAL=1` disables the throwaway rule (core.py:3206-3207, 3227).
- Threshold is `>` cap//2, measured before the build, so the folder can exceed the threshold after a run (core.py:2418).
- The walk budget is 3 s and an overrun skips the folder silently (core.py:2372, 2417).
- Whole-folder emptying was chosen over shedding stale entries (core.py:2418-2419).

## Not checked
- Tests not run. The other ~39 files, the UI, and the design lens were not reviewed. Sinks outside the cargo folders were not cleared. The checklists file was read only to line 250 of 550.

Noticed: the branch diff includes other tasks' merged commits, so "Files vs steps" and "Destructive sinks" are inflated for T-4968. The filter for merged files should run before the review.
