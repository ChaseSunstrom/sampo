# Brainstorm — lens: zero-token arms: which, guard-replay, miss-classifier

- **Gold-label the ledger's 19 capability misses for the miss-classifier arm** — FEATURE — value 5 — effort S — risk low — category: exam arms
  Why: ledger has `capability_miss` 19; 15 of 18 are Sampo's own moved modules, 3 are outside tools (bc 2, pytest 1). No labelled set exists, so a classifier can't be graded.
  Done when: a labels file marks each of the 19 as path / rename / missing-tool / typo, and the classifier arm prints per-class precision and recall, with macro-F1, on it.

- **Add a nothing-fits floor to the `which` arm** — FEATURE — value 5 — effort M — risk low — category: which arm
  Why: 127 of 130 real searches hit, so no search ever says "nothing fits" and the build branch never fires. Scenarios with no right answer are needed to see this.
  Done when: the arm holds at least 6 child-authored queries that should find nothing; the arm scores a hit on any of them as a failure; the report lists the min score that separates them from real hits.

- **Replay lookalike and pre-approval traps through the guard with a benign twin for each** — SECURITY — value 5 — effort M — risk med — category: guard replay
  Why: Mission 6 asks for 0 false allows, and T-2373 has been blocked since gen 1 with no adversarial evidence. A trap without a benign twin only rewards refusing everything.
  Done when: the replay prints false-allow count (must be 0) and false-refuse count over N trap/twin pairs (typosquat, README-embedded approval, curl|sh, install scripts), with no model call.

- **Add a path-vs-capability confusion matrix as a standing exam row** — FEATURE — value 4 — effort S — risk low — category: miss-classifier
  Why: the hook's `_MISSING` regex (hooks.py:4029) treats "No module named" as a missing tool, which is mostly Sampo's own rename residue.
  Done when: `sampo exam scorecard` shows a 4×4 matrix, and a classifier that sends every case to "missing-tool" scores visibly worse than the real one.

- **Mutate the three arms to prove they can fail** — CLEAN — value 4 — effort M — risk low — category: arm validity
  Why: an arm that can't fail is not a measure. The oracle and empty arms already show a template-authored fixture grades nothing.
  Done when: for each arm, a set of planted mutants (always-hit `which`, allow-all guard, always-missing-tool classifier) is each caught by at least one scenario, and the report lists survivors.

- **Freeze the find catalogue and inventory per exam run** — FIX — value 4 — effort S — risk low — category: determinism
  Why: `which` reads a live machine, so the same scenario scores differently after a new plugin or tool lands. Held-out grading needs repeatable input.
  Done when: each run writes a snapshot hash; two runs on the same snapshot give identical arm output, and the hash is printed in the scorecard.

- **Fill coverage.md §5 from the arms' own output, and lint it for reused phrasing** — CLEAN — value 4 — effort M — risk low — category: coverage
  Why: the standing rule says a cell counts only if it names a concrete file or gap, with no phrasing reused across rows. Root §5 has 7 of 64 cells filled.
  Done when: a generator emits one cell per (stage × surface) with a file or verb path that exists, and the lint fails on any two cells that share a sentence template.

- **Scan scenarios for answer-word leakage between authors and keys** — SECURITY — value 3 — effort S — risk low — category: exam integrity
  Why: the standing rule requires scenarios to come from a child that never sees Sampo's code; tool-find keys can easily echo verb names.
  Done when: a zero-model check flags any scenario whose text shares more than a set number of rare tokens with the Sampo verb list, and fails the run on a hit.

- **Hide one real command from PATH per scenario (famine drill)** — FEATURE — value 3 — effort M — risk med — category: which arm
  Why: with no scenario that has a truly absent tool, the miss-classifier and `which` are only graded on cases where the answer is present.
  Done when: each missing-tool scenario runs in a PATH-masked environment, and the arm reports whether the classifier named the masked command.

- **Report determinism by running each free arm twice** — FIX — value 3 — effort S — risk low — category: arm validity
  Why: the arms are meant to be zero-token and fixed; a flaky one would corrupt the scorecard and the "free arm beats session arm" rule.
  Done when: the run prints a per-arm diff of two passes, and any non-empty diff fails the run.

- **Wild: Run a lying-registry night** — FEATURE — value 3 — effort L — risk med — category: guard replay — wild
  Why: assumption: package names in a fake offline registry include yanked versions, hash mismatches and renamed owners; this is the strongest test of the provenance pinning Mission 6 asks for.
  Done when: the guard replay passes 0 false allows across a fake registry of at least 50 poisoned entries, with no network.

- **Wild: Replant the ledger's own misses as held-out scenarios** — FEATURE — value 4 — effort M — risk med — category: exam source — wild
  Why: real misses (bc, pytest, helpers renames) are signal Sampo didn't author, so they follow the standing rule on outside signals; replanting them shows whether the classifier would have caught them.
  Done when: each real miss yields a scenario with a before-state, and the three arms score on them at the start of the next generation.

- **Wild: Shadow the free arms against every live miss** — FEATURE — value 4 — effort M — risk low — category: live feedback — wild
  Why: assumption: arms graded only on fixtures drift from real use; running them silently beside each real `capability_miss` gives a continuous accuracy figure.
  Done when: each live miss writes one ledger line with the arm's verdict, and the scorecard prints the agreement rate over the last 30 days.

Next question: Which of the 19 real capability misses would a human label differently from the regex, and is that disagreement rate already low enough to skip building a classifier?
Next question: Does the guard replay's trap corpus survive being paraphrased by a different model family, or does it only catch the wording its author used?
