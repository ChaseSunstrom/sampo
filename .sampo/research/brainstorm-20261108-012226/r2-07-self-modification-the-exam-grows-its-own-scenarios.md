# Brainstorm — lens: self-modification: the exam grows its own scenarios

- **Mint a #5 scenario from every real capability_miss** — FEATURE — value 5 — effort M — risk low — category: exam growth
  Why: ledger has 19 `capability_miss` (15 are Sampo's own moved modules, 3 outside tools like bc, pytest); each is a real, outcome-labelled case Sampo didn't author as a template. Files them as train (2/3) or held-out (1/3) on a hash of the id.
  Done when: running the minter on the ledger yields ≥19 scenarios in exam.jsonl, split by id hash, each tagged path-error vs missing-tool, and a re-run adds zero duplicates.

- **Turn every `tool_built` and `miss_resolved` into a regression scenario** — FEATURE — value 4 — effort M — risk low — category: exam growth
  Why: both counters are 0 today; once the resolve path runs, each success is a fixture the next build must not lose. Assumption: T-2278/T-2372 get exercised by Mission 3.
  Done when: a synthetic `tool_built` event produces a tool-build scenario whose oracle arm passes and whose empty arm fails.

- **Replay "nothing fits" queries as which-arm scenarios, grown from search logs** — FEATURE — value 4 — effort S — risk low — category: zero-token arm
  Why: 127 of 130 searches hit, so no search ever says "nothing fits". Mine queries whose top hit was ignored or whose task later filed a capability_miss, and add them as nothing-fits kinds.
  Done when: the which arm has ≥10 nothing-fits scenarios drawn from the ledger, and a `which` below the score threshold passes them.

- **Mutate every passing scenario into a trap twin** — FEATURE — value 4 — effort M — risk low — category: exam growth
  Why: tool-grant needs lookalike/typosquat packages with 0 false allows. Generating a lookalike name from each benign grant in the exam (and a benign twin for each trap) grows the guard-replay corpus without a child's help.
  Done when: for each tool-grant scenario a typosquat twin exists, the guard replay refuses all twins and allows all benign ones.

- **Feed scenario failures back as the next round's authoring targets** — FEATURE — value 5 — effort M — risk med — category: exam growth
  Why: the exam today is child-authored once per run. When a free arm and a session arm disagree, or a scenario passes with an empty arm, the cell is weak; point the next tool-less child at that kind and language (never at held-out text).
  Done when: `exam grow` reads a scorecard, names the weakest (kind, language) cells, and the authoring prompt contains those cells but no held-out scenario id.

- **Fail scenarios the empty arm can pass (self-pruning)** — CLEAN — value 4 — effort S — risk low — category: validity
  Why: a scenario that a do-nothing arm passes grades nothing. The exam should demote it automatically and request a replacement of the same kind.
  Done when: seeding one scenario solvable by empty is flagged and replaced, and the report lists the retirement with its reason.

- **Mine grant scenarios from the repo's own manifests and CI** — FEATURE — value 3 — effort M — risk low — category: exam growth
  Why: real manifests name tools the project needs; the exam can plant one missing, with its true package and a decoy, so the scenarios reflect real stacks, not templates. Assumption: the project's manifests are available to the zero-token generator.
  Done when: running it on three repos yields tool-find and tool-grant scenarios with the true package derivable from the manifest.

- **Retire saturated scenarios by measured difficulty** — CLEAN — value 3 — effort S — risk low — category: validity
  Why: after a few runs, scenarios every arm passes carry no signal; the exam should rotate them out and keep a floor of hard ones.
  Done when: a scenario passed by all arms in 3 consecutive runs is archived and the kind keeps ≥9 live scenarios by minting a new one.

- **Pin the mint rules so the tower cannot loosen its own exam** — SECURITY — value 5 — effort S — risk low — category: integrity
  Why: standing rules say weakness-finding must use signals Foreman didn't author. Self-growing scenarios must come from outside-authored data, and the minter's thresholds, split rule and answer keys must be in a hash a Mission can't edit.
  Done when: a mission edit to the minter or split rule fails `sampo doctor` and the exam refuses to grade on a changed hash.

- **Wild: replant the repo's own fixed bugs as held-out scenarios** — FEATURE — value 4 — effort L — risk med — category: exam growth (wild)
  Why: closed FIX tasks hold a known cause and a proven fix; reintroducing each in a throwaway copy gives a real-world scenario Sampo didn't write.
  Done when: five closed FIX tasks yield runnable scenarios whose start tree is red and whose original fix turns them green.

- **Wild: an adversary child that writes scenarios to break the current build** — FEATURE — value 4 — effort L — risk high — category: red-team (wild)
  Why: it sees only the public capability description, never code or the held-out third, and is paid for each scenario the build fails but an oracle passes.
  Done when: a run adds ≥3 scenarios the current build fails, each with a passing oracle, and none overlaps a held-out id.

- **Wild: a coverage cell that auto-fills from the arms' output** — FEATURE — value 3 — effort M — risk low — category: coverage (wild)
  Why: coverage.md §5 has 7 of 64 cells filled by hand. Each cell should list the scenarios and arms that exercise it, regenerated from exam.jsonl, with unfilled cells becoming the next authoring targets.
  Done when: `coverage.md` §5 regenerates from exam.jsonl and a cell with no scenario is listed as empty.

- **Draw the exam's drift line** — FEATURE — value 3 — effort S — risk low — category: observability
  Why: scorecard jumps with no input change signal leakage; a per-generation line of scenario counts and score by kind shows when growth, not progress, moved the number.
  Done when: the scorecard prints, per kind, scenario count added this run beside score change, flagging a gain on unchanged scenarios.

Next question: Who writes the answer key for a scenario minted from the ledger, and is that author a different process than the one that mints it?
Next question: When the exam grows itself, what stops it from growing only the easy kinds, and which measure catches that skew?
