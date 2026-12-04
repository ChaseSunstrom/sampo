**Verdict: changes needed.** One MEDIUM regression in `edit_ac`. The rest are LOW. I could not run the tests, so the test criteria are not verified.

## lens: maintainer

- MEDIUM — plugin/lib/sampo/core.py:6417-6420 — The strip `if body.endswith(")") and " (typed check: " in body` runs even when `typed is None`. A text-only edit (cli.py:6054-6063 passes `verify=None`) then drops the stored typed note and appends none, while `v` falls back to `old`. The criterion loses its check text and nothing replaces it. Fix: strip and re-append only when `typed is not None`; when `typed is None`, keep the body as it is. Confidence: medium (read, not run). Siblings: core.py:6376-6381 (add_ac typed_check), core.py:12188-12196 (typed_check/typed_note), cli.py:6050-6063.
- LOW — plugin/lib/sampo/doctor.py:171-185 — `check_hook_latency` returns PASS ("no data") when no fixture was timed, so a bench that never ran reads as a green SLO. Fix: return WARN for the no-data case, keeping FAIL for real overruns. Confidence: high. Siblings: none found (checked the touched-function text only).
- LOW — plugin/tests/test_task.py:53-70 — the tripwire's CLASSIFIED list is hand-typed, so it checks only one direction: a flag added to the parser without a list entry fails, but a stale entry for a removed flag passes. Fix: derive the list from the parser's actions. Confidence: medium. Siblings: none found.

## lens: adversary

- LOW — plugin/lib/fmguard.py:23 — `focus_chain` matches `basename(argv[0])`, so a repo-planted `./sampo` or `/tmp/x/sampo` counts as `sampo focus`, and the guard grants the write for the task it names. Fix: require `argv[0] == "sampo"` (or a resolved path under the installed plugin). Confidence: medium. Siblings: none found (grepped FM_PROGRAMS in the context read only; not re-swept).

## Acceptance criteria

- Test runs named in the brief (test_focus_lock, test_guard_sampo, test_doctor, test_hooks, test_steer, test_task): not verifiable from code (no shell).
- focus_chain `--` and env-prefix holes: met (fmguard.py:23-28; test_focus_lock refusals).
- Typed-note stale text in edit_ac: partly met; introduced the finding above.
- Evidence-flags tripwire covers every option string: met (test_task.py:57-67).
- hooks.py NUMBERS (before/after timing) for the hot path: not met, the line is empty.

## Implicit decisions

- Typed checks are stored as "(typed check: …)" words, not a runnable verify.
- The focus chain accepts only `&&` and pipes; a newline continues the chain.
- A no-data hook-latency run passes.
- argparse `allow_abbrev=False` (cli.py:11134) is what keeps abbreviated run flags out.

## Not checked

- Destructive sinks not cleared: doctor.py:2307, models.py:1438/1454/1459, py.py:261, rune.py:1386, and serve.py:1817/1821 from the earlier adversary pass.
- Full test bodies outside test_task.py.
- Design lens: not applicable.

Noticed: the hooks.py hot-path NUMBERS line should be measured before merge.
