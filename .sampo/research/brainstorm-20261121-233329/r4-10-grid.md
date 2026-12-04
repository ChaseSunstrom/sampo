# Brainstorm — lens: grid

Surfaces: terminal CLI, Claude Code session (hooks, MCP, briefs), `sampo code` smith, lanes and the unattended drive, the live Board, and other harnesses. Actors: the user, a Claude agent, a local model, an unattended run. Failure modes: missing, wrong, slow, unsafe, unclear. Each idea names its cell. The pack's own cards-per-area asks are already well covered, so these go at cells the earlier ideas skipped.

- **Add a batch map mode to `card call`** — FEATURE — value 4 — effort M — risk low — category: cards
  Cell: Claude session × slow.
  Why: "Outline" and "callers" style cards are one-file calls, so answering a question over 30 files costs 30 turns. Assumption: `callcards.py` runs one scope per call today.
  Done when: `sampo card call py-outline --over 'plugin/lib/**/*.py'` returns one merged typed result, and a test shows 1 call replacing N.

- **Put brand-new cards on probation in unattended runs** — SECURITY — value 4 — effort M — risk low — category: safety
  Cell: unattended run × unsafe.
  Why: 53 requests came from a local writer, and a card passes admission on tests the same author wrote. A weak checker can still apply bytes unattended.
  Done when: a card with fewer than 3 clean real calls only produces a diff for the lane reviewer under `--unattended`, and a test shows apply is blocked until the third clean call.

- **Require an Origin check and per-session token on the Board's run-a-card endpoint** — SECURITY — value 4 — effort S — risk low — category: web UI
  Cell: live Board × unsafe.
  Why: "Run a card from the Board with one click" is proposed, and any web page open in the browser can POST to localhost. Assumption: the Board serves on a fixed local port.
  Done when: a cross-origin POST and a tokenless POST both get 403 in a test, and a same-origin call with the token succeeds.

- **Refuse symlinks and secret-pattern files when copying scope into scratch** — SECURITY — value 3 — effort S — risk low — category: card runner
  Cell: Claude and local model × unsafe.
  Why: the runner copies in-scope files to scratch. A symlink or a `.env` in scope would put outside data into the card's inputs, results and ledger. Assumption: the copy dereferences links.
  Done when: a fixture with a symlink to `/etc/hostname` and a `.env` returns `environment: refused`, naming the path.

- **Explain jail denials to card authors** — FEATURE — value 4 — effort M — risk low — category: developer experience
  Cell: author (local or Claude) × unclear.
  Why: Landlock, no sockets and rlimits give opaque failures such as `EACCES` or a killed process. A local writer then retries blind, and the 3-failure cap burns out.
  Done when: a card that opens a socket or reads an undeclared path returns "denied: connect(); declare `network` or remove it", and a test pins the text.

- **Admit a card only if it saves at least 2 turns against native Read/Grep/Glob** — CLEAN — value 4 — effort M — risk low — category: simplicity
  Cell: Claude session × wrong (the wrong kind of card).
  Why: about 33 of 37 stock cards are SVG drawers, and a big model already does one-hop lookups natively. Assumption: the bench can count turns per arm.
  Done when: `sampo card test` prints "turns saved vs native: N" and refuses admission below 2 for read-class cards.

- **Blame trunk red on the card ledger and quarantine the culprit** — FIX — value 4 — effort M — risk med — category: reliability
  Cell: unattended run × wrong.
  Why: the pack shows trunk red in 3, then 4 more places, and card-applied edits are one candidate cause nobody can currently rule in or out.
  Done when: a red `test_*` failure whose file was changed by a ledgered `applied` call names the call id in the task note and quarantines that card.

- **Stamp each result with the card's own version and invalidate caches on change** — FIX — value 3 — effort S — risk low — category: cards
  Cell: agent × wrong (stale facts).
  Why: ideas about file-hash caches, receipts and nightly replays all go stale silently when `gen.py` changes. Assumption: there is no card content hash in cache keys.
  Done when: editing `gen.py` makes the next call a cache miss, and the replay marks older receipts "superseded".

- **Run card calls at idle priority and defer model cards under load** — PERFORMANCE — value 3 — effort S — risk low — category: CPU
  Cell: user × slow, from the CPU complaints.
  Why: the user's CPU complaints (half a core per Claude session from the mod) show the machine is the scarce thing. Card runs and a burst-authoring blitz would pile onto it.
  Done when: the runner applies `nice 19` plus a load gate, and a test at synthetic load 20 returns `deferred` for model cards.

- **Wild: Vote model cards across two or three local models** — FEATURE — value 3 — effort M — risk med — category: local models
  Cell: local model × wrong.
  Why: assumption: a model card is one call. The checker passes the output only if it is valid, and agreement across models would catch plausible but wrong output for free.
  Done when: `kind: model` with `vote: 3` applies only when 2 outputs match after normalisation, and a bench arm shows a lower false-pass rate.

- **Wild: Train a tiny router on the call ledger** — FEATURE — value 3 — effort L — risk med — category: ranking
  Cell: Claude and local model × missing (the card is never found).
  Why: `pick()` ranks by text, but real use is zero calls. Once the ledger exists, a small classifier over prompt → card can beat keyword ranking at under 50 ms.
  Done when: on a held-out replay of 100 prompts, top-3 recall beats `pick()`, with the numbers printed.

- **Wild: Add a shell prompt segment showing the cards that fit your dirty files** — FEATURE — value 2 — effort S — risk low — category: terminal
  Cell: user × missing, at a surface with no Claude session.
  Why: cards are invisible when you work outside Claude, so a starship or PS1 segment like `⚒3` makes the deck visible.
  Done when: `sampo card prompt` prints in under 80 ms and nothing when no card matches.

- **Wild: Turn each denied command into a card-fix pair** — FEATURE — value 3 — effort M — risk med — category: guard
  Cell: unattended run × unclear.
  Why: T-5379's guard hard-denies ordinary commands, and every denial is a "what should I run instead" moment. Assumption: denials are logged with the command.
  Done when: a repeated denial of the same shape files a card request quoting both the denied command and the allowed form.

**Cells left empty:**
- Other harnesses × unsafe and × slow: the Ward work and the AGENTS.md menu are covered, and I have no evidence for a card-specific gap.
- User × wrong: user-visible wrongness is mostly the checker's job, which earlier ideas already cover heavily.

Next question: which cards does the user's own recurring hand work (the chores in "The user's own words") already fit, so the first measured real call can be taken from there?
Next question: what share of the 92 card requests are really a missing hook or a missing MCP exposure rather than a missing card?
