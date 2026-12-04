# Brainstorm — lens: first-hour-in-an-unknown-repo

- **Derive the build recipe from CI** — FEATURE — value 5 — effort M — risk low — category: bootstrap
  Why: assumption: CI workflows, Dockerfiles and devcontainers are the only machine-checked record of how a repo builds, and the pack's ideas run the repo's gates but never say how to get a toolchain that can.
  Done when: on a fixture repo whose README is wrong but whose CI workflow works, `sampo` reaches a green build in a cage by replaying the CI steps, and prints which file each step came from.

- **Rehearse a trivial change through the whole pipeline** — FEATURE — value 4 — effort M — risk low — category: gates
  Why: T-3841/T-3842 show proofs passing on the start tree, so nobody knew the real path to green. Push a whitespace or doc edit through every gate in a lane and record each gate's time, flakiness and pass/fail.
  Done when: the repo card lists each gate's measured seconds and required status, and the dry-run edit leaves the checkout byte-identical.

- **Record a known-red baseline with a cause class** — FEATURE — value 4 — effort M — risk low — category: tests
  Why: a foreign repo's first test run is often red for environment reasons. Classify each failure as missing tool, network, flaky or real, so later reds show up as deltas. This differs from "baseline the first scan", which covers findings only.
  Done when: a repo with 3 planted env failures and 1 real one reports 3 env and 1 real, and a later new failure is flagged as a delta.

- **Time the inner loop per area** — FEATURE — value 4 — effort M — risk low — category: developer experience
  Why: assumption: a newcomer's most useful fact is the fastest command that exercises a given file. Find single-test and watch commands, time them, and store one recipe per top-level area.
  Done when: `sampo loop <path>` prints a command and its measured seconds, and the command runs green on the fixture.

- **Publish a read-first list with reasons** — FEATURE — value 4 — effort S — risk low — category: orientation
  Why: the pack covers maps, cards and biographies but not the order to read in. Rank the first 10 files by centrality × churn × test coverage, each with a one-line reason, for the human and for the agent's context.
  Done when: on a planted-structure repo the list puts the known core module in its top 3 and every entry carries a reason.

- **Gate fixes on the blame rationale (Chesterton's fence)** — SECURITY — value 4 — effort M — risk med — category: safety
  Why: assumption: a fix to odd-looking code that was added by a bug or incident commit is the most likely "fix" to regress. Before any proposed fix touches such lines, pull the originating commit and PR text and require the proof to address it.
  Done when: a planted "weird but load-bearing" line is edited, and the run stops with the originating commit quoted, instead of proceeding.

- **Tabulate environment contradictions** — FEATURE — value 3 — effort S — risk low — category: docs drift
  Why: README, lockfile, CI and Dockerfile often name different runtime versions. List every declared version and where it is declared; each disagreement is a finding with a proof.
  Done when: a fixture with Node 18 in the README, 20 in the lock and 22 in CI yields one finding listing all three locations.

- **Take an interface census** — FEATURE — value 4 — effort M — risk low — category: map
  Why: env vars, CLI flags, ports and endpoints are where a stranger breaks things. Extract each, its default, where it's documented, where it's set in CI or deploy, and whether a test touches it. Undocumented and untested rows become findings.
  Done when: planted undocumented env var `FOO_TIMEOUT` appears in the census as undocumented and untested.

- **Start a support-window clock** — FEATURE — value 3 — effort S — risk low — category: dependencies
  Why: raw outdated lists are noise, but a runtime or base image past its end-of-life is a dated, certain fact. Use an offline EOL snapshot, with no network.
  Done when: a fixture pinned to an EOL base image reports it with the EOL date and its file:line, offline.

- **Emit findings as SARIF and LSP diagnostics** — FEATURE — value 4 — effort M — risk low — category: editor surface
  Why: assumption: the human opens an editor in the first hour, and findings living only in the terminal or the Board are never seen in the place where they'd act on them.
  Done when: a scan's SARIF file validates against the schema, and an LSP client shows a diagnostic on the finding's line.

- **Gate autonomy by area on an orientation quiz** — FEATURE — value 3 — effort M — risk med — category: trust
  Why: the pack has quiz-verified digests, but not a quiz that sets how much the agent may do unattended. Before editing an area unprompted, the agent answers 8 generated questions about it with no file access, and the answers are checked. A low score keeps that area proposal-only.
  Done when: an area with a scrambled map scores low and stays proposal-only, and a correct map unlocks edits.

- **Fear map** — FEATURE — value 3 — effort S — risk low — category: risk (wild)
  Why: skipped or xfail tests, `HACK` and "don't touch" comments, commented-out blocks and revert commits mark where people were afraid. That is a cheap, language-agnostic proxy for fragile code that no detector scores. Rank the findings by it.
  Done when: planted skipped tests and a "do not touch" block put their files at the top of the map, with each marker quoted.

- **Compare two independent maps and ask about the gaps** — FEATURE — value 4 — effort M — risk low — category: map (wild)
  Why: map errors are silent. Two independently run mappers (different models, or one tool-less) disagree exactly where the repo is ambiguous, and those disagreements become the user's question list.
  Done when: on a fixture with an ambiguous entry point, the two maps differ, and the question list names that entry point.

- **Build a confusion map from the human's wandering** — FEATURE — value 3 — effort M — risk med — category: privacy, orientation (wild)
  Why: assumption: where the user lingers, backtracks or re-runs in the first hour marks where the docs and structure fail them. Record editor and terminal events locally, opt-in, and turn them into doc and map fixes.
  Done when: with the setting on, a replayed session log yields a ranked list of files, and with the setting off, nothing is recorded.

Next question: when the first hour ends with nothing provable, what does the user see in the first 60 seconds that makes the silence trustworthy rather than broken?
Next question: which first-hour artifacts (recipe, baseline, census) should survive a branch switch or a fresh clone, and which are only true for one commit?
