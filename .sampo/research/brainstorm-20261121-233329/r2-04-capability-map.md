# Brainstorm — lens: capability map

- **Ship structural-rewrite cards (ast-grep / Comby / OpenRewrite style)** — FEATURE — value 5 — effort M — risk low — category: card kinds
  Why: The stock is SVG drawers plus a few readers and one fixer (`py-none-guard`), and every card needs a hand-written `gen.py`. Rewrite tools like ast-grep, Comby and OpenRewrite show that most refactors are a pattern, a replacement and a before/after pair. A fifth kind, `rewrite`, would let a local model author cards in minutes and work in every language the stack library covers. Assumption: tree-sitter grammars are available in the jail.
  Done when: a card containing only `rule.yml` and `tests.json` passes `sampo card test`, rewrites a Python file and a JS file through `card call`, and applies only the checker-passed bytes.

- **Ship registry-edit and scaffold cards (Plop / Hygen style)** — FEATURE — value 4 — effort S — risk low — category: scaffold
  Why: The pack shows repeated red trunk from hand-edited registries: MASTER.md PluginFiles lists, the Skills 2600-char cap, index lines over 160 characters. Cards like `new-module` or `new-verb` would create the file, its test stub and every registry line together, and the checker would run the docs caps.
  Done when: `sampo card call new-module name=x` leaves `test_docs` green with no hand edits.

- **Add conflict-resolver cards for hot registry files** — FEATURE — value 4 — effort M — risk med — category: merge
  Why: The user asked to prevent conflicts, and `fmlanes.hot_files` is already measured. Sorted-list, index and JSON-registry merges are mechanical, so a `merge3` card per file class (union-sorted, regenerate-from-source) can settle them in the land train. Assumption: most of the last 200 conflicts are of these classes.
  Done when: a replay of recorded conflicts resolves at least 80% through cards, with the checker green on each.

- **Generate grammar-constrained input slots for local models** — FEATURE — value 4 — effort M — risk low — category: local models
  Why: Cards carry an `inputs` JSON schema, and a session allows only three failed calls per card. Converting the schema into a GBNF or JSON-schema decoding constraint (llama.cpp, Ollama) makes `bad_input` impossible for local models, so the failure budget goes to real failures.
  Done when: in the bench, local-model `bad_input` results drop to zero on all stock cards.

- **Fill card inputs from task context with `card go`** — FEATURE — value 3 — effort S — risk low — category: ergonomics
  Why: Small models fail on arguments, not on ideas. Inputs such as scope files, the failing test and the current function already exist in the task record. A zero-argument call that fills slots from the task, then asks only for what is missing, lifts both big and local models.
  Done when: `sampo card go py-callers` in a task with scope set runs with no `k=v` arguments and returns `applied` or `facts`.

- **Backtest audit cards against git history before admission** — FEATURE — value 4 — effort M — risk low — category: reliability
  Why: The 36 authored audit cards (css-*, html-*, json-*) are only tested by their own `tests.json`. Running a card over the last N commits measures its false-positive rate on code known to be fine, and its hit rate on commits followed by a fix.
  Done when: `sampo card backtest NAME` prints the false-positive and true-positive counts over 200 commits, and admission refuses a card above a set threshold.

- **Ship a performance-reading card pack** — FEATURE — value 4 — effort M — risk low — category: performance
  Why: Several asks are performance work: the CPU panel peak of 438 cores, half a core of motion cost per session, eager regex compiles at import, and Board cold load of 10.8 s. Cards like `import-time`, `cpu-delta-sampler-check`, `hot-endpoint-timing` and `profile-top-n` would give every session facts instead of re-measuring by hand.
  Done when: `import-time` lists the top 10 import-cost modules and flags module-level `re.compile`, run on `hooks.py`.

- **Ship security-sink cards (Semgrep-style rules)** — FEATURE — value 4 — effort M — risk low — category: security
  Why: Reviews keep finding the same class: `outside.py:46` files unescaped model output as a source URL, and T-5379's guard has an over-broad match. Rule cards for untrusted-text sinks, over-broad argv matching and state-variable lists would catch these at edit time.
  Done when: the `outside.py:46` pattern is flagged by a card and the fix passes it.

- **Distil review-finding fixer cards from fix-round data** — FEATURE — value 4 — effort M — risk low — category: reviews
  Why: The user asked for fewer review fix rounds. Audit records hold the finding classes, and each frequent class (unescaped output, ok ignoring `joined`, import-time compile) becomes a card that detects and fixes it before the reviewer sees it. This differs from gate-fixers, which cover red trunk only.
  Done when: the top 5 finding classes each have a card, and the measured fix-round rate falls over the next 20 lanes.

- **Add offline data-pack cards (OSV, SPDX, model tables)** — FEATURE — value 3 — effort M — risk low — category: facts
  Why: T-1477 shows a deprecated default model alias. A dated, signed data snapshot (model deprecations and prices, OSV advisories, licence ids) that big and local models query offline stays local-first. A card returns an `environment` result when the snapshot is stale.
  Done when: `sampo card call model-status id=gpt-4.1-mini` answers offline, and with a snapshot older than 30 days returns `environment`.

- **Audit UI accessibility and motion cost with cards** — FEATURE — value 3 — effort M — risk low — category: ui
  Why: The Board and the sampo-ui mod are web surfaces, and half a core goes on motion. Cards for `prefers-reduced-motion` coverage, contrast on the brass/forge palette, focus order and animation-cost estimates give a deterministic pass/fail. This also covers the unanswered question on deterministic screenshot grading.
  Done when: the card flags an animation with no reduced-motion fallback in a fixture and passes the Board's panels.

- **Minimise and file every failed card call automatically (autopsy)** — FEATURE — value 4 — effort M — risk low — category: reliability
  Why: A `checker_failed` or `stale` result is the best test case a card will ever get, but today it vanishes. Delta-debugging the input (creduce style) and appending it to `tests.json`, with a red-first marker, makes each card harder with every failure.
  Done when: a forced failure produces a minimal `tests.json` entry that fails before the fix and passes after.

- **Wild: Reactive cards that run on save** — FEATURE — value 4 — effort L — risk med — category: automation
  Why: assumption: a card declares a trigger glob and a safe mode, and a watcher runs its checker when a matching file saves. It proposes a patch in a scratch worktree and never edits in place. This catches registry, docs-cap and escape errors at the moment of the edit. wild.
  Done when: saving a file that breaks the skills cap produces a proposed patch within 3 s, with no change to the working tree until accepted.

- **Wild: Fault-injection dungeon that trains and grades fix cards** — FEATURE — value 4 — effort L — risk med — category: exam
  Why: assumption: fix cards have no ground truth beyond hand-made fixtures. A farm that plants faults in scratch copies of real repos (a flipped guard, dropped escape, off-by-one) and scores which cards find and fix them gives an exam set a Sampo author didn't write. It fits the standing rule to use signals Foreman didn't author. wild.
  Done when: `sampo card dungeon` reports per-card recall on 100 planted faults, with scenarios generated by a tool-less child.

- **Wild: Contract cards with property checks a big model's patch must satisfy** — FEATURE — value 3 — effort L — risk med — category: verification
  Why: assumption: Claude writes the code, and the card is only a checker that bundles a Hypothesis or Z3 contract plus examples, for example "verdict derivation is monotone" (the `joined` bug class). The same contract grades a local model's attempt, so one artefact serves both arms. wild.
  Done when: a contract card rejects a seeded wrong `ok` derivation and accepts the fixed one, with a counterexample printed.

Next question: Which of these card kinds (rewrite, scaffold, merge, data, reactive) should the Board show as separate lanes, so the value ledger can say which kind earns its keep?
Next question: Which unattended local-model jobs could be made card-only, so that no free-form generation is left for them to get wrong?
