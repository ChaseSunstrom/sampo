# Brainstorm — lens: sci-fi: the 2030 verifier, worked back to a slice buildable today

- **Resolve every external symbol a diff adds** — FIX — value 4 — effort S — risk low — category: verification
  Why: assumption: agents invent flags, imports and API names that unit tests with mocks never reach. The pack shows checks for named verbs in skills but none for names a diff introduces.
  Done when: a fixture diff calling a nonexistent function in an installed package, or a nonexistent CLI flag, is flagged at close; a diff using only real names passes.

- **Resolve every citation in a final reply** — FEATURE — value 4 — effort S — risk low — category: honesty
  Why: assumption: replies cite `file:line`, quoted strings, test names and counts the user trusts. The pack shows prose lint and note-versus-ledger diffs, but no resolver for a reply's own citations.
  Done when: a Stop-time check marks a cited line that doesn't exist, or whose quote doesn't match, as "unresolved" in the reply footer. A fixture reply with 3 good and 1 bad citation reports exactly 1.

- **Inject a tracer dye through the front door and find it at every hop** — FEATURE — value 4 — effort M — risk low — category: end-to-end proof
  Why: the request names UI, data and infra. A unique nonce entered through the UI or CLI should show up in the stored row, the log and the rendered page. That proves the hops are connected, not just individually green.
  Done when: `sampo prove --trace` on a fixture app reports the hop where the nonce vanishes, and "all hops" when it survives.

- **Quiz a cold reader on the docs, then verify its answers** — FEATURE — value 4 — effort M — risk med — category: docs vs code
  Why: the pack's docs checks extract claims or run snippets. This tests what a reader would believe: a cold child reads only the README and answers 8 behavioural questions, and each answer is checked by a probe.
  Done when: a README with one planted false sentence yields a wrong answer that a probe refutes, and the report names the sentence.

- **Fermi-check every number a receipt or dashboard prints** — FEATURE — value 3 — effort M — risk low — category: data
  Why: the pack's SESSION_K rationale changed, and figures like "cache reads ≈70% of tokens" and "12 billion a week" circulate. An independent order-of-magnitude recount from raw ledgers catches unit and scale errors.
  Done when: a planted ×1000 (ms versus s) error in a fixture dashboard is flagged. Each checked number shows "recounted within 10×" or "no independent source", and the latter counts as unproven.

- **Test each root-cause statement by prediction** — FEATURE — value 4 — effort M — risk med — category: causal proof
  Why: a fix can pass while its stated cause is wrong, which is "the real gap" in the pack's dropped-task notes. A tool-less child gets only the cause sentence and 3 new inputs and predicts which fail.
  Done when: a fixture with a true cause scores 3/3 predictions and one with a wrong cause scores below 3. A close with a score below 3 is labelled "cause unproven".
  wild

- **Review the diff blind to the builder's prose** — FEATURE — value 3 — effort S — risk low — category: review
  Why: assumption: a persuasive close note sways reviewers, as the evaluator is swayed in Ex Machina. Two cold reviewers, one with the note and one with only diff plus raw evidence, are cheap to run.
  Done when: on a fixture with a misleading note, the blind reviewer flags the defect and the note-reading one passes it. The disagreement rate is logged per close.

- **Delta-flip a failing proof to find its cause** — FEATURE — value 3 — effort M — risk low — category: debugging
  Why: the pack flags flaky and load-sensitive failures. Re-running a failed proof from the same tree with one knob changed at a time (seed, clock, env var, order) names what flips it.
  Done when: a fixture proof that fails only under a fixed seed reports "seed" as the flipping knob; a deterministic failure reports "no knob flips it".

- **Print a surface-by-proof coverage map** — FEATURE — value 3 — effort M — risk low — category: coverage
  Why: the pack covers line coverage and a lifecycle matrix, but nothing for the user's world. This would list each screen, endpoint, table and doc page and the age of its last proof.
  Done when: `sampo prove --map` lists surfaces never proven in 30 days, and a fixture app with one untouched page shows it.

- **Re-derive what a compaction summary asserts** — FIX — value 3 — effort M — risk low — category: context
  Why: the pack says contexts reach 278k and summaries carry claims forward as facts. After compaction, the top N file-based facts should be re-checked against disk.
  Done when: a summary claiming a function that was since renamed is corrected or flagged on resume.

- **Run proofs as an anytime ladder that names its rung** — FEATURE — value 3 — effort M — risk low — category: proof budget
  Why: assumption: under caps or timeouts proofs get cut silently. An ordered ladder (static, unit, red-green, end-to-end) should stop at budget and print the highest rung reached.
  Done when: a proof cut at its budget prints "reached: unit; end-to-end unproven", never a bare pass.

- **Let the user cross-examine a close** — FEATURE — value 4 — effort M — risk med — category: legibility
  Why: the pack's receipts are read rarely, and the user's recurring need is "did it do what I meant?". `sampo ask-proof T-xxxx "…"` answers only by citing receipts or running probes, and otherwise says "unproven".
  Done when: asking about a behaviour no receipt covers returns "unproven" plus the one probe that would settle it, not a guess.
  wild

- **Re-enter any receipt in a scratch worktree (Pensieve)** — FEATURE — value 3 — effort M — risk low — category: reproducibility
  Why: assumption: disputed proofs are hard to rerun once the tree has moved. Restoring the receipt's tree hash and recorded environment, rerunning, and byte-comparing the output settles it.
  Done when: `sampo prove --reopen <receipt>` reproduces a fixture's output byte for byte, or prints which input differs.
  wild

Next question: Which verification the user has done by hand in the last 30 days (opening the Board, running a verb, reading a diff) would one of these ideas replace, and does the pack's hand-work log show it?
Next question: Which of these checks can the builder session itself weaken (hook, template or gate files it can edit), and what pins them?
