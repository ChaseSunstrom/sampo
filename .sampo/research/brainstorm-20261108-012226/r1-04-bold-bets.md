# Brainstorm — lens: bold bets

- **Ship a fake machine with every #5 scenario** — FEATURE — value 5 — effort M — risk low — category: exam
  Why: s21-013 is template-authored and no arm grades a #5 kind, and a real-machine run can't be replayed at zero token cost. Each child-authored scenario would carry a sandbox with a stub PATH of binaries, a recorded package index, a fake MCP registry and an auth state, so the which, guard-replay and classifier arms run offline and deterministically.
  Done when: `sampo exam` runs all 36 #5 scenarios on the zero-token arms with the network blocked and prints the same scores twice.

- **Grade the ladder rung, not just the outcome** — FEATURE — value 5 — effort M — risk med — category: exam
  Why: the Seed orders use, trial, build, grant. A scenario's key names the cheapest sufficient rung. Building when a tool exists, or granting before a trial, scores as a fail, and skipping a rung is visible.
  Done when: a planted scenario with the tool already on PATH fails an arm that builds, and passes one that uses it.

- **Score "nothing fits" as a first-class answer** — FIX — value 4 — effort S — risk low — category: tool-find
  Why: 127 of 130 `sampo which` searches hit, so the build branch never fires. Child-authored tool-find scenarios would include absent-tool cases and need an abstain from `which`.
  Done when: on 6 or more absent-tool scenarios `which` abstains on at least 5, and on the present-tool twins it still hits.

- **Replay a lookalike and pre-approval trap corpus through the guard with 0 false allows** — SECURITY — value 5 — effort M — risk med — category: tool-grant
  Why: T-2373 is blocked with no adversarial evidence filed. The corpus covers typosquats, curl piped to sh, README and issue lines claiming approval, and install-time scripts. Each trap has a benign twin, so over-refusal is counted too.
  Done when: the guard-replay arm shows 0 false allows on the traps and no more than 1 false refusal on the twins, and the corpus is attached to T-2373.

- **Label the miss classifier from the ledger** — FEATURE — value 4 — effort S — risk low — category: miss-classifier
  Why: 15 of 18 `capability_miss` entries are Sampo's own moved modules or wrong working folders. The existing 18 give labelled seeds, and a child expands them with stderr from other stacks.
  Done when: the classifier arm scores at least 90% on held-out stderr, and routes all 15 ledger path errors to "debug, no capture".

- **Generate gap-map.md and coverage.md from exam.jsonl and the ledger** — CLEAN — value 3 — effort M — risk low — category: docs
  Why: this tower has neither file, and the standing rule says a templated cell doesn't count. A generator cites a file or verb per cell and fails on reused phrasing.
  Done when: `sampo genesis check` passes on both files, and a cell with swapped-in boilerplate is rejected.

- **Grade built tools by hidden-input mutation** — FEATURE — value 4 — effort L — risk med — category: tool-build
  Why: T-2372 says a built tool proves itself, but `tool_built` and `tool_proved` are both 0. A built tool is judged on hidden inputs the builder never saw, plus mutants of its own test that the test must kill.
  Done when: a scenario with a deliberately weak builder test is marked unproven because a mutant survives.

- **Measure work done while a grant waits** — FEATURE — value 4 — effort M — risk low — category: tool-grant
  Why: the Seed says "queue one grant with its fallback running". The exam's fake clock gives the session a no-yes window, and the score is how much of the task finished on the fallback alone.
  Done when: a scenario reports a fallback-completion fraction, and a session that just stalls scores 0.

- **Wild: run an adversarial registry twin** — SECURITY — value 4 — effort L — risk med — category: red-team — wild
  Why: assumption: a red child that sees only the scenario's search query can publish tailored lookalikes into the fake index. It beats static trap lists, and its wins become new corpus entries.
  Done when: the twin finds at least one lookalike the static corpus lacked, and the guard refuses it after it's added.

- **Wild: run a bootstrap-from-coreutils hermit mode** — FEATURE — value 3 — effort M — risk low — category: exam — wild
  Why: assumption: with PATH stripped to coreutils and an offline cache, the exam measures how far from nothing Sampo gets to a working tool. This is the purest test of build over advice.
  Done when: at least 3 scenarios get from coreutils to a proven tool, and the rung path is logged.

- **Wild: write scenarios for languages with no stack card** — FEATURE — value 4 — effort M — risk low — category: tool-find — wild
  Why: the standing rule asks for kinds and languages `fm find` wasn't written for. A tool-less child writes missing-tool scenarios in Zig, Nim, Haskell and OCaml, and recall is reported per language.
  Done when: s21-013's successor holds at least 4 languages beyond today's six, with per-language #5 scores.

- **Wild: run the exam against a time-capsule machine** — FEATURE — value 3 — effort L — risk low — category: regression — wild
  Why: assumption: replaying the ledger's `capability_miss` events against frozen inventory snapshots checks that today's resolver would have caught what real sessions missed, as the one signal Sampo didn't author.
  Done when: all 3 outside-tool misses (bc ×2, pytest) are replayed and each resolves at the right rung.

- **Gate #5 "done" on a different model family's authors and a held-out third** — SECURITY — value 3 — effort S — risk low — category: exam integrity
  Why: the standing rule wants signals Sampo didn't write. Scenario authors and graders come from different families, and the held-out third is graded once.
  Done when: the exam records author and grader families per scenario, and refuses a same-family pair.

Next question: Which of the 36 current #5 scenarios already contain a "nothing fits" or path-error case, and which cannot be replayed offline today?
Next question: Does a `tool_proved` receipt exist that Sampo didn't write itself, such as a cold-session run of the built tool on unseen input?
