**Verdict: changes needed.** No HIGH findings. Three MEDIUM findings are confirmed or plausible from the code, and the T-9047 ratchet does not hold the way its decision log says. I could not run the named tests (no shell in this session), so the acceptance-criteria status below comes from reading code only.

## lens: intent
- MEDIUM — `plugin/lib/sampo/selfgate.py:226` (diff 275) — A pass writes `new = dict(rec, **now)`, so the record moves to each pass's median, slower or faster. Scenario: record 10.0 s, passes at 11.5, 13.2, 15.2 … ≈4× after ten merges, none refused. This contradicts the logged decision and commit wording "keeps the lower median", and test_selfgate.py:905-908 asserts the slower move. A change refused by another gate row still writes the record, because `gate()` line 850 runs the ratchet regardless of the other rows. — Record `min(old, new)` per stage, or hold a fixed baseline with an explicit reset, and correct the decision text. — CONFIRMED — siblings: none found (grepped pipeline_ratchet, PIPE_RECORD).
- MEDIUM — `plugin/lib/sampo/selfgate.py:846` with `train.py:2073-2077` — The ratchet runs only when `timing` is true. A live train's batch calls `gate(timing=False)` whenever `timing_due` is false (`selfgate.py:769-776`: the saved hook map says no hook loaded the changed file). So a `plugin/lib/sampo/serve.py`-only batch merges with no pipeline check, though `pipe_touched` says every sampo module runs it. — Run `pipeline_ratchet` on `pipe_touched` alone, outside the timing guard. — PLAUSIBLE (depends on the saved hook map, which I did not read) — siblings: `lanes.py:9056` (passes `timing` through).
- LOW — `eco.py:66-67` with `lanes.py:10018-10020` — The red-set key is searched across closed briefs too. A red set that returns after its fixer closed files no FIX, and merges wait with no builder. — Dedupe on open briefs, or add the red merge's sha to the key. — PLAUSIBLE — siblings: none found.

## lens: adversary
- Destructive sinks cleared: `selfgate.py:863` rmtree targets the `mkdtemp` dir from line 799, not untrusted text. `:345` and `:648` unlink or remove `{path}.{pid}.{tid}.tmp`, built from the caller's path. Subprocess calls use argv lists, `-I`, a 900 s timeout and no shell. The louhi.py sinks are outside the diff.
- LOW — `selfgate.py:808` — The HARNESS overlay copies only files the base has. `tests/bench_pipeline.py` is new on this branch, so the first record is set by the branch's own bench. — Fail closed when the base lacks a HARNESS file. — CONFIRMED — siblings: none found.

## lens: edge
- MEDIUM — `selfgate.py:216-217` — A corrupt, truncated or unreadable `pipeline_ratchet.json` becomes `rec = {}`, so the next pass has no baseline and records its own timings. Scenario: the file is cut mid-write, then a stage 3× slower passes. This fails open on a parse failure. — Refuse when the file exists but does not parse; treat only a missing file as "no record". — CONFIRMED — siblings: none found.
- Perf (5a, not measured): each merge touching any sampo `.py` runs 3 full fixture lands under a machine-wide lock that can wait an hour. The diff records no wall time. Cost is 3 × pipeline wall × merges per day, which I could not quantify.

## Acceptance criteria
- T-9041, T-9042, T-9043, T-9044, T-9046, T-9048: not verifiable here (tests not run; code not read this pass).
- T-9045: `_pm_red_fix` `turn[k]['sha']` is safe, because `pm_records` filters on `sha` (`lanes.py:9392`). The capture path is partly met; re-fire is the LOW above.
- T-9047: partly met. The single-step gate holds, but cumulative drift passes (first MEDIUM), and the ratchet can be skipped (second MEDIUM).

## Implicit decisions
- Margin 15%, 3 runs, 3600 s lock wait, and fixed three-stage bench.
- A pass moves the record in either direction.

## Not checked
- Test runs, all named tests.
- The working-tree edits to selfgate.py and test_selfgate.py, which are not in the audit diff.
- `cached_hook_map`, `_env`, and `train._live_timing` beyond the call sites.
- louhi.py sinks (outside the diff).
- Screenshots: none (no UI).

Noticed: `core.py` and `eco.py` serve steps but no plan step names them (intent, LOW). Also `_pm_red_fix` builds rows from `turn[k]` with no type check on `classes`.
