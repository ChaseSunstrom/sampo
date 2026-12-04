# Brainstorm — lens: honest unproven labelling: what cannot be proven and how it is marked

- **Give every proof a typed label with a machine-readable reason** — FEATURE — value 5 — effort M — risk low — category: verification
  Why: the request asks for "unprovable things labelled unproven"; the ideas list has per-domain rollups, but nothing fixes one closed vocabulary (proven / proxy-proven / simulated-only / unproven-because-X) that every verb emits identically. Assumption: labels are free text today.
  Done when: `sampo prove --json` on 5 mixed tasks returns only labels from the closed set, each unproven one with a cause code from a fixed list, and a test fails on any other string.

- **Make "unproven" a first-class close state, not a missing field** — FIX — value 5 — effort M — risk med — category: task lifecycle
  Why: hand closes and "examined zero never green" gaps show closes can pass with silence. Assumption: close gates check presence of evidence, not declared absence.
  Done when: closing a task with no proof and no explicit `Unproven: <cause>` line is refused, and closing with the line succeeds and appears in the receipt.

- **Show the residual next to every green** — FEATURE — value 4 — effort S — risk low — category: receipts
  Why: "proxy and residual" is proposed for claims, but not carried into the close receipt the user actually reads. Assumption: receipts show only pass/fail.
  Done when: a closed UI task's receipt reads e.g. "proven: tests pass; unproven: pixels, real-device rendering" and a golden test pins the format.

- **Lint prose claims for unscoped absolutes** — CLEAN — value 4 — effort S — risk low — category: docs honesty
  Why: the request covers docs against code; README/MASTER.md say "proves its work", "never". Assumption: absolutes exist unqualified.
  Done when: `sampo doctor` lists every "always/never/all/every/guarantees" in README and MASTER.md lacking a nearby scope or test link, and the count falls to zero or each is annotated.

- **Check docs-against-code with extracted claims, tagged by checkability** — FEATURE — value 4 — effort M — risk med — category: docs
  Why: the request names docs-vs-code verification; claims about behaviour (numbers, flags, verbs) are checkable, claims about intent are not, and today both look alike. Assumption: only verb/file existence is checked.
  Done when: a run over MASTER.md emits each claim as checked-true, checked-false, or "uncheckable: intent", and a planted false constant is caught.

- **Explain "does it do what the user meant" as a labelled judgment, never a pass** — FEATURE — value 5 — effort M — risk med — category: intent
  Why: intent match is the least provable item in the request; a cold-model reading is evidence, not proof. Assumption: it is currently folded into green.
  Done when: the intent check always prints "judged by <model>, unproven by execution" with the user's quoted words beside the observed behaviour, and never contributes to a "proven" count.

- **Count unproven claims on the scorecard and ratchet them down only by new receipts** — FEATURE — value 4 — effort M — risk low — category: scorecard
  Why: the direction scorecard exists (`sampo scorecard`); an unproven total makes honesty measurable. Assumption: no such measure exists.
  Done when: the scorecard prints an unproven count by cause, and a test shows it rises when a proof is removed and falls only when a receipt is added.

- **Label simulated evidence by what was simulated** — FIX — value 4 — effort S — risk low — category: infra proof
  Why: `prove --infra` checks a compose file statically; passing it says nothing about the service running. Assumption: output says "ok".
  Done when: infra proof output reads "static config valid; not started, not reachable, not load-tested" and a fixture with a broken runtime but valid config still prints those residuals.

- **Perf claims carry noise and sample size or are labelled anecdotal** — FEATURE — value 4 — effort M — risk low — category: performance
  Why: bench hooks and the duel report speed; one run's difference is not proof. Assumption: single-number reports exist.
  Done when: a perf claim without n≥N runs and an interval is printed as "anecdotal", and a noisy fixture is never printed as improved.

- **Wild: run a "false-pass story" child for every proof** — FEATURE — value 3 — effort M — risk low — category: adversarial — wild
  Why: assumption: a tool-less child asked "how could this check pass while the thing is broken?" finds unlabelled residuals cheaply.
  Done when: on 10 planted weak proofs, the child names the planted hole in at least 7, and those holes appear as residuals in the receipt.

- **Wild: an Unprovable Museum page on the Board** — FEATURE — value 3 — effort S — risk low — category: delight — wild
  Why: assumption: showing every standing unproven claim with its cause and "becomes provable when…" turns honesty into a to-do list the user can browse.
  Done when: the Board page lists all unproven items grouped by cause, each with a one-line unlock condition, and an item disappears when its proof lands.

- **Wild: expiring proofs that decay to "stale" on their own** — FEATURE — value 3 — effort M — risk med — category: freshness — wild
  Why: assumption: a green from three weeks ago on a changed tree is still shown green. Proofs carry the tree hash and a half-life.
  Done when: changing a file a proof touched flips its label to "stale: re-prove" within one tick, shown in the statusline.

- **Refuse a "no regression" verdict without naming what it could have seen** — FEATURE — value 4 — effort M — risk low — category: verification
  Why: the request lists UI, data and performance; "nothing broke" is only as strong as the probes' reach. Assumption: absence claims aren't scoped.
  Done when: every "no regression" line lists the probes run and the areas not probed, and an empty probe list prints "examined nothing".

Next question: Which existing verdict strings in the code (prove, check, finish audits, exam) already imply more than they test, and what grep over real receipts would list them?
Next question: When the user sees an "unproven" label, what do they actually do with it, and does any signal show they act on or ignore it?
