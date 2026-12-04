# Brainstorm — lens: deepen: reach

- **Close the offer→call→effect loop with a card ledger** — FEATURE — value 5 — effort M — risk low — category: reach
  Why: no calls.jsonl exists; "exists ≠ used ≠ effective". Every offer (brief, MCP list, nudge) and every call writes one row (card, surface, task, offered/called/result/seconds saved vs a recorded hand baseline).
  Done when: after one lane, `sampo card report` prints per card offered, called, applied, and hand-turns avoided, and a card never called in 30 offers is flagged.

- **Expose cards through `sampo mcp` as card_find, card_call and card_show** — FEATURE — value 5 — effort M — risk low — category: reach
  Why: Claude sessions can't see cards today; MCP has no card tools. Keep it to 3 tools with typed results so the tool list stays small.
  Done when: a Claude Code session in a fixture repo lists the three tools and a card_call returns an `applied` result with the checker's verdict.

- **Rank cards into every builder and reviewer brief, then score uptake** — FEATURE — value 5 — effort S — risk low — category: reach
  Why: builder briefs don't name cards though pick() already ranks them. Name the top 3 with an 80-character description and an example call line; the ledger scores uptake.
  Done when: a generated brief contains a "Cards" block, and the ledger shows offered vs called for that lane.

- **Fire a just-in-time nudge hook on hand-done card work** — FEATURE — value 4 — effort M — risk med — category: hooks
  Why: the moment of need is a Grep/Bash/Edit pattern a card replaces (outline, callers, none-guard). A PreToolUse hint, rate-limited to one per card per session, says "card py-callers does this in one call".
  Done when: a test session running grep for callers gets exactly one hint, and a second identical grep gets none.

- **Autopsy every offered-but-ignored card with `sampo card why-not`** — FEATURE — value 4 — effort M — risk low — category: feedback
  Why: the system learns nothing from misses today. Replay the transcript: was the description unmatched, were the inputs awkward, did the checker refuse? Output feeds description tuning against a reach set (like the playbook T-1620 idea).
  Done when: why-not on an ignored offer names one of a fixed set of causes and files a tuning task for description misses.

- **Turn the 36 audit cards into pre-land gates with a one-line fix output** — FEATURE — value 4 — effort M — risk low — category: gates
  Why: css-/html-/json-* audits are authored but unused; the land train already runs shape stages. A gate failure prints the exact `sampo card call` that fixes it.
  Done when: a lane touching a JSON file with a known defect fails the train stage and the message contains a runnable card call.

- **Generate a card menu for every harness (AGENTS.md, GEMINI.md, opencode rules, SKILL.md)** — FEATURE — value 4 — effort S — risk low — category: harness reach
  Why: the standing rule says Sampo isn't Claude-only; Codex, Gemini and opencode see none of the cards. Build the menu from card.json, regenerated on card change, with a CI check against drift.
  Done when: editing a card's purpose regenerates all four files and the drift test fails if one is stale.

- **Mine real sessions for new cards: repeated tool sequences become card requests** — FEATURE — value 5 — effort L — risk med — category: card supply
  Why: the user wants "a crap ton more"; the 92 requests are guesses. The 7,000+ lines of transcripts and the turn-cost measurements (T-5549 neighbours) show chores that cost agent turns. Count n-gram tool sequences that recur across sessions and feed them to cardauthor.grow, with the ledger as the acceptance test.
  Done when: the miner emits the top 10 repeated sequences from the last 100 sessions and at least 3 become cards whose tests pass confined.

- **Add a big-model tier: cards that return facts for Claude, not edits** — FEATURE — value 4 — effort M — risk low — category: card kinds
  Why: the stock is code readers and SVG drawers; big models want precomputed answers (who calls this, which tests cover this file, what the last 200 conflicts touched). Facts-kind cards run offline at commit time and cache to plain files.
  Done when: a `facts` card for hot files is read by a brief and cuts one measured grep turn in the A/B bench.

- **Run the cards-on vs cards-off bench on Claude too, every session** — PERFORMANCE — value 4 — effort M — risk low — category: measurement
  Why: bench exists only for local models; the user's ask names big models. A tiny S/M scenario, offline pass/fail plus cost and latency, answers "effective" for both arms.
  Done when: `sampo card bench --arm claude` prints a paired turns/cost/latency delta on one scenario with n≥5.

- **Wild: Cards as a self-pricing market that Claude bids on** — FEATURE — value 3 — effort L — risk med — category: wild
  Why: wild. Each card publishes its measured cost (seconds, tokens) and success rate; at a task's start, an orchestrator "buys" the cheapest card set that clears the task's checks and records the saving. Cards that never win get retired or rewritten.
  Done when: a task brief shows a priced card plan and the ledger reconciles predicted vs actual turns.

- **Wild: Expose every card as an executable `sampo-NAME` on PATH with tab-completion and --help from card.json** — FEATURE — value 3 — effort S — risk low — category: wild
  Why: wild. Any harness, any model, and any human can call a card with no MCP or skill discovery; shell history becomes free usage data.
  Done when: `sampo-py-callers --help` prints the input schema and a call runs the same confined path as `sampo card call`.

- **Wild: A pre-call oracle — cards propose themselves from the diff as "ghost edits" shown before the model writes anything** — FEATURE — value 4 — effort L — risk high — category: wild
  Why: wild. On a prompt, run all applicable generators in scratch, show the checker-passed diffs as ready-made options, and let the model accept one with one call. Reach by default rather than discovery.
  Done when: for a seeded none-guard defect, the session's context contains the passed diff before the model's first edit, and accepting it applies the same bytes.

- **Wild: Local models write cards for Claude overnight against the ledger's miss list** — FEATURE — value 4 — effort M — risk med — category: agents
  Why: wild; cardauthor.grow already goes local-first. Point it at ledger misses and ignored-offer autopsies each night, gated by confined tests and a cold review, so supply tracks real demand.
  Done when: one unattended night turns at least 5 misses into cards that pass tests, each linked to its originating miss.

Next question: Which of the card calls would a Claude session have made by hand anyway (hand baseline), so saved turns are measured rather than claimed?
Next question: What stops a large card store from bloating the tool list and briefs, and what is the budget in tokens per brief?
