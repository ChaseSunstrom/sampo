**Verdict:** approve with nits. I could not run the tests (read-only tools), so the acceptance checks below are from reading the code.

## lens: intent
- LOW — plugin/lib/sampo/hooks.py:6496-6498 — the guard asks on a state name even when no Sampo, fm or plugin code runs (`FOREMAN_HOME=/x ls`, pinned at plugin/tests/test_guard_sampo.py:1662). The AC says "and runs sampo, fm or plugin code". Fix: narrow to a visible Sampo run, or amend the AC. Confidence: PLAUSIBLE. Siblings: none found.

## lens: maintainer
- LOW — plugin/lib/sampo/hooks.py:6512 (fed by fmguard.py:8544 and :9155-9156) — the reason string `_STATE_UNREAD` is returned as a set name, so the hook says "this command sets a script read from an unknown folder". Fix: keep reasons out of `names`, or word the message by reason. Confirmed by the assert at test_guard_sampo.py:907. Confidence: CONFIRMED. Siblings: plugin/lib/fmguard.py:9147, :9149 (`_RUNNER_REWRITE`, same pattern).
- LOW — CHANGELOG.md:9 and docs/map/ops-3.md:409-410 — serve no plan step (Files vs steps). The CHANGELOG no-step nit is a past nit that came back. Fix: drop them or tie them to a step. Confidence: CONFIRMED. Siblings: none found.

## lens: adversary
- Destructive sinks cleared: test_guard_sampo.py:860, :1001, :1179, :1239. Each target comes from mkdtemp or TemporaryDirectory under the test's own scratch, with no stub or None reaching it.
- No findings verified. Lead, not run: fmguard.py:8645 and :9154 read `pyload` in walk order, so `for i in 1 2; do TMPDIR=/t python3 plugin/tests/run.py test_x; PYTHONPATH=/x; done` may keep the runner exemption on pass 2. Needs a reproducer.

## Acceptance criteria
- Asks on a state name with a Sampo run: met by code (test_guard_sampo.py:379-408, 597-637). Not run.
- Test runner unaffected: met by code (TMPDIR-only runner passes, test_guard_sampo.py:1003). Not run.

## Implicit decisions
- An unknown cwd (none given, or gone) fails closed, so a relative script or runner asks (fmguard.py:9129, :8540).
- A `BASH_` substring in fallback text ends the runner exemption (fmguard.py:8525-8529).
- env's `--split-string`, `-a` and `-P` take a value (fmguard.py:9342).
- A gitdir read is 8192 characters (fmguard.py:9316).

## Not checked
- Test execution, timing (no perf claim in the diff), the rest of the 849 KB fmguard.py beyond the hunks, and the perf lens (not named).

Noticed: a write into another module the runner imports, through a directory symlink (`ln -s plugin/lib l; echo … > l/sampo/core.py; python3 plugin/tests/run.py`), is outside `_runner_opaque_write`, which only judges run.py and the runner's real path. Pre-existing scope, unverified.
