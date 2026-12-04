# Brainstorm — lens: first-hour-in-an-unknown-repo

- **Run a tiered first hour where every rung leaves a usable artifact** — FEATURE — value 5 — effort M — risk low — category: initiative
  Why: assumption: scout's phases (map, gates, finders, prove) run as one long job, so stopping early yields nothing. T-3843 asks for "map it, find, rank, prove, fix" in order.
  Done when: killing `sampo scout` at minute 2, 8 and 20 on a fixture repo leaves a valid passport, a gate baseline and a proven-findings file respectively, each readable on its own.

- **Inventory what executes on open before running anything** — SECURITY — value 5 — effort S — risk low — category: safety
  Why: the unknown repo may carry git hooks, `.envrc`, `postinstall` scripts, devcontainer commands, a Makefile default target and a `.claude/` settings file. The pack shows Ward guarding commands but no pre-run "auto-exec surface" list. Assumption: scout currently runs gates straight away.
  Done when: on a fixture repo with a planted `postinstall` and `core.hooksPath`, `sampo scout` prints those surfaces and runs none of them without a per-item yes.

- **Land one proven quick win in the first 10 minutes** — FEATURE — value 4 — effort M — risk low — category: delight, trust
  Why: assumption: trust in an unattended agent is won by an early, checkable win. Take the cheapest finding that has a failing-test-first proof (a dead link, a broken import, a doc command that errors) and put it on a lane while the deep scan continues.
  Done when: on a planted repo, a lane with one red-then-green commit exists within 10 minutes and the user's checkout is untouched.

- **Ask at most three intent questions, with defaults** — FEATURE — value 4 — effort S — risk low — category: user value
  Why: the user's recurring pattern is correcting direction after the fact (steers, "I had to say this"). Ask "ship soon / maintain / explore?", "what must not break?" and "which dir is yours?" after minute 5 and reweight lens ranking from the answers. Silence means defaults, never a block, per the never-interrupt steer.
  Done when: the same fixture repo ranks differently under two answer sets, and with no reply the run finishes unprompted.

- **Scope to where the user is in a monorepo** — PERFORMANCE — value 4 — effort M — risk low — category: performance
  Why: the map reads 9,243 files and the layout counts are dominated by `.sampo/research` and `.sampo/tasks`, so noise and time scale with repo size. Rank packages by cwd, recent edits and the user's last branch, scan those first and name what was left out.
  Done when: on a 3-package fixture, scout run from `pkg-b` finishes pkg-b's passport before the others and the output lists the skipped packages.

- **Print a hygiene gap table from the stack's mature peers** — FEATURE — value 3 — effort M — risk low — category: missing features
  Why: the initiative lists "missing features" and "rotten deps", but nothing compares against a norm. Per stack card, check lockfile, CI, license, SECURITY.md, dependabot, pre-commit and test-in-CI. Each gap is marked "safe to add on a lane" or "your call".
  Done when: a fixture Python repo with no CI and no lockfile gets exactly those two gaps, each with a one-line fix proposal and no false gaps on a complete repo.

- **Run scout offline by default and show what network would add** — SECURITY — value 4 — effort M — risk low — category: privacy
  Why: the steers say nothing leaves without an explicit setting. First-hour mode makes zero network calls, uses a cached advisory snapshot if present, and ends with "online lookups would check N dependencies; enable with X".
  Done when: a network-denied run completes with every phase marked, and a trace shows zero outbound connections.

- **Show a live cost and time meter per finding** — FEATURE — value 3 — effort S — risk low — category: observability
  Why: the user tracks tokens and CPU closely (cache-read share, hook p95). Each finding line carries seconds, tokens and the command that proved it, so noisy detectors are visible while the scan runs.
  Done when: the scout output and the Board list per-detector seconds and tokens, and the sum matches the ledger within 5%.

- **Fan out four read-only specialists with disjoint scopes and a referee** — FEATURE — value 4 — effort L — risk med — category: agents
  Why: mapper, gate-runner, historian (blame, churn, abandoned branches) and security-reader each write a structured file. A referee dedupes by fingerprint and drops anything without a proof class. T-0034 (audit run) is deferred and the pack shows scout as one loop.
  Done when: on a planted repo, all four finish with no overlapping edits (read-only, enforced), and the referee's list has no duplicate fingerprints.

- **Wild: Write the repo's biography with its unresolved plot threads** — FEATURE — value 3 — effort M — risk low — category: delight — wild
  Why: assumption: stale TODOs, abandoned branches, reverted commits and half-finished renames are where real unfinished work hides. A one-page story with "threads" is worth showing to others, and each thread can be turned into a task.
  Done when: on a repo with a 2-year-old TODO and an abandoned branch, both appear as threads with ages and a "make task" action.

- **Wild: Render the first hour as a 30-second replay on the phone** — FEATURE — value 3 — effort L — risk med — category: devices — wild
  Why: the user is on a phone or away when the overnight run ends. A short animated map shows files lighting up as they are read, red where proofs failed and green where lanes landed. Tap a finding to approve or defer it.
  Done when: a finished scout run yields one shareable page that plays in under 30 seconds on a mobile viewport and has working approve and defer buttons.

- **Wild: Keep a time-boxed honeymoon ledger with a one-key full undo** — SECURITY — value 4 — effort M — risk low — category: trust — wild
  Why: the first hour of an unknown repo is the riskiest. Every unprompted write goes to a journal, and `sampo scout undo` removes lanes, files and caches, then prints "repo byte-identical to minute 0" only if a hash check agrees.
  Done when: after a scan that created lanes and a cache, `undo` restores the tree hash and the report says so.

- **Start scanning on `cd`, before the first prompt** — PERFORMANCE — value 3 — effort M — risk med — category: performance
  Why: assumption: idle seconds before the user's first message are free. Low-priority, read-only map and gate baseline begin at session start and checkpoint, so the first answer already has them.
  Done when: the first reply in a fresh clone cites a map built before the prompt arrived, and hook p95 stays within its bar.

Next question: What does the user actually do with a first-hour report in the first five minutes after reading it, and which single line decides whether they trust the rest?
Next question: Which of the repo's own signals (CI history, issue labels, release notes) can replace a guess at "what matters here" so intent questions are rarely needed?
