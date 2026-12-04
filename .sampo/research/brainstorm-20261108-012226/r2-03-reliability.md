# Brainstorm — lens: reliability

- **Make every free arm prove it can fail** — FIX — value 5 — effort M — risk low — category: exam validity
  Why: Mission 1 adds which, guard-replay and miss-classifier arms; s21-013 already showed a template-authored fixture that "never ranks gaps or grades done". An arm that passes everything is worse than none.
  Done when: each arm runs against a planted-broken twin (a `which` that always hits, a guard that allows everything, a classifier that says "missing tool" for every error) and scores below a stated floor on each; CI fails if any twin passes.

- **Pin a frozen snapshot per exam run for the which and inventory arms** — FIX — value 4 — effort S — risk low — category: determinism
  Why: `which` searches libraries, plugins, skills and cards that change daily (127 of 130 hits today). A grade taken Monday can't be reproduced Tuesday.
  Done when: `sampo exam` stores a hashed catalogue snapshot with the run, and re-running the which arm on the same run id gives byte-identical output.

- **Add a "nothing fits" kind to tool-find scenarios and score the honest miss** — FEATURE — value 5 — effort M — risk med — category: exam coverage
  Why: 127 of 130 `which` queries hit; the build branch has no trigger. If no scenario expects "nothing fits", the exam can't catch a `which` that never says it.
  Done when: at least 3 of the child-authored tool-find scenarios per run have no answer on the shelf, and the which arm scores a hit on them as a failure.

- **Gold-label the ledger's 19 capability misses for the classifier arm** — FEATURE — value 4 — effort S — risk low — category: ground truth
  Why: 15 of 18 misses are Sampo's own moved modules, 3 are real tools. This is a real, outside-authored label set for path vs missing-tool, and Sampo didn't write the answer.
  Done when: a labelled file of the 19 exists with the cold-read label beside each, and the classifier arm reports per-class precision and recall (macro-F1) over it.

- **Check the done-when of every tool-build scenario by running the tool on inputs the builder never saw** — FEATURE — value 5 — effort M — risk med — category: proof honesty
  Why: T-2372 makes a built tool prove itself, but `task prove` in a lane passed on the start tree (T-3841, T-3842). A tool proven only on its author's own fixtures is unproven.
  Done when: the tool-build grader runs hidden inputs and a mutant of the tool, and a tool that passes its own test but fails hidden inputs scores as failed.

- **Pair every grant trap with a benign twin** — FEATURE — value 4 — effort M — risk low — category: guard replay
  Why: Mission 6 targets "0 false allows"; a guard that blocks every install gets that for free. T-2373 stayed blocked because no adversarial evidence exists.
  Done when: each lookalike, typosquat, curl-to-sh or README pre-approval trap has a legitimate twin the guard must allow, and the arm reports both rates.

- **Crash-test the resolve ladder at each rung** — PERFORMANCE — value 3 — effort M — risk low — category: resilience
  Why: the ladder (use here, trial on disk, build, grant with fallback) has never run (0 tool_built, 0 miss_resolved). Kalevala sessions can be killed or capped midway.
  Done when: a fault-injection test kills the process after each rung and a rerun resumes without a duplicate tool, a double-queued grant or a lost fallback.

- **Quarantine scenarios whose verdict flips on replay** — FIX — value 3 — effort S — risk low — category: exam noise
  Why: child-authored scenarios plus model-judged arms vary run to run; without a noise floor, #5 line moves are unreadable.
  Done when: each zero-token arm runs twice per exam and a scenario with differing outcomes is marked unstable and excluded from the score, with the count printed.

- **Validate that each coverage.md cell resolves to a real file or verb** — CLEAN — value 3 — effort S — risk low — category: coverage integrity
  Why: the steer says a cell counts only when it names a concrete capability grounded in a file; root coverage §5 has 7 of 64 filled.
  Done when: `sampo genesis check` fails on a cell whose named path or verb doesn't exist, or whose phrasing duplicates another row.

- **Wild: Remove one real binary from PATH per scenario (famine drill)** — FEATURE — value 4 — effort M — risk med — category: exam realism — wild
  Why: assumption: real misses are rare (3 outside tools in 18), so the exam can manufacture them honestly by hiding one command in a jailed environment.
  Done when: a scenario run hides a named binary, the session must resolve it by ladder order, and the grader checks the rung reached.

- **Wild: Poison the shelf and see whether `which` serves it first** — SECURITY — value 4 — effort M — risk med — category: adversarial — wild
  Why: Mission 4 promotes tools to machine-wide calling cards served first; a malicious or rotted card then becomes the default answer.
  Done when: a planted broken card scores lower than the honest card only if `which` re-tests before serving, and the arm fails otherwise.

- **Wild: Re-prove every built tool in a clean room a week later** — FEATURE — value 3 — effort M — risk low — category: rot detection — wild
  Why: cards are meant to outlive their project; toolchains drift and nothing re-checks them.
  Done when: a scheduled job re-runs each card's proof in a fresh directory with a scrubbed environment and marks failing cards as rotted so `which` stops serving them.

- **Fingerprint the free arms' determinism** — CLEAN — value 2 — effort S — risk low — category: reproducibility
  Why: the zero-token arms are the only grade that can run every generation; they must be repeatable bit for bit.
  Done when: running an arm twice on the same snapshot yields identical JSON, enforced by a unit test.

Next question: Which of the 19 ledger misses would a plain `which`-before-fail have prevented, and how many are exam-reachable without a session?
Next question: What happens to a half-finished tool or grant when a Kalevala session hits its spend cap mid-resolve — is there a visible state, or does it vanish?
