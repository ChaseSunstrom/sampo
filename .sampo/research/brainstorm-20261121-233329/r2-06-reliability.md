# Brainstorm — lens: reliability

- **Write a card call ledger first, and make a missing ledger a doctor failure** — FIX — value 5 — effort S — risk low — category: observability
  Why: no calls.jsonl exists, so "exists ≠ used ≠ effective" can't be measured. Every reliability claim below depends on this record. Rows are typed (offered/called/result/bytes applied/latency), and a failed append never fails the call.
  Done when: after `sampo card call` and `sampo card test`, calls.jsonl has one row per call. `sampo doctor` goes red when the file is absent after N sessions.

- **Make apply atomic and crash-safe** — FIX — value 5 — effort M — risk med — category: integrity
  Why: a card applies "exactly the bytes the checker passed, only if files are unchanged", and the call is a multi-file write. A kill mid-apply could leave a half-applied change. Assumption: apply is not yet journaled.
  Done when: a fault-injection test kills the process after each file write. The tree is then either fully before or fully after, and `sampo card call --recover` reports which.

- **Run a post-apply smoke check and auto-revert on regression** — FEATURE — value 4 — effort M — risk med — category: safety net
  Why: the checker proves the card's own invariant, not that the repo still builds. Each card declares a cheap `verify:` command (parse, import, lint), and a failure restores the pre-call bytes and returns `checker_failed`.
  Done when: a test card that emits syntactically valid but import-breaking code is reverted, and the result names the failing command.

- **Mutation-test every checker at admission and every week** — FEATURE — value 4 — effort M — risk low — category: test quality
  Why: the 36 authored cards came from a local writer, and the only gate is that their own tests.json passes. A checker that passes everything passes its own tests too. Mutate the generator output (drop a line, swap a name) and require the checker to reject at least 80%.
  Done when: a deliberately vacuous `check.py` is refused by `sampo card author`, and the score appears in `sampo card show`.

- **Pin each card to its input contract with a golden corpus** — FEATURE — value 4 — effort M — risk low — category: regression
  Why: stack and language drift can silently break the readers (py-outline, py-callers). Each card stores 3-5 frozen repo snippets with expected outputs, run in `sampo test`, and a card that fails is quarantined from ranking.
  Done when: bumping the Python grammar in a fixture breaks one card's golden, and `pick()` stops ranking it until it's fixed.

- **Quarantine cards on failure streaks instead of relying on the three-failure session limit** — FIX — value 4 — effort S — risk low — category: self-healing
  Why: the limit resets per Session, so a broken card is retried by every new session. Persist the failure count with a decaying window, and a quarantined card says why in `card list`.
  Done when: three `checker_failed` results across two sessions drop the card out of `pick()` until `sampo card test NAME` passes again.

- **Make the confined runner's degraded modes loud** — SECURITY — value 4 — effort S — risk low — category: sandbox
  Why: the jail relies on Landlock, which is absent on older kernels, and a silent fallback to an unjailed run would void the "confined" guarantee. Assumption: a fallback path exists. Return `environment` and refuse model-authored cards when the jail isn't enforced.
  Done when: running with Landlock disabled makes model cards return `environment`, and built-in cards run only if flagged trusted.

- **Time-box and budget every card call, with a typed timeout result** — PERFORMANCE — value 3 — effort S — risk low — category: latency
  Why: rlimits and timeouts exist, but a hung model card blocks a local-model session with no signal. A per-kind latency p95 is stored, and a call above 3× p95 is cancelled as `timeout`, not `checker_failed`.
  Done when: a card with `sleep(999)` returns `timeout` within its budget, and the ledger row carries the elapsed time.

- **Wild: Replay every ledger row nightly against current trunk to catch silent rot** — FEATURE — value 4 — effort M — risk low — category: canary
  Why: assumption: the ledger will hold the inputs and file hashes. Re-running a sample of past successful calls on a scratch checkout detects when a refactor or a stack update changes a card's output. This is wild because it turns history into a regression suite for free.
  Done when: renaming a function a past call touched makes the nightly report list that card as `stale-by-drift` with the row id.

- **Wild: Run twin generators from two authors and flag divergence as a reliability bug** — FEATURE — value 3 — effort L — risk med — category: cross-check
  Why: a card with a local-model draft and a Sonnet draft can run both on the same input. Disagreement on a deterministic output means one is wrong, and the ledger records which author tends to be right.
  Done when: seeded with a deliberately buggy twin, the call returns `disagree` and applies nothing.

- **Wild: Fuzz card inputs during idle CPU and file crashes as card requests** — SECURITY — value 3 — effort M — risk low — category: fuzzing
  Why: the inputs are JSON schemas, so a schema-driven fuzzer is cheap. The user's work on untrusted-text sinks (outside.py:46) shows that unescaped model output reaches parsers. A crash or an escape from the scratch dir becomes a filed `fix` request.
  Done when: a card seeded with an unguarded `int()` yields a filed request with the minimized failing input.

- **Verify model-card output against its schema and retry once with the validator's message** — FIX — value 3 — effort S — risk low — category: local models
  Why: a model card is one local call with an output schema, so malformed JSON from small models is the common failure. Use one repair attempt with the exact schema error before counting a failure against the three-call limit.
  Done when: a stub model returning invalid JSON then valid JSON passes in one call, and the ledger shows `repaired:1`.

- **Make card-test results hermetic by pinning clock, locale, env and fonts** — FIX — value 3 — effort M — risk low — category: determinism
  Why: the panel-* and art-* SVG drawers are about 33 of the 37 built-ins, and an earlier question asked how to grade them deterministically. The runner sets TZ, LANG and SOURCE_DATE_EPOCH, and bundles one font for rasterised checks.
  Done when: the same card test gives byte-identical output under two different locales and hosts.

Next question: Which card results are safe to apply unattended on trunk versus needing a human or a second reviewer, and who decides that per card?
Next question: What is the rollback story when a card applied cleanly but a later land bisects to it, and can the ledger name the card by commit?
