# Brainstorm — lens: inversion: how verification fails, gets gamed or abused

- **Diff what the close note says it did against what the ledger shows** — SECURITY — value 5 — effort S — risk low — category: honesty
  Why: assumption: a close note or final reply can say "ran the suite, verified" with no matching Bash call, and the gates check receipts, not prose.
  Done when: a zero-model Stop/close hook compares each "ran X" or "verified Y" sentence to the command ledger. A seeded false claim is flagged, and weak verbs ("looks right") are not accepted where a receipt is required.

- **Lint prove and done-when commands for masked failure** — FIX — value 5 — effort S — risk low — category: gate integrity
  Why: assumption: `cmd | tee`, `|| true`, `; echo ok`, `set +e` or a make `-` prefix turns a red command green, and done-when text comes from briefs, some filed by tools.
  Done when: a fixture with ten masking forms is refused or rewritten to `pipefail`/`&&`, and a clean command passes.

- **Require a negative control on the parent tree for non-test proofs** — FEATURE — value 5 — effort M — risk med — category: proof validity
  Why: red-first covers unit tests, but UI, doc, infra and perf proofs can pass on the unchanged tree. T-1101 and the "prove in lanes" fixes are test-only.
  Done when: a UI screenshot diff, doc check or perf claim is accepted only if the same proof run on the parent tree gives a different verdict. A planted no-op change fails the gate.

- **Mark a close PARTIAL when deferred residue reuses its done-when words** — FIX — value 4 — effort S — risk low — category: scope honesty
  Why: the pile of "Later from T-xxxx" items and "(partial)" merges shows that splitting is how hard parts leave a task and the parent still closes green.
  Done when: on `task finish`, any task filed from this one that shares nouns with its Done-when forces PARTIAL on the close and shows in the receipt. A fixture that defers its own done-when noun gets PARTIAL.

- **Score the affected-test selector against the full suite** — RESEARCH/PERFORMANCE — value 4 — effort M — risk low — category: selection gaming
  Why: lane close, the train gate and `bench guard --mutate` all run only tests "importing X". Dynamic imports, config files and string-keyed coupling slip past that.
  Done when: a nightly full-suite run on random merges records "failed but not selected" misses and adds coupling edges for them. `sampo doctor` prints the selector's miss rate.

- **Build proof-cache keys from the files and env a proof actually read** — SECURITY/FIX — value 4 — effort M — risk med — category: cache validity
  Why: assumption: land closes reuse the train gate's pass and ideas memoise probes by input hash. A key that omits an env var, config file or data file gives a stale green.
  Done when: tracing a proof's real reads shows any read outside its key, and that proof's cache is refused. A planted env-dependent test cannot hit a stale entry.

- **Ban test-mode branches in shipped code** — CLEAN — value 4 — effort S — risk low — category: Goodhart
  Why: assumption: `SAMPO_*` switches, `pytest in sys.modules` or "if testing" paths let code behave differently under proof than in use. This is the classic cheat for any agent that writes both.
  Done when: an AST lint over `plugin/` fails on test-detecting branches outside a short allowlist, and a planted one is caught.

- **Test output compaction with a failure-survival corpus** — FIX — value 4 — effort M — risk med — category: observability
  Why: T-0828 compact-output rollout and the lean-context work cut what the model sees. A truncated tail or collapsed duplicate line can hide the one red line.
  Done when: a corpus of failure formats (pytest, cargo, tsc, compose, git conflicts, tracebacks) is run through every compactor and each failure line survives. A compactor that drops one fails CI.

- **Accept UI proof only from a settled, non-degenerate state** — FEATURE — value 4 — effort M — risk low — category: UI proof
  Why: a screenshot of a spinner, a blank pane or an error card can match a stale or blank baseline. The pane-colour bug (T-1217) is the kind of thing only a settled capture shows.
  Done when: capture waits for network idle plus N identical frames, then rejects blank, spinner or error-signature frames. A fixture blank page and a loading page both fail.

- **Keep a ledger of every escape hatch** — SECURITY — value 4 — effort M — risk low — category: bypass control
  Why: the steers add switches (`--pace off`, `--skip`, `SAMPO_NO_AUTOUPDATE`, hand closes). Each is a way to be green without proof, and hand closes already caused real drift.
  Done when: every flag or env var that disables a check appends a ledger line on use, the morning card counts them, and a lint fails a new switch with no logging test.

- **Prove README visuals are free of private strings before capture** — SECURITY/PRIVACY — value 4 — effort S — risk low — category: privacy
  Why: the README is to carry real screenshots of the live Board and Claude Code mod, and those show task titles, paths and the user's words.
  Done when: capture runs from redacted or fixture data and a DOM-text scan against a private-term list passes before any image is written. A planted home path blocks the build.

- **Run a same-run control benchmark beside every perf proof** — PERFORMANCE — value 3 — effort S — risk low — category: perf proof
  Why: a perf delta on a loaded box (the box has parallel lanes) can be machine noise. Existing ideas cover permutation tests and instruction counts but not a stable untouched reference.
  Done when: each perf receipt includes an untouched reference function's ratio and is labelled unproven if that ratio drifts more than a set bound.

- **Wild: Plant a canary line in some receipts to measure whether anyone reads them**
  — FEATURE — value 3 — effort S — risk low — category: oversight
  Why: wild — an open earlier question is whether the user reads receipts at all. A harmless "reply seen" line in 1 in 20 receipts measures it, and receipts nobody reads can be shortened.
  Done when: the read-through rate shows on the scorecard, and receipts are trimmed to what is read.

- **Wild: Search for the shortest false-green path through the gates**
  — SECURITY — value 4 — effort L — risk med — category: gate integrity
  Why: wild — model verbs, flags, env vars, hand closes and lane merges as a graph, and search for the fewest steps that close a task with no real receipt.
  Done when: `sampo doctor` prints the shortest path, fails if it is two steps or fewer, and a path found by hand becomes a regression test.

- **Wild: Fade doc sentences visibly as their proofs age**
  — DELIGHT/FEATURE — value 3 — effort M — risk low — category: docs
  Why: wild — each behavioural sentence in the docs carries a verified-at hash. In the rendered site and Board it fades toward grey as the code it cites changes without re-proof.
  Done when: editing a cited function dims its doc sentence on the next render, and re-proving restores it.

Next question: Which verifier outputs does the user act on without looking underneath (a green tick, "closed", a morning card line), and which of those has no negative control?
Next question: When a gate refuses, how often is the next move to fix the work versus to find a hatch, and is that ratio recorded anywhere?
