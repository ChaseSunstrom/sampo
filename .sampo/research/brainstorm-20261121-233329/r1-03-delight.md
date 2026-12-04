# Brainstorm — lens: delight

- **Show cards to Claude through `sampo mcp`** — FEATURE — value 5 — effort M — risk low — category: reach
  Why: no calls.jsonl exists, `sampo mcp` has no card tools, and Claude Code sessions never see cards. Exists is not used.
  Done when: a fresh Claude Code session lists `card_rank` and `card_call` over MCP, calls one card, and `calls.jsonl` gets a row with caller=claude.

- **Print a "card saved you" receipt after every call** — FEATURE — value 4 — effort S — risk low — category: feedback
  Why: assumption: people only keep using what visibly pays off. The receipt shows the card name, the tokens a model would have spent, the seconds taken, and the checker verdict, e.g. `py-callers · 0.4s · ~3.1k tokens not spent · checker ✓`.
  Done when: a card call prints a one-line receipt, and the Board's card panel sums the week's savings.

- **Nudge the builder when a card fits** — FEATURE — value 5 — effort M — risk low — category: adoption
  Why: builder briefs don't name cards, though `pick()` already ranks them. A "cards that fit this task" line in the brief, and a hook that suggests one when a session starts hand-editing something a card covers.
  Done when: a lane brief for a CSS task names `css-*` cards, and the next week's calls.jsonl shows builders called at least one.

- **Run a weekly "card league" on the Board** — FEATURE — value 3 — effort M — risk low — category: Board
  Why: the bench already compares cards-on and cards-off arms. It becomes a leaderboard of which cards win, which are never called, and which fail on local models, with small badges (🔥 streak, 🪦 unused 30 days). Unused cards get retired with a graceful sendoff.
  Done when: the Board shows a ranked card list with calls, pass rate and last-used date, and a card unused for 30 days is flagged.

- **Tier each card by model size** — FEATURE — value 4 — effort M — risk med — category: cards
  Why: the ask is cards for big models and cards local models can use. Each card gets a "reach" tag (a 7B model can fill the inputs / needs a strong model) measured by the bench, so `sampo card rank` hides what the caller can't drive.
  Done when: `sampo card list --for qwen-7b` and `--for claude` give different lists, each justified by a bench row.

- **Add big-model cards: whole-capability recipes** — FEATURE — value 5 — effort L — risk med — category: stock
  Why: stock is about 33 SVG drawers plus a handful of readers. Add cards a strong model would otherwise improvise each time: `review-lens` (structured findings file), `bisect-trunk-red`, `rename-across-repo`, `write-red-test`, `release-notes-from-commits`, `trunk-red-triage` (the pack shows three trunk-red asks in one day). Each has a checker.
  Done when: 10 new cards pass their tests.json in the confined runner, and at least 3 are called by real sessions within a week.

- **Preview a card's result as an animated diff before apply** — FEATURE — value 3 — effort M — risk low — category: delight
  Why: the call model already copies files to scratch and applies only checker-passed bytes. Show the before/after as a quick terminal sweep, or on the live page, with the checker's tick landing last. It makes the safety visible and worth screenshotting.
  Done when: `sampo card call --preview` renders a diff with a checker verdict line, and the live page shows the same preview for the latest call.

- **Run `sampo card suggest` over your repo** — FEATURE — value 4 — effort M — risk low — category: discovery
  Why: 92 card requests sit mostly unanswered. A scan of the repo's own repeated chores (friction logs, fix repeats, trunk-red patterns) lists "you did this by hand 6 times; here's the card", with one key to author it via `card grow`.
  Done when: `suggest` prints the top 5 repeated chores with counts from friction/fix history and one opens `card author` pre-filled.

- **Auto-generate the card catalogue as a browsable gallery** — FEATURE — value 3 — effort S — risk low — category: docs
  Why: the site and README show off other things; cards have nothing to show. A page renders every card's purpose, example inputs, and a live before/after thumbnail from tests.json.
  Done when: `site/cards/` builds from card.json with one tile per card and a "copy call" button.

- **Wild: Let a Claude session "teach" a card mid-task** — FEATURE — value 5 — effort L — risk high — category: wild
  Why: wild. When a big model performs the same transformation twice, Sampo offers: "Turn this into a card?" It drafts gen.py and check.py from the two observed diffs, runs them in the jail against both, and files the card. Claude's repeat work becomes local-model-callable.
  Done when: after two similar edits, the offer appears, and accepting yields a card whose tests replay both edits and pass.

- **Wild: Add a card pack exchange between machines** — FEATURE — value 3 — effort L — risk high — category: wild
  Why: wild, and assumption: the user runs several machines (the second-laptop question). Cards sync as signed bundles over LAN, with checker tests as the trust gate and nothing taking effect until the tests pass locally.
  Done when: `sampo card pull laptop2` imports a card, its tests pass locally, and an unsigned bundle is refused.

- **Wild: Make a card duel, big vs small, on the Board** — FEATURE — value 3 — effort M — risk low — category: wild
  Why: wild. Pick a card scenario and race the local model with the card against Claude without it, live: cost, seconds and pass/fail tick up side by side. It's the shareable demo for "cards lift local models".
  Done when: `sampo card duel NAME` runs both arms on one scenario and prints a three-row result (cost, latency, pass).

- **Wild: Give cards a voice** — FEATURE — value 2 — effort S — risk low — category: wild
  Why: wild. Each card has a short character line in card.json ("py-outline: I only read, never touch."), shown in rank results and the gallery. It's cheap and gives cards identity, which fits the Kalevala/forge theme and gives a reason to remember them by name.
  Done when: `sampo card show` prints the card's line and the gallery tile displays it.

- **Fix the empty state of the card panel** — FIX — value 2 — effort S — risk low — category: Board
  Why: with no calls.jsonl the panel can only show nothing. It should say "no calls yet, try `sampo card call py-outline file=…`" with a one-click sample call and a first-call celebration.
  Done when: the panel with zero calls shows a runnable example, and the first real call replaces it with a receipt.

Next question: Which single card, called by Claude in a real session this week, would the user notice saving them a turn?

Next question: What does a card checker need so a strong model can't trick it (the cards-on arm gaming its own checker)?
