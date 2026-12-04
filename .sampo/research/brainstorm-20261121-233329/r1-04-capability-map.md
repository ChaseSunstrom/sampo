# Brainstorm — lens: capability map

Best-in-class references I'm mapping from: OpenRewrite/Codemod recipes, ast-grep/Comby/Semgrep rule packs, Aider's repo map, Anthropic Skills, MCP registries (Smithery), Voyager-style skill libraries, Cline memory bank, and Renovate/Dependabot. A complete card system has a catalogue, a way to reach it, enforced use, measurement, and a supply chain. The pack shows only the catalogue's first slice.

- **Expose cards as MCP tools in `sampo mcp`** — FEATURE — value 5 — effort S — risk low — category: reach
  Why: Claude Code sessions never see cards, and `sampo mcp` has no card tools. This is the largest "exists ≠ used" gap.
  Done when: a Claude Code session lists `card_list`, `card_show` and `card_call` over MCP, and a recorded call lands in `calls.jsonl`.

- **Name ranked cards in builder briefs and fm next** — FEATURE — value 5 — effort S — risk low — category: reach
  Why: builder briefs don't name cards, and `pick()` already ranks them. Assumption: the brief builder can call it cheaply.
  Done when: a generated brief has a "Cards for this task" block, and a test asserts it for a task whose scope matches a card.

- **Add a PreToolUse nudge when a card would do the job** — FEATURE — value 4 — effort M — risk med — category: enforcement
  Why: "actually have them be used" needs a hook. A hand-edit that matches a card's change pattern should suggest the card once.
  Done when: a seeded hand-edit prints the card suggestion, and it isn't repeated within the same session.

- **Write a card usage ledger and "unused card" report** — FEATURE — value 4 — effort S — risk low — category: measurement
  Why: no `calls.jsonl` exists. Cards need calls, hit rate, saved tokens and a stale-card list per week.
  Done when: `sampo card stats` prints per-card calls, pass rate and last use, and it lists cards with zero calls.

- **Ship a refactor-recipe card pack (rename, extract, move, signature change)** — FEATURE — value 5 — effort L — risk med — category: code cards
  Why: OpenRewrite and Codemod show this is the highest-value deterministic class. Stock has only readers and one fixer. Assumption: tree-sitter is available.
  Done when: 15 recipes each pass their `tests.json` in the confined runner, with a Claude-arm vs card-arm token comparison in `card bench`.

- **Ship a dependency and version-bump card pack** — FEATURE — value 4 — effort M — risk med — category: maintenance cards
  Why: the pack has an open model-table deprecation (T-1477) and "nothing version-checks SQL" (T-1583). Renovate-style cards do this mechanically.
  Done when: a card bumps a manifest and lockfile pair offline from a vendored table, and a checker confirms the result parses.

- **Ship a "big-model" planning-card class (checklist, brief, review-lens cards)** — FEATURE — value 4 — effort M — risk low — category: model-facing cards
  Why: the ask names cards for models like Claude. These are `kind: template` cards that return structured scaffolds such as a review lens or a migration checklist, with a checker that validates shape.
  Done when: 10 template cards exist and a reviewer-lens card is invoked in a real lane review record.

- **Ship test-scaffold and failing-test-repro cards** — FEATURE — value 4 — effort M — risk med — category: test cards
  Why: `failing-frame` reads but doesn't repair. Many open trunk reds (`test_docs` caps, import-time regex) are patterned.
  Done when: a card generates a test skeleton for a function and the checker runs it red-first.

- **Convert the 36 authored audit cards into pre-land gates** — FEATURE — value 3 — effort S — risk low — category: reach
  Why: the css/html/json/jsonl audits are authored but unreached. Assumption: the land train has a pluggable stage.
  Done when: a lane touching `.css` runs the matching audit in the train's shape stage and reports its result.

- **Add a card registry with signed import and export** — FEATURE — value 3 — effort L — risk high — category: supply chain
  Why: Smithery and Anthropic Skills show demand. The jail already confines running, but provenance and review gates are missing.
  Done when: a card exported on one machine imports on another only if its signature and `tests.json` verify.

- **Add card-per-language packs from stack cards (`sampo lib`)** — FEATURE — value 4 — effort M — risk low — category: coverage
  Why: the stack library covers each language and framework, while cards are Python/SVG heavy. A coverage grid (cards × language × task kind) shows the gaps.
  Done when: `sampo card coverage` prints the grid, and each of the top 6 stack languages has at least 3 cards.

- **Wild: Let local models mine the transcript history for repeated hand-edits and propose cards** — FEATURE — value 5 — effort L — risk med — category: self-growth
  Why: wild. `cardmine.py` and `grow` exist, but the trigger is request files. Mining finished-task diffs for recurring edit shapes would write cards no one asked for.
  Done when: a weekly job proposes at least 3 cards from the last 200 diffs, and one passes its tests unattended.

- **Wild: Run a "card or hand" duel on every closed task and retire the cards that lose** — PERFORMANCE — value 4 — effort M — risk low — category: measurement
  Why: wild. The standing rule is that a free arm beating the session arm is the top gap. Replaying the closed task with and without cards gives a continuous ranking.
  Done when: the card ranking changes after a nightly replay, and a losing card is flagged for rewrite.

- **Wild: Distil each Claude solution into a local-model card, so Claude teaches the local model** — FEATURE — value 5 — effort L — risk med — category: distillation
  Why: wild. When a big model solves a task a local model failed, `grow` could turn the diff into a generator with tests. This makes the next local-model attempt cheap.
  Done when: one failed local task is solved by Claude, converted to a card, and the local model then passes it via `card call`.

Next question: Which task kinds do builders hand-edit most often (from lane diffs), and which of those would a deterministic card cover correctly?
Next question: Does a card call by Claude through MCP cost fewer tokens than the edit it replaces, once the schema and result are in context?
