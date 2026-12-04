# Brainstorm — lens: bold bets

- **Backtest every card against git history** — FEATURE — value 5 — effort M — risk low — category: evidence
  Why: no calls.jsonl exists, so there is no value signal at all. Card use also can't start until a card has shown value, and waiting for real calls could take weeks. Replaying each card's generator on the repo's past commit states and comparing its output with the real diff that followed gives instant hit, miss and false-positive rates for all 73 cards.
  Done when: `sampo card backtest --last 200` prints per card the commits where it applied, matched the real change, or produced a wrong change, and writes a ledger row for each.

- **Run a card-coverage exam with a tool-less child** — FEATURE — value 5 — effort M — risk low — category: coverage
  Why: the steers require exam scenarios from a child that never sees Sampo's code. The ask is "all possible areas", and the 92 requests are the stock's own self-view. Have a child write 300 realistic chores per area, then score what fraction `pick()` matches with a card that passes its tests. Misses file card requests, and the scoreboard says which areas are empty.
  Done when: `sampo exam cards` prints coverage per area and language, with the held-out third reported separately.

- **Compile plans into ephemeral card chains for a local executor** — FEATURE — value 5 — effort L — risk med — category: big-to-small
  Why: chain is already a card kind, and the Session limits a local model to three failed calls per card. Claude plans a task as a JSON chain of existing card calls with checker gates between steps. A local model then executes it mostly unattended, and anything that fails escalates to Claude with the exact failed step. This turns the big model into a planner and the local model into a checked runner.
  Done when: a task from the bench passes with Claude emitting only the plan (under N tokens) and a local model doing every card call.

- **Distil verified card calls into a local-only training and few-shot bank** — FEATURE — value 4 — effort L — risk med — category: local models
  Why: every passed call is an (input, output, checker pass) triple. Model cards are one local call with an output schema, so these triples are exactly the training format. Retrieved as few-shot examples they lift small models immediately. An optional overnight adapter fine-tune would stay on the owner's hardware.
  Done when: bench arm "cards + shots" beats "cards" on the same local model, with data never leaving the machine.

- **Run speculative card calls while the model thinks** — PERFORMANCE — value 4 — effort M — risk low — category: latency
  Why: a Claude turn takes seconds, and facts cards are read-only and jailed. Rank the cards likely to be needed from the transcript tail (open task, files named), run them in scratch, and cache the results by file hash. A real call then returns instantly, and a hit or miss is logged to prove the guess rate.
  Done when: median `card call` latency for fact cards in a session drops, and the log shows the speculative hit rate.

- **Route mechanical work to cards when the usage pace holds** — FEATURE — value 4 — effort M — risk low — category: budget
  Why: T-5562 downgrades subagents to Haiku when pace holds, but a card call costs zero paid tokens. Before downgrading, check whether a card covers the work (rank, then the checker's pass history) and send it there. Report the dollars the cards saved in `sampo budget`.
  Done when: with pace holding, an Agent launch for a card-covered chore is answered by a card call, and `sampo budget` shows the saving.

- **Emit a card index for every harness** — FEATURE — value 4 — effort S — risk low — category: reach
  Why: Claude Code never sees cards, and the standing rule says Sampo isn't Claude-only. Generate a short, capped card section for AGENTS.md, GEMINI.md and the opencode config, plus MCP tools, from one source. Tie it to T-0335 to T-0337 (blocked harness work) as a read-only fallback that needs no grants.
  Done when: a fresh Codex session lists and calls a card with no Sampo plugin installed beyond the index and `sampo` on PATH.

- **Red-team the card jail with child-written escape cards** — SECURITY — value 4 — effort M — risk low — category: jail
  Why: cards run model-written gen.py under Landlock, rlimits and no sockets, and the bold bets here (marketplace imports, skill scripts) widen that attack surface. A tool-less child that never sees the jail's code writes cards that try to read outside scope, write after the checker, or exhaust resources. Every successful escape becomes a permanent regression test.
  Done when: the escape corpus runs in `plugin/tests`, and an escape that succeeds fails the suite.

- **Add per-card SLOs to `sampo doctor`** — FEATURE — value 3 — effort S — risk low — category: observability
  Why: results are typed (applied, bad_input, checker_failed, stale, environment), so failure budgets are computable. A card whose `stale` or `checker_failed` rate exceeds its budget is quarantined, and doctor names it with the first failing input.
  Done when: doctor lists cards over budget with their rates, and quarantined cards drop out of `pick()`.

- **Wild: expose cards as a virtual file view any agent can read** — FEATURE — value 5 — effort L — risk med — category: harness-agnostic
  Why: assumption: every harness reads files. A read-only mount or generated paths such as `.sampo/view/callers/foo.py.md` or `outline/x.rs.md` run the card on read. That gives Codex, Gemini and opencode cards with no integration at all, and Claude's Read tool gets them too.
  Done when: `cat` on a view path returns the card's facts, and an unmodified Codex session uses one.

- **Wild: evolve cards by selection** — FEATURE — value 4 — effort L — risk med — category: autonomy
  Why: fitness is available (tests.json, the backtest, the checker pass rate) and a local writer already drafts cards. Overnight, mutate low-fitness cards' gen.py with a local model, keep a mutant only if it beats its parent on the backtest and passes the mutation-tested checker, and keep the lineage.
  Done when: after one night, at least one card's fitness rises and the run records parent, mutant and score.

- **Wild: make a card out of any shell one-liner you run twice** — FEATURE — value 4 — effort M — risk med — category: capture
  Why: the user's chores cost agent turns. A shell hook spots a repeated pipeline (same shape, different arguments), and a local writer lifts it into a typed card whose checker is the pipeline's own exit status plus a before/after file check. It joins the store only if its tests pass.
  Done when: the third run of a repeated pipeline produces a card request, then a passing draft.

- **Wild: make the card library its own tutor for small models** — FEATURE — value 3 — effort M — risk low — category: bench
  Why: assumption: the library is graded work. Find the smallest local model that passes each card's tests, write that tier into the model tables (T-1477 is a stale table), and have `sampo code` pick it per card automatically.
  Done when: `sampo card show NAME` states its minimum passing model, and smith routes to it.

Next question: what is the actual rate at which a Claude session's turns match a card, measured on a replay of recent transcripts, so we know whether more cards or better ranking is the bottleneck?
Next question: which card consumers (Claude, Codex, local smith) fail for reasons other than card quality, such as the guard denying the call or an input-schema mismatch?
