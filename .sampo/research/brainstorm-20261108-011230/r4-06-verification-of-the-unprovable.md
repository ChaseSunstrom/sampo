# Brainstorm — lens: verification of the unprovable

- **Pin each unproven claim to its weakest assumption** — FEATURE — value 4 — effort S — risk low — category: unproven pointers
  Why: The unproven shelf names a claim but not the line it rests on. Assumption: the verifier can usually point to the file:line of the step it could not check.
  Done when: every unproven verdict in a run prints at least one file:line and the assumption text, and a planted unverifiable claim with no pointer fails the run.

- **Tag every expected value with its author class to catch circular oracles** — FIX — value 5 — effort M — risk low — category: oracle provenance
  Why: Snapshot and golden expectations captured from the code under test prove nothing. Assumption: some fixtures were recorded from output rather than written from the spec.
  Done when: a snapshot whose expected value was produced by the run under test is labelled circular, counts as unproven, and a planted self-captured golden turns green-to-unproven.

- **Print why each claim is unprovable, from a fixed cause list** — FEATURE — value 4 — effort S — risk low — category: unprovability causes
  Why: "Unproven" lumps together no oracle, too costly, nondeterministic, human-judged and future-dependent, and each needs a different fix. Assumption: a short closed enum covers most cases.
  Done when: every unproven label carries one cause from the enum and the rollup counts each cause per domain.

- **Make proof runs unable to write the system under test** — SECURITY — value 4 — effort M — risk med — category: verifier isolation
  Why: A proof that can write the product can produce its own evidence. Assumption: proof runs currently share the drive's write scope.
  Done when: a planted proof that writes into the tree under test fails with a named error, the verdict is unproven, and the tree hash is unchanged afterwards.

- **Parse claim quantifiers and refuse "all", "every" or "never" without an enumerated domain** — FIX — value 4 — effort S — risk low — category: claim quantifiers
  Why: Universal claims pass on a sample and get labelled proven. Assumption: most quantified claims in briefs name no domain.
  Done when: a claim with a universal quantifier and no listed domain is rejected from proven status and the missing domain is named in the verdict.

- **Print the exact scope an absence claim searched** — FEATURE — value 3 — effort M — risk low — category: absence proof
  Why: "No other caller exists" passes whenever the search misses a directory. Assumption: absence checks run over a fixed glob with no scope printed.
  Done when: an absence verdict shows the searched paths and file count, and a planted caller outside that scope flips the verdict to unproven.

- **Downgrade each claim to its strongest provable form and list what was dropped** — FEATURE — value 4 — effort S — risk low — category: claim weakening
  Why: "Faster" is often provable only as "faster on N runs on this host". (wild) Keeping the provable core and printing the lost part keeps the claim honest without silencing it.
  Done when: an unproven "is faster" claim is reported as its measured form with the dropped clause printed beside it.

- **Scrub builder-only environment and cache state from proof runs** — SECURITY — value 3 — effort M — risk low — category: environment leakage
  Why: A proof that passes only with the builder's env vars or warm caches proves little about a clean machine. Assumption: proofs inherit the builder's shell.
  Done when: a planted builder-only variable that changes the result is caught, and the proof reruns in a scrubbed env before its verdict is printed.

- **Ratchet verdicts so an unproven label can only be upgraded by a new receipt** — FEATURE — value 3 — effort M — risk low — category: verdict integrity
  Why: (wild) Cards get edited by hand, and a label can quietly flip from unproven to proven. Assumption: nothing stops an edit to a card's status line.
  Done when: changing a status without a matching signed receipt fails the card check, and an upgrade with a receipt is accepted.

- **Forecast which claims will go stale before the next diff lands** — FEATURE — value 3 — effort M — risk low — category: verification forecast
  Why: (wild) Verdicts decay as the code around them churns, and the user sees the decay only after it bites. Assumption: churn per file is measurable from history.
  Done when: each shelved claim shows an expected-stale date from its files' churn, and a backtest on past closes shows the forecast ranks real stale verdicts above the median.

- **Importance-sample rare branches before calling a path safe** — FEATURE — value 3 — effort L — risk med — category: rare-path proof
  Why: (wild) Random testing says little about branches that fire once in a thousand inputs. Assumption: the branch conditions are readable from the code.
  Done when: a rare-branch claim reports its sampling weight and the smallest failure probability it could have missed, and a planted rare bug is found at the stated rate.

Next question: Which unproven labels, once printed, changed what the user did, and is that recorded anywhere the verifier can read?
Next question: Who checks the cause enum and the quantifier parser themselves, given they are the instruments that label everything else?
