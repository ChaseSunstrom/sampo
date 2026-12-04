# Brainstorm — lens: approaches

- **Put card tools in `sampo mcp` so Claude sessions can see them** — FEATURE — value 5 — effort S — risk low — category: reach
  Why: no `calls.jsonl` exists, and `sampo mcp` has no card tools. Claude Code sessions never see a card, so adding cards first changes nothing. Trade-off: this reuses the existing server and needs no new surface. It costs a few tool-description tokens per session, so keep it to three tools (`card_rank`, `card_show`, `card_call`) and not one per card.
  Done when: a real Claude session calls `card_call` through MCP and a row lands in `calls.jsonl`.

- **Name the top-ranked cards in every builder brief** — FEATURE — value 5 — effort S — risk low — category: reach
  Why: builder briefs don't name cards, and `pick()` already ranks cards per task. Trade-off: this is cheap push-based discovery, but a wrong ranking trains builders to ignore the line. Show at most 3 cards and log whether each was called.
  Done when: a lane brief for a task lists its ranked cards, and the lane's close report records called or not called for each.

- **Drain the 92 card requests before inventing new ones** — FEATURE — value 4 — effort M — risk low — category: backlog
  Why: 92 requests are filed, 53 proposed by a local writer. They are demand-shaped, so they beat guessing. This is the "do less" path: no new idea source. Trade-off: it only covers areas where someone already hit a wall.
  Done when: `sampo card grow` is run over the backlog, and the count of requests left open falls below 20 with every accepted card passing its tests in the confined runner.

- **Wrap existing ecosystem tools as checker-only cards** — FEATURE — value 5 — effort M — risk med — category: ecosystem
  Why: the standing rule says detection is never hand-written per language. Ruff rules, semgrep and ast-grep rules, `cargo clippy` lints and tree-sitter queries each become a read-only fact card with an input schema. Trade-off: this gives hundreds of cards across languages almost at once. It needs sandbox care and a version pin per tool, and some tools won't be installed. Missing ones queue through the existing path (#5).
  Done when: 30 wrapped-tool cards exist across at least 4 languages, each with a tests.json, and `sampo card list` shows them.

- **Add gate cards that verify a big model's output, not generate it** — FEATURE — value 4 — effort M — risk low — category: verification
  Why: the cards in stock are drawers and readers, which suit local models. Claude gains most from cheap deterministic checks it can't do alone. T-1583 says nothing runs or version-checks the SQL in playbooks. Trade-off: verifier cards need no generator, so they are easier to trust. They help correctness more than speed.
  Done when: a SQL-syntax card, a JSON-schema card and a markdown-link card exist, and a builder close report cites one.

- **Fill the coverage grid by area × stage and write a card for each empty cell** — FEATURE — value 4 — effort M — risk med — category: coverage
  Why: the standing rules already demand a grid of areas by stages. About 33 of 37 built-in cards are SVG drawers, so the code and test areas are nearly empty. Trade-off: this gives systematic breadth. Cards written for a cell with no demand risk becoming shelfware, so each cell also needs a use-measure. Assumption: the grid file is machine-readable.
  Done when: a coverage report lists cards per cell, and the empty-cell count falls with each generation.

- **Mine cards from repeated tool sequences in real transcripts** — FEATURE — value 4 — effort M — risk med — category: mining
  Why: `fmcardmine` exists in the MASTER file list, and 4 card requests already came from fix repeats. Trade-off: mined cards match what agents actually do. They only see past habits, and repeated Read→Grep→Edit patterns may be too varied to generalize.
  Done when: running the miner on the last 30 days of transcripts files at least 10 card requests, each citing the sequence that produced it.

- **Ship a card scorecard and prune the unused ones** — CLEAN — value 4 — effort S — risk low — category: measurement
  Why: the user's complaint is that "exists ≠ used ≠ effective". Trade-off: this doesn't add cards. It does stop shelfware growing, and it gives the later steps a feedback signal. Per card it reports calls, applied rate and the bench delta from the cards-on versus cards-off arms.
  Done when: `sampo card rank --usage` shows per-card call counts, and a card with zero calls in 30 days is flagged.

- **Inject read-only fact cards automatically through hooks (wild)** — FEATURE — value 4 — effort M — risk med — category: reflexes
  Why: assumption: agents skip tools they must remember to call. When a file is opened, a PostToolUse hook runs `py-outline` or `failing-frame` and puts the result in context at zero model turns. Trade-off: this guarantees use. It can bloat context, and the hook-latency bench (`bench_hooks.py`) must stay green.
  Done when: opening a Python file in a session shows an outline in context, and hook benchmarks stay within the current budget.

- **Have each finished task teach back one card (wild)** — FEATURE — value 4 — effort M — risk med — category: distillation
  Why: assumption: a big model that has just solved a task knows which steps were mechanical. `sampo task finish` asks "what in this took more than 5 tool calls and could be a card?" and files a request with the trace attached. Trade-off: this moves big-model skill into local-model reach. It adds a step at close, and proposals may be junk without a held-out check.
  Done when: finishing a task with a long tool trace files one card request that includes the trace.

- **Synthesize codemod cards from git history pairs (wild)** — FEATURE — value 3 — effort L — risk high — category: synthesis
  Why: assumption: the repo has thousands of before/after commit pairs that make free test cases. A local writer proposes a transform from a few pairs, and held-out pairs verify it offline. Trade-off: the verification is objective. Pairs are noisy and many commits mix several changes.
  Done when: one card generated from history passes on at least 5 held-out historical pairs it never saw.

- **Run a nightly local-vs-Claude card duel and promote only what helps (wild)** — FEATURE — value 4 — effort M — risk med — category: evolution
  Why: `sampo card bench` already runs cards-on against cards-off arms for local models. Trade-off: a card that makes a failing local model pass is promoted into brief rankings, and a card with no delta is retired. This costs tokens and compute. Use free arms first, per the standing cadence rule.
  Done when: a nightly run writes a promote/retire list with a measured delta per card.

- **Compose chain cards from existing cards** — FEATURE — value 3 — effort S — risk low — category: composition
  Why: the card kinds already include `chain`. Combining `py-callers` + `pick-function` + `py-none-guard` gives new capability without a new generator. Trade-off: this is cheap breadth, but chains multiply failure points. Cap chain depth at 3.
  Done when: five chain cards are listed, and each passes its own tests.

- **Share signed cards across projects on one machine** — SECURITY — value 3 — effort M — risk med — category: sharing
  Why: authored cards sit in each project's state directory (`state/callcards/cards`). Trade-off: a machine-wide pool multiplies value per card, but a bad card spreads further. Each card keeps the confined runner and a signature, and nothing leaves the machine.
  Done when: a card authored in one repo can be called from another after `sampo card import`, and an unsigned card is refused.

Next question: which three task kinds cost the most agent turns today, so the first cards target measured pain and not a coverage grid?
Next question: should card descriptions be injected as Claude Code skills, given the skill listing is already at 2699 of a 2600-character cap, or is MCP the only safe route?
