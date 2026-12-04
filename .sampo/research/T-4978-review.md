**Verdict:** approve with nits. Both acceptance criteria are unverified until the two commands run, and I did not run them (read-only).

## lens: intent: ok
- LOW — CHANGELOG.md:9; docs/map/files-lib-2.md:22 — no plan step names either hunk, and CHANGELOG-only-scope is a recurring nit — drop them or tie them to a step — confidence high — siblings: none in this diff

## lens: adversary: ok
- No findings. The credential path is cleared: error_facts keeps only program, answer and refused, and test_friction.py:179 pins it. hooks.py:7863-7871 wraps error_facts in try/except and falls back to log_error, so the hook does not fail.

## lens: edge: changes needed
- LOW — friction.py ~128-142 (_WRAPPERS includes "command") — `command -v pytest` (a missing-tool lookup) parses to red_run, so its exit 1 is booked as an answer, not a failed call. Lead, not run: trace _argv(["command","-v","pytest"]) → "pytest". Fix: do not treat `command -v`/`-V` as a wrapper, so exit 1 stays a failure — confidence low — siblings: none found (grepped "command" in _WRAPPERS)

## lens: operator: ok
- No findings. error_facts runs shlex only on failed Bash calls, and the hook imports friction only then, so cost is negligible.

## lens: maintainer: ok
- Not verified: I did not confirm the new tests fail without the change.

## Acceptance criteria
- AC1 (timing lines excluded, latency line shown): not verifiable from code alone. Code path present: doctor.py:1777-1790, friction.py:505-511. Run `python3 plugin/tests/run.py test_friction -k hook`.
- AC2 (red run or evidence exit 1 is an answer): not verifiable from code alone. Code path present: _a_no and _answer_of, minutes() ~697-703. Run `python3 plugin/tests/run.py test_friction`.

## Implicit decisions
- Answer-run durations drop out of failed_ms.
- _ANSWERS_NO is kept and bypassed through _answer_of.
- A refused `evidence --run` is a failure.
- The hook imports friction on each failed Bash call.

## Not checked
Test execution; the full test diff past line 484; sibling consumers (bench.py:1164, lanes.py:957, watch.py:676, risk.py:746, scene.py:1590); the refusal messages behind `^sampo: `; the session final_audit (orchestrator's step).

**Noticed:** the FrictionRetryRule pytest→npm test edit and the T-8705 threading assertion (test_friction.py:779-787) look outside this task's scope; confirm they are in the diff.
