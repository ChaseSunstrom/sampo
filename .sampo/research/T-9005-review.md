**Verdict:** approve with nits. No finding is introduced by this diff at HIGH. The MEDIUM below is pre-existing and not reproduced.

## lens: intent
- none. The requested fixes are present: null git codes fail loudly (`_run_tests` :176-185), an unreadable baseline is recorded in the note (:189-203), build files are kept as source, and root probes match by whole name segment (:388-390).

## lens: adversary
- MEDIUM — plugin/lib/sampo/bench_swe.py:146-160, :210-225 — a model-added `conftest.py` whose `pytest_terminal_summary` prints `PASSED <id>` for each F2P/P2P id makes every id PASSED. `grade` ignores the test exit code and `_worst` only closes FAILED-then-PASSED, so `resolved=True`. The conftest is not in the test patch, so the reset does not remove it. Not reproduced (no Bash); the reproducer is the conftest described here. Pre-existing, not introduced by this diff. — Require each id in the run's own result, reset model-added conftest/plugin files before the run, or grade from a result the model cannot write. — PLAUSIBLE — siblings: bench_swe.py:195 (baseline_failures), smith.py:9794 (`_per_test`, model output only, not a grading sink)

## lens: edge
- LOW — plugin/lib/sampo/bench_swe.py:170-175 (`_chunks` at :401-410) — the 60 KB bound counts only the quoted paths, but each path appears three times in the reset string plus about 183 fixed bytes. About 200 files of 158+ characters in one chunk exceed 131072 bytes, so the reset hits E2BIG. The failure is loud ("could not be reset"). Test at test_bench_swe.py:545-558 uses 50-char names, so it does not cover the boundary. — Size chunks on `len(reset)`, and add a test with 170-char names. — confident — siblings: test_command bench_swe.py:117-125 (joins all files unchunked, same limit, pre-existing)

## lens: operator
- ok. Baseline runs once per instance, capped at 300 s (BASELINE_SECONDS), shared across harnesses.

## lens: maintainer
- ok. Worst-status, reset and classify changes each have a test.

## Acceptance criteria
- AC1 (`python3 -m unittest discover -s plugin/tests -p test_bench_swe.py`): not verifiable from the code; not run (no Bash). The test definitions exist for each change.

## Implicit decisions
- Reset restores the base commit, not HEAD; a file absent at base is removed.
- Baseline `excluded` holds only explicit FAILED ids; unnamed P2P stay in the count.
- classify reads only the reason before OUTPUT_TAIL.
- Chunk limits: 200 names, 60000 characters.

## Not checked
- Tests not run. The checklists file was only partly read; security.md and silent-failures.md were not read.
- The conftest reproducer was not executed.
- Docker and exec_quiet behaviour was read, not run.

**Noticed:** test_command (bench_swe.py:117-125) passes all test files on one command line with no chunking; the same argument limit applies.
