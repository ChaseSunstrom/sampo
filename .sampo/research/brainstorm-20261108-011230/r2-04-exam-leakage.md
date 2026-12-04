# Brainstorm — lens: exam-leakage

- **Noise the held-out score and charge a leak budget per release** — FEATURE — value 4 — effort M — risk low — category: adaptive overfitting
  Why: assumption: the Seed reads the held-out score every generation, and each exact read lets the tower adapt to the third. Release a rounded, noised score and debit a fixed privacy budget per release, so repeated reads stop revealing answers, and retire the third when the budget runs out.
  Done when: after 50 simulated releases on a fixed planted-defect set, the released scores carry the calibrated noise, and the ledger refuses releases once the budget is spent.

- **Grade the held-out third only against a committed Seed hash** — SECURITY — value 4 — effort S — risk low — category: grading order
  Why: the Seed picks gaps from the exam results, so a held-out result read before the Seed freezes can steer selection (assumption, from "the Seed picks the biggest open gaps from the gap map and the exam results"). Refuse to write held-out results for any Seed that changed after it saw a train-only run.
  Done when: editing a Seed after a train-only run makes the grader refuse to write held-out results for that generation.

- **Scrub the metadata side channels of generated scenarios** — SECURITY — value 4 — effort M — risk low — category: scenario hygiene
  Why: the pack scrubs git history, but not file sizes, mtimes, line counts, directory order or compression ratio. A planted defect often changes one of these, so the tower can read the answer without reading the code (assumption).
  Done when: two scenarios with the same structure and different planted bugs produce identical size, mtime and listing fingerprints.

- **Lint test names and failure text for answer words** — SECURITY — value 3 — effort S — risk low — category: answer leakage
  Why: a failing test called `test_off_by_one_pagination` names the planted bug before any reasoning, so the held-out third would read as its own key (assumption).
  Done when: the scenario lint fails on any test name or assertion message that contains a planted-defect label from its key, and passes on the six-language fixture set.

- **Hold out whole generator families, not only instances** — FEATURE — value 5 — effort M — risk med — category: distribution holdout
  Why: each generator template carries its own fingerprint. A tower trained on one family's templates can pass held-out instances of the same family by recognising the template (assumption). Hold out entire families and report them separately.
  Done when: a tower that memorises the train-family template scores lower on the held-out family than on train, and the exam report shows the two scores on separate lines.

- **Plant a canary string in every answer key and check the judge's input** — SECURITY — value 3 — effort S — risk low — category: contamination
  Why: an LLM judge or model output may echo an answer key from a shared prompt or pretraining data (assumption). A random canary per key lets the grader detect the key in any model output or judge context.
  Done when: inserting one key's canary into a fake Mission output makes the grader flag the run as contaminated and void its score.

- **Grade by executable invariant, so no answer text exists** — FEATURE — value 4 — effort L — risk med — category: oracle design
  Why: wild: if each planted defect is stated as a runnable property the fixed code must satisfy (a round trip holds, a query returns the planted row), there is no prose to read, paraphrase or leak. Assumption: most planted defects can be stated this way.
  Done when: deleting every answer-text file leaves grades unchanged, and a fixture patched to special-case the property is caught by a mutated twin.

- **Time-lock each held-out key until its generation is archived** — SECURITY — value 3 — effort M — risk low — category: key custody
  Why: wild: a key that the grader can read during the run is one a stray read can leak, even with logging. Encrypt the held-out key to a grade-host key that is released only after the generation's towers are archived.
  Done when: a read of the key during the run fails with no plaintext returned, and the key decrypts after archival in a fresh process.

- **Calibrate the leak detector with planted leaks** — FEATURE — value 3 — effort S — risk low — category: leak detection
  Why: the pack calibrates the drift check against planted drift, but nothing measures whether the leak checks themselves catch leaks. Plant known leaks (a key path in a Mission, a key token in a Seed) and report recall.
  Done when: the leak checker catches at least 95% of planted leaks in a fixed set and the recall is written to `research/genesis/exam.jsonl`.

- **Diff the shape of accepted fixes between train and held-out thirds** — FEATURE — value 4 — effort M — risk low — category: leak detection
  Why: assumption: a fix shape that appears only in graded held-out runs, such as a file path or helper name that exists only in the held-out third, is a leak even if no answer file was read. Compare fix-shape distributions per third and flag shapes that appear only in the held-out third.
  Done when: a planted held-out-only helper name in the fixture set produces a leak flag, and the train-only control produces none.

- **Require every Mission to name its exam aliases, not its scenarios** — CLEAN — value 2 — effort S — risk low — category: naming hygiene
  Why: assumption: the Mission's own filenames and headings can echo a scenario's name, which the pack's opaque aliases only partly cover. Require Missions to reference scenarios by generation alias only, and fail the Seed if any name is not an alias.
  Done when: a Seed that names a real scenario is rejected by the Seed validator, and an aliased Seed passes.

Next question: which leaks reach the tower through the grader's own logs, caches and crash dumps, and who can read those files?
Next question: does the held-out third grade the same when the tower runs on a different machine, or does the grade host's timing reveal which scenarios it sampled?
