# Brainstorm — lens: user value

Lens: user value. The gap is reach, not stock. 73 cards exist, `calls.jsonl` doesn't, and Claude Code sessions never see a card. Ideas 1-5 make cards used and measured, 6-9 add cards where evidence shows demand, and 10-13 are bigger bets.

- **Expose cards to Claude Code through `sampo mcp`** — FEATURE — value 5 — effort S — risk low — category: reach
  Why: the pack says `sampo mcp` has no card tools and only `sampo code` and the bench call cards. Add `card_rank`, `card_show` and `card_call`, typed and jailed, on the same path as `sampo card call`.
  Done when: a Claude Code session lists cards over MCP and applies `py-outline` on a fixture, and a record lands in `calls.jsonl`.

- **Log every card call and flag dead cards in `sampo doctor`** — FIX — value 5 — effort S — risk low — category: measurement
  Why: no `calls.jsonl` exists, so "used" can't be shown. Record card, caller (claude, smith, bench, hook), result type, tokens and latency. `doctor` names cards with zero calls after N sessions.
  Done when: one call from each surface appends a row and `doctor` lists a never-called card.

- **Put ranked cards into builder briefs and `sampo next`** — FEATURE — value 5 — effort S — risk low — category: reach
  Why: `pick()` already ranks cards for a task and a miss files a request, but briefs don't name cards. Add the top 3 with a one-line `call` example to `plugin/agents/fm-builder.md` output.
  Done when: a brief for a Python task contains `sampo card call py-callers …` and the call rate rises in the ledger.

- **Add a nudge hook that suggests the card at the moment of need** — FEATURE — value 4 — effort M — risk med — category: reach
  Why: models ignore listings but follow just-in-time hints. When the agent reads a file over N lines or greps for callers, a PreToolUse note says "`py-outline` returns this in ~200 tokens". Rate-limit it so it doesn't nag. Assumption: hook latency stays inside the `bench_hooks.py` budget.
  Done when: the hook fires once per session per card and the bench shows a hook p95 regression of 0.

- **Mine card requests from real agent turns** — FEATURE — value 5 — effort M — risk low — category: demand
  Why: the user measured chores costing turns (lens audits typed by hand, express-lane batching, stale affected runs). Rank repeated tool sequences from transcripts and `friction` by turns saved, then file them as card requests ahead of the 92 speculative ones.
  Done when: a weekly report lists the top 10 repeated sequences with turns-saved estimates and files the top 3.

- **Ship gate-fixer cards for the recurring red-trunk classes** — FEATURE — value 5 — effort M — risk low — category: chores
  Why: trunk went red repeatedly on the same kinds: skill listing over its 2600-char cap, MASTER.md lines over 160 chars, MASTER.md file lists out of sync, import-time regex compiles, a joined run read as red. A checker-confined card can fix each deterministically.
  Done when: the next occurrence is fixed by one `card call`, with its test failing before and passing after.

- **Wrap the ecosystem's standard tools as fact cards** — FEATURE — value 4 — effort M — risk low — category: breadth
  Why: the standing rule says detection isn't hand-written per language. Typed wrappers for ruff, clippy, tsc, eslint, go vet and shellcheck give structured findings a small model can act on. Stock is Python and SVG heavy, so the ecosystem gap is wide. Assumption: the tools are installed or queued through #5.
  Done when: a Rust, a TS and a Go fixture each return typed findings from a card.

- **Add checker-only "verifier" cards for big models** — FEATURE — value 4 — effort M — risk low — category: verification
  Why: Claude benefits less from generators than from cheap offline proof. Cards that check a claim (scope respected, no new import-time work, a docs cap held) and return typed pass/fail give reviewers evidence instead of prose. This also feeds the reviewer-lens-audit ask.
  Done when: a reviewer report cites a verifier card result instead of a hand-typed audit line.

- **Run a card-on/card-off arm with Claude and local models and keep a per-card value ledger** — FEATURE — value 5 — effort M — risk med — category: proof
  Why: "exists ≠ used ≠ effective". Answers the earlier question: use `py-none-guard`, which has a typed input and an offline checker, on a `failing-frame` fixture. Compare local vs Claude with and without the card, scoring pass, tokens and latency. Cards that don't earn their keep drop out of briefs.
  Done when: one command prints pass/cost/latency for four arms and the ledger demotes a zero-gain card.

- **Wild: pre-fetch cards at session start** — FEATURE — value 4 — effort M — risk med — category: zero-turn
  Why: assumption: read-only fact cards (outline, callers, failing frame) on the task's scope can run before the first turn and be injected as context, which costs the agent no turns. Wild.
  Done when: a session on a fixture task starts with the outline in context and the first tool call is an edit.

- **Wild: let merged lane diffs write cards** — FEATURE — value 5 — effort L — risk med — category: compounding
  Why: when a lane's fix repeats a class (4 requests already come from fix repeats), the grow pipeline distils the diff into a candidate card, tests it in the jail and files it. The fleet then learns permanently from its own landings. Wild.
  Done when: a landed lane produces a card that passes its tests and fixes a second, different fixture.

- **Wild: import skills and plugin scripts as jailed cards** — FEATURE — value 4 — effort L — risk high — category: ecosystem
  Why: anthropics/skills and marketplace plugins have `scripts/` dirs that are already small tools. Wrapping them with a schema and a checker inside the Landlock jail makes them safe and callable by local models. Answers the guard question: do these scripts trigger the exec-broker path? Wild.
  Done when: one third-party script runs as a card with no network and an unchanged-files check.

- **Wild: overnight card dreaming with a morning digest** — FEATURE — value 4 — effort M — risk low — category: unattended
  Why: idle local-model time can work through the request backlog, draft cards and keep only the ones that pass their tests, then report counts and the first call of each. Wild.
  Done when: a morning digest lists N drafted, M passing and K called in the first session.

Next question: What does a card call save a Claude session, in turns and tokens, compared with the same task done by reading and grepping, and does it justify the added tool-list size?
Next question: Which card kinds can a small local model call correctly on the first try, and which need a big model to choose the inputs?
