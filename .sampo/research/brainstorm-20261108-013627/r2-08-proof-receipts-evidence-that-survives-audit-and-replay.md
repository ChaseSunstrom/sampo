# Brainstorm — lens: proof receipts: evidence that survives audit and replay

- **Replay any receipt in a clean checkout and classify the drift** — FEATURE — value 5 — effort M — risk low — category: replay
  Why: the pack's ideas cover receipt formats, hermetic bundles and standalone verification. None says what a replay returns when it disagrees. Assumption: receipts record tree hash, command, and toolchain versions.
  Done when: `sampo receipt replay R-…` re-runs the command at the recorded tree and prints exactly one of reproduced / output-drifted / env-drifted (naming the tool whose version changed) / irreproducible. A fixture covers each case.

- **Mint receipts only in a runner the session cannot write to** — SECURITY — value 5 — effort M — risk med — category: integrity
  Why: "commands it really ran" is the product's promise. Assumption: a session can currently write a receipt file itself. The runner executes the proof, hashes stdout and exit code, and appends the receipt. The session gets a read-only handle.
  Done when: a test session that writes a forged receipt file is rejected at close. Only runner-minted receipts count.

- **Cross-check every receipt against the session transcript** — SECURITY — value 4 — effort M — risk low — category: audit
  Why: a receipt can be genuine yet cited for the wrong thing. At close, `sampo audit` matches each cited receipt to a command and exit code in the Claude Code transcript (or Codex/Gemini log).
  Done when: a close citing a receipt whose command is absent from, or differs in the transcript from, the task's session log fails with the quoted mismatch.

- **Show a verified proof dossier inside `sampo update`** — FEATURE — value 4 — effort M — risk low — category: update trust
  Why: T-3874 adds auto-update and "what changed for you" ideas exist, but nothing lets an update prove itself. The release ships a bundle of receipts for the tasks it contains. `sampo update --check` verifies hashes locally and prints "N claims proven, M attested, K unproven".
  Done when: tampering with one receipt in a release bundle makes `sampo update --check` refuse and name the receipt.

- **Record human attestation as its own receipt kind** — FEATURE — value 4 — effort M — risk low — category: unprovable, phone
  Why: the request says unprovable things must be labelled unproven. The honest upgrade path is "a person looked". From the phone card or terminal, a tap records what the user was shown (card text hash, screenshot hash) and who said fine. It is labelled `attested`, never `proven`.
  Done when: a UI-only claim closes as `attested` with the shown-artifact hash. The rollup counts it separately from proven.

- **Require sub-agent returns to be receipt envelopes** — FEATURE — value 4 — effort M — risk med — category: agents
  Why: lanes and sub-agents return prose summaries that the orchestrator trusts. "No receipt, no credit": a return is `{claim, receipt ids, residue}`, and prose-only claims are recorded as hearsay.
  Done when: an orchestrator run where a lane claims "tests pass" without a receipt records the claim as hearsay and does not count it toward close.

- **Diff the proof set between two releases** — FEATURE — value 4 — effort S — risk low — category: anti-loosening
  Why: standing rules forbid the tower loosening its own gates. A diff of which proofs, tests and done-when checks exist in v(n) vs v(n-1) makes silent deletion or weakening visible, with an author and reason for each removal.
  Done when: removing a done-when command in a lane makes `sampo receipt proofset-diff` list it as "vanished", and the ship gate requires a recorded reason.

- **Anchor a monthly Merkle root of all receipts in a git tag** — SECURITY — value 3 — effort S — risk low — category: tamper evidence
  Why: the repo holds ~2,400 tasks and thousands of research files. Receipts need to be prunable without losing the ability to show they existed. The tag ships with `sampo ship`.
  Done when: editing an archived receipt breaks `sampo receipt verify --root <tag>`, and a pruned receipt can be shown to have been in the root via its inclusion path.

- **Wrap any command in a receipt for the user's own work** — FEATURE — value 4 — effort S — risk low — category: developer experience
  Why: receipts exist only inside tasks. `sampo run --receipt -- <cmd>` produces the same artifact for hand work and offers a one-line footer for PR descriptions.
  Done when: running it outside any task writes a verifiable receipt, and `--footer` prints a line a stranger can check with `sampo receipt verify`.

- **Link receipts into a dependency graph with cascading staleness** — FEATURE — value 3 — effort M — risk med — category: audit
  Why: a close cites sub-receipts, and earlier ideas fade a receipt when its own files change. They don't propagate. When a base receipt goes stale or is refuted, every claim that cited it is marked "stale via R-…".
  Done when: invalidating a leaf receipt changes the status of a close that cited it, and `sampo receipt why-stale` prints the chain.

- **Tier receipt retention by audit value** — PERFORMANCE — value 3 — effort M — risk low — category: storage
  Why: the map shows 9,243 files, mostly research and task state. Keep full evidence for ship-relevant and unproven-labelled closes. Collapse the rest to digest plus Merkle path after N days, with the policy in one file.
  Done when: a size test shows the receipt directory falls after a prune, and replaying a collapsed receipt says "evidence pruned, digest verified" rather than failing.

- **Wild: have the JARVIS box notarize receipts independently** — FEATURE — value 4 — effort M — risk med — category: second witness
  Why: the user runs a second machine. It pulls a receipt, replays it in its own environment, and countersigns "reproduced on a different host" or reports the drift. Assumption: the box keeps its own signing key outside Sampo's reach.
  Done when: a receipt carries a second-host countersignature, and a deliberately machine-specific proof shows as "single-host" on the rollup.

- **Wild: store terminal casts as receipts and play them on the Board** — FEATURE — value 3 — effort M — risk low — category: delight
  Why: a text log makes a poor demo of a proof. A timed cast of the red run, the change, and the green run is something the user can show others. Assumption: casts are redacted before storage.
  Done when: the Board plays a task's red and green cast, and a hash check ties the cast to the receipt.

- **Wild: carbon-date every receipt by how long it stays replayable** — FEATURE — value 3 — effort S — risk low — category: replay health
  Why: replays fail as toolchains drift. A nightly sample replays old receipts and plots a half-life of replayability per proof kind. Kinds that die fast (network, UI) are flagged for tighter pinning or an `attested` downgrade.
  Done when: the scorecard shows a replay half-life per proof kind from at least 30 sampled replays.

Next question: which of today's receipts could a session have forged or edited after the fact, and has anyone tried it?
Next question: when the user disputes a "proven" close, what do they open first, and does a receipt answer them in under a minute?
