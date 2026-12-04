# Brainstorm — lens: proof of unattended work

- **Seal each unattended run in a witness bundle** — FEATURE — value 5 — effort M — risk low — category: proof
  Why: spec #6 and #11 want proof beyond unit tests for work that starts without the user; no run today leaves one artifact tying trigger, inputs, diff and checks together. Assumption: runs currently leave scattered ledger lines.
  Done when: any trigger-born task ends with one hash-listed file (event, input snapshot, diff, evidence output, clock) and `fm verify-bundle <file>` re-checks the hashes offline.

- **Claim-to-evidence map gating unattended close** — FEATURE — value 5 — effort M — risk low — category: verification
  Why: `finish --claim` exists, but unattended closes can assert "fixed" with nothing mapped to a run. Assumption: the claim gate is not yet enforced on trigger-born tasks.
  Done when: a scenario where a night task claims a fix with no matching evidence run is refused and marked unproven in the morning card.

- **Re-check red-before-fix automatically at every unattended close** — FEATURE — value 5 — effort S — risk low — category: test integrity
  Why: the user's own T-3841/T-3842: `task prove` passed on the start tree for a test that was never red. Unattended work would repeat it unseen.
  Done when: a planted vacuous test in a trigger-born task fails the close with "test not red on start tree".

- **Second-reader audit of every overnight close** — FEATURE — value 4 — effort M — risk med — category: review
  Why: nobody watches the night; a cold child (no tools, only the bundle) judges whether the evidence supports the claim. Assumption: a model judge is calibrated against held-out verdicts first (earlier idea).
  Done when: a planted mismatch (claim says perf win, evidence shows none) is flagged in ≥ the held-out third of exam cases with no more than the agreed false-alarm rate.

- **Diff the whole world after each unattended run** — SECURITY — value 4 — effort M — risk low — category: containment
  Why: rule "unprompted actions stay local and reversible" is currently trust, not proof. A before/after snapshot of git state, units, crontab, home dotfiles, and listening ports proves it.
  Done when: a scenario in which a task writes a file outside its lane produces a named violation and a one-key undo list.

- **Score the do-nothing night** — FEATURE — value 4 — effort S — risk low — category: exam
  Why: "no request at all" scenarios test initiative, but the correct result for decoys is silence; nothing proves silence. Assumption: the exam has no "must not fire" family.
  Done when: decoy events (touched noise files, a bot issue) produce zero tasks and the report prints "0 fired, 5 decoys, correct".

- **Per-domain unproven rollup on the morning card** — FEATURE — value 5 — effort S — risk low — category: honesty
  Why: gap map names "unproven rollup labelled everywhere" (4). Each night's work is tallied as proven / unproven / inconclusive per domain (UI, data, docs, perf, infra).
  Done when: the card shows e.g. "docs: 2 unproven (no drift check exists)" and the counts match the bundles.

- **Hash-pin the answer key against agent writes** — SECURITY — value 4 — effort S — risk low — category: exam integrity
  Why: held-out scenarios only mean something if the tower cannot read or edit keys. Assumption: keys live in the same tree readable by lanes.
  Done when: a test lane that tries to read or modify the key is blocked, and the pinned hash is verified before scoring.

- **Verify one claim by two unrelated methods** — FEATURE — value 3 — effort M — risk low — category: verification
  Why: single-check proofs fail silently (the vacuous test). E.g. a perf claim needs a timer and a counted-operations check.
  Done when: a claim whose two methods disagree is labelled inconclusive, not pass.

- **wild — Dead-man's canary that proves the night happened** — FEATURE — value 3 — effort S — risk low — category: liveness
  Why: a silent tower looks identical to a healthy idle one. A signed canary event is injected nightly and must be seen to fire and finish.
  Done when: killing the watcher yields a "night did not run" card by morning.

- **wild — Adversarial twin tries to break each overnight result** — FEATURE — value 4 — effort L — risk med — category: red team
  Why: proof of absence of bugs is weak; a separate lane gets the diff only and has to write one failing test or concede.
  Done when: a planted subtle regression in a trigger-born diff is caught by the twin's test in held-out scenarios.

- **wild — Learn from the user's morning edits as ground truth** — FEATURE — value 4 — effort M — risk med — category: calibration
  Why: what the user reverts or rewrites after waking is the only real label of whether unattended work was right (spec 6: "does it do what the user meant").
  Done when: each overnight task has a "survived / reverted / edited" label by next night and the scorecard reports survival rate.

Next question: What does the user do first each morning with overnight output, and how long are they willing to spend verifying it before they stop trusting the card?
Next question: Which unattended actions can't be re-run safely for replay (network, time, external issues), and how are those labelled unproven rather than skipped?
