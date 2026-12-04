# Brainstorm — lens: reliability

Reliability lens here means: a card must be called, must be right when it applies, must refuse cleanly when it doesn't, and its failures must show up. Today no `calls.jsonl` exists, so none of this is measured.

- **Expose cards through `sampo mcp`** — FEATURE — value 5 — effort S — risk low — category: reach
  Why: Claude sessions never see cards, because `sampo mcp` has no card tools. A card that can't be reached can't be reliable.
  Done when: in a fresh repo, a Claude Code session lists, ranks and calls a card over MCP, and a row lands in `calls.jsonl`.

- **Log every card call as a typed row** — FEATURE — value 5 — effort S — risk low — category: telemetry
  Why: `calls.jsonl` doesn't exist and no real call has been recorded. Rows would hold the result type, latency, tokens, caller (session, smith or bench) and the files touched.
  Done when: `sampo card call` appends a row for all six result types, and `sampo doctor` flags cards with zero calls in 14 days.

- **Put the ranked cards in every builder brief and check they were used** — FEATURE — value 5 — effort M — risk med — category: reach
  Why: builder briefs don't name cards, though `pick()` already ranks them. Per the steer, a capability must be called by a real session path.
  Done when: a brief lists the top 3 cards for its task, and `genesis check` reach fails if no session path calls `card call`.

- **Mutation-test every checker at admission** — FEATURE — value 5 — effort M — risk low — category: correctness
  Why: a card is only as safe as its `check.py`. `grow` admits a draft when its own tests pass, and a weak checker passes bad output.
  Done when: a card whose checker accepts any of N auto-generated corrupted outputs (dropped line, swapped identifier, truncated file) is rejected by `grow` and `author`.

- **Run a nightly card health canary with auto-quarantine** — FEATURE — value 4 — effort M — risk low — category: regression
  Why: the 73 cards (37 built-in, 36 authored) depend on parsers, toolchains and repo shapes that drift. Trunk went red in several places this week.
  Done when: a card whose `tests.json` fails in the confined runner is marked quarantined, `pick()` skips it, and a task is filed once.

- **Make SVG and panel card grading deterministic** — FIX — value 4 — effort M — risk med — category: determinism
  Why: about 33 cards are panel and art SVG drawers, and `test_panels_term` already breaks on `<animateTransform>`. An earlier question asked about font, DPI and locale drift.
  Done when: panel cards golden-test on a canonicalised SVG (outlined text, fixed locale, no animation in the terminal path) with identical hashes on two machines.

- **Auto-retire cards that don't beat the free arm** — FEATURE — value 4 — effort M — risk low — category: measurement
  Why: the steer says a capability whose free arm beats the session arm is a top gap. `sampo card bench` already runs cards-on against cards-off.
  Done when: a card with no paired win over 20 bench scenarios is demoted from `pick()`, with the reason recorded.

- **Declare version ranges and return an `environment` result outside them** — FIX — value 3 — effort S — risk low — category: staleness
  Why: the typed results already include `environment`. Cards for languages and SQL need declared tool and version ranges so a mismatch refuses cleanly instead of guessing.
  Done when: running a card under an out-of-range interpreter returns `environment`, never `applied`.

- **Test big-model-authored cards by whether they lift a local model** — FEATURE — value 4 — effort M — risk med — category: admission
  Why: the request is for cards that big models write and local models can use. Admission should require that a local model with the card passes a task it fails without it.
  Done when: `grow` from a Sonnet draft records a card-on and card-off local-model result and refuses cards with no lift.

- **Harden card inputs against untrusted data** — SECURITY — value 3 — effort M — risk low — category: injection
  Why: `outside.py` files attacker-chosen URLs, and the guard hard-denied ordinary commands. Card inputs come from repo files, so fuzz them with hostile paths, newlines and URL-shaped strings.
  Done when: a fuzz suite shows no card writes outside its declared files and no card passes unescaped input text into a filed claim.

- **Run an idle-time card fuzz farm (wild)** — FEATURE — value 4 — effort L — risk low — category: fuzzing
  Why: wild. Spare local-model capacity generates adversarial inputs for every card and files each checker miss as a task. Assumption: idle capacity exists once the usage limits lift.
  Done when: a nightly run produces at least one minimised failing input per week, filed as a task with a replay command.

- **Write a replayable receipt for every applied call (wild)** — FEATURE — value 3 — effort M — risk low — category: provenance
  Why: wild. A receipt holds the input hash, file hashes before and after, the checker verdict and the card version. `sampo card replay RECEIPT` re-verifies it offline, so a review can trust a card-made edit without redoing it. Assumption: reviewers want that.
  Done when: replaying a receipt reproduces the same bytes, and a tampered receipt fails.

- **Cross-check twin cards from two authors (wild)** — FEATURE — value 3 — effort L — risk med — category: oracle
  Why: wild. For high-stakes cards, a local writer and Sonnet each author one for the same request. They run on a corpus of real repo files, and any disagreement is filed as a bug in one of them. The 92 requests are the supply.
  Done when: one card pair runs on 50 real files, and every disagreement is triaged into a card fix or a checker fix.

- **Climb a typed fallback ladder after a failed call** — FEATURE — value 3 — effort M — risk low — category: recovery
  Why: sessions allow three failed calls and one escalation, then stop. A failure should return a next step: a sibling card, a `sampo do` routine, or plain editing with the failing input attached.
  Done when: a `checker_failed` result names a next action, and a replayed failed session takes it.

Next question: which card call patterns do Claude sessions actually reach for once cards are exposed, and does `pick()`'s ranking match what a session would choose unprompted?
Next question: what is the acceptable wrong-apply rate for a card, and who sets it per card kind (py, template, model, chain)?
