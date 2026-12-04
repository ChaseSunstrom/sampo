# Brainstorm — lens: unspoken needs

- **Expose cards to Claude Code through `sampo mcp`** — FEATURE — value 5 — effort M — risk low — category: reach
  Why: No calls.jsonl exists; Claude sessions never see cards (`sampo mcp` has no card tools, builder briefs don't name them). The user's phrase "actually have them be used" is the whole ask; exists ≠ used.
  Done when: a Claude Code session in a test project lists cards via MCP, calls one, and a row appears in calls.jsonl.

- **Name the ranked cards in every builder brief** — FEATURE — value 5 — effort S — risk low — category: reach
  Why: pick() already ranks cards for a task, yet briefs never mention them. Briefs are where lanes decide how to work.
  Done when: a generated brief for a task with a matching card contains "card: NAME inputs…", verified by a unit test on the brief text.

- **Record every call and a use-rate scoreboard** — FEATURE — value 4 — effort S — risk low — category: measurement
  Why: There's no usage data at all, so nobody can tell used from effective. Assumption: calls.jsonl is the right sink.
  Done when: `sampo card stats` prints calls, outcome mix, and calls per finished task per card, and `sampo doctor` flags cards with zero calls in 14 days.

- **Mine cards from the repeated tool sequences in finished tasks** — FEATURE — value 5 — effort M — risk med — category: card supply
  Why: Only 4 of 92 requests come from fix repeats; most are local-writer proposals. Transcripts and the 40+ turn chores the user listed (lens audits, mechanical close blockers, scope-widening logs) are the real repeated work. Mining those yields cards the user needs rather than guesses.
  Done when: a mining run over the last 200 tasks proposes at least 10 cards, each with a replayed example that passes its checker.

- **Ship a "big model" card kind: checklists and fact-pack cards** — FEATURE — value 4 — effort M — risk low — category: card kinds
  Why: The ask is for cards a model like Claude uses too. Today's kinds (py/template/model/chain) are generators. Claude benefits more from read-only fact cards (outline, callers, "what gates this repo", "hot files") that cut turns. Assumption: turns, not generation, are Claude's main cost.
  Done when: a `facts` kind returns bounded JSON to Claude, and 10 such cards exist, each with a test.

- **Add a card-vs-no-card A/B per real task, not only the bench** — FEATURE — value 4 — effort M — risk low — category: proof
  Why: The user's rule: a capability must be called by a real session path and a free arm must not beat the session arm. `sampo card bench` covers local models only.
  Done when: over 20 tasks, a report shows turns, tokens and pass rate with and without the card path, and a card that loses gets flagged for retirement.

- **Turn the user's listed chores into the first twenty cards** — FEATURE — value 4 — effort M — risk low — category: card supply
  Why: Their own words name them: the reviewer's lens-audit record, express-lane batching, scope-widened logging, hot-file counts for merge conflicts, fix-round rate, and the red-trunk doc-cap checks (skills listing over 2600 chars, MASTER.md lines over 160). These are deterministic.
  Done when: each of 20 named chores has a card whose call replaces the manual steps, with tests.

- **Make cards cover every language in the stack library** — FEATURE — value 3 — effort L — risk low — category: breadth
  Why: Stock code readers are Python-only (py-outline, py-callers) while the stack library spans many languages. Tree-sitter-backed cards avoid hand-writing each. Assumption: tree-sitter is available.
  Done when: outline, callers, and locate-function cards pass tests on Rust, TypeScript, Go and C fixtures.

- **Retire or fix cards automatically when they never fire or often fail** — CLEAN — value 3 — effort S — risk low — category: card hygiene
  Why: 36 authored cards are mostly css/html/json audits that were generated without demand evidence. Without pruning, more cards would dilute pick().
  Done when: a sweep moves cards with zero calls and failing tests to a quarantine folder, and the sweep result appears in `sampo doctor`.

- **Wild: let cards compete in a nightly tournament on local models** — FEATURE — value 3 — effort M — risk low — category: card evolution
  Why: wild. The bench exists, the usage limits are lifted, and card requests pile up (92). Rival versions of a card duel on replayed real inputs, and the winner takes the slot.
  Done when: two variants of one card run on 30 recorded inputs and the loser is archived, with the scoreboard visible in the Board.

- **Wild: cards as a tiny market between your projects** — FEATURE — value 3 — effort M — risk med — category: sharing
  Why: wild. Every Sampo project grows its own card store, and the user wants the same performance everywhere. Cards that pass tests in two projects get promoted to the machine store; nothing leaves the machine.
  Done when: a card proven in project A appears, untouched, in project B's `sampo card list` with its provenance.

- **Wild: a card that teaches a card — "show me once" authoring** — FEATURE — value 4 — effort L — risk med — category: authoring
  Why: wild. When a session does the same edit shape twice by hand, Sampo offers to turn the pair of diffs into a template card, verified by replaying both originals.
  Done when: two recorded diffs yield a template card whose call reproduces both byte for byte.

- **Warn when a session hand-does what a card would do** — FEATURE — value 4 — effort M — risk low — category: reach
  Why: The "exists ≠ used" gap needs a nudge at the moment of the work. A hook sees the Edit or Bash pattern and says "card X does this, checked." Assumption: hook latency stays under the bench budget.
  Done when: a hand edit matching a card's shape triggers a one-line hint, and bench_hooks stays within its current budget.

Next question: Which turns in the last 200 sessions would a card have removed, and is that share large enough to justify more cards over better routing?
Next question: Does a card's value for a big model come from saved tokens, saved turns, or fewer wrong edits, and which one should the scoreboard rank by?
