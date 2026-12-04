# Brainstorm — lens: approaches

- **Import rule corpora in bulk as cards** — FEATURE — value 5 — effort M — risk med — category: coverage
  Why: 37 stock cards, about 33 of them SVG drawers, cannot reach "a crap ton in all areas" by hand-authoring. Semgrep, ast-grep, ruff, clippy and OpenRewrite already hold thousands of vetted rules. A converter turns each rule into a card with a generated checker and the existing confined runner, so the work is plumbing rather than authoring. Assumption: the rule licences allow it.
  Done when: `sampo card import semgrep <pack>` yields at least 200 cards that each pass `sampo card test`, and the import shows per-language counts.

- **Add parametric card families (do less, cover more)** — FEATURE — value 4 — effort M — risk low — category: coverage
  Why: the authored stock is many near-duplicate `css-*`, `html-*`, `json-*` and `jsonl-*` audits. A card taking `lang=` and `query=` (tree-sitter query packs, one outline/callers/locate family) covers every language in `sampo lib` from one body. The trade-off is a bigger schema per card in exchange for far fewer cards to maintain and rank.
  Done when: one `outline` card answers on 6 languages with a test row each, and `sampo card list` shows one entry.

- **Rank the 92 card requests by replayed turn savings** — FEATURE — value 4 — effort M — risk low — category: demand
  Why: there are 92 requests, no `calls.jsonl`, and no signal for which card to build first. Replay finished tasks' transcripts offline at zero tokens, count the tool turns each candidate would have replaced, and build in that order. This differs from mining new cards in that it prices an existing backlog.
  Done when: `sampo card requests --by savings` prints a table with a turns-saved column computed from at least 50 finished tasks.

- **Write precomputed fact cards as plain files on post-commit** — FEATURE — value 4 — effort M — risk low — category: reach
  Why: Claude sessions never see cards, and the standing rule says Sampo must not depend on Claude Code. Having a post-commit hook materialise outline, callers and test-map facts into `.sampo/facts/*.md` gives any harness (Codex, Gemini, opencode) a `cat`-able card with no MCP and no call. The trade-off is staleness, handled by keying on a file hash.
  Done when: after a commit, `.sampo/facts/` has a fact file for each changed module, and a stale hash is flagged.

- **Expose two meta-tools only: `card_find` and `card_run`** — FEATURE — value 4 — effort S — risk low — category: mcp design
  Why: listing hundreds of cards as MCP tools would bloat every big model's context. Search-then-call progressive disclosure keeps the tool surface at two entries however large the stock grows. Assumption: models call `card_find` unprompted when the tool description says what it covers.
  Done when: `sampo mcp` lists 2 card tools, and a scripted session finds and runs `py-callers` through them.

- **Turn each steer's automatic check into a card** — CLEAN — value 4 — effort M — risk low — category: unify
  Why: the standing rules say every steer gets an automatic check (`fm decide --check`, `fm genesis sweep`). These checks are card-shaped (input, checker, typed result) but live in a separate store. Unifying them gives dozens of real cards with real reach, run by the sweep every generation. They are also the recurring red-trunk classes (docs caps, import-time regex compiles).
  Done when: `sampo card list --kind steer` shows each stored check, and `sampo genesis sweep` calls them via `card call`.

- **Constrain model cards with grammars from their input and output schemas** — PERFORMANCE — value 4 — effort M — risk med — category: local models
  Why: a model card is one local-model call with an output schema. Compiling the schema to a GBNF or JSON grammar for the local engine removes malformed output, so small models stop burning their three failed calls per card. Assumption: the local engine supports grammar sampling.
  Done when: on the bench, the `bad_input` and `checker_failed` rate of a 3B model on model cards drops against the unconstrained arm.

- **Mine SWE-bench-style failures to choose card areas** — FEATURE — value 3 — effort M — risk low — category: demand
  Why: `fmbenchswe` already exists in the repo, and `sampo card bench` compares cards on against cards off. Running the bench over failing instances names the task classes where local and Claude agents both stall, which is a demand signal Sampo did not author (matches the standing rule on outside signals).
  Done when: a report lists the top 10 failing task classes, each linked to a drafted card request.

- **Publish `card.json` as a spec with a one-file runner and conformance suite** — FEATURE — value 3 — effort M — risk med — category: ecosystem
  Why: Landlock jailing is Linux-only and the macOS CI is red on shared-temp problems. A small standalone runner plus a conformance suite lets other agents and other OSes host cards, and lets outsiders contribute them. Assumption: the card format is stable enough to freeze.
  Done when: a third-party script runs `py-outline` with the standalone runner and passes the conformance suite on macOS CI.

- **Keep the card catalogue line byte-stable for the prompt cache** — PERFORMANCE — value 3 — effort S — risk low — category: cost
  Why: a card index in every session's context is a recurring token cost for big models. A sorted, hash-stable one-line-per-card header, placed in the cacheable prefix and rebuilt only when the set changes, makes it nearly free after the first call.
  Done when: two consecutive sessions show the same index bytes, and a cache-read metric is nonzero for it.

- **Wild: compile cards to WASM so they run on any OS, in the browser and on a phone** — FEATURE — value 3 — effort L — risk high — category: runtime — wild
  Why: assumption: WASM gives a sandbox without Landlock, so a card runs from the live page and on mobile, and the macOS red goes away by construction.
  Done when: `py-outline` compiled to WASM returns the same facts as the jailed Linux run, from a browser tab.

- **Wild: write a `Card:` trailer on every commit** — FEATURE — value 3 — effort S — risk low — category: observability — wild
  Why: there is no `calls.jsonl`, so use is invisible. A `Card: name@hash` trailer makes git history a harness-agnostic ledger that `git log --grep` can query and the card league can count.
  Done when: a lane that called a card lands a commit whose trailer names it, and `sampo card usage --from-git` counts it.

- **Wild: train a small local model on card-call traces** — FEATURE — value 3 — effort L — risk high — category: local models — wild
  Why: assumption: once a call ledger exists, accepted calls (input, result) become training pairs. A LoRA on a 3B model that knows the card vocabulary should call cards correctly where untuned small models fail.
  Done when: the tuned model beats the base model's pass rate on the card-only bench by a margin set in advance.

Next question: What does one real Claude session do on its first turn with a card in reach, and what stops it from taking it?
Next question: Which cards would a user pay a local-model hour for, as opposed to ones a big model would never miss?
