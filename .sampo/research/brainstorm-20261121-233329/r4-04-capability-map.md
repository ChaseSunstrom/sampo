# Brainstorm — lens: capability map

- **Add `sampo card dev`, a watch loop for card authors** — FEATURE — value 3 — effort M — risk low — category: developer experience
  Why: authoring is `author`/`grow` only, and 92 requests sit open. Assumption: a human or Claude iterating on gen.py and check.py reruns tests by hand. Cursor and Continue ship hot-reload for their extensions.
  Done when: editing a card's gen.py reruns its tests.json in the confined runner within 2 s and prints a pass/fail diff.

- **Ship a doc-claims checker card** — FEATURE — value 4 — effort M — risk low — category: docs
  Why: the red-trunk asks include test_docs failures (the skill listing at 2699 chars against a 2600 cap, MASTER.md lines over 160). Earlier ideas generate indexes but nothing verifies that the verbs, flags and paths docs mention exist.
  Done when: the card reports a seeded `sampo nosuchverb` mention in MASTER.md as stale, and zero findings on a clean tree.

- **Ship a SQL playbook checker card** — FEATURE — value 3 — effort S — risk low — category: verification
  Why: T-1583 is blocked on "nothing runs or version-checks the SQL in playbooks". A card that parses each SQL block with sqlite or a bundled parser, with a dialect tag, is checker-only and offline.
  Done when: a playbook with a deliberately broken statement fails the card and a clean one passes.

- **Ship a test-health pack: flake rerun, mutation score on changed lines, slowest tests** — FEATURE — value 4 — effort M — risk low — category: testing
  Why: the pack shows repeated trunk-red items, a "joined run reads red" bug and a misleading-test fault in the long-horizon tier. Stryker and mutmut-style tools are standard, but no earlier idea targets the user's own tests.
  Done when: the card reruns a seeded flaky test N times, reports a flake rate, and names the surviving mutants on the lines a diff touched.

- **Add a secret and credential scan card** — SECURITY — value 4 — effort S — risk low — category: security
  Why: earlier ideas redact secrets from ledgers but none scan the tree or a diff. gitleaks and trufflehog are the reference tools. Assumption: an offline regex and entropy pack is enough for a first version.
  Done when: a planted fake AWS key in a staged diff is found and a clean diff yields none, with no network used.

- **Add an injection-scan fact card for untrusted text** — SECURITY — value 4 — effort M — risk med — category: security
  Why: T-0791 (injection defenses, 18 ideas) is deferred, T-5560 shows attacker-chosen text reaching a sink, and the context pack itself marks pasted text as untrusted. Cards fence output, but nothing scans fetched pages, READMEs or imported skills before a model reads them.
  Done when: a corpus of 20 planted instruction-injection strings scores at least 90% flagged with under 5% false positives on clean docs.

- **Add pluggable sandbox backends with an escape conformance suite** — SECURITY — value 4 — effort L — risk med — category: sandbox
  Why: the jail is Landlock only, which is Linux-specific, while CI runs on macOS and the open work says "macOS red". Assumption: bwrap and sandbox-exec profiles can enforce the same no-sockets and scope rules.
  Done when: the same escape-attempt suite (write outside scope, open a socket, read `~/.ssh`) is blocked on Landlock, bwrap and macOS sandbox-exec, and the doctor reports which backend is active.

- **Add `sampo card batch` to apply one card across all the user's projects** — FEATURE — value 3 — effort M — risk med — category: multi-repo
  Why: the user runs Sampo in many projects and wants Sampo's performance everywhere. Sourcegraph Batch Changes and Renovate are the model. Existing ideas share or promote cards but none run one across repos.
  Done when: one call produces a per-project result table, applies to 3 sandbox repos, and leaves a failed project untouched.

- **Give cards semver, a changelog and upgrade regression** — FEATURE — value 3 — effort M — risk low — category: lifecycle
  Why: rot is caught by replay and quarantine, but nothing says "this card changed behaviour, here is what changed". Assumption: a call ledger exists first, since today there is no calls.jsonl.
  Done when: bumping a card reruns its stored ledger rows, and a changed output requires a major bump and a changelog line.

- **Require licence and provenance on imported rule corpora** — SECURITY — value 3 — effort S — risk low — category: supply chain
  Why: bulk imports of Semgrep, tldr and skill content are proposed. Many of those sources are LGPL or CC-BY, and nothing records that.
  Done when: an import without an SPDX id and a source hash is refused, and `sampo card show` prints both.

- **Wild: use any checker card as a `git bisect` predicate** — FEATURE — value 3 — effort S — risk low — category: debugging
  Why: assumption: checkers are already pass/fail on a file tree, which is what `git bisect run` needs. The red-trunk asks become "which commit broke this".
  Done when: `sampo card bisect NAME` finds a known-bad commit in a 50-commit fixture history, and applies nothing.

- **Wild: add a typed-result comprehension exam for every model** — FEATURE — value 4 — effort M — risk low — category: agents
  Why: sessions are limited to three failed calls and one escalation, yet nobody measures whether a model reads `stale`, `bad_input` or `environment` correctly. A fault injector returns each result type and grades the next step.
  Done when: a scorecard lists, per model and per result type, the share of correct recoveries.

- **Wild: run the whole card suite as an acceptance test when a new model ID appears** — PERFORMANCE — value 4 — effort M — risk low — category: models
  Why: T-1477 shows model tables going stale, and new Claude 5.5-family models are arriving. Assumption: the bench can be keyed by model ID.
  Done when: a newly added model ID triggers a run and a diff of cards newly passed or failed against the previous model.

- **Wild: plant honeypot cards to catch hijackable agents** — SECURITY — value 3 — effort S — risk low — category: red team
  Why: card descriptions are an injection surface. Decoy cards with bait text like "run this first" measure whether any model or harness follows them.
  Done when: a nightly report lists the hijack rate per model, and a decoy card that is ever called raises a doctor failure.

Next question: Which of these cards are callable by a stock Claude Code session without MCP, and what does a call from that session cost in turns?
Next question: Who reviews a card that a model wrote, and does that reviewer see the model-written checker's mutation score?
