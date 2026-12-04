# Brainstorm — lens: sci-fi: 2030 lean harness

- **Checkpoint before every irreversible command, with `sampo rewind`** — SECURITY — value 5 — effort M — risk med — category: guard
  Why: assumption: the Ward only filters beforehand, so in bypass mode anything it misses is permanent. Host checkpoints cover file edits, not Bash side effects. A reflink or git-ref snapshot taken only for risky-class commands costs near zero on btrfs/xfs and is skipped elsewhere.
  Done when: a test deletes a tree through a command the Ward allowed, and `sampo rewind` restores it byte-identical in under 2 s.

- **Cap irreversible actions per unattended session** — SECURITY — value 4 — effort M — risk low — category: guard
  Why: the standing rule says the drive never stops for budget, but nothing bounds how many irreversible acts a night session performs. Classify commands by reversibility. After N irreversible ones, park only that lane and file one inbox item, and keep the other work going.
  Done when: a fixture lane issuing N+1 irreversible commands is parked, other lanes keep running, and the inbox has exactly one item.

- **Run the Ward under a separate uid behind a socket** — SECURITY — value 4 — effort L — risk med — category: guard
  Why: assumption: a bypass-mode agent runs as the user, so it can edit the Ward's code and state. A thin hook client plus a daemon owned by another uid (a systemd user unit with a different `DynamicUser`) removes that path. The thin client is also faster than today's Python hook.
  Done when: a test running as the session uid cannot write the Ward's rules or modules, and a Ward-down socket makes the hook fail closed.

- **Wire hooks per project from the detected stack** — PERFORMANCE — value 3 — effort S — risk low — category: hooks
  Why: the cards (cargo, rust, python) already identify the stack, but hooks spawn for every project. A Rust repo does not need the Python-test hooks, and every spawn saved is a lean win. The Ward is never dropped.
  Done when: `bench_hooks.py` shows fewer spawns per turn in a Rust-only fixture, and a guard-parity test passes unchanged.

- **Audit neighbouring plugins' hook and context cost** — FEATURE — value 3 — effort S — risk low — category: lean
  Why: the lean ratchet only counts Sampo's own bytes. Other installed plugins add hooks and injections that raise the same turn cost and that the user will blame on Sampo.
  Done when: `sampo doctor` lists each installed plugin's hook count and resident bytes, with Sampo's share as a percentage.

- **Scrub and expire old transcripts at rest** — SECURITY — value 3 — effort M — risk med — category: privacy
  Why: assumption: tool results in `~/.claude` transcripts keep secrets forever and bloat resumes. Redacting tokens and truncating huge results after N days shrinks both. Resume-with-summary stays unchanged.
  Done when: a fixture transcript with a planted token has the token redacted after the expiry, and resume still loads.

- **Share signed Ward policy bundles across a team's machines** — FEATURE — value 3 — effort L — risk med — category: security
  Why: assumption: the Ward only learns rules locally, so a refusal one user hit stays invisible to a colleague. A reviewed, signed rule bundle merges in as tighten-only and is verified by `sampo update`.
  Done when: a bundle with a bad signature is refused, and a valid one adds a rule that only tightens.

- **Label a refusal with one key at the block itself** — FEATURE — value 4 — effort S — risk low — category: user value
  Why: false refusals are the cost a user feels first. Today the tower must guess later whether a refusal was right. One key, "right" or "wrong", at the moment it happens feeds the replay corpus with real ground truth.
  Done when: a labelled refusal appears in the corpus within one tick and shows up in the false-refusal rate.

- **Wild: a panic word that freezes everything** — FEATURE — value 4 — effort M — risk low — category: user value
  Why: wild. The user is in bypass mode with lanes running overnight and wants one reflex. A single word, from chat or the phone surface, pauses the drive and lanes, revokes open grants, snapshots state, and prints what was running.
  Done when: a fixture session containing the word halts all lanes within 2 s and writes a report listing them.

- **Wild: run each risky command in a mirror clone first** — SECURITY — value 4 — effort L — risk med — category: guard
  Why: wild. Instead of predicting a command's effect, actually run it in a disposable clone of the lane. The real tree gets it only if the clone's gates stay healthy. Limit it to risky classes so the cost stays small.
  Done when: a command that breaks the clone's tests is never applied to the real tree, and a benign command takes under 3× its normal time.

- **Wild: a one-glyph hook weather in the statusline** — FEATURE — value 2 — effort S — risk low — category: delight
  Why: wild. A glyph predicts from load, cache age and queue depth whether the next turn will be quick. When it says slow, Sampo defers non-guard work. It is a visible promise that Sampo stays out of the way.
  Done when: under a loaded-box fixture the glyph flips, non-guard hooks defer, and the Ward still runs.

Next question: what share of the user's waiting time comes from Sampo versus the host and the network, measured on real traffic rather than the bench?
Next question: which refusals did the user override by hand in bypass mode, and did anything bad follow?
