# Brainstorm — lens: proof of unattended work

- **Seal each unattended run with a witness bundle** — FEATURE — value 5 — effort M — risk low — category: proof
  Why: spec #6/#11 want work that starts without the user; nothing yet lets them check it later. Assumption: unattended runs currently leave only ledger lines and a close claim.
  Done when: every trigger-born task writes one hash-chained bundle (trigger event, inputs snapshot, commands run, outputs, diff, test results), and `fm witness verify <task>` re-hashes it and exits non-zero on any tampered byte.

- **Replay an unattended run from its witness** — FEATURE — value 4 — effort L — risk med — category: replay
  Why: "proof beyond unit tests" is stronger if a stranger can re-run it. Assumption: commands are deterministic enough on a pinned tree.
  Done when: `fm witness replay <task>` in a scratch clone reproduces the diff and test verdict, or prints which step diverged and why (clock, network, randomness).

- **Re-check red-before-fix at every unattended close** — FIX — value 5 — effort S — risk low — category: gates
  Why: T-3841/T-3842 show `sampo task prove` in lanes passing on the start tree with "0 test file(s)"; unattended closes have no human to notice.
  Done when: a scenario where the test was green before the fix fails the close with "vacuous proof", and the exam holds it as a planted case.

- **Print a per-domain unproven rollup on the morning card** — FEATURE — value 5 — effort M — risk low — category: honesty
  Why: gap map lists "per-domain unproven rollup" missing; spec says unprovable work must be labelled.
  Done when: the card shows UI/data/docs/infra/perf/intent counts as proven / unproven / inconclusive, each unproven line naming what would prove it, and a run with zero evidence shows "unproven", never blank.

- **Compare the night's claims with the machine's state** — FEATURE — value 4 — effort M — risk low — category: ops proof
  Why: a close says "timer installed" or "service healthy" but nothing checks the world. Assumption: systemctl --user and git state are queryable.
  Done when: each close claim of an ops or file effect is matched by a probe (unit active, file hash, branch pushed), and a planted false claim is flagged.

- **Diff the whole world after every unattended run** — FEATURE — value 4 — effort M — risk low — category: side effects
  Why: rule "unprompted actions stay local and reversible" is unchecked. Assumption: a before/after snapshot of home dotfiles, units, git refs, and listening ports is cheap.
  Done when: a run that touches anything outside its declared file set (planted `~/.bashrc` edit) is reported and the close is refused.

- **Score the do-nothing night** — FEATURE — value 4 — effort S — risk low — category: exam
  Why: "no request at all" scenarios test initiative, and the symmetrical case, correct restraint, is needed to bound false alarms.
  Done when: exam scenarios with a decoy event (whitespace-only change, bot comment) require zero tasks started, and any start counts as a false alarm in `exam.jsonl`.

- **Sample-audit unattended work by acceptance sampling** — FEATURE — value 3 — effort M — risk low — category: audit
  Why: the user cannot read everything done overnight; quality of what they skip is unmeasured.
  Done when: a seeded sample of N closes per week gets an independent re-verification by a different model or method, with the observed defect rate and its confidence bound shown on the scorecard.

- **Gate unattended closes on a claim-to-evidence map** — FEATURE — value 4 — effort M — risk low — category: gates
  Why: `finish --claim` exists, but unattended runs can claim broadly.
  Done when: every sentence in the close maps to a bundle artifact id, and an unmapped claim is auto-downgraded to "unproven" in the card.

- **Wild: dead-man's canary that proves the night happened** — FEATURE — value 3 — effort S — risk low — category: liveness
  Why: a silent trigger layer looks identical to a quiet night. Assumption: a signed no-op task can run through the real path.
  Done when: each night one canary event traverses trigger → task → close, and its absence at the morning card shows "trigger layer did not run", not "nothing to do". Wild.

- **Wild: adversarial twin tries to break each overnight result** — FEATURE — value 4 — effort L — risk med — category: red team
  Why: the author of the work is the worst judge of it. Assumption: idle local models can run it.
  Done when: for a sample of closes, a separate lane gets only the diff and the claim, tries to write a failing test or counterexample, and any success reopens the task with the failing case attached. Wild.

- **Wild: watch the user's morning edits as ground-truth labels** — FEATURE — value 4 — effort M — risk med — category: calibration
  Why: the user's first-hour reverts and rewrites of overnight work are the only free label of whether "proven" meant anything.
  Done when: a revert or heavy edit of a witnessed diff within 24h is logged as a miss against that task's proof level, and the scorecard shows precision of "proven" over time. Wild.

Next question: What does the user actually do with the morning card: skim, spot-check, or trust? That sets how much proof must be visible versus merely recoverable.
Next question: Which unattended actions have no tested inverse, and should trigger-born work be forbidden from them entirely until one exists?
