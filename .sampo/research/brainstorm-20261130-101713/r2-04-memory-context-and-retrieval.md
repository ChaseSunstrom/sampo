# Brainstorm — lens: memory, context and retrieval

- **Invalidate stale memory when the code it describes changes** — FIX — value 5 — effort M — risk low — category: reliability
  Why: lessons, findings-in-brief and accepted-diff exemplars are all proposed above, but nothing ties a memory to the code it describes. A lesson about a function that has since been rewritten will mislead a 27B model more than it misleads a frontier model. Assumption: recall today has no file or symbol anchors.
  Done when: each lesson and card stores the hashes of the files and symbols it cites. A land that changes them marks the item stale. Recall excludes stale items, and a test proves it.

- **Log which retrieved items each lane actually used** — FEATURE — value 5 — effort S — risk low — category: observability
  Why: there are many retrieval ideas but no way to tell which ones help. Record each recalled item against whether the builder read, cited or edited near it, and against the lane's first-pass outcome. Recall items that are never used should be pruned.
  Done when: `sampo recall stats` prints use-rate and first-pass lift for each memory source over the last 7 days.

- **Ablate context items against outcomes to learn a context policy** — FEATURE — value 4 — effort M — risk med — category: selection
  Why: the ledger holds the corpus. Shadow lanes on the LAN box can drop one memory source per run at no Claude cost and measure whether parity falls.
  Done when: a report ranks memory sources by measured first-pass contribution, and the brief builder orders and trims by that ranking.

- **Persist the 27B's prefilled KV state to disk, keyed by commit and card hash** — PERFORMANCE — value 5 — effort M — risk med — category: local inference
  Why: a cold call takes 168–235 s. The existing "keep warm" ideas don't survive restarts or repo switches. The llama.cpp-style slot save and restore would reload a prefilled system, card and repo-map prefix in seconds. Assumption: the inference server on the LAN box supports slot save.
  Done when: the median cold first call on the LAN box is under 20 s across a server restart.

- **Build an incremental symbol and call graph at land time** — FEATURE — value 5 — effort M — risk low — category: retrieval
  Why: context grows from 3k to 40k tokens per lane because builders read whole files. Rebuilding a tree-sitter graph off the critical path after each land lets briefs and act turns request "callers of X" slices of about 1k tokens. This is a cheap precursor to the deferred LSP task T-0788.
  Done when: a shadow-lane run on the 27B shows peak context down by 30% or more, with no drop in parity.

- **Retrieve "why it is this way" history for every touched function** — FEATURE — value 4 — effort S — risk low — category: retrieval
  Why: review rounds often undo intentional choices (assumption, based on the changes-round p90 of 9). For the touched lines, the brief would carry the last 3 task briefs and commit messages from blame, as a Chesterton's-fence record.
  Done when: the brief shows a "history" block, and its tokens are logged in the per-source use-rate stats above.

- **Record a per-file test-impact map** — PERFORMANCE — value 4 — effort S — risk low — category: verification
  Why: there is no full suite per train, yet builders still guess which tests to run. The ledger already records which tests went red after edits to which files.
  Done when: the builder is given a ranked targeted-test command, and the median verify time per act turn drops in a measured lane sample.

- **Share a live blackboard across parallel lanes** — FEATURE — value 4 — effort M — risk med — category: agents
  Why: parallel lanes rediscover the same environment quirks, flaky tests and API facts. One lane would append a dated, short, hashed fact, and the next lane's recall would pick it up.
  Done when: two concurrent test lanes both hit a planted quirk, and the second spends fewer turns on it (shown in a turn log).

- **Embed and index memory on the LAN box only** — SECURITY — value 4 — effort S — risk low — category: privacy
  Why: privacy is thin in the pack. Retrieval should use a small local embedding model, secrets should be redacted before indexing, and there should be no remote embedding API.
  Done when: a test fails if any memory or recall code path opens a non-LAN socket, and planted secrets never appear in the index.

- **Compile per-directory convention cards from recurring review findings** — FEATURE — value 4 — effort M — risk low — category: memory
  Why: this goes past feeding raw findings into the brief. Findings that recur three or more times get distilled into a card of 10 lines or fewer per directory (invariants, naming, error style), which a small model follows better than a list of findings. It also ties into T-0365.
  Done when: the card exists for the top 5 directories by findings, and that finding class recurs less often over the next 2 weeks.

- **Prefetch the reads a lane will predictably need** — PERFORMANCE — value 3 — effort M — risk med — category: context
  Why: there are 19,273 lead turns that start from a tool result. Ledger trajectories show common read sequences (for example, a brief that touches X always reads Y next). The likely next file excerpt would be injected alongside the current result.
  Done when: turns per lane fall in a replay, and prefetched content stays within the context budget.

- **Show a memory browser in the web UI** — FEATURE — value 4 — effort M — risk low — category: ui (wild)
  Why: there is no surface for what Sampo knows. Each memory would show its provenance, staleness, use-rate and lift, with forget and pin buttons. The user can then trust the memory, correct it, and show it to others.
  Done when: the page lists memories with live stats, and "forget" removes the item from the next recall, verified in the browser.

- **Run a nightly memory exam on the 27B** — FEATURE — value 4 — effort M — risk med — category: memory (wild)
  Why: overnight, the 27B writes questions about the repo answerable only from memory ("which helper must wrap env reads?") from landed diffs. It answers them with and without recall, then merges duplicate lessons and rewrites any that fail. This is memory that tests itself, not LoRA training.
  Done when: a nightly score is logged, and the duplicate-lesson count falls week over week.

- **Give each lane a successor letter** — FEATURE — value 3 — effort S — risk low — category: continuity (wild)
  Why: the 381 builders that never returned left no message. At about 80% of its turn limit, a builder writes a 200-token "dear next builder" note covering where it is, what it tried and what is next. This is cheaper than a full checkpoint and is readable by people too.
  Done when: resumed lanes with a letter finish in fewer turns than resumed lanes without one, in a sample.

- **Fold the dreaming into the context: let the 27B annotate code overnight** — FEATURE — value 3 — effort L — risk med — category: retrieval (wild)
  Why: on idle nights, the LAN box writes one-line purpose and invariant summaries per symbol, hashed to the code. Daytime retrieval then serves the summaries instead of whole bodies, which makes the repo map semantic.
  Done when: the summary index covers 80% of symbols, and stale summaries are detected through the hash anchors.

Answer to the open question on repeat reads (19,273 lead turns): through this lens the count can't be known from the pack. The read-use logging idea above, together with an output hash on each read, gives the number within a day.

Next question: How often did a lane fail because recalled memory was wrong or stale, as opposed to missing? Does any review finding cite a lesson the builder followed?
Next question: What is the LAN box's VRAM and server stack? That decides whether a KV snapshot, a semantic index and LoRA can coexist without evicting each other.
