# Brainstorm — lens: bold bets

**Answering earlier questions through this lens:**
The token ceiling isn't a vibe — it's $CC_cost ÷ 10 per task, and the shadow run (below) measures CC_cost. The "most expensive lead tool call" question is malformed: the loop itself is the cost, not one chore inside it. The source of truth for "red" is the compiled invariant set, not a hand-kept file.

- **Split any module over 2000 lines as a standing background lane** — CLEAN — value 5 — effort M — risk med — category: self-maintenance
  Why: 11+ lanes parked on conflicts in cli.py (12k), train.py, lanes.py, core.py; one merge committed conflict markers that turned 77 classes red. Module size *is* the conflict-park root cause. A standing lane that splits over-threshold modules, tests, and lands the split keeps the tree small enough that conflicts can't form.
  Done when: no module exceeds 2000 lines for more than one train cycle; conflict parks hit zero over 7 days.

- **Compile the test suite into millisecond invariants for the gate** — PERFORMANCE — value 5 — effort L — risk med — category: gate-architecture
  Why: gate mean was 153 min (11-21) → 9.2 min (11-22); still the bottleneck. Tests are for development; the gate is for verification. Compile the suite into type-checks, structural checks, and cached verdicts so the gate is a 90-second check, not a test run.
  Done when: a 7-lane train gates in under 2 min without running the full suite.

- **Merge all pending lanes in a virtual tree before starting any** — FEATURE — value 5 — effort L — risk low — category: conflict-prediction
  Why: 11+ lanes parked on conflicts discovered *after* work is done. Merge all pending lanes in a virtual tree first; report "lane X conflicts with lane Y on cli.py:4200" before spending tokens. The user can re-sequence before the conflict becomes real.
  Done when: zero lanes parked on a conflict that a virtual merge would have predicted.

- **Treat the brief as source code and the pipeline as a compiler** — FEATURE — value 5 — effort L — risk high — category: task-architecture
  Why: 3–4 plan-gate refusals per M plan; builders → reviewer → fix → re-review; security fixes 2–4 rounds. The brief is a document, so the pipeline is a conversation. Make the brief typed source: the pipeline compiles it in one pass or fails with a specific error. No rounds.
  Done when: a well-typed brief lands a PR in one pipeline pass, zero review rounds.

- **Delete the command layer: the user's words are the task** — FEATURE — value 5 — effort M — risk med — category: interface
  Why: "if I ask you to do something, you should be able to do it without me running a command." Current flow: words → parse → command → run. Delete the middle. Words → act. No task ID, no `sampo triggers set`, no intermediate representation.
  Done when: "set the self filed tasks to unlimited" lands with no `sampo` command in the trace.

- **Replace the CLI with a notification** — FEATURE — value 4 — effort M — risk med — category: interaction-model
  Why: the user wants zero commands. Sampo wakes on a schedule, runs what's ready, and sends "I did X, Y, Z; PR here." The interface is a push notification, not a terminal you pull.
  Done when: a task lands queue→PR with zero user-initiated commands.

- **Key the evidence cache by structural equivalence, not tree hash** — PERFORMANCE — value 4 — effort M — risk low — category: evidence
  Why: tree-hash caching means any change invalidates everything. If two changes share shape (same files, same diff structure, same test impact), the prior proof *is* the proof. Survives unrelated changes.
  Done when: a structurally identical change lands without re-running the suite.

- **Build the immune system: every failure class gets a permanent antibody** — SECURITY — value 5 — effort M — risk low — category: reliability
  Why: one flaky class parked 16 lanes; shape-cull blamed all 16 for a red in every subset; awk `>` read as a state write. Each is a class that should never recur. Identify the class, emit a checker/guard/test, and require the class count to monotonically decrease.
  Done when: new failure classes per week strictly decrease for 4 consecutive weeks.

- **Make the pipeline a DAG: back-edges are bugs, not features** — CLEAN — value 5 — effort L — risk high — category: one-shot
  Why: builder → review → fix → re-review; 2–4 rounds for security. The cycle is the cost. A DAG has no back-edges. If review finds an issue, the pipeline was under-informed, not the work. Fix the first pass, don't add rounds.
  Done when: 10 consecutive tasks land in one review pass.

- **Simulate the next 24 hours before any lane starts** (wild) — FEATURE — value 4 — effort L — risk med — category: simulation
  Why: the pipeline is reactive: start, discover conflicts, discover flakes, discover reds. At 03:00, Sampo dry-runs the full next day on the local model (free): which lanes start, finish, conflict; total cost; completion times. The user sees the day before it happens and can re-sequence. (wild)
  Done when: the user sees a 24-hour prediction with conflicts, cost, and completion before any lane starts.

- **Score every module by fitness and let Sampo evolve the codebase** (wild) — CLEAN — value 4 — effort L — risk high — category: evolution
  Why: the 12k-line monolith is a population with no selection pressure. Score each module: conflict rate, review rounds, cost per task, test pass rate. Low-fitness modules get auto-refactored; high-fitness patterns get amplified. The codebase is a living population; Sampo is the selection pressure. (wild)
  Done when: the worst module's fitness improves 50% in one month with no manual refactoring.

- **Show the metabolism: tokens in, code out, waste** (wild) — FEATURE — value 3 — effort S — risk low — category: observability
  Why: "10x cheaper" is a vibe. Per run, show: tokens spent, tokens that became landed code, tokens wasted (retries, re-reads, false-denies). The 10x target becomes "90% metabolic efficiency." The user sees exactly where the tokens go. (wild)
  Done when: the dashboard shows token-to-code ratio and top-3 waste categories for the last 100 runs.

- **Digest the repo overnight into a 20k-token semantic model** (wild) — PERFORMANCE — value 4 — effort M — risk med — category: context
  Why: the lead re-reads ~180k tokens per compaction. At 03:00, the free local model reads every file, builds the module map, dependency graph, API surface, and test coverage into a 20k-token "stomach" file. Next day, every agent starts with the model, not by re-reading. (wild)
  Done when: a builder completes a task using the 20k model without reading more than 3 files directly.

- **Run the shadow: Sampo vs plain Claude Code on the same task** — FEATURE — value 4 — effort M — risk low — category: proof
  Why: "10x cheaper than CC" is asserted, not measured. For every task, run a shadow on plain CC in parallel. Compare cost, wall-clock, rounds, breakage. The user sees "Sampo: $0.02, 3 min, 1 round. CC: $0.20, 17 min, 3 rounds." The 10x is proven.
  Done when: 10 shadow comparisons show Sampo winning on cost and time for ≥ 8 of 10.

- **Run a 10-minute birth protocol for every new repo** — FEATURE — value 4 — effort S — risk low — category: onboarding
  Why: "all repos and projects, not just the ones I have." Current onboarding is ad-hoc. A 10-minute birth: read every file, run tests, detect patterns, write the project profile and birth certificate. Done once; every later run is cheap because the project is born.
  Done when: a stranger's repo is onboarded in under 10 min and the first task lands with zero user-supplied config.

Next question: what is the exact structural-equivalence relation for the proof cache — same files + same diff shape + same test impact, or a learned embedding — and who computes it, the compiler or the local model?
Next question: if the pipeline is a DAG with no back-edges, what is the typed failure contract when the *first* pass is wrong — does the compiler emit a fixable error, or does the task fail and re-queue with a corrected brief, and who writes the correction, the local model or the user?
