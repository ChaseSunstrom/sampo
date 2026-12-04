# Brainstorm — lens: first-hour-in-an-unknown-repo

- **Run a time-boxed first-hour pass** — FEATURE — value 5 — effort M — risk low — category: initiative
  Why: the mission is "any repo, no request"; `fm scout` today watches Foreman. Assumption: the existing verbs (map, find --rank, prove) can be chained.
  Done when: on a fresh clone of an unfamiliar repo, `sampo scout --first-hour` finishes inside its box, writing one ranked ledger in which every entry shows its phase, detector and proof status.

- **Run the repo's own gates as the baseline** — FEATURE — value 5 — effort M — risk low — category: reliability
  Why: the map already lists gates, and a red baseline is the most trustworthy finding there is. Assumption: commands found via CI files and manifests are runnable offline.
  Done when: scout runs each discovered gate three times at idle priority and reports red, green or flaky per test. Planted failing and flaky tests in a fixture repo are classified correctly.

- **File only findings that carry a proof class** — FEATURE — value 5 — effort M — risk low — category: trust
  Why: the mission says "prove each", and an unproven finding is noise.
  Done when: every finding is tagged failing-test, repro-command, tool-output or static-claim. A static claim never becomes a fix task, and a test asserts that.

- **Discover the ecosystem's own scanners from manifests** — FEATURE — value 4 — effort M — risk med — category: security
  Why: the standing rule says detection beyond `fm find` is never hand-written per language. Standard tools (osv-scanner, pip-audit, cargo audit, govulncheck, npm audit) are found from manifests and stack cards.
  Done when: on repos in four languages, scout picks and runs the right scanner when it is installed. When it is missing, it queues an install grant and falls back to a stdlib check, and the output is normalised into findings.

- **Rank by bug-fix history, then test there first** — FEATURE — value 4 — effort M — risk low — category: performance
  Why: `sampo hotfn` already ranks Sampo's own functions by churn × size × FIX touches. Extending it to any repo's git log is the cheapest way to point mutation and test effort.
  Done when: on a repo with 500+ commits, the top 10 hot files include a planted file with 5 prior "fix" commits, and `bench guard --mutate` runs there first.

- **Reduce noise with per-detector precision and a surfacing cap** — FEATURE — value 5 — effort M — risk low — category: trust
  Why: this is the inversion lens: initiative fails by crying wolf, and the questions left open ask what a false alarm costs this user.
  Done when: findings are fingerprint-deduped and surfaced at most N per hour. A dismiss persists as a suppression, and a detector below 50% accepted over 10 verdicts is auto-muted with a visible line.

- **Triage open issues by reproducing them** — FEATURE — value 4 — effort M — risk low — category: initiative
  Why: the mission lists open issues. Assumption: `gh` is authed read-only, with a clean no-op when it isn't.
  Done when: scout pulls open issues, extracts stack traces and commands, and attempts a repro in a shadow worktree. Each issue is labelled reproduced, not reproduced or needs-info, and nothing is posted to the remote.

- **Do the whole first hour in a shadow copy** — SECURITY — value 5 — effort M — risk low — category: safety
  Why: "unprompted actions stay local and reversible".
  Done when: after a full scout run the user's working tree and git state are byte-identical (hash test). Fixes land only on lanes, and an undo receipt lists each artefact created.

- **Prefer reachable dependency rot to a raw outdated list** — FEATURE — value 4 — effort M — risk low — category: security
  Why: raw `npm audit` lists are mostly noise (assumption: the same goes for other ecosystems).
  Done when: for each vulnerable or outdated dependency, scout checks whether the affected package is imported by non-test code, and ranks reachable ones first. A planted unreachable CVE ranks below a reachable one.

- **Replay a cold clone and file onboarding friction** — FEATURE — value 4 — effort M — risk low — category: docs
  Why: the mission lists docs drift, and a README that doesn't get you to green is the sharpest form of it.
  Done when: scout clones into an empty directory, follows the documented setup, and reports time-to-green plus each missing prerequisite or failing step as a finding with the command's output.

- **Save a repo card for the next session** — FEATURE — value 4 — effort S — risk low — category: memory
  Why: the map cards exist (`fm lib show`). Assumption: sessions currently re-derive the gates and conventions each time.
  Done when: after a first hour, a card records the gates, flaky tests, hot files and suppressions. The next session loads it in one call, and the card is flagged stale when the manifest hash changes.

- **wild — Have a stranger predict the repo, then diff the prediction** — FEATURE — value 3 — effort M — risk low — category: docs
  Why: a tool-less child reads only the README and file tree, and says what the project does and where bugs would live. Wherever its account disagrees with the real map, there is docs drift or surprising structure.
  Done when: the disagreements are filed as ranked docs-drift findings, and on a fixture with a planted false README claim the child's mismatch list catches it.

- **wild — Time-lapse the history and bisect the oldest red** — FEATURE — value 4 — effort L — risk med — category: reliability
  Why: `sampo bisect --hunks` exists. Building at 12 points in history shows when the repo went red and for how long it has been broken.
  Done when: scout samples commits at idle priority, charts green/red over time, and names the first bad commit and hunk for the current baseline failure.

- **wild — Fuzz the parsers the map finds** — SECURITY — value 4 — effort L — risk med — category: security
  Why: parsers and file readers are where unknown repos hide crashes, and a crash is a self-proving finding.
  Done when: scout finds an input-handling function, generates a harness with the language's native fuzzer (assumption: atheris, cargo-fuzz, go fuzz or jazzer is available), runs it in the idle-priority shadow copy, and files any crash with its minimised input as a failing test.

Next question: How many hours of wall time and tokens can an unprompted first hour spend before the user would call it an intrusion, and does a bare repo with no tests change that budget?
Next question: What is the smallest set of planted-defect repos (languages × bug types) that would show whether the first-hour ranking beats a plain linter run on precision?
