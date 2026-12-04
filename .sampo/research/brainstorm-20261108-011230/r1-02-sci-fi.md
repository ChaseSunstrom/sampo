# Brainstorm — lens: sci-fi

- **Find the minimum gen-0 by deleting sections** — FEATURE — value 4 — effort S — risk low — category: genesis spec
  Why: assumption: gen-0 carries prose that a model could regenerate from the other sections. Dropping each section in turn and re-running the exam will show which ones carry weight and which only add length.
  Done when: a bench script removes each section of gen-0 in turn, regenerates the Seed, and writes one exam-delta row per section to `exam.jsonl`; any section with zero delta is listed as redundant or unmeasured.

- **Write MUST and NEVER lines as typed predicates** — FEATURE — value 4 — effort M — risk low — category: spec language
  Why: assumption: prose MUST/NEVER lines can be read differently by different models, so coverage-diff results depend on the reader. Each line needs a predicate that a checker can evaluate.
  Done when: a linter rejects any MUST/NEVER sentence that lacks a predicate or a named check, and a deliberately ambiguous line in a test gen-0 fails the lint.

- **Run the tower from an empty directory and a one-line request** — FEATURE — value 4 — effort M — risk low — category: cold start
  Why: the spec asks for "make this great" with no project, but the exam only covers repos that already exist. Starting from zero files is the case that separates a real genesis from a refactor tool.
  Done when: from an empty directory and the single request "make this great", the tower produces a repo whose build and test commands pass the held-out smoke set.

- **Give every verdict a light-delay due date** — FEATURE — value 4 — effort M — risk low — category: verification
  Why: some proofs need evidence that arrives later (production metrics, next-day CI, a real user session). The spec says unproven work must be labelled, but it has no way to mark "not yet provable, evidence due at T".
  Done when: a verification record carries an `evidence_due` time, reports `provisional` until that time, and moves to proven or refuted when its evidence lands, tested with a fake clock.

- **Check that the tower is still the same tower after each rewrite** — FEATURE — value 3 — effort M — risk med — category: lineage
  Why: `lineage.md` records what changed, not whether the generation still keeps the gen-0 MUSTs and NEVERs. After many rewrites the tower can keep its name and lose its purpose (a Ship of Theseus failure).
  Done when: each generation gets a fingerprint of its MUST/NEVER set, and selection refuses any generation whose overlap with gen-0 falls below a fixed threshold, tested with a planted drift.

- **Excavate intent from deleted code** — FEATURE — value 3 — effort M — risk low — category: intent
  Why: abandoned features in git history record what the user asked for and then dropped. The current pack only sees intent drift in the code that is still there.
  Done when: on a seeded repo whose history contains a removed feature with a stated reason, the pass names the removal commit and the reason in one line.

- **Wind-tunnel the context pack** — FEATURE — value 4 — effort M — risk low — category: robustness
  Why: assumption: a Seed that changes sharply when one steer is removed is leaning on that steer, and the user should see the dependency. The pack gives no way to test this.
  Done when: removing the top three steers from a pack produces a Seed whose changed items match a list predicted before the run, with the mismatch rate reported.

- **Show that the Rosetta bundle regrows the tower** — FEATURE — value 3 — effort S — risk low — category: portability
  Why: a gen-0 that only makes sense with the repo, history and chat attached cannot be carried to another project or model. A bundle with its glossary and the pack's essentials would give a clean test of that.
  Done when: a fresh model given only the bundle, with no repo or history, reproduces the Seed's lens list on a held-out pack.

- **Run the tower on a dataset release instead of code** — FEATURE — value 3 — effort L — risk low — category: generality
  Why: the spec's verification list already includes data, but genesis is tested only on code repos. A dataset release has different failure modes (schema drift, leaked rows, stale labels) and would test whether the tower generalises.
  Done when: a generated dataset-release scenario with a planted schema drift gets a Seed, one Mission and a verdict tagged with a proof label.

- **Publish a Merkle root of the held-out third, not its contents** — wild — FEATURE — value 3 — effort S — risk low — category: exam integrity
  Why: the held-out third must stay hidden from missions, yet the run should be auditable. A committed root lets anyone check that the scenarios were fixed before a generation ran and that none was swapped afterwards.
  Done when: the exam writes a root hash before the first Mission starts, and a checker proves that a scenario revealed after grading belongs to that root and was not added later.

- **Translate gen-0 into a second language and back** — wild — CLEAN — value 2 — effort S — risk low — category: spec drift
  Why: a round-trip through another human language shows which MUST and NEVER lines lose their meaning. It is cheap and needs no model to grade.
  Done when: the round-trip diff lists every MUST or NEVER whose meaning changed, and the linter flags each one for rewording.

- **Branch the tower at each fork and keep the survivors** — wild — FEATURE — value 3 — effort L — risk med — category: selection
  Why: assumption: the current selection keeps one parent per generation, so path dependence goes unseen. Forking at each decision and scoring the branches would show which early choices matter.
  Done when: two runs of the same Seed with two different first-mission choices produce two scored lineages, and the exam table names the survivor and the choice that made the difference.

Next question: Which gen-0 section would a 2030 model most likely misread, and does the typed-predicate linter catch it before the exam does?
Next question: When the held-out third is committed by root hash, who checks the root itself, and does that check run on a machine the tower can't write to?
