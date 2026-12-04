**Verdict:** changes needed. Two of the four acceptance criteria are not fully met. I could not run anything in this session (no shell tool), so both gaps are traced by reading the regexes, not executed.

## lens: intent: changes needed
- LOW — ~/.claude/foreman.lanes/T-7801/plugin/tests/test_guard_sampo.py:1000-1002 — the "73 of 73 drops" criterion is checked by a unit test run, not by a recorded before/after share of lane runner commands. — record the measured share on the lane's runner commands in the task — confidence medium — siblings: none found

## lens: adversary: changes needed
- MEDIUM — plugin/lib/fmguard.py:8244-8245 (_GEN_CODE, read by _runner_moves at 8868-8869) — `env = dict(os.environ)` then `env.update([("HOME", "/tmp/x")])` (or `zip(["TMP"], ["/x"])`) sets no name, so _runner_moves returns set(), _plain_runner (8898) is True, and the run.py is the runner. The criterion says HOME/TMP/TEMP/XDG_* in run.py asks. Fix: add a tuple/zip-pair alternative such as `\(\s*\[?\s*\(?\s*['\"](?:{_GEN_NAMES})['\"]\s*,`, and a case in test_guard_sampo.py:1009-1013 that asserts a non-empty set for it. Confidence high (static trace) — siblings: fmguard.py:8349 (_state_code, same regex on -c text, so `python3 -c` with a tuple pair and a sampo word passes), fmguard.py:8830-8831 (_RUNNER_SET has no tuple form)
- MEDIUM — plugin/lib/fmguard.py:8855 (docstring residual) with _RUNNER_COMPUTED at 8839 — `k = "FOREMAN_STATE"; env = dict(os.environ); env[k] = "/tmp/x"` yields set() and the run.py is plain. The criterion names FOREMAN_STATE, and the docstring is the only waiver: it is not on the user's accepted list. Fix: treat a subscript write with a non-literal key on a name bound to dict(os.environ) or os.environ.copy() as computed, or get the user to accept it. Confidence high — siblings: fmguard.py:8855 (alias `e = os.environ; e[k] = v`), fmguard.py:8839

## lens: edge: ok
Missing, non-regular (FIFO, O_NONBLOCK), unreadable and >1 MiB runners fail closed (8890-8898).

## lens: operator: ok
Not measured: each python run.py command now reads up to 1 MiB and runs about 8 regex passes. No number is recorded.

## lens: maintainer: ok
The test gap is folded into the adversary fix above.

**Acceptance criteria**
- Worktree runner plain when only TMPDIR is set: met (8882-8898; test 900).
- run.py moving FOREMAN_STATE/SAMPO_HOME/HOME/TMP/TEMP/XDG_* asks: not met for the two forms above; met for dict, subscript, kwarg, setdefault and __setitem__.
- Unreadable run.py asks: met (test 935).
- Share drops from 73 of 73: not verifiable from code, and not run.

**Implicit decisions**
- Runner identity is text-based, not byte identity.
- TMPDIR is allowed in any run.py.
- Reads are capped at 1 MiB, failing closed.
- The file is opened O_NONBLOCK.
- A non-UTF-8 PEP 263 cookie counts as a move.

**Destructive sinks cleared:** test_guard_sampo.py:769 rmtree(d) targets a fresh mkdtemp under ROOT/.fm-scratch (758); 945 os.remove(fifo) targets a file inside a TemporaryDirectory created at 940.

**Not checked:** nothing was executed. The test run, the share measurement, and the cost of the run.py read are unmeasured. Accepted residuals were excluded.

**Noticed:** none
