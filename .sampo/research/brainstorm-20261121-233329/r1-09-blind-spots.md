# Brainstorm — lens: blind spots

Class questions I asked of the whole project: "What is built but never reached by a session?", "Which surface has no first-paint or CPU budget?", "Which launch path escapes a policy?", "Where does untrusted text reach a record?", "Which hand-run chore does the lead repeat?" and "What turns trunk red between lands?"

Earlier question answered: the smallest card-gated scenario is `py-callers` on one fixed repo, local model versus Claude, scored offline by the card's own `check.py`, with cost and latency taken from the bench. That gives one pass/fail, cost and latency number per session.

- **Expose cards as MCP tools** — FEATURE — value 5 — effort M — risk low — category: card reach
  Why: `sampo mcp` has no card tools, and the stock cards are never seen by Claude Code sessions. That is the "exists ≠ used" gap in the ask.
  Done when: a Claude Code session lists `card_list`, `card_show` and `card_call` over MCP, and one call leaves a row in `calls.jsonl`.

- **Name ranked cards in every builder brief** — FEATURE — value 5 — effort S — risk low — category: card reach
  Why: `pick()` exists but briefs never name cards. Assumption: the brief builder can call `pick()` with the task scope.
  Done when: a fresh lane brief lists up to 3 cards for its task, and the report records which were called.

- **Report reach per card: exists, used, effective** — FEATURE — value 4 — effort S — risk low — category: telemetry
  Why: there is no `calls.jsonl`, and the 36 authored and 37 built-in cards have no usage evidence. This follows the standing rule that every capability needs a real session path.
  Done when: `sampo doctor` lists cards with zero calls over 14 days and cards whose call result was later reverted.

- **Mine cards from big-model sessions' hand-done chores** — FEATURE — value 5 — effort M — risk med — category: card growth
  Why: the lead's own turns show repeated manual steps (lens audit lines, stale affected reruns, closing mechanical blockers). The 92 card requests came mostly from local writers, not from where Claude actually spends turns. Assumption: transcripts are accessible to `fmcardmine`.
  Done when: running the miner on one session's transcript files at least 3 card requests, each with the repeated tool sequence cited.

- **Race every card against raw Claude and retire the losers** — FEATURE — value 4 — effort M — risk low — category: card quality
  Why: `bench` compares cards-on with cards-off only for local models. The ask is also to lift big models. Assumption: a Claude arm can be priced inside the budget.
  Done when: the scoreboard shows pass rate, tokens and seconds per card for local, Claude and no-card arms, and the worst card is flagged.

- **Check the docs caps at edit time, not only in the full suite** — FIX — value 4 — effort S — risk low — category: trunk health
  Why: T-5552 and T-5553 show `test_docs` caps (2699 against 2600 chars, MASTER index lines over 160 chars) turning trunk red after the lane passed.
  Done when: editing a capped file prints the remaining character budget, and a lane that exceeds a cap fails `sampo check` before landing.

- **Lint import-time work such as eager regex compiles** — CLEAN — value 3 — effort S — risk low — category: trunk health
  Why: `hooks.py:7514` `_REVIEW_BRIEF` compiled at import (`LazyPatterns`), which also hurts hook latency.
  Done when: a lint check flags module-level `re.compile` outside the allowed lazy wrapper, and `bench_hooks.py` shows no regression.

- **Serve the Board's last snapshot instantly and refresh behind it** — PERFORMANCE — value 4 — effort M — risk low — category: surface speed
  Why: T-5549 reports 10–60 s of "waiting for the first snapshot", with `/api/state?project=all` taking 10.8 s cold and an open page costing about a core.
  Done when: the page paints a cached snapshot under 500 ms with a stale badge, and an idle page uses under 5% of a core.

- **Mark every untrusted-text sink and escape it** — SECURITY — value 4 — effort M — risk med — category: injection
  Why: `outside.py:46` files an attacker-chosen URL as a claim source, and model output is unescaped in the same line. Other sinks of this class are likely.
  Done when: a sink inventory covers every writer of records built from web or model text, with a test per sink that feeds hostile input and checks it is escaped.

- **Test every model-launch path against the budget policy** — FIX — value 4 — effort M — risk med — category: policy coverage
  Why: T-5562 had to be asked for because subagents ignored the usage horizon. Agent, Workflow, `claude -p`, brainstorm children and smith are separate launch paths. Assumption: more than one of them still escapes it.
  Done when: a matrix test launches each path under a held pace and asserts the model downgrade, and any uncovered path fails the test.

- **Check verdict derivation with property tests** — FIX — value 3 — effort S — risk low — category: record truth
  Why: `run.py:3560` `ok` ignores `joined`, so a fully joined run reads red.
  Done when: a table test over joined, partial, skipped and timed-out runs matches the expected `ok` for each state.

- **Wild: let the big model teach the small one at session end** — FEATURE — value 5 — effort L — risk med — category: card flywheel
  Why: wild. Claude proposes cards for what it did by hand, a local writer drafts them, and a draft joins the store only when its tests pass in the confined runner (the existing `author` and `grow` path).
  Done when: a session ending produces at least one card that passes its tests, and a later local-model run uses it.

- **Wild: intercept a grep or read that a card answers in one call** — FEATURE — value 4 — effort L — risk high — category: reflex cards
  Why: wild. A PreToolUse hook sees the agent about to `grep` for callers, runs `py-callers` and returns the result, saving turns without the agent having to remember cards.
  Done when: on a fixture session the hook swaps 3 matching greps for card calls with the same answers, and the transcript shows fewer turns.

- **Wild: import third-party skill scripts as sandboxed cards** — FEATURE — value 3 — effort L — risk high — category: ecosystem
  Why: wild. The anthropics/skills `scripts/` directories could run through the exec-broker and Landlock jail as cards with typed inputs. Assumption: a script's inputs can be inferred well enough to write a schema.
  Done when: one imported skill script runs as `sampo card call` and passes the jail's no-socket check.

Next question: Which sessions' hand-run chores are never recorded anywhere, so no miner could find them (user's shell, second laptop)?
Next question: What does a card cost a big model in context (listing, schema and result tokens), and at what card count does listing them cost more than it saves?
