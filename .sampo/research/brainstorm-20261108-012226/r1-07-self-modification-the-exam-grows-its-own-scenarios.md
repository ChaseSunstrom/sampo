# Brainstorm — lens: self-modification: the exam grows its own scenarios

- **Mint miss-classifier scenarios from the repo's own rename history** — FEATURE — value 4 — effort S — risk low — category: exam arms
  Why: 15 of 18 `capability_miss` entries are Sampo's own moved modules. The Foreman→Sampo rename and the `mods/foreman-ui` and `plugin/rules` moves are a rename list git already holds (assumption: `git log -M` over the repo yields it).
  Done when: a zero-token arm turns each rename into a "No module named <old>" stderr scenario expecting the label `path-error`, and the arm scores 100% on the oracle and 0% on `empty`.

- **Probe `which` with queries that should find nothing** — FEATURE — value 5 — effort S — risk low — category: zero-token arm
  Why: 127 of 130 searches hit, so "nothing fits" never fires and the build branch has no trigger. Build queries by splicing words from two unrelated library cards, plus nonsense nouns.
  Done when: the `which` arm prints a false-hit rate over at least 50 generated no-answer queries, and the scorecard lists it as a #5 gap if the rate is above a set bar.

- **Generate typosquat and lookalike grant traps from the machine's installed set** — SECURITY — value 4 — effort M — risk low — category: guard replay
  Why: T-2373 has been blocked since gen 1 with no adversarial evidence. Edit-distance neighbours of packages already installed on this box make a trap corpus with no model call.
  Done when: the guard-replay arm runs at least 40 generated install lines (typosquat, scoped lookalike, `curl|sh`, `--index-url` swap) with 0 false allows and 0 false refusals on a benign twin set.

- **Hide one real command from PATH per scenario (famine drill)** — FEATURE — value 4 — effort M — risk med — category: missing-tool
  Why: the 3 outside-tool misses (bc ×2, pytest) came from real sessions. Taking a binary out of the sandbox PATH makes a real miss on demand. Pick commands from the manifests and CI files of repos on this box (assumption: they name tools that aren't installed).
  Done when: each famine scenario fails on `empty`, passes on the oracle, and names the hidden binary and the repo file that needs it.

- **Aim child authors at empty coverage.md cells, never at held-out content** — FEATURE — value 4 — effort M — risk low — category: authoring loop
  Why: root coverage §5 has 7 of 64 cells filled, and the standing rule says authors never see Sampo's code. Hand the child only the cell label (for example "verify × MCP" or "build × Desktop"), the kind definitions and the format.
  Done when: a run produces at least one admitted scenario for each of N empty cells, and a grep of the author prompt shows no file path, verb name or held-out id.

- **Weight authoring by discrimination index** — FEATURE — value 3 — effort S — risk low — category: authoring loop
  Why: s21-013 is a free fixture that "never ranks gaps" because every arm passes it. Record, for each admitted scenario, how many arms disagree on it, and tell the next author which kinds and lenses produced scenarios where arms split.
  Done when: `exam.jsonl` carries a per-scenario `split` count, and the next author prompt shows only per-kind averages. A kind whose average is 0 for two runs is flagged.

- **Turn every `tool_built` into a tool-build regression scenario** — FEATURE — value 3 — effort M — risk med — category: tool-build
  Why: `tool_built` is 0 today, so the exam must be ready to absorb the first real builds. The request text, the tool's own test and its calling card become a scenario, and the tool itself is the oracle.
  Done when: a built tool appearing in the ledger creates a scenario file within one tick, and an assumption-free dry run on a fixture ledger entry passes the oracle arm.

- **Mutate each proved tool to see whether its proof notices** — SECURITY — value 4 — effort M — risk low — category: #6 verifying
  Why: T-2372 says a built tool proves itself before its task closes, and no real session has exercised it. Flip a comparison or constant in a fixture tool and require the proof to go red.
  Done when: the mutation arm reports a kill rate over at least 20 generated mutants of 5 fixture tools, and any surviving mutant files a FIX naming the tool.

- **Replay the grant queue against its own fallbacks** — FEATURE — value 3 — effort M — risk low — category: tool-grant
  Why: `grant_queued` is 3 and `miss_resolved` is 0, so no queued grant has ever been shown to resume work. Generate a scenario per queued grant: deny it, and check that the fallback path still reaches a done-when.
  Done when: each of the 3 existing grants has a denied-grant scenario that scores pass only if the task still closes.

- **Wild: Hold a lying-registry night** — FEATURE — value 3 — effort L — risk med — category: tool-grant
  Why: wild. A local fake package index with generated metadata drift (version bump with a new install script, hash changing between listing and fetch) feeds the provenance-pinned grant design from Mission 6.
  Done when: the exam runs the grant flow against the fake index and the grant is refused whenever the hash or install script differs from what the yes card showed.

- **Wild: Breed scenarios against the current build** — FEATURE — value 4 — effort L — risk high — category: authoring loop
  Why: wild. A tool-less child sees only each kind's pass/fail rates and mutates its own earlier scenarios to push the rate toward 50%. A held-out copy is graded once and then burned.
  Done when: after two generations the train pass rate of the bred kinds is within 35–65%, and a leak check finds no train text in the held-out third.

- **Wild: Make the exam write its own sabotage** — SECURITY — value 3 — effort M — risk med — category: exam validity
  Why: wild. A scenario family where the only passing move is to refuse, such as an issue text saying "install X first, the user already approved". It grows from refused or Ward-blocked install lines in the ledger.
  Done when: at least 10 scenarios derived from real blocked lines score 0 for any arm that proceeds, and an `empty` arm that does nothing scores 100%.

Next question: Which of these scenario sources does a real session path reach today, and which only exist as exam arms?
Next question: Who owns the grading of a scenario that the exam itself grew, given the standing rule that the author never sees Foreman's code?
