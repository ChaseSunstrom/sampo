# Brainstorm — lens: bold bets

- **Mine the escape ledger into a shared edge corpus** — FEATURE — value 5 — effort M — risk low — category: escapes
  Why: 3,301 round-2 findings are "edge", and about 208 of 307 WHY-NOT-CAUGHT lines say no test covered the case. Each escaped edge becomes a fixture that every later brief in the same class inherits, so the class is covered once, not per task.
  Done when: replaying the last 30 days of same-class briefs with the corpus attached cuts round-2 edge findings by at least 50%.

- **Generate property tests from each brief's invariants** — FEATURE — value 4 — effort M — risk med — category: test generation
  Why: assumption: briefs state invariants in prose, and the builder then writes only example tests. Property tests cover the input space the examples miss.
  Done when: a brief with one stated invariant yields a generated property test that fails on a seeded mutant and passes on the real change.

- **Skip paid reviews with a local reviewer model trained on past verdicts** — FEATURE — value 5 — effort M — risk med — category: review cost
  Why: 381 paid re-reviews ran all five lenses (USD 322.82), and most deltas are small. A local classifier over diff features, trained on the ledger's verdicts, can decide the easy cases and send only uncertain ones to Claude.
  Done when: on 200 held-out past reviews, at least 40% skip Claude and their false-pass rate is no worse than the paid lens's own.

- **Send non-urgent review and research calls through async batch pricing** — PERFORMANCE — value 4 — effort S — risk low — category: cost
  Why: assumption: the provider offers batch or async pricing below live pricing. Lanes already wait for verdicts, so latency costs little for review, scout and card-writing calls.
  Done when: a recorded review batch returns identical verdicts at a lower recorded USD than the live run.

- **Review a semantic diff, not the raw patch** — PERFORMANCE — value 4 — effort M — risk low — category: review input
  Why: Read outputs are 294.8M of subagent re-reads, and each review round re-reads whole diffs. A summary of changed symbols, signatures, call sites and behaviour deltas gives the reviewer the same signal in fewer tokens.
  Done when: review input tokens drop by at least 50% on a sampled set, and verdicts match the full-diff review on at least 95% of cases.

- **Generate the CHANGELOG entry from the brief and the landed diff** — CLEAN — value 3 — effort S — risk low — category: docs
  Why: docs/CHANGELOG is 2,964 round-2 findings, a mechanical class no builder should spend a review round on.
  Done when: every landed lane carries a generated changelog line, and no lane gets a docs or CHANGELOG finding for the next 20 landings.

- **Expose verify and land as an MCP server any agent can call** — FEATURE — value 4 — effort M — risk med — category: interop
  Why: harness parity is a standing rule, and Codex, Gemini CLI and opencode can then use Sampo's gates without the Sampo lead.
  Done when: a Codex session calls the `verify` tool on a fixture lane and gets the same verdict as the headless runner.

- **Publish the lane contract as a versioned spec with a conformance suite** — DX — value 3 — effort M — risk low — category: standards
  Why: any harness that passes the suite can produce lanes Sampo will land, which widens the "discipline layer" claim from a slogan into something testable.
  Done when: a second independent implementation passes the conformance suite and its lanes land through the same gates.

- **Wild: Break a review tie with a second vendor's model and the test run** — FEATURE — value 3 — effort M — risk med — category: review quality
  Why: wild. When two cold reviews disagree, a model from another vendor reads only the disputed lines, and the tests decide where it can. Disagreement becomes evidence, not a third round.
  Done when: on past disputed reviews, the tie-break's verdict matches the later escape record at least as often as the original majority did.

- **Wild: Run a weekly harness bake-off per task class and set the default by result** — PERFORMANCE — value 4 — effort M — risk med — category: routing
  Why: wild. Every class runs once each week on Sampo's lane path and on plain Claude Code, and the cheaper harness that holds first-pass quality becomes that class's default. The 3.75x-versus-plain gap then closes itself.
  Done when: the default flips for at least one class with a recorded per-lane USD drop and no fall in one-shot rate.

- **Wild: Open a certified-lane intake that outside agents can submit to** — FEATURE — value 2 — effort L — risk high — category: ecosystem
  Why: wild. An outside agent submits a brief and a patch, Sampo runs the gates and returns a signed certificate or a named refusal, and nothing lands without the owner's approval. This is outward-facing, so it stays off until the owner opts in.
  Done when: an external submission gets a certificate or a named refusal within one runner pass, with no trunk write before the owner approves.

Next question: What share of the 1,623 exception-outcome pilot reviews would a 1-bit "would this change verdict" model have skipped, and does that rate hold across the three most-used classes?
Next question: Which lanes reach trunk with no edge finding in round 2 even without a corpus, and does their brief share a footprint that the corpus could be keyed by?
