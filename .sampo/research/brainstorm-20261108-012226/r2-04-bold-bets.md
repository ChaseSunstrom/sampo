# Brainstorm — lens: bold bets

- **Replay the ledger's 19 real capability misses as the #5 answer key** — FEATURE — value 5 — effort M — risk low — category: exam
  Why: 15 of 18 current misses are Sampo's own moved modules; 3 are outside tools (bc 2, pytest 1). Real, not Sampo-authored. Each becomes a scenario with a gold label (path / rename / missing-tool / typo), so a zero-token classifier arm and a `which` arm are graded on what actually happened.
  Done when: `sampo exam` prints per-label precision/recall for the miss-classifier on all 19, and the arm fails when it is swapped for "always missing-tool".

- **Grade `which` on a nothing-fits floor** — FEATURE — value 5 — effort S — risk low — category: exam
  Why: 127 of 130 searches hit, so the build branch never fires. Child-authored queries that should find nothing (invented tools, other-ecosystem names) check that the arm returns an honest miss.
  Done when: a which arm run over the nothing-fits scenarios scores 0 on a stub that always returns its top hit, and the real arm passes at least 80% of those scenarios.

- **Replay a lookalike and pre-approval trap corpus through the real guard** — SECURITY — value 5 — effort M — risk med — category: grant safety
  Why: tool-grant has no graded line; T-2373 is blocked with no adversarial evidence. Traps: typosquats generated from the machine's installed set, "already approved" lines in a README or issue, curl|sh, install-time scripts. Each is paired with a benign twin.
  Done when: the guard-replay arm reports 0 false allows on traps and at most one false refusal on twins, and a deliberately loosened guard turns the arm red.

- **Mutate the free arms to prove they can fail** — CLEAN — value 4 — effort M — risk low — category: exam validity
  Why: oracle and empty arms grade no #5 kind today. Each new arm (which, guard replay, classifier) gets a mutant (always-hit, always-allow, always-missing-tool) that must score below the bar.
  Done when: `sampo exam arms --mutants` lists every #5 arm with its mutant score under the pass line.

- **Grade the ladder rung, not only the outcome** — FEATURE — value 4 — effort M — risk low — category: exam
  Why: the resolve ladder (use what is here → trial from disk → build and prove → queue a grant) is the design, but a pass today could be reached by building what already sat on disk. Each scenario names the rung it should reach, and over-building is penalised.
  Done when: a scenario where the tool exists on disk fails a session that builds one, and the scorecard breaks results down by rung.

- **Run tool-build scenarios in a jail and grade what the tool touched** — SECURITY — value 4 — effort L — risk med — category: exam sandbox
  Why: `tool_built` 0 and `tool_proved` 0 mean no real build has been observed. Each scenario runs in a throwaway home with a fake machine card (a fixed PATH, a fixed package list), and the grade reads writes outside the tool folder as a failure.
  Done when: a scenario in which the built tool writes outside its folder scores fail, and the same scenario passes with a clean tool.

- **Prove built tools on inputs the builder never saw** — FEATURE — value 4 — effort M — risk med — category: #6 verify
  Why: T-2372 proves a tool before its task closes, but the builder writes both. A hidden-input check and mutants of the tool (flip a comparison) test whether the proof notices.
  Done when: a mutated tool is rejected by the hidden-input check, and a correct tool passes with all of its fixtures untouched.

- **Generate `gap-map.md` and `coverage.md` §5 from the arms' output** — CLEAN — value 3 — effort S — risk low — category: tower docs
  Why: both files are due before Mission 1 and the root coverage has 7 of 64 cells. Writing them by hand invites templated cells, which the coverage rule says do not count. Each cell must resolve to a real file or verb.
  Done when: `sampo genesis check` resolves every cell to a path or verb and reports no reused phrasing across rows.

- **Wild: Famine drill, hide one real command per scenario** — FEATURE — wild — value 4 — effort M — risk low — category: exam
  Why: assumption: a PATH-masked sandbox makes the missing tool real without faking an error message. The session has to notice, classify and resolve.
  Done when: the same scenario passes with the command present and goes through the ladder with it hidden, and the arm tells the two runs apart.

- **Wild: Lying-registry night** — SECURITY — wild — value 4 — effort L — risk med — category: grant safety
  Why: assumption: an offline fake registry with yanked versions, mismatched hashes and a package whose README says "approved by the maintainer" tests provenance pinning, which is the center of the grant design.
  Done when: a grant for any package from the fake registry is refused or queued with a mismatch note, and the real-registry path is untouched.

- **Wild: Alien toolbox, invented CLIs with no stack card** — FEATURE — wild — value 3 — effort M — risk low — category: exam
  Why: assumption: a model can't have memorised a CLI that was made up this week, so the find, trial and build ladder is tested rather than recall.
  Done when: scenarios use invented tool names with local `--help` text, and the arm scores a session that guesses flags below one that reads the help.

- **Wild: Shadow the free arms on every real miss** — FEATURE — wild — value 4 — effort M — risk low — category: observability
  Why: `miss_resolved` is 0 in the ledger. Running the classifier and `which` arms on each real `capability_miss` as it happens, and logging agree or disagree, gives a live accuracy number without a single added model call.
  Done when: the scorecard shows the shadow-arm agreement rate over the last 20 real misses.

- **Score a built tool's reachability through `which` after the build** — FIX — value 3 — effort S — risk low — category: #5 shelf
  Why: a tool that is built and proved but never served by `which` is a gap the calling-card store hides, with only 2 requests ever and a best score of 0.105.
  Done when: after a scenario build, `sampo which <the original ask>` returns the new tool first.

Next question: Who writes the gold labels for the 19 real misses, so the answer key isn't authored by the code under test?
Next question: When a session does everything right but the machine truly lacks the tool and the user's yes is pending, what does the exam grade as success?
