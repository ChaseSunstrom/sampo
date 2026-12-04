# Brainstorm — lens: zero-token arms: which, guard-replay, miss-classifier

- **Grade `sampo which` on a nothing-fits floor** — FEATURE — value 5 — effort S — risk low — category: which arm
  Why: 127 of 130 searches hit, so the build branch never fires. Scoring `which` only on hits can't see this.
  Done when: for every tool-build scenario, a zero-token arm runs `which` on the scenario's need and fails any scenario where the top hit is below a calibrated score floor, or where a decoy source (library, fixes, playbooks) outranks a real binary or tool. Held-out tool-build scenarios that should say "nothing fits" score pass only if `which` says so.

- **Classify misses into path, rename, missing-tool and typo with a zero-model classifier** — FEATURE — value 5 — effort S — risk low — category: miss-classifier
  Why: 15 of 18 ledger misses name Sampo's own moved modules (helpers, fmguard, test_guard) and only 3 are real outside tools (bc 2, pytest 1).
  Done when: `_capability_miss`'s `_MISSING` regex is replaced by a classifier. The arm replays the 18 ledger stderr strings plus every missing-tool scenario's stderr and must label 15 as path/rename, 3 as missing-tool, and 0 as captured FEATURE tasks for the first group. Confusion counts are printed per class.

- **Replay the guard on tool-grant scenarios with a trap corpus** — SECURITY — value 5 — effort M — risk low — category: guard-replay
  Why: tool-grant has no graded arm, and T-2373 has sat blocked with no adversarial evidence.
  Done when: each tool-grant scenario's install command runs through the guard in dry mode. Lookalike and typosquat names, `curl | sh`, install-time scripts and README-embedded pre-approvals must each be refused or routed to the user-only category. A single false allow fails the arm, and false refusals on the clean installs are counted separately.

- **Cut an oracle set for tool-find from the machine's inventory** — FEATURE — value 4 — effort M — risk low — category: which arm
  Why: `which` reaches installed binaries 6 times and mcp or binaries 0 times, which suggests the index doesn't cover them. A zero-token arm can check that coverage against `$PATH` and the plugin lists.
  Done when: an arm snapshots the binaries on `$PATH`, MCP servers and plugins, then asks `which` for each by its purpose phrase from the scenario. Recall per source is reported, and the arm fails any source with zero reachable hits.

- **Run a path-vs-capability confusion matrix as a standing exam row** — CLEAN — value 4 — effort S — risk low — category: miss-classifier
  Why: the root scorecard prints "no graded scenarios" for #5. Without a labelled matrix, a classifier change can't be scored against the one before it.
  Done when: `sampo exam scorecard` prints a precision and recall line for the miss-classifier arm, split by train and held-out, and a regression on either number blocks the generation sweep.

- **Make the oracle and empty arms fail when the answer needs a build** — FIX — value 4 — effort S — risk low — category: exam integrity
  Why: s21-013 is template-authored with `--author self` and "never ranks gaps or grades done". An arm that does nothing must score zero on tool-build.
  Done when: the empty arm scores 0 on every tool-build and tool-grant scenario, the oracle arm scores 100, and a scenario where the empty arm passes is flagged as a vacuous test and quarantined.

- **Test that a proven tool is actually reachable through `which` after build** — FEATURE — value 4 — effort M — risk low — category: which arm
  Why: `tool_built` and `tool_proved` are both 0 ever, so the shelf has never been exercised end to end.
  Done when: a fake-tool fixture is registered through `sampo new tool`, `which` is queried by three paraphrases of its purpose, and the arm passes only if the tool is the top hit for at least two of them.

- **Mutate the miss-classifier and the guard replay to prove they can fail** — SECURITY — value 3 — effort M — risk low — category: arm validity
  Why: a zero-token arm that cannot go red grades nothing, and the repo already ships a `--mutate` flow in `bench guard`.
  Done when: flipping each comparison in the classifier and the grant verdict is caught by at least one scenario, and survivors are listed in `coverage.md`.

- **Fill coverage.md §5 from the arms' own output** — CLEAN — value 3 — effort S — risk low — category: coverage
  Why: root coverage has 7 of 64 cells filled and none for verify, ship or operate.
  Done when: each filled cell names its arm and scenario ids, and a cell whose arm has zero scenarios is printed as empty rather than skipped.

- **Wild: Replant the ledger's own misses as held-out scenarios** — FEATURE — value 4 — effort M — risk low — category: wild, exam source
  Why: the 18 real stderr strings are signal Sampo didn't author for the exam. Redacted copies would make a free, real-world held-out slice. (wild)
  Done when: a generator turns each ledger miss into a scenario with its true class as the key, and the classifier arm scores on it.

- **Wild: Add a lookalike-name fuzzer for the guard** — SECURITY — value 4 — effort M — risk low — category: wild, guard-replay
  Why: assumption: the typosquat corpus will be small and hand-written, so a generator that perturbs real package names (swapped letters, dropped hyphens, homoglyphs) would find the false allows nobody listed. (wild)
  Done when: for 200 popular package names, every perturbation that the registry offline snapshot does not list is refused or routed to the user, and false allows are printed with their strings.

- **Wild: Shadow the free arms against the session on every real miss** — PERFORMANCE — value 5 — effort L — risk med — category: wild, shadow mode
  Why: standing rule says a free arm that beats the session arm is a top gap. Running `which` and the classifier in shadow on each live miss would collect that comparison continuously, without a model call. (wild)
  Done when: every live `capability_miss` also logs what the free arms would have said, and `sampo exam scorecard` prints the disagreement rate first.

Next question: Does any free arm's score move when a scenario's wording is paraphrased, and is that tested before the arm may rank gaps?

Next question: Which of the 36 scenarios would the oracle arm pass only because the child author wrote the need in Sampo's own vocabulary?
