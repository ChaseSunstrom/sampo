# Brainstorm — lens: sci-fi 2030 slice

- **Guard the default branch** — FEATURE — value 5 — effort M — risk med — category: CI
  Why: the mission names CI flakes, and `sampo bisect --hunks` and lanes already exist. Nothing closes the loop from red main to a proposed fix. Assumption: `gh` or a CI log source is reachable, otherwise the local gate result is used.
  Done when: on a planted repo whose main goes red, the scout reruns to separate flake from real, bisects to the commit or lockfile change, and opens a lane holding a failing test plus a revert or fix, with no human prompt.

- **Wake on events, not only on a timer** — FEATURE — value 4 — effort M — risk low — category: triggers
  Why: the hourly tick is the only trigger shown. By 2030 a sentinel wakes on a push, a CI result or a new advisory. Assumption: a git hook and one polled advisory feed are enough for a first slice.
  Done when: a `post-merge` or `post-commit` hook queues a bounded scout pass on only the changed paths, and a fixture advisory for a vendored package yields a reachability verdict within one tick.

- **Find calendar bombs** — FEATURE — value 4 — effort S — risk low — category: time risk
  Why: the mission lists rotten deps and real bugs, but nothing hunts the date a repo will break on its own. Assumption: a local EOL table snapshot, kept offline, is acceptable.
  Done when: a planted repo with a hardcoded 2027 date, an expiring checked-in cert, a runtime past EOL and a 2-digit-year parse gets four findings, each with a "breaks on" date and zero findings on a clean repo.

- **Run the suite across an environment matrix** — FEATURE — value 4 — effort M — risk med — category: test depth
  Why: the pack covers flakes and reruns but not variation. Bugs tied to timezone, locale, offline mode, low memory or clock skew pass on the author's machine. Assumption: the repo's own test command is discoverable from the map's gates.
  Done when: the gate command runs in a cage under 6 environment profiles, and a planted TZ-dependent test is reported as "fails only under TZ=Pacific/Auckland" with a reproducing command.

- **Climb an autonomy ladder per finding class** — FEATURE — value 4 — effort M — risk med — category: trust
  Why: user steers say unprompted actions stay local and reversible, and the pack lists false-alarm cost as open. A 2030 agent earns more autonomy per class. Assumption: acceptance and revert signals are readable from the ledger.
  Done when: each finding class starts at propose-only, moves to "fix on a lane" after N accepted with zero reverts, drops back on one revert, and `sampo doctor` prints each class's rung.

- **Sweep sibling repos for a proven bug's variant** — FEATURE — value 4 — effort M — risk low — category: variant search
  Why: a proven finding is only used in its own repo today. This box holds many repos, and the same mistake recurs. Assumption: tree-sitter or a regex derived from the fix diff is enough for a first slice.
  Done when: after a proof closes, a pattern is derived from the diff and run read-only over the user's other local repos, and a planted twin bug in a second repo appears as a candidate carrying its own failing test.

- **Make every proof a portable replay capsule** — FEATURE — value 3 — effort M — risk low — category: proof
  Why: the pack says the lane `task prove` passed on the start tree, so proofs are fragile. A capsule pins the tree hash, the command and the expected failure text, and anyone can rerun it. Assumption: the capsule is a plain script, not a container.
  Done when: `sampo prove --capsule` writes one file, running it on the pinned tree reproduces red, and running it on the fixed tree reproduces green, with no Sampo install needed.

- **Map bus-factor and knowledge risk** — FEATURE — value 3 — effort S — risk low — category: maintainability
  Why: a full repo audit should surface modules no one else has touched, and the pack lists no such finder. Assumption: git blame concentration plus the existing tests-to-src map is the signal.
  Done when: files with one author, no linked test and high churn rank first, and each gets a generated one-paragraph orientation note.

- **Imprint merged-PR conventions on patches** — FEATURE — value 3 — effort S — risk low — category: patch quality
  Why: fixes made on any repo should read like the repo's own, and a style card exists only for forged tools. Assumption: the last 50 merged commits are enough to learn from.
  Done when: a fix's commit message, test location and naming match the repo's last-50 pattern on a fixture, checked by a script that scores conformance.

- **Time-warp the suite** — FEATURE — wild — value 3 — effort M — risk med — category: dynamic time
  Why: the calendar-bomb scan is static. This one runs tests at +1 day, +1 year, a leap day, a DST edge and 2038 using faketime or a shim. Assumption: faketime is available or stdlib-only shims are acceptable.
  Done when: a planted test that fails only when the clock is past 2038-01-19 is reported with the offending date and the command that reproduces it.

- **Attack each fix before it ships** — FEATURE — wild — value 4 — effort M — risk med — category: fix verification
  Why: proofs show a bug is fixed, but not that the fix is safe. A 2030 agent assumes its own patch is wrong until it has tried to break it. Assumption: the changed functions can be fuzzed with the existing mutation and property tooling.
  Done when: each initiative fix gets a 5-minute attack pass on its changed functions, and a planted fix that breaks on an empty or unicode input is held back with the failing input attached.

- **Work offline and sync in one batch** — FEATURE — wild — value 3 — effort M — risk low — category: resilience
  Why: the user wants overnight work to survive limits, and the pack asks what a project without a GPU gets. Treat the network as high latency and queue every network need as one reviewable manifest. Assumption: most findings need no network.
  Done when: with the network down, a scout pass completes every local finding, writes one `needs-network` manifest, and replaying the manifest later fills it in without redoing local work.

- **Let the repo dream a roadmap and spike it** — FEATURE — wild — value 3 — effort L — risk med — category: missing features
  Why: the mission lists missing features, and the pack has 30 deferred feature tasks nobody ranks. Cluster TODOs, issues and churn into one candidate capability, then build a throwaway spike on a lane. Assumption: spikes stay local and unmerged.
  Done when: a fixture repo's top TODO cluster becomes a ranked candidate with a lane holding a passing spike test, and nothing outside the lane changes.

Next question: What does the user actually do with a first-scan report in the first ten minutes, and which of these findings would they dismiss unread?
Next question: Which of these detectors works with no model at all, and what does each cost in CPU on a 500,000-file repo?
