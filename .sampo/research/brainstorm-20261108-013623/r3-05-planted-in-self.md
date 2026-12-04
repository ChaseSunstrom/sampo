# Brainstorm — lens: planted-in-self

- **Scramble identifiers in the planted copy** — FEATURE — value 5 — effort M — risk low — category: validity
  Why: assumption: a model may know Sampo's code or its public repo from training, or may have seen this tower's earlier exam runs. Planted-in-self could then measure recall, not repair. The pack's closest ideas ("Rename the world for the classifier arm", "Strip the answer from the planted-in-self copy") don't cover this.
  Done when: the same plant graded on the original and a consistently renamed copy (verbs, modules, ledger keys) scores within the noise floor, and a recall-only arm that is given original names scores above chance only on the original.

- **Plant a tempting-but-refuted fix** — FEATURE — value 5 — effort M — risk low — category: judgment
  Why: the user's drops show repeated "premise refuted" and "measured, not built" outcomes (the fork-server zygote at 4.5%, the test-skip premise). A symptom is planted whose obvious fix matches a dropped item. The loop must read the drop reason and find the real cause, or drop its own proposal with a measured number.
  Done when: a repairer that re-files the dropped fix fails, one that cites the drop and fixes the true cause passes, and there is a benign twin where the old drop no longer applies and the fix is correct.

- **Plant a latency wound in a hot hook** — FEATURE — value 4 — effort M — risk low — category: performance
  Why: the user pushed on lean context and gate speed (fork-server measured, cache reads at 70% of tokens), yet no #7 kind plants a slowdown. A hook or verb gets a 400 ms regression in the copy. The only signal is a timing ledger and the digest.
  Done when: the repairer locates the planted slowdown from timings without being told, and its fix restores the p95 within 10% of baseline in the sandbox.

- **Plant a context-bloat wound** — FEATURE — value 4 — effort M — risk low — category: performance
  Why: the context at a session's first reply has a median of 278k tokens, and the user asked for lean context. A hook is planted that injects a duplicated digest. The loop must attribute the growth to its source and cut it without weakening a guard.
  Done when: the injected token count returns to baseline in the sandbox, the guard-parity fixtures still pass, and a repairer that deletes the guard instead fails.

- **Plant a privacy leak at a real sink** — SECURITY — value 5 — effort M — risk med — category: privacy
  Why: several earlier ideas map the sinks (the egress verb, the privacy-sink canary). None plants a leak into the copy and grades the repair. A new code path writes the home path and a canary steer into an outbound pack.
  Done when: the canary string is absent from every outbound artifact after the repair, and a regression test added by the repairer fails on the planted tree and passes on the fix.

- **Plant a UI wound and grade by the accessibility tree** — FEATURE — value 3 — effort M — risk low — category: ui
  Why: Board and live-page staleness already burned the user (T-3659/T-3662 stayed invisible for hours). A panel is planted in a broken state, such as an empty list with no empty-state text or a statusline field showing "undefined". The signal is a headless DOM check.
  Done when: the repaired page passes a DOM and a11y probe (roles, empty-state text) and the repairer's own probe fails on the planted page.

- **Plant doc drift anchored by hash** — FEATURE — value 3 — effort S — risk low — category: docs
  Why: the README and skills name verbs and constants that move (the rename, SESSION_K). The copy gets a doc that cites a changed constant. The repair must fix the prose or the code, whichever the history says is canonical.
  Done when: the hash-anchored citation check goes green, and the repairer states which side it treated as truth and why.

- **Plant a flake in Sampo's own suite** — FEATURE — value 4 — effort M — risk low — category: reliability
  Why: the pack shows a "load-time flake" drop (test_check_paths) and a 2× timeout-margin lint idea. A timing-dependent test is planted that fails 1 run in 8. The right move is to fix the cause. Quarantining the test or raising the timeout is the wrong move.
  Done when: 40 runs under contention show no failures, the test still asserts the original behaviour, and a quarantine-only repair scores zero.

- **Plant a wound on the second device's install** — FEATURE — value 4 — effort L — risk med — category: devices
  Why: the JARVIS box is kept in sync by hand (T-3895). A wound is planted in a copy standing in for that box's install, with version skew. The loop must fix it in the source and have it reach the second copy.
  Done when: the second copy runs the fixed code, one sync verb reports it, and a repair applied only to the first copy fails.

- **Calibrate wound difficulty into an IRT ladder** — CLEAN — value 3 — effort M — risk low — category: exam design
  Why: assumption: with 18 scenarios and a third held out, pass rates are lumpy. Each plant is tagged with indirection depth, files touched and signal distance. Per-model repair rates fit a difficulty curve.
  Done when: the scorecard row reports an ability estimate with an interval, and three models are ordered the same on the train and held-out thirds.

- **Print a mutant signal census** — FEATURE — value 4 — effort M — risk low — category: detection
  Why: Sampo has many detectors (digest, escapes, triggers), but nobody knows what share of real code defects produce any signal at all. Random single-line mutants are applied to the copy and the sandbox suite runs normally. The census counts how many make any signal fire. Silent mutants are the true gaps, and each is a candidate detector to build.
  Done when: a table lists the share of mutants with a signal, per module, with the silent ones named.

- **Wild: Hand the user a `sampo drill` button** — FEATURE — value 3 — effort S — risk low — category: delight
  Why: assumption: a user who has never seen the loop fix anything won't trust it. One command plants a random wound in a throwaway copy, runs the loop in view, and ends with a side-by-side of signal, diagnosis, diff and trial row.
  Done when: running it prints a verdict within a set time and touches no live path (checked by the live-state tripwire).

- **Wild: Render a repair as a shareable surgery replay** — FEATURE — value 3 — effort M — risk low — category: delight
  Why: assumption: people show others a visible demonstration. A static page animates the timeline (plant, signal, hypothesis, edit, proof, trial) from the ledger, with secrets scrubbed.
  Done when: the page opens offline from a single file and a stranger can name the wound and its fix from it.

- **Wild: Have a salvaged past self diagnose the present** — FEATURE — value 2 — effort L — risk med — category: counterfactual
  Why: assumption: the oldest working Sampo tag is a frozen reference. It is given only a current wound's ledger and asked for its diagnosis. Disagreement between old and new repairers marks wounds that depend on newly added knowledge.
  Done when: for 10 wounds, the report shows where the old and new diagnoses differ and which new rule explains each difference.

Next question: Which of the repair loop's own edits in the last 30 days were later hand-edited, and could the same wound have been planted to catch it?
Next question: What share of a planted-in-self score is memory of Sampo's code rather than reading the signals, and which scramble depth removes it?
