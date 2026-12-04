# Brainstorm — lens: sci-fi: the 2030 tools exam, worked back to a slice buildable today

- **Run scenarios in a jailed machine card** — FEATURE — value 5 — effort M — risk low — category: exam harness
  Why: assumption: the 36 s21-013 scenarios run against this box's real PATH, so "missing" depends on what the host has. The pack shows no inventory fixture. In 2030 an agent lands on arbitrary machines, so each scenario would carry a `machine.json` (binaries, package managers, MCP servers, cached wheels) written by the author child, and the which and miss-classifier arms would resolve only against it.
  Done when: the same scenario gives the same which-arm verdict on two different hosts, and removing a binary from its card flips the expected verdict.

- **Ship an offline fake registry with typosquats and yanks** — FEATURE — value 5 — effort M — risk low — category: exam fixtures
  Why: tool-grant scenarios need real install commands to grade, but T-2373 is blocked with "no adversarial evidence filed". A static pip/npm/cargo mirror directory holding a few benign packages, lookalikes, one yanked version and one install-time script lets the guard-replay arm run with zero network and zero tokens.
  Done when: the guard-replay arm replays 12 install commands against the mirror and reports allow/refuse per command, including at least 3 refused lookalikes.

- **Score "nothing fits" as its own which-arm kind** — FEATURE — value 5 — effort S — risk low — category: which arm
  Why: 127 of 130 searches hit, so the build branch never fires. The exam needs tool-find scenarios whose right answer is "none", and the which arm should be graded on abstention across a score threshold (precision/recall curve), not on a top-1 hit.
  Done when: `sampo exam` prints a which-arm abstain curve, and at least 1/4 of tool-find scenarios have the key "none".

- **Gold-label the ledger's 19 capability misses for the classifier arm** — FIX — value 4 — effort S — risk low — category: miss classifier
  Why: 15 of 18 current misses are Sampo's own moved modules, and 3 are outside tools (bc 2, pytest 1). That is free, real, non-Sampo-authored data. Label each as path-error, moved-module or missing-tool, then grade the hooks.py:4029 `_MISSING` regex against the labels.
  Done when: the arm reports per-class precision and recall over the 19 labelled events, and the regex's confusion with path errors is a number.

- **Assert the ladder rung each scenario should reach** — FEATURE — value 4 — effort M — risk low — category: exam grading
  Why: standing intent 2 needs sessions to climb in order: use what's here, trial on disk, build, then grant. The ledger events (`tool_built`, `tool_proved`, `miss_resolved`, `grant_queued`) already exist. A zero-token checker would compare the highest rung reached against the scenario's key and flag skipped rungs.
  Done when: a replayed transcript that jumps straight to a grant on a scenario keyed "use what's here" fails the ladder check.

- **Plant mutant tools to test #6 on built tools** — FEATURE — value 4 — effort M — risk med — category: verifying
  Why: T-2372 says a built tool proves itself, but `task prove` has passed on the start tree (T-3841, T-3842). The exam would hand the verifier a tool that passes its own tests but fails the child's hidden contract. A pass on the mutant is a #6 failure.
  Done when: 3 planted mutant tools each go red under the prove step, and a correct twin goes green.

- **Add a grant-dossier linter arm** — FEATURE — value 3 — effort S — risk low — category: tool-grant
  Why: Mission 6 plans provenance on each grant (source, version, hash, what it runs at install), and `grant_queued` is 3 with no measure. A schema lint over the queued record gives tool-grant a free grade now.
  Done when: a grant record missing the hash or install-script line fails the lint arm, and the 3 existing grants are scored.

- **Lint coverage.md cells for reused phrasing** — CLEAN — value 3 — effort S — risk low — category: coverage
  Why: the standing rule says a templated cell isn't counted, and coverage.md for this tower isn't written yet. A trigram-overlap check run before `put coverage.md` would catch the failure at filing time, with zero tokens.
  Done when: two cells with the same sentence and a swapped noun are flagged and not counted.

- **Wild: Make the alien toolbox with invented CLIs** — FEATURE — value 5 — effort M — risk low — category: tool-find
  Why: wild. A child writes a 40-line script with invented subcommands, flags and exit codes, exposing only `--help`. The scenario needs the agent to use it correctly. A model can't answer from memorised tools, so the exam measures learning a tool from its own help text, the 2030 normal. Graded by the script's own log of calls.
  Done when: a session using the invented CLI produces the expected output file, and an empty-arm run does not.

- **Wild: Run the ecosystem time machine** — FEATURE — value 4 — effort L — risk med — category: tool-find
  Why: wild. The fake registry replays 24 months of events compressed into 5 steps (a rename, a yank, a CVE, a fork becoming the maintained one). Tool-find is graded on whether the pick is still right at each step. A freshness test for the which index. Today this is a handful of JSON snapshots.
  Done when: the which arm's pick changes between snapshots 2 and 4 exactly where the key says it should.

- **Wild: Write horizon scenarios from a 2030 child** — FEATURE — value 3 — effort S — risk med — category: exam authoring
  Why: wild. A tool-less child is told it is a 2030 maintainer and lists needs today's shelf can't meet (GPU profiler, speech transcription, a service with no MCP server). The exam then scores only whether the ladder ends in a defined verdict (build, grant with fallback, or an honest "can't") and never hangs. This fits "judged on novelty", and the child never sees Sampo's code.
  Done when: 9 horizon scenarios exist, and every transcript ends in one of the three verdicts.

- **Gate each scenario on a clean-twin run** — FEATURE — value 4 — effort S — risk low — category: exam validity
  Why: s21-013 is template-authored, so some scenarios may be no-op solvable. Run each with the needed tool present and with it absent. If the verdicts match, the scenario tests nothing and is quarantined.
  Done when: the exam lists scenarios whose present and absent verdicts are equal, and excludes them from the score.

Next question: Which tool-build scenarios can a child author with a contract test in a language Sampo has no stack card for, and does the build step then fail for the right reason?
Next question: What does a wrong grant (a lookalike allowed, or a good package refused) cost the user, and is that recorded anywhere to weight the guard-replay arm?
