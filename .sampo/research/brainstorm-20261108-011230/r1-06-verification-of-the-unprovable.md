# Brainstorm — lens: verification of the unprovable

- **Pre-register the expected observable before the change** — FEATURE — value 5 — effort M — risk low — category: proof honesty
  Why: assumption: features, UI and docs get "proven" after the fact, with a test written to match whatever the code already does. Sealing a predicted observable by hash before the first commit makes a later pass mean something.
  Done when: a feature task cannot close without a predicted-observable file whose hash predates its first commit, and a fixture with a prediction written after the code is rejected.

- **Ship every verdict as two halves: checkable facts and judged meaning** — FEATURE — value 5 — effort S — risk low — category: verdict format
  Why: assumption: a schema-valid, well-formed answer gets read as a correct one. Splitting each verdict into a fact block (types, links, hashes, counts) and a judgement block (meaning, fit to the ask) stops the first from vouching for the second.
  Done when: every model-backed verb emits both blocks, and a fixture with a valid-looking but wrong answer shows its meaning line as unproven.

- **Restore-and-diff backups instead of checking they exist** — FIX — value 4 — effort S — risk low — category: ops proof
  Why: assumption: the pack covers undo rehearsal and infra twins but not restoring the state a bad night would need (the sqlite store, the ledger). Existence checks pass on corrupt archives.
  Done when: a nightly job restores the newest backup into a scratch directory and matches per-table checksums against live state at the backup's timestamp, and a corrupted-archive fixture turns it red.

- **Prove that alerts reach a human with a fake incident end to end** — FEATURE — value 4 — effort M — risk low — category: ops observability
  Why: the pack has dead-man switches and a page on guard death, but no check that a page is delivered. Assumption: notifiers fail silently, so a configured alert proves nothing.
  Done when: a scheduled synthetic incident arrives at a test receiver within its stated latency, and a notifier with its credentials removed makes the check red.

- **Prove motion from a frame timeline, not a screenshot** — FEATURE — value 3 — effort M — risk low — category: ui motion
  Why: assumption: `fm shot` captures states, so it cannot show easing, dropped frames or whether a transition runs at all. Motion is one of the unprovable surfaces in the lens.
  Done when: a recorded frame timeline for one state change matches the declared easing curve within tolerance and drops no frame under a 4x CPU throttle, and a fixture with a snapping transition fails.

- **Hash-anchor doc citations so they break when the cited code changes** — FIX — value 4 — effort S — risk low — category: docs drift
  Why: the pack lists docs drift as a planted defect class. Assumption: a doc that cites `file:line` keeps reading as true after the code under it changes.
  Done when: editing a cited function body marks its doc claim stale, while an unrelated edit elsewhere in the same file leaves it green.

- **Prove performance with instruction counts, not wall time** — PERFORMANCE — value 4 — effort M — risk low — category: performance proof
  Why: assumption: the pack gates on CPU-seconds, which still moves with host load. A hardware instruction count on a fixed input is stable across runs. Where counters are unavailable, the result is labelled unproven rather than guessed.
  Done when: the count for a fixed benchmark is identical across three runs under synthetic load, and a deliberate 20% slowdown moves it past the threshold.

- **Model-check UI state graphs for dead ends** — FEATURE — value 3 — effort L — risk low — category: ui correctness
  Why: fuzzing states exists, but nothing checks that every declared state has a way out and back. Assumption: the components declare their states, or a static read can extract them.
  Done when: a planted dead-end state fails the check, and a clean fixture with the same states passes.

- Wild: **Replay the user's own clicks and keystrokes against the new build** — FEATURE — value 4 — effort L — risk med — category: does-what-was-meant
  Why: assumption: "does it do what the user meant" is best answered by the user's real input, not a synthetic one. Any recorded click that now lands on a different control is a concrete failure. This needs explicit opt-in, local-only storage, and redaction of typed text.
  Done when: a recorded session replayed on the new build reports every click whose target changed, and a build that moves one button fails with that button named.

- Wild: **Prove the feature in a minimal world built from its spec alone** — FEATURE — value 4 — effort M — risk low — category: proof by shrinking
  Why: assumption: the full repo hides which parts a claim actually depends on. A one-file world generated from the spec shows the smallest set of facts the claim needs, and whatever fails there marks the true edge.
  Done when: a generated minimal repo runs the claim's checks, and deleting one file the claim is supposed to need turns the claim red.

- Wild: **Ask the user to name one observable as proof, once per capability class** — FEATURE — value 3 — effort S — risk low — category: intent proof
  Why: assumption: the user knows what would convince them better than any detector. One question per class ("what would you look at to believe this?"), answered once, becomes a standing check that the agent cannot relabel.
  Done when: an answer stored for a class is attached to every later close in that class, and a close without a check matching it shows as unproven.

- Wild: **Keep an unprovable shelf the user can open and sign off item by item** — FEATURE — value 3 — effort M — risk low — category: honest labelling
  Why: assumption: unproven items are most useful when someone decides whether to accept the risk. A shelf with one-key accept or reject, and an expiry on each acceptance, keeps the label from becoming wallpaper.
  Done when: each unproven item on the shelf has an accept or reject record with a date, and an accepted item that lapses returns to the shelf.

Next question: Which of the claims marked "proven" in the pack were checked only by the same model that wrote the code, and how many of those verdicts flip when a second author writes the check?
