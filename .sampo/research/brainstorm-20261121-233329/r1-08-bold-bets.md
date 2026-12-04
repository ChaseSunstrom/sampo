# Brainstorm — lens: bold bets

- **Expose the card store to Claude Code through `sampo mcp`** — FEATURE — value 5 — effort M — risk low — category: reach
  Why: `sampo mcp` has no card tools and no `calls.jsonl` exists. Claude sessions never see cards, so there are zero real calls. The MCP server already serves state, recall and outline, so card tools fit beside them.
  Done when: a headless Claude session lists the cards (`card_list`, `card_call`) and one call appears in `calls.jsonl` with the session id.

- **Put the top-3 ranked cards in every builder and reviewer brief** — FEATURE — value 5 — effort S — risk low — category: reach
  Why: builder briefs don't name cards, though `pick()` already ranks them for a task. "Actually have them be used" is the request.
  Done when: a lane brief contains a "cards for this task" block, and a test shows the block's names match `pick()` for that scope.

- **Add a use-rate scoreboard: offered, called, passed, saved** — FEATURE — value 5 — effort S — risk low — category: measurement
  Why: the pack says exists ≠ used ≠ effective, and there is no usage data at all. Without a funnel, 1,000 new cards would just be 1,000 unused cards.
  Done when: `sampo card stats` prints per-card offered/called/passed counts and median tokens saved, and the Board's library panel shows the same numbers.

- **Mine cards from finished tasks' tool-call transcripts** — FEATURE — value 5 — effort L — risk med — category: authoring
  Why: `fmcardmine` and `fmcardauthor` exist, and 92 requests are queued. Repeated multi-step edits that a human or Claude did by hand are the best card requests because the checker already exists (the tests that passed).
  Done when: a mining run over the last 200 closed tasks files at least 10 ranked card requests, each citing the transcripts it came from.

- **Scale the cards by stack: one reader, fixer and auditor per language and framework in `sampo lib`** — FEATURE — value 4 — effort L — risk med — category: coverage
  Why: the stock is about 33 SVG drawers plus 5 readers and 1 fixer. The user wants "all possible areas". An unmet detection need is already standing-ruled to come from ecosystem tools, not hand-written rules.
  Done when: the coverage grid (area × stage) has a card or a recorded n/a in each cell for 10 languages, and each card's `tests.json` passes in the jail.

- **Make cards a compression layer for big models: Claude calls a card instead of reading files** — PERFORMANCE — value 4 — effort M — risk low — category: tokens
  Why: the user's perf asks (cheaper, faster agent). `py-outline` and `py-callers` replace whole-file reads with a few lines of facts.
  Done when: on 10 recorded tasks, the cards-on arm uses at least 30% fewer input tokens than cards-off with the same pass rate, as reported by `sampo card bench`.

- **Run a nightly local-vs-Claude shootout per card** — FEATURE — value 4 — effort M — risk low — category: bench
  Why: `sampo card bench` exists but only for local models, and nobody runs it on a schedule. It would answer which cards lift small models and which only help big ones.
  Done when: a nightly job writes one row per card × model, and `sampo card rank` uses the pass rates it recorded.

- **Turn recurring friction and steers into cards automatically** — FEATURE — value 4 — effort M — risk med — category: authoring
  Why: friction and steers already file "why did the mechanism not catch it" tasks. Each repeat fix (4 are already in the card requests) is a ready-made card spec.
  Done when: the third occurrence of a fix pattern files a card request with a test fixture attached, and a card draft is produced for it.

- **Wild: Let Claude write card checkers that a local model then fills in** — FEATURE — value 5 — effort L — risk med — category: authoring
  Why: assumption: big-model effort should go into the checker, which is the verifiable part, so a small model can run the generator cheaply. A `check.py` is a spec the small model can't cheat, so the hard thinking is paid once.
  Done when: for 5 requests, Claude writes the checker and tests, a local model passes them, and the local model's draft is accepted without Sonnet.

- **Wild: Show a hit-rate card ranking on the Board as a card league** — FEATURE — value 3 — effort S — risk low — category: delight
  Why: assumption: a visible league (promotion, relegation, "retire a card that never fires") keeps the library from rotting and makes users look at it.
  Done when: the Board shows top and bottom cards by passes per week, and a card with zero calls in 30 days is flagged for retirement.

- **Wild: Compile Claude's own tool-call habits into "reflex" cards via a PreToolUse hook** — FEATURE — value 4 — effort L — risk high — category: hooks
  Why: assumption: when Claude is about to run `grep` then `sed` across a file, a hook that suggests the matching card (or calls it, if the checker is trusted) makes use automatic instead of voluntary.
  Done when: on a recorded session, the hook proposes a card for at least 20% of repeated read patterns, and each proposal is logged as accepted or ignored.

- **Wild: Cross-project card exchange, with each card carrying its test proofs** — FEATURE — value 3 — effort L — risk high — category: sharing
  Why: assumption: every project Sampo runs in should get the same performance (user ask), and the confined runner makes untrusted cards safe to try. Cards are authored per repo today.
  Done when: a card exported from one project installs in a second, its tests re-run in the jail, and it is refused if they fail.

- **Make model cards run on the user's local engine by default, with a size-matched tier** — FEATURE — value 3 — effort M — risk low — category: local models
  Why: the user asked for cards "local models can also use". Model cards are one call with an output schema, so each can declare the smallest model that passes it.
  Done when: each model card records a minimum passing local model, and `sampo card call` routes to it with no paid API call.

- **Gate "done" on card checkers where a card covers the changed files** — FEATURE — value 3 — effort M — risk med — category: verification
  Why: `css-*`, `html-*` and `json-*` audits already exist and are only run on request. Running the covering audit at `sampo task finish` makes them used by construction.
  Done when: a task that touches a JSON file runs the `json-*` audits at finish and records the result in its evidence.

Next question: Which one failure class would a Claude session most often hit that a card could prevent, measured over the last 200 closed tasks?
Next question: Should a card call by Claude count as a gain only if it beats the same task done without cards on tokens and pass rate, and who sets that bar?
