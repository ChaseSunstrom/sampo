# Brainstorm — lens: sci-fi 2030 slice

- **Inject syscall faults to expose swallowed errors** — FEATURE — value 5 — effort L — risk med — category: detection
  Why: assumption: the pack names no language-agnostic way to find "fails quietly" bugs. `strace -e inject`, libfiu or an LD_PRELOAD shim can fail the nth write, open or connect in any language's binary. A 2030 scout would run the repo's own tests this way and ask whether anything noticed.
  Done when: on a planted-defect repo, a swallowed `write()` failure is reported with a one-line replay command, and a clean repo gives zero findings.

- **Turn production error logs into failing tests** — FEATURE — value 4 — effort M — risk low — category: proof
  Why: assumption: the user can drop a log file in. The pack covers CI logs and open issues but not real stack traces. Cluster the traces by signature, map frames to the repo's lines, and write the smallest failing test per cluster.
  Done when: a sample log with 3 distinct traces yields 3 red-first tests, and `sampo task prove` shows each fails on the base tree.

- **Hunt races with schedule fuzzing** — FEATURE — value 4 — effort L — risk med — category: detection
  Why: evidence: "test order dependence" and "chaos-rerun" cover flakes, not data races. Use TSan, `go -race`, loom-style yield injection or free-threaded Python (assumption: available), and replay the failing schedule seed.
  Done when: a planted race is found, the seed reproduces it 10 of 10 times, and a lock-guarded version of the same code is clean.

- **Fit empirical scaling curves to find complexity cliffs** — FEATURE — value 4 — effort M — risk low — category: performance
  Why: the initiative text asks for slow paths. Slow paths are usually input-size cliffs, so run the repo's own bench or test at 1x, 2x, 4x and 8x and flag any superlinear fit. This is language-agnostic because it only times a command.
  Done when: a planted O(n²) loop is flagged with its fitted exponent and the scaling command, and an O(n) twin is not.

- **Price findings in dollars and watts** — FEATURE — value 3 — effort M — risk low — category: ranking
  Why: assumption: in 2030 cost is the common currency. N+1 queries, API calls in loops and uncached rebuilds can be given a rough monthly cost from call counts and published prices, which makes ranking by value concrete.
  Done when: the ranked list shows a $/month estimate with its stated inputs for at least the planted N+1 finding.

- **Rank by authorship: unreviewed agent-written regions first** — FEATURE — value 3 — effort M — risk low — category: ranking
  Why: assumption: most 2030 repos are mostly agent-written. Commit trailers, lane-branch names and absence of a human-review marker can tag regions, and those regions get a higher prior in `fm find --rank`.
  Done when: with two identical planted bugs, one in a tagged region, the tagged one ranks higher and the rank line says why.

- **Compile the user's quarter goal into detector weights** — FEATURE — value 3 — effort M — risk low — category: intent
  Why: assumption: the user would rather say "this quarter: stability before features" once than answer a triage prompt each time. A one-line goal becomes a weight table over finding classes, shown and editable.
  Done when: changing the goal line reorders a fixed finding set in a test, and the weights print in `fm scout --why`.

- **Patrol by staleness** — FEATURE — value 3 — effort S — risk low — category: scheduling
  Why: the pack has coverage receipts but nothing rotating attention over time. Keep a per-area, per-detector "last looked" stamp and schedule the stalest area first, so a long-lived repo is not scanned in the same corner every night.
  Done when: after 5 simulated ticks every area has been visited, and `fm scout --patrol` lists areas oldest first.

- **Check against standards conformance vectors** — FEATURE — value 3 — effort M — risk low — category: detection
  Why: assumption: parsers, protocols and schemas in the repo cite RFCs or JSON Schema. Detect the claim from docs and imports, then run an offline vector set (the Wycheproof and JSON-Test-Suite style) against it.
  Done when: a planted RFC-violating parse is flagged with the failing vector id.

- **Run a strict-mode mirror universe** — FEATURE — value 3 — effort S — risk low — category: detection
  Why: assumption: warnings become errors in a throwaway copy (`-Werror`, `python -W error`, TS strict, clippy pedantic). The delta against the normal build is the finding list, and the user's checkout stays untouched.
  Done when: the strict-build delta lists a planted deprecation use and the original tree has a clean `git status`.

- **Wild: Publish a lighthouse beacon for other agents** — FEATURE — value 4 — effort M — risk med — category: coordination
  Why: wild. By 2030 several agents work in one repo. Scout writes a signed `.sampo/beacon.json` with known-red areas, held locks, proven-open bugs and "do not touch" files, and Ward-governed agents read it before editing. Assumption: other harnesses can read a file.
  Done when: a second agent session is refused or warned on a beaconed file, and an unsigned or tampered beacon is ignored.

- **Wild: Record dev commands in a flight recorder** — FEATURE — value 4 — effort M — risk med — category: proof
  Why: wild. An opt-in shim on repo scripts and make targets records argv, env hash, cwd and stdin for failed runs. The next crash then becomes a replayable test without anyone writing a repro. Local only, with secrets redacted.
  Done when: a deliberately crashing script run once produces a replay capsule that reproduces the same exit code on a clean checkout.

- **Wild: Watch upstream for silent security patches** — SECURITY — value 4 — effort L — risk med — category: dependencies
  Why: wild. Classify a dependency's new commits (diff shape, "fix overflow", "bounds check") as likely silent security fixes before any advisory exists. Then check whether the repo's own call sites reach the patched code. Assumption: needs an explicit network setting, off by default.
  Done when: replaying a known past silent fix flags it before its advisory date, and the report names the call site that reaches it.

- **Resurrect old TODOs as dated promises** — FEATURE — value 2 — effort S — risk low — category: missing features
  Why: assumption: TODO and FIXME comments older than a year, with git-blame dates, are the repo's cheapest missing-feature list. Prove each one by a test that fails today or a note that it is already satisfied.
  Done when: an aged TODO becomes a task with a red test, and one already done is closed with the evidence.

Next question: What does "the scout was wrong" cost this user in minutes, and what weekly false-alarm count makes them switch Initiative off?
Next question: Which of these detectors need a cage (syscall injection, dev-command recording, load scaling) that no non-Linux or no-container user can get, and what do they get instead?
