# Brainstorm — lens: grid

Grid used: surfaces are Claude Code sessions (MCP, hooks, briefs), the `sampo card` CLI, `sampo code` (smith), the live Board, and unattended lanes. Actors are the user, a big model, a local model, and an unattended run. Failure modes are missing, wrong, slow, unsafe, unclear.

- **Expose cards as MCP tools** — FEATURE — value 5 — effort M — risk low — category: reach
  Cell: big-model agent × MCP × missing.
  Why: `sampo mcp` has no card tools, so Claude sessions can't call a card at all, and calls.jsonl doesn't exist.
  Done when: a Claude session lists `card_rank` and `card_call` over MCP, and one real call writes a calls.jsonl row.

- **Name the top 3 ranked cards in every builder and reviewer brief** — FEATURE — value 5 — effort S — risk low — category: reach
  Cell: other agents × briefs × missing.
  Why: builder briefs don't name cards, and `pick()` already ranks them per task.
  Done when: a generated brief for a task with scope lists ≥1 card with its call line, and a test asserts it.

- **Add an offered → called → passed → saved ladder to the Board** — FEATURE — value 4 — effort M — risk low — category: observability
  Cell: user × web UI × unclear.
  Why: "exists ≠ used ≠ effective" is the user's own framing. A card panel needs call data, so it depends on the calls.jsonl from the MCP idea above.
  Done when: the Board panel shows per-card counts for offered, called, passed, and tokens or seconds saved.

- **Mine cards from the chores that cost agent turns** — FEATURE — value 5 — effort L — risk med — category: card supply
  Cell: unattended × transcripts × missing.
  Why: the user's own list (lens audits, hand-closes, hand-run affected checks) names mechanical chores. `fmcardmine` exists, but 36 authored cards are mostly css/html/json audits, not the work Claude actually repeats.
  Done when: a mine run over recent transcripts files ≥10 card requests ranked by turns saved, with a draft passing its tests.

- **Ship review, plan and close-out rubric cards for big models** — FEATURE — value 4 — effort M — risk low — category: card kinds
  Cell: Claude × template cards × wrong.
  Why: stock is ~33 SVG drawers and a few code readers, with nothing aimed at the review and brief work the user's asks describe. A template/chain card with a schema-checked output makes a report's shape deterministic and still works for local models.
  Done when: a `review-report` card rejects a report missing a lens verdict, and a local model passes it in the bench.

- **Mutation-test every card's checker** — SECURITY — value 4 — effort M — risk low — category: trust
  Cell: unattended × authored cards × wrong/unsafe.
  Why: a local-writer-authored card applies bytes only if its own check.py passes, so a weak checker approves anything. Admission can require that the checker rejects ≥N mutated outputs.
  Done when: a card with a checker that accepts a corrupted output fails admission.

- **Fill the per-language grid from the stack library** — FEATURE — value 4 — effort L — risk low — category: coverage
  Cell: local model × non-Python languages × missing.
  Why: the code readers (py-outline, py-callers, py-none-guard) are Python-only, while the ask says "all possible areas". One outline/callers/locate card per stack card language would close it (assumption: tree-sitter is available offline).
  Done when: a coverage grid lists ≥6 languages each with outline, callers and locate cards, all passing tests.

- **Cache card results by file hash and budget latency** — PERFORMANCE — value 3 — effort S — risk low — category: speed
  Cell: any agent × CLI × slow.
  Why: each call copies files to scratch and runs a jailed generator, and a slow card loses to a plain grep.
  Done when: a repeat call on unchanged files returns in <50 ms, and the bench reports p50 latency per card.

- **Nightly cards-on vs cards-off duel with auto-retire** — FEATURE — value 5 — effort M — risk med — category: evidence
  Cell: unattended × bench × unclear. Wild.
  Why: `sampo card bench` exists but nothing runs it unattended. A card that loses to its free arm should be demoted and one that wins promoted into briefs (assumption: usage limits are lifted, as the pack says).
  Done when: a scheduled run writes a scorecard and flips ≥1 card's rank from the results.

- **Offer a card where Claude is about to spend turns by hand** — FEATURE — value 4 — effort M — risk med — category: reach
  Cell: Claude × hooks × missing/slow.
  Why: `sampo code` and the bench are the only callers today. A hook that spots a hand pattern (read a big file for a symbol, grep for callers) and names the matching card gets it used without the model remembering.
  Done when: a hook run on a Read of a >2000-line .py file prints a `py-outline` call line, and a test covers it.

- **Draft a card live when the same hand edit repeats three times** — FEATURE — value 4 — effort L — risk med — category: card supply
  Cell: Claude × session × missing. Wild.
  Why: `cardauthor.grow` already turns requests into tested cards. Triggering it from live repetition, not a backlog, closes the loop within the session.
  Done when: a third identical edit pattern files a request, and a passing draft appears in the store.

- **Publish signed cards as a plugin others can install** — FEATURE — value 3 — effort L — risk high — category: distribution
  Cell: other people's sessions × marketplace × missing. Wild.
  Why: cards are self-contained folders with tests, so they are portable. Signing plus the confined runner is the trust story. Assumption: the marketplace ids can carry a cards plugin.
  Done when: a fresh install lists the cards, and an unsigned or tampered card is refused.

- **Run a card from the Board with one click** — FEATURE — value 3 — effort M — risk med — category: UI
  Cell: user × web UI × missing. Wild.
  Why: the Board shows the card library but is read-only. A button that runs a card on a file, shows the diff, and applies on accept turns it into a tool the user touches.
  Done when: clicking a card on a chosen file shows a typed result, and accept applies only the checked bytes.

- **Explain every non-applied card result in plain words** — FIX — value 3 — effort S — risk low — category: clarity
  Cell: local model × CLI × unclear.
  Why: results are typed (bad_input, stale, environment), but a model limited to three failed calls needs the next action. Each type should name the fix.
  Done when: each result type prints a one-line next step, and a test asserts it.

**Cells left empty:**
- Local model × unsafe: the jail already confines it.
- User × CLI × slow: calls are one-shot.
- Unattended × Board × unclear: Board already has a snapshot path.

Next question: Which five repeated agent chores, ranked by measured turns, would each be removed by one card, and can calls.jsonl prove it within a week?
Next question: Should card admission for big models and local models use the same checker bar, or does a big model's output need a stricter schema?
