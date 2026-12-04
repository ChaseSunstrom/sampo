# Brainstorm — lens: approaches

Earlier brainstorms covered mining, ledgers, nudges and nightly duels. This pass is about other ways to get card breadth cheaply. The evidence is that 37 stock cards, mostly SVG drawers, have no recorded real calls.

Answering one left-over question: the smallest card-gated scenario is `py-outline` on a held-out repo, scored with no network. It gives pass/fail, tokens and latency for local versus Claude.

- **Burst-author the grid while limits are lifted** — FEATURE — value 4 — effort M — risk med — category: authoring
  Why: the pack says usage limits are lifted for now and 92 requests sit unfilled. This differs from `grow --drain` because it is a time-boxed parallel push: one lane per coverage-grid cell, each admitted only through the confined runner plus a mutation test. Trade-off: breadth comes fast, but weak cards flood in unless admission is strict.
  Done when: one run adds at least 40 cards across at least 8 areas, each with passing tests and a killed mutant.

- **Derive cards from the CLI's own verbs** — FEATURE — value 4 — effort S — risk low — category: reuse
  Why: Sampo has many read-only verbs (state, recall, outline, sym, lib), and `sampo mcp` already exposes some. A script reads each verb's argparse spec and emits a `card.json` with an inputs schema, kind `py` and no authoring. Trade-off: the schemas are shallow, but it gives instant breadth and consistent naming.
  Done when: `sampo card list` shows a card for every read-only verb, and `sampo card call` on one matches the verb's output byte for byte.

- **Turn each project's task runners into cards** — FEATURE — value 4 — effort S — risk low — category: reuse
  Why: Makefile targets, `package.json` scripts, justfile recipes and `.pre-commit-config.yaml` hooks already encode that project's chores. Importing them as jailed checker or fact cards means every new project starts with cards. Trade-off: the jail may block builds that need the network, so those cards run as `environment` results. Assumption: most repos have at least one of these files.
  Done when: in a fresh repo with a Makefile, `sampo card list` names its targets and one runs confined.

- **Fan out outline, definition and reference cards per language from tree-sitter `tags.scm`** — FEATURE — value 4 — effort M — risk low — category: breadth
  Why: only Python has code readers (`py-outline`, `py-callers`). The community `tags.scm` files cover about 100 languages, so one generator plus a query file per language adds many cards. Trade-off: the results are structural only, with no type awareness. Assumption: the grammars can be vendored offline.
  Done when: `outline` and `callers` cards exist for at least 8 languages and pass golden tests.

- **Generate dependency-surface cards from the lockfile** — FEATURE — value 4 — effort M — risk med — category: local-model lift
  Why: local models hallucinate API signatures. A card that reads the installed package source and returns the real signature, docstring and deprecations answers offline, for every dependency. Big models save reads too. Trade-off: it needs a per-ecosystem reader (pip, npm, cargo). Assumption: installed sources are on disk.
  Done when: `card call dep-sig pkg=X name=Y` returns the true signature for a Python and a Rust dependency, with no network.

- **Gate new cards on the reach of old ones** — CLEAN — value 3 — effort S — risk low — category: doing less
  Why: "exists ≠ used ≠ effective", and no `calls.jsonl` exists. A one-in-one-out rule means a new card is admitted only after the deck's median real call count passes a threshold, or after a weakest card is retired. Trade-off: it slows the user's "crap ton" ask but stops shelf-ware.
  Done when: `sampo card author` refuses with the named blocker when fewer than half the cards have a real call.

- **Import tldr-pages as typed template cards** — FEATURE — value 3 — effort M — risk low — category: breadth
  Why: thousands of short command examples across git, tar, ffmpeg, docker, systemd and more become `template` cards with `{{placeholders}}` mapped to schema inputs. They are cheap for small models to fill. Trade-off: they are templates, not verified generators, and licence terms need checking (assumption: CC-BY).
  Done when: at least 200 template cards load, and 20 sampled ones pass a dry-run checker.

- **Ship a machine-doctor fact pack for the user's Arch box** — FEATURE — value 3 — effort S — risk low — category: ops area
  Why: T-0325 stalled on a missing `libappindicator-gtk3`. Read-only cards for pacman owners, missing shared libraries, systemd units, journal tails and listening ports cover the "all areas" ask beyond code. Trade-off: they are Linux and Arch specific.
  Done when: a card names the missing package for a failing binary and gives the install command.

- **Expose LSP code actions as parametric cards** — FEATURE — value 3 — effort L — risk med — category: refactors
  Why: T-0788 defers LSP work. Rename, extract and organize-imports already exist per language server, so cards need no hand-written codemods. Trade-off: server startup cost and a config per language.
  Done when: a rename card changes every reference in a two-file fixture and the checker passes.

- **Let a tagged function in the project become a card** — FEATURE — value 3 — effort M — risk med — category: authoring — wild
  Why: assumption: users and Claude already have scripts. A `# sampo:card` tag on a typed function builds the inputs schema from the type hints, and the function runs in the jail with no separate `gen.py`.
  Done when: tagging a typed function makes it callable via `sampo card call` with schema validation.

- **Add a "big" card kind that a local model calls to reach Claude** — FEATURE — value 3 — effort M — risk high — category: tiers — wild
  Why: the Session already allows one escalation. A typed, schema-bound call with a fixed price, off by default and enabled by an explicit setting, serves the ask that big models be part of the system. Trade-off: it spends paid usage and sends content out, so the setting and a redaction pass are mandatory.
  Done when: with the setting off the call refuses, and with it on a local session gets a schema-valid answer plus a cost row.

- **Run model cards on a second machine over the LAN** — FEATURE — value 2 — effort L — risk med — category: devices — wild
  Why: the yardstick already has a LAN-local arm. A laptop session calls cards while a stronger machine's local engine fills the model-card slot. Trade-off: it needs pairing and trust, and the work stays inside the LAN.
  Done when: a model card called on machine A runs on machine B and returns a schema-valid result with a latency row.

Next question: which of the new card sources (verbs, task runners, tree-sitter, dependency surfaces) actually gets called by a real Claude session in its first week?
Next question: can a card's input schema double as the guard's allow-list, so that offering a card is also the permission?
