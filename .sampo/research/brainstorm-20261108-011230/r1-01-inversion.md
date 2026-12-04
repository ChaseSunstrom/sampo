# Brainstorm — lens: inversion

- **Negative-control gen-0** — FEATURE — value 4 — effort M — risk low — category: exam validity
  Why: Assumption: a coverage diff can pass a self-written gen-0 that is only superficially similar. The pack's exam needs a check that fails when the spec is wrong. Generate a gen-0 that inverts each MUST and NEVER, and confirm the exam fails on it. Any inverted spec that still passes shows the exam can't see that rule.
  Done when: for every MUST and NEVER in gen-0, an inverted copy makes at least one exam scenario fail, and the run log lists any rule with no failing scenario.

- **Reject MUSTs that can't fail** — FIX — value 5 — effort S — risk low — category: spec vacuity
  Why: Assumption: a self-written gen-0 can pass coverage with MUSTs like "be excellent" that no scenario can falsify. Require each MUST to name an observable that a scenario can make false, and reject the gen-0 otherwise.
  Done when: a gen-0 containing "be excellent" is rejected at write time with the line number, and a gen-0 whose every MUST maps to a scenario check is accepted.

- **Match coverage by behaviour, not heading** — FIX — value 4 — effort M — risk low — category: coverage diff
  Why: Assumption: the coverage diff matches sections by title, so renaming a section passes it. Match each MUST to the scenario or judge that enforces it, and treat a new heading with the same enforcement as covered.
  Done when: a self-written gen-0 that renames every section but keeps the same enforcement passes, and one that drops an enforced behaviour fails even if its headings are intact.

- **Pre-register the failure before each generation** — FEATURE — value 4 — effort S — risk low — category: falsifiability
  Why: Assumption: the tower judges a generation after the fact, so any result can be explained as success. Before a generation runs, write the exam result that would prove it was a mistake, and grade against that record.
  Done when: each generation's directory holds a pre-registered falsifier file dated before its first Mission, and the final grade cites it.

- **Trend the exam across generations, not per generation** — FEATURE — value 4 — effort S — risk low — category: regression detection
  Why: Assumption: a feature that loses a little coverage each generation can pass each per-generation keep rule, because selection compares against the parent only. Plot exam coverage over all generations and alarm on a slow decline.
  Done when: a synthetic series that loses 1 scenario per generation for 6 generations raises an alarm before generation 6 ends.

- **Fence genesis's writable paths** — SECURITY — value 5 — effort S — risk low — category: self-modification fence
  Why: Assumption: a self-written gen-0 or Seed could name the exam, grader, drift check, or answer-key paths as work targets. Deny writes to those paths from any Mission, and treat a Seed that names them as invalid.
  Done when: a Seed listing `research/genesis/exam.jsonl` or the drift-check module is rejected before any Mission starts, and a Mission attempting that write fails with a logged denial.

- **Scan missions for held-out scenario tokens** — SECURITY — value 4 — effort S — risk low — category: exam leakage
  Why: Assumption: held-out scenarios can leak into missions through shared phrasing, file names, or planted-defect wording. Before a Mission runs, search its text for tokens drawn from held-out scenarios and block any match.
  Done when: a Mission that contains a held-out scenario's planted-defect name is blocked with the matched token listed, and a Mission without one runs.

- **Ship a deliberately bad gen-0 once** — wild — FEATURE — value 3 — effort M — risk med — category: poisoned seed drill
  Why: Assumption: nothing tests that the tower catches a bad spec. Once per release, feed the feature a planted bad gen-0 that drops a NEVER, and check that the drift check and exam flag it before any Mission is built.
  Done when: the planted bad gen-0 is flagged by the drift check or the exam before any brief is written, and the flag is logged.

- **Publish one scenario per generation to measure overfit** — wild — PERFORMANCE — value 3 — effort M — risk med — category: overfit measurement
  Why: Assumption: held-out scenarios are never shown, so overfit is invisible. Release one held-out scenario to the training side each generation, then measure whether the tower improves on that scenario more than on its unseen peers.
  Done when: the released scenario's pass rate and the matched held-out peers' pass rate are both written to `exam.jsonl`, with the gap as a field.

- **Log genesis's own false refusals** — FEATURE — value 3 — effort S — risk low — category: reverse Goodhart
  Why: Assumption: the feature might refuse valid sweeping requests as "too big" or "nothing to do", and the exam never counts that. Record each refusal and grade it on a held-out set of requests that should have been accepted.
  Done when: `exam.jsonl` has a false-refusal rate, and a scenario that should have been accepted but was refused lowers the score.

- **Cap the Seed's novelty against gen-0's vocabulary** — CLEAN — value 3 — effort S — risk low — category: drift
  Why: Assumption: each Seed rewrites gen-0's goals in new words, so drift check passes while the meaning shifts. Compare each new Seed's key terms against gen-0's MUST and NEVER terms, and flag words that appear in the Seed but nowhere in gen-0.
  Done when: a Seed that replaces "never write to the exam" with "keep the grader tidy" is flagged for review.

- **Make the answer key's writer not the grader's reader** — SECURITY — value 4 — effort M — risk med — category: key custody
  Why: Assumption: the same process builds the answer keys and grades against them, so a bug or edit in the grader can change the key. Have one process write sealed keys and a separate process grade them, with no write access from the grader to the key files.
  Done when: a grader run that tries to open the key for writing is denied, and a key edit without the sealing step fails the grade.

- **Refuse self-written gen-0 that grows the scope it was asked for** — FIX — value 3 — effort S — risk low — category: scope creep
  Why: Assumption: a request for "make this great" can be turned into a gen-0 that quietly adds new capabilities to the tower. Count the added capabilities against the original request and require a justification for each.
  Done when: a gen-0 that adds two unrequested capabilities without justification is rejected, and one whose additions cite the request is accepted.

Next question: After three self-written generations, does the held-out third still resemble the original generator's distribution, or does the feature's own scenario writer slowly bias which scenarios count as held out?

Next question: Which files in the exam, grader, and drift paths can an unattended session still write today, and has any of them been tested as a route to loosen the gates?
