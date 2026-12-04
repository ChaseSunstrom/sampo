# Brainstorm — lens: simplicity

- **Make "no calls.jsonl" the one metric: ship a ledger before any new card** — FIX — value 5 — effort S — risk low — category: measurement
  Why: pack says no calls.jsonl exists, so exists ≠ used ≠ effective can't be answered; more cards without it is guessing.
  Done when: one `sampo card call` appends a row (card, caller, result type, ms) and `sampo doctor` fails if the file is missing after a call.

- **Expose cards to Claude as one MCP tool, `card(name, args)`, plus `card_find(query)`** — FEATURE — value 5 — effort S — risk low — category: reach
  Why: Claude Code sessions never see cards; `sampo mcp` has no card tools. Two tools keep the catalogue out of context.
  Done when: a Claude session lists exactly two card tools and a call returns a typed result.

- **Cut the catalogue to a 60-card deck before adding "a crap ton"** — CLEAN — value 4 — effort M — risk low — category: catalogue
  Why: ~33 of 37 built-ins are SVG art drawers; 36 authored cards are near-duplicate css/html/json audits. Volume isn't value.
  Done when: `card list` shows ≤60 cards, art drawers sit in a separate namespace, and audits are folded into parameterised cards.

- **Make a card one file: a script with a docstring and type hints** — CLEAN — value 4 — effort M — risk med — category: authoring
  Why: a folder of card.json, gen.py, check.py, tests.json is why 92 requests sit unanswered; cheap authoring is the volume lever.
  Done when: a single `.py` file with a signature and an example passes `card test` with the schema generated from it.

- **Let examples be the tests: every real passing call appends to tests.json** — FEATURE — value 4 — effort S — risk low — category: authoring
  Why: no real calls are recorded and tests are hand-written; use should become the suite.
  Done when: a passing call adds a case, and `card test` replays it.

- **Name the top 3 cards (80-character descriptions) in each builder brief, and log offered vs called** — FEATURE — value 5 — effort S — risk low — category: reach
  Why: builder briefs don't name cards, so even good cards go unused.
  Done when: a brief contains ≤3 card lines and the ledger shows offered vs called per card.

- **Delete a card unused for 30 days, with no committee** — CLEAN — value 3 — effort S — risk low — category: pruning
  Why: 92 requests plus 73 stock cards with zero calls; a hard expiry keeps the deck small.
  Done when: `sampo doctor` lists cards with zero calls in 30 days and `card prune` removes them.

- **Collapse card kinds to two: deterministic and model; a chain is a list of names** — CLEAN — value 3 — effort M — risk med — category: schema
  Why: four kinds (py, template, model, chain) multiply the runner, checker and doc paths.
  Done when: the runner has two code paths and every existing card still passes its tests.

- **Wild: expose every card as a plain executable `sampo-NAME` on PATH** — FEATURE — value 4 — effort M — risk med — category: reach
  Why: assumption: any harness (Codex, Gemini, local smith) and any shell habit can use a card with zero protocol, MCP or hook. wild
  Done when: `sampo-py-outline file.py` runs the confined card and prints the typed result.

- **Wild: make a card out of any shell one-liner you run twice** — FEATURE — value 4 — effort M — risk med — category: authoring
  Why: assumption: the cheapest source of real cards is repeated commands in transcripts; the user listed chores that cost agent turns. wild
  Done when: the same command seen twice in a session yields a drafted wrapper card with a proposed input schema.

- **Wild: the card catalogue is a directory of `--help` pages; no ranker** — CLEAN — value 3 — effort S — risk low — category: discovery
  Why: assumption: `ls cards/ | grep verb` beats a ranker that misses and files requests; a fixed verb list (outline, find, rename, move, bump, scaffold, fix, audit) makes names guessable. wild
  Done when: a fresh model finds the right card in ≤2 commands on 10 sample chores with no ranker.

- **Wild: a "card or hand" receipt that shows the hand-done equivalent in one line** — FEATURE — value 3 — effort S — risk low — category: trust
  Why: assumption: big models and the user trust a card more when its result prints the plain command it replaces; a card with no by-hand equivalent is a smell. wild
  Done when: every card result ends with a `by hand:` line and CI rejects cards missing one.

- **Make a failed call print the one next step, not a taxonomy** — FEATURE — value 3 — effort S — risk low — category: developer experience
  Why: results are typed (bad_input, stale, environment, checker_failed), but a small model needs "run X" in a sentence.
  Done when: each non-applied result carries a single `next:` line, verified across all five failure types.

Next question: Which five chores would the user hand to a card tomorrow, and does the one-file path make each of them under 20 lines?
Next question: What is the smallest ledger-plus-MCP slice that shows a real Claude call within one session?
