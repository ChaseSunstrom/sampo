# Brainstorm — lens: simplicity: delete, merge and automate chores

- **Write close fields and audit as git trailers on the lane's commit** — CLEAN — value 5 — effort M — risk med — category: close paperwork
  Why: close:fields (586 refusals, 409 h) and close:audit (1,582 refusals) fail because the builder must reproduce a separate close form. A trailer sits on the commit the audit already points at, so the lander reads one git query.
  Done when: replaying the last week's 531 landed lanes, every close check reads from trailers and the close:fields refusal count is 0.

- **Replace the Write-confine table with the git pathspec the brief declares** — CLEAN — value 4 — effort S — risk low — category: write guards
  Why: 1,186 Write-confine refusals across 285 sessions. The confine table repeats the footprint already in the brief, so two lists can disagree.
  Done when: a write outside the brief's footprint is refused by one pathspec check, and the confine table file no longer exists.

- **Replace the cold Haiku tower read with a deterministic linter, calling a model only on hits** — PERFORMANCE — value 4 — effort S — risk med — category: cold reads
  Why: every tower file gets a Haiku read against gen-0's MUSTs and NEVERs. Assumption: most MUST/NEVER breaks are literal phrases a grep can catch, so the model reads only what the linter flags.
  Done when: a tower file with a seeded NEVER phrase fails with zero model calls, and a clean file also costs zero model calls.

- **Generate coverage.md cells from the file tree and delete the hand-written rows** — CLEAN — value 3 — effort S — risk low — category: coverage grid
  Why: templated cells are not counted, and hand-filled rows drift from the tree. A cell that names no real path can be detected mechanically.
  Done when: `fm coverage` regenerates coverage.md byte-for-byte from the tree, and a hand-edited row fails fm doctor.

- **Make a lesson compile to a test or be deleted** — CLEAN — value 3 — effort S — risk low — category: lessons
  Why: lessons are injected into prompts with no measured effect (one-shot 33.7% with a lesson vs 36.3% without). A lesson that names a checkable case can become a regression test instead.
  Done when: fm doctor fails on any lesson file without a linked test id, and no lesson text reaches a prompt.

- **Merge findings and escapes into one defect record** — CLEAN — value 3 — effort M — risk low — category: defect ledger
  Why: 17,344 round-2+ findings and 163 escapes describe the same event (a defect found later) in two schemas, so nobody can count one against the other.
  Done when: one query returns each escape with the earlier finding that predicted it, and both ledgers print from one table.

- **Make a lane a branch plus one trailer, and delete the lane directory** — wild — CLEAN — value 2 — effort L — risk high — category: lane state
  Why: wild: git already holds the trunk, tip and tree hash. The lane directory is a second source of truth, and the stale-tip and lease bugs in the pack come from keeping both. Assumption: the lane directory holds nothing git can't.
  Done when: the Board and the lander show the same lane state with the lane directory absent, and the lease and stale-tip tests still pass.

- **Delete any module no run has entered in 60 days, with a restore receipt** — wild — CLEAN — value 3 — effort M — risk med — category: dead code
  Why: wild: removal is decided by real runs, not by the code map (plugin/ alone is 3,116 files). A receipt with the commit to restore makes a wrong deletion cheap to undo.
  Done when: a run-coverage report lists the modules no run entered for 60 days, and deleting one passes the roundtrip gate.

- **Read the repo's README test fence as the gate list when no config exists** — wild — FEATURE — value 2 — effort S — risk high — category: onboarding
  Why: wild: a README already names its test commands, so a new repo needs no config to start. Assumption: READMEs carry runnable test commands. Executing doc text needs an allowlist, which is why the risk is high.
  Done when: on a repo with a fenced test block and no config file, fm verify runs that block and records the same verdict as the manifest path, and a non-allowlisted fence is refused.

- **Let git rerere replay resolved conflicts in later lanes** — FEATURE — value 2 — effort S — risk low — category: merges
  Why: assumption: lanes that touch the same hunk conflict the same way, and the pack gives no conflict count to confirm it. Recording the resolution once would save the lead a turn each time.
  Done when: a conflict resolved in one lane resolves automatically in the next lane that touches the same hunk, shown by a rerere hit count above 0.

Next question: Which close checks could still run if the trailers were the only record, and does any check need a fact a commit can't hold, such as a live run result?
Next question: Do the user's other repos show the same long-unused modules, so run-coverage deletion could be measured across projects and not only in Sampo?
