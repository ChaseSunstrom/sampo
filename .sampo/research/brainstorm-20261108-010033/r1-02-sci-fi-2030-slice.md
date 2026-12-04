# Brainstorm — lens: sci-fi 2030 slice

- **Backtest the bug forecast on the repo's own history** — FEATURE — value 5 — effort M — risk low — category: scout ranking
  Why: `sampo hotfn` ranks churn × size × FIX touches, but nothing says whether that ranking predicts anything for a given repo. 2030 slice: a "bug weather" map with a measured hit rate. Roll back to commit N, rank, and score precision@k against where fixes landed in the next N+k commits. Print the repo's own hit rate beside every ranked finding.
  Done when: `sampo scout --backtest` on a repo with 200+ commits prints precision@10 computed from its history, and a fixture repo with planted fix hotspots scores above a random-order baseline.

- **Verified onboarding map: only commands that actually ran** — FEATURE — value 5 — effort M — risk low — category: map
  Why: the pack's map lists gates and entry points, but nothing shows they were run. A cold repo's first deliverable should be a baseline of what builds, what's red before anyone touches it, and how long each step takes. Each command is executed once in a lane under a timeout and marked ok, red or unrunnable with its stderr tail.
  Done when: on a fresh clone with no Sampo state, `sampo scout map --verify` prints each build and test command with its exit code and duration, and a deliberately broken command shows red.

- **Reproduce open issues into failing tests** — FEATURE — value 5 — effort L — risk med — category: issues
  Why: the initiative text lists "open issues", and `sampo scout` only watches Foreman. Pull issues with `gh` (read-only), try to reproduce each in a lane, and write the failing test. Label each issue reproduced, not reproducible, or needs info. The reproduced ones become FIX tasks with red-first proof already attached.
  Done when: on a fixture repo with 3 seeded issues (2 real bugs, 1 user error), the scout reproduces both bugs with a red test each, labels the third not reproducible, and files nothing else.

- **Proof-or-silence contract for every scout finding** — FIX — value 5 — effort S — risk low — category: false alarms
  Why: the mission names false alarms as an exam axis, and inversion says initiative fails by noise. A finding reaches the user only with an attached artifact (a failing test, a repro command that was run, or a quoted rule match with file and line). Everything else stays in a quiet ledger and is never surfaced or counted.
  Done when: a planted-defect repo run yields zero surfaced findings without an artifact, and a unit test fails if a finding is emitted with an empty `proof` field.

- **Turn surviving mutants into missing-test findings** — FEATURE — value 4 — effort L — risk med — category: test gaps
  Why: `bench guard --mutate` works only on Sampo's own modules, and "missing tests" is a named target for any repo. Apply language-agnostic mutation operators (flip comparison, constant, negate condition) to the functions that churn the most. Run only the tests that import them, at idle priority. Each survivor is a finding whose proof is the mutant diff the suite ignores.
  Done when: on a Python and a Rust fixture, `sampo scout --mutate` lists the planted weak spot as a survivor and reports zero survivors for a fully covered function.

- **Hunt in your own code for the pattern of each dependency's security fix** — SECURITY — value 4 — effort L — risk med — category: variant analysis
  Why: "rotten deps" is usually just a version number. 2030 slice: when a dependency ships a security fix, read the fix diff and search the project's own code for the same unsafe shape. Start with grep-level rules derived from OSV advisory references, offline-cacheable.
  Done when: given a fixture dependency advisory with a fix diff, the scout flags a planted call site matching the vulnerable shape, with the advisory ID and file:line, and does not flag the patched version of that call.

- **Chaos-rerun intermittent CI failures to find the deterministic cause** — FEATURE — value 4 — effort M — risk low — category: CI flakes
  Why: "CI flakes" is on the list, with nothing behind it. Mine `gh run list` history for tests that failed and then passed on the same SHA. Rerun each in a lane under seed, order, CPU-throttle and clock perturbations until it fails reproducibly, then record the perturbation as the proof.
  Done when: a fixture test that fails only under shuffled order is classified flaky with the failing order saved, and a stable red test is classified real.

- **Rank findings by predicted merge acceptance** — FEATURE — value 3 — effort M — risk low — category: ranking
  Why: assumption: value ranking ignores whether the project would take the fix. Learn from the repo's merged and rejected PRs, covering size, area and test presence. Rank a finding lower when similar changes were declined, and show the nearest accepted PR as its precedent.
  Done when: on a repo with ≥30 closed PRs, each ranked finding shows a precedent PR number and the rank changes versus the unweighted order in a fixture.

- **Give scout one undo for everything it did unprompted** — SECURITY — value 4 — effort S — risk low — category: reversibility
  Why: the mission says unprompted actions stay local and reversible, but nothing records a scout's actions as a unit. Every scout run writes a receipt listing lanes created, files touched and tasks filed, plus a one-line revert command. A cap on runs per day prevents runaway loops.
  Done when: after a scout run, `sampo scout undo <run>` removes its lanes and tasks and leaves the tree byte-identical, and a loop that tries a 6th run in a day is refused with the reason.

- **wild — Bisect every proven bug to the commit that introduced it and draw the sediment** — FEATURE — value 3 — effort M — risk low — category: history
  Why: `sampo bisect --hunks` already names the guilty hunk. Run it automatically on each proven finding and plot the repo as strata, with bugs placed by introduction date. Cheap reports can say "this bug is 14 months old, 3 releases shipped it".
  Done when: for 3 seeded bugs, the scout reports the correct introducing commit and the page lists them in age order.

- **wild — Behavioural diff between HEAD and the last release** — FEATURE — value 4 — effort L — risk med — category: regression finding
  Why: bugs with no spec and no tests are the blind spot. Build both versions in lanes, derive invocations from `--help`, the README and existing tests, and run both. Report any output that changed without a changelog line as a suspect regression.
  Done when: a fixture CLI with one silent output change between tags is flagged, and an intentional change documented in its changelog is not.

- **wild — Leave a "what I would do tonight" plan, then do only the part that is local and proven** — FEATURE — value 3 — effort M — risk med — category: unattended initiative
  Why: the 2030 version of initiative is a night shift on an unfamiliar repo. Today's slice: `sampo night` on any repo writes a ranked plan, builds only the top three in lanes with red-first proof, and stops with a summary. The summary lists what was skipped for lack of proof or time.
  Done when: running it on a planted-defect fixture produces a plan, at least one merged-ready lane with a red-then-green test, and a "skipped, with reasons" list.

- **Scan CI workflow files for injection and unpinned-action risks** — SECURITY — value 3 — effort S — risk low — category: CI security
  Why: assumption: any repo with `.github/workflows` has this attack surface and the scout does not check it. Language-agnostic static rules cover `pull_request_target` with a checkout, `${{ github.event.* }}` in `run:`, unpinned third-party actions, and broad `permissions`.
  Done when: a fixture workflow with each of the four patterns yields four findings with line numbers, and a hardened version yields none.

Next question: What dismissal rate and weekly finding count does this user tolerate before they switch scout off, and is there a per-repo ledger to measure it?
Next question: Which languages and repo shapes (monorepo, no tests, no CI, vendored code) has scout never been run end to end on, and what did the map say for each?
