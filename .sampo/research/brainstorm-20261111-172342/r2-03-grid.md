# Brainstorm — lens: grid

- **Run Fable-with-Sampo as a paid reference arm** — FEATURE — value 5 — effort M — risk low — category: frontier arm
  Why: Cell: frontier/user/missing. The user verbatim asked to run Fable with Sampo; the pack has Fable alone 38 and Sonnet+Sampo 40 but no Fable+Sampo, so the harness’s effect on the strongest model is invisible.
  Done when: a fixed paid subset emits a Fable+Sampo score, cost, instrument-use log, and pass/fail receipt.

- **Enforce candidate preflight before accepting a scenario** — FEATURE — value 5 — effort M — risk low — category: validity
  Why: Cell: generator/unattended/wrong. The pack demands start-fails, known-solution-passes, do-nothing-zero, and correct-variant-accepted; a generated scenario should not reach a model until those checks are green.
  Done when: `exam gen` rejects any candidate without a preflight receipt showing start-red, oracle-green, empty-zero, and correct-variant-accepted.

- **Quarantine `--from-repo` mutations to disposable worktrees** — SECURITY — value 5 — effort M — risk low — category: safety
  Why: Cell: generator/user/unsafe. The pack says `--from-repo` makes one mutation of a real repo; unattended or repeated exam runs could leave the user’s real tree dirty or damaged.
  Done when: running `exam gen --from-repo` on a dirty source leaves the source repo byte-identical except a logged disposable worktree.

- **Add an exam resource envelope and queue governor** — PERFORMANCE — value 4 — effort M — risk low — category: scheduling
  Why: Cell: ops/local-agent/slow. The machine has 16 shared cores and one model server with at most 4 requests; local scenarios must stay under 30 minutes, so concurrent arms can starve each other.
  Done when: the runner refuses to start a new local scenario when projected wall time or model slots exceed the envelope and shows a queued receipt.

- **Add a request-to-check reachability ledger** — FEATURE — value 4 — effort M — risk med — category: request design
  Why: Cell: generator/user/unclear. Requests must be short, sometimes wrong, and not list defects or hints; without a non-regex map from request phrases to hidden checks, validity may be accidental.
  Done when: every hidden check has a recorded path from request text that names no file, symbol, defect kind, or checker.

- **Make instrument availability a scenario precondition** — CLEAN — value 4 — effort S — risk low — category: prerequisites
  Why: Cell: store/local-agent/missing. The exam should make skills, cards, and calling cards necessary, but a missing, unregistered, or undiscoverable instrument would fail the run for the wrong reason.
  Done when: `exam validate` fails when a required skill, stack card, or calling card is absent or has no logged use path.

- **Add reversible fault sandboxing with snapshot rollback** — SECURITY — value 4 — effort M — risk med — category: sandboxing
  Why: Cell: run/unattended/unsafe. Broken-environment faults such as kill, missing file, misleading note, and broken dependencies can leave shared boxes, model servers, or repos in bad states.
  Done when: after any fault scenario, a sandbox diff is clean except explicitly allowed artifacts.

- **Run hidden-test mutation testing as a grader self-check** — SECURITY — value 4 — effort M — risk med — category: grader testing
  Why: Cell: grader/oracle/wrong. Objective grading must reject wrong solutions and accept other correct ones; zero-token arms check extremes but not whether hidden tests are brittle or wrong.
  Done when: 20 small mutations of oracle or hidden tests produce the expected red/green classification in a report.

- **Mint cards only from redacted local exam failures** — SECURITY — value 4 — effort M — risk med — category: privacy
  Why: Cell: store/unattended/unsafe. The pack wants failures to mint cards/skills, but local repos may contain paths, tokens, or user-specific data that should not enter a reusable card.
  Done when: a redaction receipt shows zero source paths, git hashes, tokens, or user strings in minted cards.

- **Add an unattended exam budget and pause manifest** — SECURITY — value 4 — effort S — risk low — category: budget
  Why: Cell: ops/user/unsafe. Paid Claude arms cost money and local runs share hardware; an unattended exam should stop before spending or resource damage outruns user intent.
  Done when: the run pauses and emits a receipt when token/cost, model slots, or wall-time budgets are exceeded.

- **Publish a grid coverage ledger for the exam** — CLEAN — value 4 — effort S — risk low — category: coverage
  Why: Cell: ops/user/unclear. Surfaces: gen, run, frontier, grader, report, store, ops. Actors: user, local, frontier, other, unattended. Failure: missing/wrong/slow/unsafe/unclear. Empty cells: user-only missing, frontier/slow, store/slow, user/slow; they need no exam change or are receipt-covered.
  Done when: one ledger maps every active idea to a surface/actor/failure cell and explicitly lists empty cells with a one-line reason.

- **Add a failure-mode heatmap to the live Board** — FEATURE — value 3 — effort S — risk low — category: reporting
  Why: Cell: report/user/missing. Surfaces must be seen live and crafted; aggregate scores hide whether a run failed from missing evidence, wrong cause, slowness, unsafe state, or unclear request.
  Done when: each scenario cell on the Board shows pass, wrong, slow, unsafe, and unclear counts.

- **Expose an “exam weather” cell for shared load and spend** — FEATURE — value 3 — effort S — risk low — category: observability
  Why: wild. Cell: ops/user/slow. The user meets the exam on shared cores, one model server, and paid arms; a small live metaphor would make congestion, spend, and pauses obvious without reading logs.
  Done when: the Board shows live core load, model request queue, spend remaining, and a pause reason.

- **Run a split-repair duel across a cross-file defect** — FEATURE — value 3 — effort L — risk high — category: duel
  Why: wild. Cell: frontier/local-agent/wrong. The user wants to see local+Sampo against Fable, not only separate totals; disjoint halves of one cross-file defect can expose which arm fixes, which regresses, and where harness credit belongs.
  Done when: a deterministic merge test grades both halves and names the arm whose fix or regression failed.

- **Add a “ghost card” near-miss probe at known traps** — FEATURE — value 2 — effort M — risk high — category: affordance
  Why: wild. Cell: store/local-agent/wrong. A card can be necessary without being spoon-fed if it materializes only when a run enters a known trap, then logs whether the run recognized and used it.
  Done when: the run log shows the ghost card was offered at the trap and records use or missed opportunity, with no unconditional injection.

Next question: For the cheapest per-session harness, does the user accept one local run plus one paid Fable-with-Sampo arm as the whole-session truth, and which receipt fields are mandatory: pass/fail, cost, latency, or instrument-use?
Next question: Which grid cell breaks first under four concurrent local requests: the 30-minute local scenario, the paid reference arm, or the live receipt?
