# Brainstorm — lens: capability map

- **Serve diagnostic-code fix cards** — FEATURE — value 5 — effort M — risk low — category: fix cards
  Why: the pack has only one fix card (`py-none-guard`), and fix repeats produced only 4 card requests. Rust, TypeScript, Python and clippy diagnostics carry machine-applicable suggestions keyed by code (E0382, TS2322, F401). Big models and local models both waste turns on these. Assumption: the checker can run the repo's own compiler.
  Done when: `sampo card call fix-diag code=E0382 file=...` applies the compiler's suggestion in a fixture and the checker confirms the diagnostic is gone.

- **Add LSP-backed reader cards** — FEATURE — value 4 — effort M — risk med — category: code intelligence
  Why: the open item T-0788 (LSP for blast radius, references, renames) is deferred. `py-callers` is Python-only, so every other language has no reader card. One generic card family would cover them. Assumption: language servers are installed (missing ones return `environment`).
  Done when: `lsp-references` returns the same call sites as `grep` plus the type-resolved ones on a TypeScript and a Rust fixture.

- **Build a budget-fitted repo-map card** — FEATURE — value 4 — effort M — risk low — category: context
  Why: Aider's ranked repo map is the standard answer to "read less". Claude can call one card instead of ten reads, and a small local model fits it in a short window. The pack shows per-language outline cards but no ranked, token-capped map. Assumption: tree-sitter is available.
  Done when: `repo-map budget=2000` returns at most 2000 tokens, always includes the files named in the task, and is byte-stable on an unchanged tree.

- **Predict a task's files from the co-change graph** — FEATURE — value 4 — effort M — risk low — category: planning
  Why: the user asked for fewer merge conflicts and tasks need `scope=`. The git history already says which files change together, and the card could give scope hints to `sampo task set`. Assumption: history is deep enough on the project.
  Done when: on 50 closed tasks, the predicted scope contains at least 70% of the files actually touched.

- **Add an allowlisted-egress card tier** — SECURITY — value 3 — effort M — risk med — category: sandbox
  Why: cards run with no sockets, so any card that needs OSV, advisories, GitHub run logs or docs cannot exist. A declared host allowlist, off unless the user turns it on, would unlock a whole class without opening the jail. Assumption: Landlock plus a connect proxy can enforce per-host rules.
  Done when: a card with `egress: [osv.dev]` reaches that host and fails on any other host, and the default setting refuses it.

- **Ship an infra-config card pack** — FEATURE — value 3 — effort M — risk low — category: infra
  Why: the stock covers css, html, json and Python only, and the stack library names other areas. GitHub Actions, Dockerfile, compose, k8s and terraform files are where agents break things quietly. Assumption: the target repos have such files.
  Done when: `gha-audit` catches an unpinned action and a missing permissions block in a fixture workflow, and its checker rejects a false fix.

- **Ship a git-archaeology card pack** — FEATURE — value 3 — effort S — risk low — category: history
  Why: "why does this line exist", "which commit broke this test" (bisect with a named test) and "who last owned this" cost many turns by hand. Nothing in the pack covers history reading. Assumption: bisect cost is bounded with timeouts.
  Done when: `bisect-test` finds a planted breaking commit in a 40-commit fixture inside the card timeout.

- **Ship property-test and counterexample cards** — FEATURE — value 3 — effort M — risk med — category: verification
  Why: test-scaffold cards were suggested, but none produce counterexamples. A checker-style card that searches for an input breaking a stated property gives a big model hard evidence for its patch. Assumption: Hypothesis or an equivalent is available.
  Done when: `counterexample fn=... property=...` returns a failing input for a seeded bug and none for the fixed function.

- **Add a system-state reader pack** — FEATURE — value 3 — effort S — risk low — category: ops
  Why: the user's complaints (a core burned by the mod, CPU peaks, a 10-60 s page load) are all diagnosed by reading `ps`, `journalctl`, `ss` and load. A read-only card pack would let any agent do it consistently. Assumption: Linux first.
  Done when: `cpu-top by=process-tree` reports per-interval CPU, never lifetime CPU, and passes a fixture with a known busy process.

- **Add a UI screenshot-diff card** — FEATURE — value 3 — effort M — risk med — category: visual verification
  Why: T-0797 (verification via native tools: browser) is deferred, and there is an open question about deterministic screenshot grading. A card that pins the font, DPI and locale in its own headless render and returns a pixel-diff fact would be the first check for UI lanes. Assumption: Chromium is present.
  Done when: two renders of an unchanged page match byte for byte, and a one-pixel CSS change returns a nonzero diff with a bounding box.

- **Record and replay model-card responses (cassettes)** — FEATURE — value 4 — effort S — risk low — category: testing
  Why: a model card is one local-model call, so its `tests.json` is not deterministic and can't gate admission offline. Recorded responses keyed by input hash make model cards testable like VCR cassettes. Assumption: the model and prompt hash are part of the key.
  Done when: `sampo card test` on a model card passes with the engine stopped, and fails when the prompt changes without a re-record.

- **Wild: Add a binary and format inspector pack** — FEATURE — value 2 — effort M — risk low — category: inspectors
  Why: wild. SQLite schema and rows, zip and wheel contents, ELF imports, WASM exports and pcap summaries are things agents guess at. Each is a read-only fact card, and local models handle facts better than raw hex.
  Done when: `sqlite-schema file=x.db` returns tables and columns, and the same call on a corrupt file returns `bad_input`, never a crash.

- **Wild: Ship an adversary card that attacks the agent's own claim** — FEATURE — value 4 — effort L — risk med — category: verification
  Why: wild. Before `task finish`, a card takes the stated criterion and the diff and tries to produce a passing test that still shows it unmet, which is cheap and hard to game. The user's steers stress signals Sampo didn't author. Assumption: a local model can do the first pass.
  Done when: on 10 seeded "criterion met only on paper" diffs, it flags at least 7 and flags none of 10 genuinely correct ones.

- **Wild: Add a diagnostic-to-card flywheel from the user's own compiler output** — FEATURE — value 3 — effort M — risk low — category: authoring
  Why: wild. Every distinct diagnostic code seen in a session's tool output that has no fix card becomes a ranked card request, the same way a pick() miss does today. Request counts then follow what actually hurts. Assumption: diagnostics are parsed from `Bash` results.
  Done when: after a session with three new error codes, `sampo card requests` lists them with occurrence counts.

- **Wild: Make an offline docset card for installed library versions** — FEATURE — value 3 — effort M — risk low — category: docs
  Why: wild. Dash-style docs built from the exact installed package versions (signatures, deprecations) answer "does this API exist in my version" without the web. It helps a local model that can't recall the API and a big model that guesses at it. Assumption: generated from docstrings and type stubs.
  Done when: `api-sig pkg=requests name=Session.request` returns the installed version's signature and notes a removed parameter in a fixture.

Next question: Which of these cards would a big model call without being told, and what is the cheapest experiment that shows it?
Next question: Which areas of work have no card and no request yet, and how would we find them without the user listing them?
