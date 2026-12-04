# Brainstorm — lens: deepen: privacy

- **Build a privacy ledger that unifies egress, words-travel and sink map** — FEATURE — value 5 — effort L — risk med — category: privacy
  Why: the pack lists `sampo egress`, "label where the user's own words travel" and the "privacy sink map" as three separate ideas. Assumption: they share one data source (every place a byte leaves a process or lands in a file).
  Done when: `sampo privacy` prints one table of sinks (network host, file path, child model, notification, public repo), each with data class, trigger and setting, and a canary string planted in a session shows up in exactly the rows the table predicts.

- **Run a canary on every release gate** — SECURITY — value 5 — effort M — risk low — category: privacy
  Why: the map shows gates such as `fm doctor` and roundtrip e2e. Assumption: a leak is caught only if it is tested for. A unique token goes into a fake steer, task, memory and transcript, then the gate greps everything bound for GitHub, the site, artifacts, logs and child prompts.
  Done when: a deliberately added leak path (a test patch that writes the canary to `site/genesis` data) turns the gate red and names the file.

- **Classify every steer and memory by exposure at write time** — FEATURE — value 4 — effort M — risk med — category: privacy
  Why: the standing rules are quoted verbatim in the pack, and the user's own words feed the digest, cold reads and the public site (`site/genesis`). Assumption: some of those words are personal (email, paths, names) and others are fine to publish. Each record gets `private | project | public`, and publishers read only `public`.
  Done when: a steer containing `casunstrom@gmail.com` is stored as private and absent from the next `fm genesis live` output, with a test.

- **Gate the "work in progress is published" rule with a redaction pass** — SECURITY — value 5 — effort M — risk med — category: privacy
  Why: the steer "work in progress is published, not held" plus artifacts and a live page server create a constant outbound stream. A scrubber (secrets, home paths, emails, tokens, hostnames) with an allowlist runs before any artifact or push, and records what it removed.
  Done when: publishing a report containing `~/...` and an API-key-shaped string yields a version with both replaced and a receipt listing the counts.

- **Make `sampo forget` cascade through derived data** — FEATURE — value 4 — effort L — risk high — category: privacy
  Why: this extends the "forget with a receipt" idea. A user's words get copied into lessons, drafted skills, tower files, research notes (2836 files), the archive and cold-read prompts. Forget needs a provenance graph (which derived item cites which source) so it can delete, or flag for rewrite, every descendant.
  Done when: forgetting a topic removes or marks every derived item that cites it, and a second scan finds zero hits in the working tree and history except those explicitly kept as tower history, with the exception listed.

- **Tag every child prompt with a data-class manifest** — SECURITY — value 4 — effort M — risk low — category: privacy
  Why: Sampo spawns many headless sessions (Kalevala steps, brainstormers, cold reads, Haiku and Sonnet judges). Assumption: each prompt can include more than its role needs, such as the steer list. A manifest lists which classes went into which child, and a policy caps classes per role (a tool-less brainstormer never gets raw transcripts).
  Done when: a brainstorm child's recorded manifest contains no `transcript` class, and a test fails if a builder adds one.

- **Add a local-only mode that fails closed** — FEATURE — value 5 — effort L — risk med — category: privacy
  Why: the Sampo Smith runs on any model, and the standing rule says Sampo is not tied to Claude. One switch routes all child work to a local engine (assumption: ollama or llama.cpp), disables auto-update fetches, push and notifications, and refuses anything else rather than falling back quietly.
  Done when: with the mode on and the network namespace empty, `sampo task` and `sampo next` complete a toy task, and any attempted socket opens as a logged refusal.

- **Wild: Encrypt the state at rest with a key held in the OS keyring, so a stolen laptop or backup leaks nothing readable** — SECURITY — value 4 — effort L — risk high — category: privacy — wild
  Why: assumption: `~/.claude/sampo`, lanes and research hold the user's words in clear text and get swept into home backups. Per-directory sealing with transparent open at session start, plus a "locked" state when the keyring is absent.
  Done when: copying the state dir to another machine yields only ciphertext, and a session on the original machine reads and writes it normally.

- **Wild: Differential-privacy "share my lessons" export for other Sampo users** — FEATURE — value 3 — effort L — risk high — category: privacy — wild
  Why: lessons and the held-rate scorecard (T-0867) would be more valuable pooled. Export strips and generalizes each lesson (a rule plus a failure class, never a path or a quote), with k-anonymity across users before any lesson leaves, and the exact payload is shown first.
  Done when: an export of 50 real lessons shows a diff view of what was dropped, and a re-identification test (search each exported line against the source corpus) finds no verbatim 8-gram.

- **Wild: A "paranoid replay" that re-runs a day with a hostile network observer** — SECURITY — value 3 — effort M — risk low — category: privacy — wild
  Why: it combines the canary and the egress list. It replays a recorded session under a recording proxy, then reports, in plain language, what a network observer could have learned (hosts, sizes, timing, any content), ranked, before the user ships Sampo to others.
  Done when: the report for a fixture session lists every contacted host and flags the one deliberately planted unexpected host.

- **Make notifications and the live page redact by device trust** — FEATURE — value 3 — effort M — risk low — category: privacy
  Why: this goes beyond "lock-screen-safe". The live page server and notifications reach phones and shared screens. Assumption: three trust levels (this terminal, a paired device, a link). Task titles show only to the first, a count only to the second, and nothing sensitive to links, which expire.
  Done when: the same task renders with its title at level one and as "1 task needs you" at level two, with a test per level.

- **Scrub drafted skills and shareable fixtures through one shared sanitizer** — CLEAN — value 4 — effort M — risk low — category: privacy
  Why: `sampo repeats` drafting skills from history (T-3859) and synthesized fixtures from real sessions need the same scrub (secrets, home paths, names, usernames). One module serves both so a fix applies to both.
  Done when: both paths import the same sanitizer, and a corpus of 20 planted identifiers is removed from each output.

- **Lock down file modes and add `doctor` checks that cannot be loosened by the tower** — SECURITY — value 4 — effort S — risk low — category: privacy
  Why: the earlier question asks which files the tower can write that change behavior. A doctor check, held by a standing rule (`fm decide --check`), asserts 0600/0700 on state, and the check lives outside the tower's writable set.
  Done when: `chmod 644` on a state file turns `fm doctor` red naming the file, and the tower's write allowlist excludes the check itself.

Next question: Which of the user's words are meant to be public (the site shows steers verbatim) and which only reached Sampo by accident, and who decides, per item?
Next question: What does Sampo already send to Anthropic, GitHub or any service per session (prompts, transcripts, artifacts), measured rather than assumed, so a privacy ledger starts from fact?
