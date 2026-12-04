# Brainstorm — lens: simplicity

Lens: simplicity. The fewest moving parts that get many more cards used. The pack shows 37 stock cards, no `calls.jsonl`, and Claude sessions that never see cards. That makes the bottleneck exposure, not card count.

- **Add card_list and card_call to `sampo mcp`** — FEATURE — value 5 — effort S — risk low — category: reach
  Why: `sampo mcp` already serves read-only tools to Claude Code and has no card tools, so Claude can't reach cards at all.
  Done when: a Claude Code session with the MCP server lists cards and one `card_call` returns a typed result recorded in `calls.jsonl`.

- **Name the top 3 ranked cards in every builder brief** — FEATURE — value 5 — effort S — risk low — category: reach
  Why: `pick()` already ranks cards for a task, but briefs never name them. This reuses the ranker with no new system.
  Done when: a generated builder brief contains a "Cards for this task" line, and a test fails if it's missing for a task that has a matching card.

- **Write one call ledger and show it in `sampo doctor`** — FEATURE — value 4 — effort S — risk low — category: measurement
  Why: no `calls.jsonl` exists, so "exists ≠ used ≠ effective" can't be seen. One append-only line per call (card, caller, result, ms) is enough.
  Done when: `sampo doctor` prints calls per card over the last 7 days and flags cards with zero calls.

- **Keep SVG art cards out of default ranking** — FIX — value 3 — effort S — risk low — category: ranking
  Why: about 33 of 37 stock cards are `panel-*`/`art-*` drawers, so they crowd out the few code-reader cards that help with coding.
  Done when: `pick()` on a coding task never returns an art card unless the task names a panel or SVG.

- **Add declarative wrapper cards: a manifest names a command and a parser, no gen.py** — FEATURE — value 5 — effort M — risk med — category: scale
  Why: the standing rule says detection isn't hand-written per language and uses the ecosystem's own tools (ruff, eslint, clippy, tree-sitter). A 10-line JSON card per tool turns each into a check-only card.
  Done when: adding `ruff.json` creates a working `ruff` card, verified by `sampo card test`, and ten such cards land with no new Python.

- **Make stack-library knowledge cards listable as note-kind cards** — CLEAN — value 4 — effort S — risk low — category: unify
  Why: `sampo lib` knowledge cards and `callcards` overlap, and a big model wants a short recipe more than a generator. Unifying the listing avoids a third system.
  Done when: `sampo card list --kind note` shows lib cards, and `pick()` can return one.

- **Drain the 92 card requests with one `sampo card grow --drain` run** — FEATURE — value 4 — effort S — risk med — category: scale
  Why: requests are already filed (53 from a local writer), and the grow pipeline is built. Draining needs no new design, because a draft joins the store only if its tests pass in the confined runner.
  Done when: the command ends with a pass/fail count per request and the open-request count drops.

- **Demote cards with zero calls in 30 days** — CLEAN — value 3 — effort S — risk low — category: pruning
  Why: more cards only helps if they're used. A store that prunes itself stays small and ranks well.
  Done when: a card with no calls in 30 days leaves the default `pick()` pool and `sampo card list --all` still shows it.

- **Wild: emit every card as a Claude Code SKILL.md so native discovery finds it** — FEATURE — value 4 — effort M — risk med — category: reach
  Why: assumption: a generated skill file, whose body is "run `sampo card call NAME`", is simpler than any new protocol, and Claude already loads skills. Generation is mechanical from `card.json`.
  Done when: a fresh session sees a card in its skill list and calls it without being told.

- **Wild: mine transcripts for repeated shell sequences and file them as card requests** — FEATURE — value 4 — effort M — risk med — category: self-growth
  Why: assumption: Claude repeats greps for definitions, callers and failing frames constantly, so demand is observable. This is a data source Sampo didn't author, in line with the steers.
  Done when: after a day of sessions, at least 3 requests appear with the sequence as evidence.

- **Wild: add an optional "card-only" smith mode where the local model's only tool is `card call`** — FEATURE — value 3 — effort S — risk low — category: forcing use
  Why: smith and the bench are the only current callers. Forcing the card path gives a clean cards-on vs cards-off number for local models.
  Done when: `sampo bench` reports pass rate and latency for card-only vs free-tool runs on the same S/M scenarios.

- **Wild: add a one-line `sampo card quick` for sandboxed shell cards** — FEATURE — value 3 — effort M — risk med — category: scale
  Why: assumption: many useful cards are just one command with a typed argument. The Landlock jail already confines them, so the cost of a new card falls to one line plus one test case.
  Done when: `sampo card quick NAME 'cmd {path}'` creates a card that passes `card test` and runs jailed.

- **Add a nudge hook that suggests a card when a matching Bash/Grep call happens** — FEATURE — value 3 — effort M — risk med — category: reach
  Why: assumption: hooks already intercept tool calls, so a one-line hint when Claude greps for a function definition can name `locate-function` at the moment it's useful.
  Done when: a grep for `def foo` yields a hint naming the card, and a test confirms no hint fires for unrelated commands.

Next question: Once cards are exposed, which one number (calls per session, or first-time pass with vs without) decides whether a card stays?
Next question: Does a Claude session call a card more readily when it arrives as an MCP tool, a skill or a brief line? A cheap three-arm test would settle it.
