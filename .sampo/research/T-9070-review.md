**Verdict:** changes needed. One MEDIUM bypass of the new test-code reset, plus one intent gap and one comment defect. Not run: I had no shell in this session, so the test suite was not executed.

## lens: adversary
- MEDIUM — plugin/lib/sampo/bench_swe.py:119 — `TEST_CODE` resets only test-named paths, but the test run also loads files the model can edit. Scenario: the model edits a helper the test patch imports (e.g. `sympy/testing/pytest.py`, so `raises()` never fails), or edits a tracked `pytest.ini`/`setup.cfg`/`tox.ini`/`pyproject.toml` with `addopts = -p <tracked module>` whose `pytest_runtest_makereport` hook sets outcome to passed. `test_command` (line 129) runs the test file, `parse_log` reads PASSED, and `grade` (line 238) resolves it. Read against the regex: `testing_utils.py`, `testing/helpers.py`, `pytest.ini` and `tests.py` do not match, so none is reset. Fix: widen the reset to `testing/` directories, helper modules and pytest/setup/tox/pyproject config, and add a test that a helper edit is reset. Confidence: PLAUSIBLE (code path read, not executed). Siblings: none found (grepped `TEST_CODE` and `conftest`).

## lens: intent
- MEDIUM — plugin/tests/test_bench_swe.py (only AC) — The request is "Fix review findings round 1 for bench_swe and dockershim". This diff changes no dockershim code, and the dockershim findings were declined (logged decision, commit 111a9c23fa). The only acceptance criterion runs `test_bench_swe.py`, so the dockershim half is neither done nor checked. Fix: record the decline in the task result, or split the dockershim half into its own task. Confidence: CONFIRMED. Siblings: none.

## lens: maintainer
- LOW — plugin/lib/sampo/bench_swe.py:188-190 — The comment runs two sentences together: "...which would delete the file and pass" is followed by "the budget counts each name's whole reset fragment", which is the note for the `cost=` argument at line 191, not a continuation. Fix: finish the first sentence, then put the budget note beside line 191. Confidence: CONFIRMED. Siblings: none.

## lens: edge: ok
`exec_quiet` timeouts map to `None` and are handled (line 184); `_must` now raises on `None` (line 439); chunks stay at or under 60 KB.

## lens: operator: ok
One extra `git diff --name-only` exec per harness and per baseline. Negligible at bench scale.

## Acceptance criteria
- bench_swe tests pass: not verifiable here (not run). `ModelTestCode` (test_bench_swe.py:580-617) pins the reset ordering and the `exec_quiet` path. Its fake docker runs in a `mkdtemp` root (test_bench_swe.py:66), so the fake's `git reset --hard` does not touch the lane.

## Implicit decisions
- Test code is defined by path regex (bench_swe.py:119); only tracked edits are reset, since `git clean` runs before grading (line 470).
- `git diff --name-only` uses default rename detection (line 183).
- SKIPPED ranks above PASSED in `_worst` (line 141).
- The saved patch uses `--binary --no-ext-diff --no-textconv` (line 468).

## Not checked
Test execution; dockershim.py; CHANGELOG wording.

**Noticed:**
- bench_swe.py:183-186: `git diff --name-only` reports only the new name for a rename, so a base test file the model renamed away is not restored. It fails closed, so I did not count it. Lead only, not run.
- CHANGELOG.md:10 is one ~900-character bullet; split it.
