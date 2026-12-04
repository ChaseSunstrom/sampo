# Brainstorm — lens: approaches

- **Backward-generate tasks from required instruments** — FEATURE — value 5 — effort M — risk med — category: exam generation
  Why: the pack says nothing in the current exam requires a skill, card, or calling card; trade-off: constrained generation can feel contrived unless validation includes a solvable path.
  Done when: 10 backward-generated tasks fail for a zero-instrument arm and pass for the reference arm while logging the named instrument.

- **Grade by behavioral equivalence, not patch diff** — FEATURE — value 5 — effort M — risk med — category: grading
  Why: hidden tests today can be overfit to one fix; trade-off: differential suites cost more authoring but avoid spoon-feeding and accept multiple correct solutions.
  Done when: two intentionally different correct patches both pass the hidden suite while do-nothing and one wrong-cause patch fail.

- **Tune the exam to the Sampo-to-Fable gap** — FEATURE — value 5 — effort M — risk med — category: calibration
  Why: Fable alone already scores 38 of 48 and the goal is to see harness value; trade-off: optimizing for delta may drop raw-difficulty scenarios.
  Done when: the scorecard reports per-family Fable-alone, local+Sampo, and delta, and the paid arm uses the three largest-delta families.

- **Author held-out prompts from the user's own recent verbatim asks** — FEATURE — value 4 — effort M — risk med — category: realism
  Why: the user's recent asks show short, vague, and sometimes wrong-cause requests; trade-off: reusing real asks risks leakage unless sanitized and held out.
  Done when: five generated prompts include one wrong-cause bug, one missing acceptance criterion, and no checker or instrument names.

- **Build a cross-repo dependency-graph exam** — FEATURE — value 4 — effort M — risk med — category: environment
  Why: the current exam is one source file and one test file; trade-off: multi-repo setup is heavier but forces research, cards, and integration judgment.
  Done when: a candidate that fixes only the visible failing repo fails the hidden cross-repo contract test, while the reference fix passes.

- **Run an adaptive difficulty ladder per family** — FEATURE — value 4 — effort M — risk med — category: calibration
  Why: the pack asks for calibrated 40–60 percent Fable-alone; trade-off: multiple run versions increase cost, but it finds the right band without guessing.
  Done when: for three families, one ladder step has Fable-alone between 40 and 60 percent and the do-nothing arm scores zero.

- **Mutation-test the exam grader** — FEATURE — value 4 — effort M — risk med — category: verification
  Why: the current zero-token arms check only oracle and empty, not whether hidden checks kill plausible wrong patches; trade-off: mutation testing is extra runtime but catches weak checkers.
  Done when: 20 mutated candidate runs fail at least one hidden check and no mutated run passes the full grader.

- **Add a release-gate scenario** — FEATURE — value 4 — effort M — risk med — category: release
  Why: the release skill exists but no exam makes it necessary; trade-off: it adds versioning and changelog mechanics, but it matches a real user request.
  Done when: the hidden release test fails on missing version bump, changelog entry, or unpinned dependency, and the reference release passes.

- **Collapse the exam to one canonical app with procedural defect compositions** — CLEAN — value 4 — effort M — risk med — category: scope
  Why: the current 30-line template is too small, but adding many languages and files before difficulty is validated can waste calibration budget; trade-off: narrower surface for deeper variation.
  Done when: 50 instances from one app have zero-token zero, reference pass, and no shared answer file across instances.

- **Run a time-travel incident exam from a recorded trace** — FEATURE — value 4 — effort L — risk high — category: incident
  Why: wild: the user wants hard, real problems, not spoon-fed defects; trade-off: trace replay is infrastructure-heavy, but it makes debugging skills necessary.
  Done when: the candidate fixes the latent defect, the replayed trace passes, and a wrong-cause patch fails the replay.

- **Run a memory-fragment exam across three sessions** — FEATURE — value 4 — effort L — risk high — category: persistence
  Why: wild: the pack lists compaction and context kept, but no scenario forces persistent notes or cards; trade-off: multi-session orchestration is complex, but it tests real Sampo use.
  Done when: a single-session run fails, while a three-session run that persists the contract to a card passes the final hidden test.

- **Run a multi-agent council exam** — FEATURE — value 4 — effort L — risk high — category: orchestration
  Why: wild: the goal is for a small local model with Sampo to do Fable-level work, which may require subagent proposals and rejection; trade-off: grading council quality is hard, so only observable outcomes are scored.
  Done when: accepting the first subagent proposal fails, while the reference council rejects it, integrates the correct patch, and passes hidden tests.

Next question: Which of the 4161–4165 asks would first appear in the delta-focused families, and what registry lists every user-surface boundary that the exam must cover?
Next question: Which grader mutation class currently produces a false pass, and what minimum paid-arm runtime keeps calibration affordable?
