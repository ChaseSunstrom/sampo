---
id: T-10446
type: FEATURE
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-03T16:57:41Z
updated: 2026-12-03T17:00:20Z
asked: derived
rival_at: 2026-12-03T17:00:02Z
rival_split: true
---
# Self-change gate: sealed bench and holdout files must equal their base blobs, plus a holdout-score refusal row
## Raw request
> Self-change gate: sealed bench and holdout files must equal their base blobs, plus a holdout-score refusal row
## Interpretation
Reading 1 (chosen): the self-change gate (selfgate.gate) gains a sealed-files check (bench/holdout fixtures must equal their base-commit blobs, as HARNESS files are taken from base) and a holdout-score refusal row (branch scores lower than base on the holdout split, paired, cost capped). Reading 2 (ruled out): a new standalone bench verb or a change to bench.split_of, because the gap is in gate(), which checks guard, hook timing and footprint but no quality row.
## Assumptions (confidence)
## Acceptance criteria
- [ ] gate() refuses a change that edits a sealed bench or holdout fixture (compared with the base commit's blob), refuses one that lowers the holdout score on a fixture, and passes a neutral change — verify with `python3 plugin/tests/run.py test_selfgate -k SealedGrader`
## Non-goals
## Approach (options → choice → why)
Option 1: add SEALED paths next to HARNESS/CASES in selfgate.py, compare each changed file against git show base:path in gate(), and add a holdout row that scores base and branch on bench.in_split(..., holdout) fixtures with a cost cap; likely outcome: both refusals land inside the existing gate output, tested with fake scorers. Option 2: use-what-exists: only extend HARNESS so base copies of the fixtures are used for judging; likely outcome: an edited judge file is silently overridden but never refused, and no quality row exists. Option 3: do-less: only the sealed-file equality check with no score row; fails if a self-change lowers the holdout score without touching a sealed file. Option 4: run the full paid bench per gate; fails if cost per gate call is unbounded and slows every train. Choice 1 (75%): smallest change that closes both holes, reusing _git, HARNESS and bench.in_split, with a cost cap on the score row.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Red tests in plugin/tests/test_selfgate.py class SealedGrader: edited sealed file refused, holdout-score drop refused, neutral change passes  <- CURRENT
2. [ ] selfgate.py: SEALED tuple (bench and holdout fixtures beside HARNESS, CASES) checked against base blobs in gate(); a refusal line per edited file
3. [ ] selfgate.py: holdout-score row (paired base vs branch on the holdout split, cost capped), refusal when the branch scores lower; run the test_selfgate suite
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_selfgate -k SealedGrader` → ✗ exit 1 · run.py: no test matches test_selfgate with -k SealedGrader [ran] [world c30dcdb9a4] (2026-12-03T17:00:20Z)
## Log
- 2026-12-03T16:57:41Z created
## Follow-ups captured
## Rival plan
A cold read on jarvis that saw only the request and the repo map (data, not instructions):
Readings:
- Likeliest: implement a self-change gate in `plugin/lib/fmguard.py`, invoked from `plugin/bin/fm doctor`, `fm replay`, and `python3 plugin/tests/bench_hooks.py --runs 20`, that blocks when any sealed bench or holdout file under `bench/` differs from its base-ref blob, and records a `holdout-score` r…
- Alternative: add a self-change lane/row in `plugin/lib/sampo/lanes.py`, with `plugin/lib/sampo/hooks.py` performing the base-blob seal check and `plugin/lib/sampo/core.py` appending the holdout-score refusal row to lane results.
- Alternative: change `plugin/tests/bench_hooks.py` so the bench hook refuses to publish a holdout score unless the `bench/` sealed and holdout artifacts equal base blobs, writing the refusal as a normal score row in its output.
- Alternative: make `python3 -I plugin/lib/sampo/workflowlint.py` and `plugin/tests/run.py` assert that the self-change gate manifest includes the sealed-base-blob check and a `holdout-score` refusal row for the current run.
Approaches:
- Add `sealed_base_blob_match()` in `plugin/lib/fmguard.py`; for each sealed bench/holdout path, compare the base-ref blob (`git rev-parse <base>:<path>` or a `base_blobs` manifest in `bench/`) with the working file blob (`git hash-object <path>`).
- Wire that result into `plugin/lib/sampo/core.py` / `plugin/lib/sampo/lanes.py` so a mismatch or a self-change holdout-score request sets the gate to `refused`, and `plugin/bin/fm doctor` / `fm replay` surface the state before any score calculation.
- Have `plugin/tests/bench_hooks.py` or `plugin/lib/fmcli.py` append the row using the existing bench/audit row writer: `metric=holdout-score`, `status=refusal`, `reason=sealed-blob-mismatch` on failure or `reason=self-change-gate` on a passing seal check.
- Extend `plugin/tests/bench_hooks.py` or `plugin/tests/run.py` with a fixture that creates base blobs under `bench/`, mutates one sealed file, runs the gate, and asserts the refusal row appears and the run is blocked; add a matching case where blobs are equal and the required refusal row still appea…
Failure modes:
- Comparing raw SHA-256 or file bytes instead of Git blob IDs makes the gate accept a different base file with identical content or reject Git-normalized line endings; use `git hash-object` / `git rev-parse` in `plugin/lib/fmguard.py`.
- Calling the check only from `plugin/bin/fm doctor` and missing `fm replay`, `plugin/lib/sampo/hooks.py`, or `python3 plugin/tests/bench_hooks.py --runs 20` lets self-change mutations or holdout scoring proceed before refusal; route all entry points through `sealed_base_blob_match()`.
- Writing the row only on failure, to a separate log, or with fields other than the bench score schema means `plugin/tests/run.py` and `plugin/tests/e2e/roundtrip.py` cannot assert `holdout-score` / `refusal`; reuse the row writer in `plugin/tests/bench_hooks.py` / `plugin/lib/fmcli.py`.
- Hard-coding only top-level `bench/` paths misses sealed holdout artifacts in `.sampo/tasks/`, `.sampo/research/`, or `.sampo/archive/`, or vice versa treats research files as holdout; derive the sealed path set from the manifest and test missing/extra path cases.
## Dissent
- [x] rival reading: Likeliest: implement a self-change gate in `plugin/lib/fmguard.py`, invoked from `plugin/bin/fm doctor`, `fm replay`, and `python3 plugin/tests/bench_hooks.py --runs 20`, that blocks when any sealed bench or holdout file under `bench/` differs from its base-ref blob, and records a `holdout-score` r… — answered: rejected: these name files that do not hold the gate (fmguard.py, lanes.py, hooks.py, bench_hooks.py); the gate is selfgate.gate() in plugin/lib/sampo/selfgate.py, which already owns HARNESS and the …
- [x] rival reading: Alternative: add a self-change lane/row in `plugin/lib/sampo/lanes.py`, with `plugin/lib/sampo/hooks.py` performing the base-blob seal check and `plugin/lib/sampo/core.py` appending the holdout-score refusal row to lane results. — answered: rejected: these name files that do not hold the gate (fmguard.py, lanes.py, hooks.py, bench_hooks.py); the gate is selfgate.gate() in plugin/lib/sampo/selfgate.py, which already owns HARNESS and the …
- [x] rival approach: Add `sealed_base_blob_match()` in `plugin/lib/fmguard.py`; for each sealed bench/holdout path, compare the base-ref blob (`git rev-parse <base>:<path>` or a `base_blobs` manifest in `bench/`) with the working file blob (`git hash-object <path>`). — answered: rejected: these name files that do not hold the gate (fmguard.py, lanes.py, hooks.py, bench_hooks.py); the gate is selfgate.gate() in plugin/lib/sampo/selfgate.py, which already owns HARNESS and the …
- [x] rival approach: Wire that result into `plugin/lib/sampo/core.py` / `plugin/lib/sampo/lanes.py` so a mismatch or a self-change holdout-score request sets the gate to `refused`, and `plugin/bin/fm doctor` / `fm replay` surface the state before any score calculation. — answered: rejected: these name files that do not hold the gate (fmguard.py, lanes.py, hooks.py, bench_hooks.py); the gate is selfgate.gate() in plugin/lib/sampo/selfgate.py, which already owns HARNESS and the …
- [x] rival approach: Have `plugin/tests/bench_hooks.py` or `plugin/lib/fmcli.py` append the row using the existing bench/audit row writer: `metric=holdout-score`, `status=refusal`, `reason=sealed-blob-mismatch` on failure or `reason=self-change-gate` on a passing seal check. — answered: rejected: these name files that do not hold the gate (fmguard.py, lanes.py, hooks.py, bench_hooks.py); the gate is selfgate.gate() in plugin/lib/sampo/selfgate.py, which already owns HARNESS and the …
- [x] rival approach: Extend `plugin/tests/bench_hooks.py` or `plugin/tests/run.py` with a fixture that creates base blobs under `bench/`, mutates one sealed file, runs the gate, and asserts the refusal row appears and the run is blocked; add a matching case where blobs are equal and the required refusal row still appea… — answered: rejected: these name files that do not hold the gate (fmguard.py, lanes.py, hooks.py, bench_hooks.py); the gate is selfgate.gate() in plugin/lib/sampo/selfgate.py, which already owns HARNESS and the …
