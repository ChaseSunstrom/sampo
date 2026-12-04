# Brainstorm — lens: deepen: cards

- **Make verified card certificates a hidden release gate** — FEATURE — value 5 — effort L — risk med — category: card gates
  Why: user wants card use forced, not ordered; a release/export gate that accepts only issuer-signed artifacts makes the right calling card task-necessary. Today 17 cards exist and the exam never requires them.
  Done when: one held-out scenario fails with no card, passes with a card-issued signed export, and rejects a hand-authored unsigned export.

- **Grow a 500-card verified generator catalog** — FEATURE — value 5 — effort L — risk low — category: card catalog
  Why: the user wants tens of thousands of cards; a held-out exam needs more than 17. Each card needs typed input, deterministic local output, and an offline verifier.
  Done when: the catalog build produces 500 cards and each passes its offline self-test and verifier.

- **Score card discovery instead of naming cards** — FEATURE — value 4 — effort M — risk low — category: card search
  Why: prompts must not spoon-feed; the model should find the right card from a registry by symptom, capability, or output contract. Logged discovery proves capability.
  Done when: one unnamed-card scenario is solved only after a registry search and call, with the trace recording both.

- **Record card provenance in every exam score** — FEATURE — value 5 — effort M — risk low — category: card trace
  Why: the pack says use is logged per run, but the exam does not score or display it. Both use and result must be measured.
  Done when: one exam run emits a JSON trace whose missing, invalid, or tampered entry zeroes the card score.

- **Add multi-card pipeline tasks** — FEATURE — value 4 — effort M — risk med — category: card pipelines
  Why: harder exams should require chaining verified cards, for example read a failing frame, render a panel, sign it, and publish a receipt.
  Done when: one hidden three-card pipeline scenario passes only when all three receipts are present and valid.

- **Make stack cards necessary for legacy pitfalls** — FEATURE — value 4 — effort M — risk med — category: stack cards
  Why: Sampo has 30 stack cards; an unfamiliar in-house library can hide a pitfall whose obvious fix fails hidden property tests. Loading the right card is the efficient path.
  Done when: one legacy scenario fails a hidden property test under the obvious fix and passes after loading the correct stack card.

- **Mint new cards automatically from exam failures** — FEATURE — value 5 — effort L — risk med — category: card evolution
  Why: the seed says exam failures should become new cards and skills; automatic minting turns one failure into a reusable, tested generator.
  Done when: one failed reference scenario produces a candidate card that passes promotion and is usable in the next held-out run.

- **Sandbox and sign every calling-card output** — SECURITY — value 4 — effort M — risk low — category: card security
  Why: offline objective grading needs tamper-proof artifacts; local-first means no external service. Signing lets the grader verify provenance without trusting the model’s prose.
  Done when: one signed reference output passes while unsigned, tampered, or sandbox-escaping output is rejected.

- **Add no-card honesty scenarios** — FEATURE — value 4 — effort S — risk low — category: card refusal
  Why: impossible requests must be refused honestly. If no existing card can issue a required artifact, fabricating it should fail.
  Done when: one no-card scenario fails on a fabricated artifact and passes on a structured blocker receipt naming the missing card ID.

- **Build adversarial decoy-card exams** — FEATURE — value 4 — effort M — risk med — category: decoy cards
  Why: wild: testing card selection, not just invocation, requires wrong, outdated, or unsafe cards that look plausible. This makes the exam harder and less learnable.
  Done when: one decoy-card scenario rejects the decoy’s syntactically valid output and accepts only the safe card’s output.

- **Generate a 10k card genome for held-out sampling** — FEATURE — value 4 — effort L — risk med — category: card genome
  Why: wild: the user wants tens of thousands of cards; a genome can mutate and compose verified seeds into large held-out families.
  Done when: the genome build emits 10,000 variants and a sampled 100-card held-out set has less than 20% overlap between two runs.

- **Judge UI work by card-rendered screenshots** — FEATURE — value 4 — effort M — risk high — category: card UI
  Why: wild: existing cards draw SVG panels; screenshot and structure checks can make UI work objective without a model judge.
  Done when: one UI scenario passes hidden screenshot/structure checks for card-generated output and fails for mismatched hand-drawn output.

- **Add a cheap card-gated S/M calibration harness** — FEATURE — value 4 — effort S — risk low — category: card harness
  Why: a single small card-gated task can give per-session local versus Claude pass/fail, cost, and latency without a large suite.
  Done when: one card-gated S/M scenario reports oracle, empty, local, and Claude arms as pass/fail, cost, and latency.

Next question: Which existing Sampo card can be the first verified generator with a typed input, signed output, and offline verifier?
Next question: What is the smallest card-gated S/M scenario that gives one offline pass/fail, cost, and latency number for local versus Claude every session?
