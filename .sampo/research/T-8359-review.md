**Verdict: changes needed.** Two MEDIUM bypasses of the generic-name ask (Rule B) are plausible from code reading. I could not run tests, so both are unconfirmed. Edge, operator, maintainer and intent lenses were not completed, so none is recorded as clean.

## lens: adversary

- MEDIUM — plugin/lib/fmguard.py:~8517 (_STATE_RAW), ~8497 (_STATE_UNQ) — `S=sampo; HOME= $S status` passes. The `\+?=\S` pattern needs a non-empty value, so the empty HOME assignment never reaches facts["a"]. _state_close drops generic sets for a non-Sampo command, so HOME="" reaches Sampo unasked. Fix: allow an empty value (`\+?=`) in both patterns and add an ask case to StateEnvAsk in test_guard_sampo.py. Confidence: PLAUSIBLE (code read, not run). Siblings: _STATE_UNQ ~8497.
- MEDIUM — plugin/lib/fmguard.py:~8520 (_INDIRECT_RUN), ~8530 (_INDIRECT_EVAL) — the `{0,12}` operand cap hides a `$` command word. `HOME=/x xargs -a a -b c -d e -f g -h i -j k -l m -n o -p q $S status` gets past the computed-run test, so HOME passes. Fix: scan by segment with no count cap, as _indirect_body does. Confidence: PLAUSIBLE. Siblings: _INDIRECT_EVAL ~8530, _INDIRECT_RUN ~8520.
- LOW (lead, unverified) — plugin/lib/fmguard.py:~8327 (_STATE_HINTS) — CLAUDE_* names are missing, so _may_set skips a script whose only setter is select or getopts. Siblings: none found (grep refused, not retried).
- LOW (lead, unverified) — plugin/lib/fmguard.py:~289-300 (findings) — the raw text is judged unless glue fires. Confirm with a test.

Destructive sinks: all 10 lines at plugin/tests/test_guard.py:6372-6387 are cleared. Each is an input to g.check, which returns a verdict and runs nothing.

## Acceptance criteria

- T-6949 (`-k Substitution`): not verifiable from code alone. SubstitutionGlue cases are present.
- T-7206 (`-k StateEnv`): not verifiable from code alone. test_t7206_indirect_and_undeclared_forms_ask is present, but no empty-value case exists, so Candidate A is untested.

## Implicit decisions

- CLAUDE_CONFIG_DIR and CLAUDE_PLUGIN_DATA join Rule B, asking only with a visible Sampo run.
- An escaped `echo -e` body stays unread.
- A computed run with HOME set asks for any command (accepted over-ask).
- check_bash runs twice when the glue changes the text; _DISCARDS takes entries from both calls (fail-closed).

## Not checked

- No test runs (no execution tool).
- Herestring and stdin shell input; the printf -v and select gaps.
- Performance measurements.
- Operator install path; edge and maintainer lenses.
- docs/map/ops-3.md co-change.
- plugin/tests/test_guard_sampo.py was not searched: the Grep was refused.

Noticed: the Grep on test_guard_sampo.py was refused, so the _STATE_HINTS sibling search is outstanding; the builder's lens pass is missing.
