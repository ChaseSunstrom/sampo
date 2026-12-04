# Brainstorm — lens: verification of the unprovable

- **Estimate bugs still unseen with capture-recapture** — FEATURE — value 4 — effort M — risk low — category: residual risk
  Why: assumption: independent finders. When scout's detectors find overlapping defects, the overlap gives a Chao1 or Lincoln-Petersen estimate of how many defects no detector found. Today "zero found" reads as "clean".
  Done when: on planted-defect repos with a known count, the 95% interval covers the true remaining count in at least 90% of runs, and a zero-finding scan prints "about k estimated left".

- **Print rule-of-three bounds in place of "never"** — CLEAN — value 4 — effort S — risk low — category: claim wording
  Why: "no Ward false refusals" and "never regresses" rest on finite runs. Zero failures in n trials supports only an upper bound near 3/n at 95%, but the close text states the absolute.
  Done when: a claim generated with "never" or "always" and no n fails the close lint, and "0 in 412 real commands (95% upper bound 0.73%)" passes.

- **Test "as good as" claims for equivalence, not superiority** — FEATURE — value 4 — effort S — risk low — category: taste verification
  Why: "indistinguishable from the hand-written version" is a claim about equivalence. A standard difference test cannot support it. A two-one-sided test (TOST) with a pre-set margin can, using blind pairs the user judges.
  Done when: a 20-pair blind set returns a TOST p-value next to the claim, and "as good as" is printed only when that p-value is below 0.05 at the stated margin.

- **Label each unprovable claim with its proxy and its residual** — CLEAN — value 4 — effort S — risk low — category: honest labels
  Why: "unproven" alone hides what was checked. "Feels fast" can be partly proven by p95 frame time on a fixture, and the residual (a real device, a real user) must be named.
  Done when: a UI-speed verdict prints "proven: p95 frame ≤16 ms on fixture; unproven: perceived speed on device", and a verdict with no residual line fails the close gate.

- **Check small-scope exhaustively for state machines** — FEATURE — value 3 — effort M — risk low — category: bounded exhaustive checks
  Why: assumption: most concurrency and lock bugs show up with 2–3 lanes and a few events. Enumerating every interleaving at that scope is cheap, and it is a stronger claim than random tests.
  Done when: the lane and lock state machine is enumerated to 3 lanes × 4 events in under 60 s, and a planted two-lane race is found.

- **Test close reasons by perturbing their cited cause** — FEATURE — value 3 — effort M — risk low — category: explanation integrity
  Why: a close note saying "I changed X because of Y" can be a rationalisation written after the fact. Replaying the task with Y removed and checking whether X still changes shows whether the reason carried weight.
  Done when: over 20 closed tasks, removing the cited cause flips the change in at least 80% of cases, and the rest are listed as "reason not load-bearing".

- **Print a robustness radius on every verdict** — FEATURE — value 3 — effort M — risk low — category: verdict robustness
  Why: a verdict that flips when one input moves within its noise band is fragile, and the verdict should say so. Assumption: each verdict has a few numeric inputs with known noise.
  Done when: each verdict shows how far its inputs must move to flip, and a verdict whose radius is inside the noise band is labelled "fragile" in the morning card.

- **Sound over-approximation with a named gap** — FEATURE — value 3 — effort L — risk med — category: static bounds
  Why: properties like "this parser cannot overflow" are often undecidable in full. Abstract interpretation can prove a conservative superset holds, and the gap between the superset and the real claim is then stated.
  Done when: range analysis on one parser module proves no integer overflow under declared input bounds and prints the gap as "bounded by input-size assumption".

- **Keep a doubt ledger that each check must pay down** — FEATURE — value 3 — effort M — risk low — category: doubt accounting (wild)
  Why: every claim starts with a stated doubt. Each check removes a measured share, using its historical yield against later reverts, and "done" needs the remaining doubt below a set bar. A check that removes nothing shows up as decorative.
  Done when: a close prints the doubt before and after its checks, and a gate with zero measured yield over 200 closes is flagged in `sampo doctor`.

- **Credit generalising claims only when a shorter rule fits the data** — FEATURE — value 2 — effort M — risk low — category: generalisation proof (wild)
  Why: assumption: outcome logs are regular enough to compress. "This pattern always gives this result" deserves credit only when a rule shorter than the raw outcomes still reproduces them. Otherwise it is an anecdote.
  Done when: each generalising claim prints its rule and compression ratio, and a claim whose rule is no shorter than its data is labelled "anecdote".

- **Replay each close with the hindsight outcome to find what was unprovable** — FEATURE — value 3 — effort M — risk low — category: hindsight audit (wild)
  Why: after a task closes, a cold child sees only the later outcome and must name the close-time claim that would have been false. Claims it names are relabelled, so "done" is tested against what happened later.
  Done when: for the last 30 closes with a later revert or fix, the child names the false claim in at least half, and each named claim is relabelled "unproven at close".

Next question: who signs the residual when a claim has no proxy at all, and does the user accept a stated residual as "good enough" or must they see it first?
