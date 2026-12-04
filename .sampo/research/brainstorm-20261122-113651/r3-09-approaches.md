# Brainstorm — lens: approaches

- **Adopt a patch-only builder contract for all model edits** — FEATURE — value 5 — effort M — risk med — category: one-shot
  Why: builders cannot edit headless because Claude Code treats `.claude` lanes as sensitive, yet the same work can be applied outside the model; patch-only also lets syntax, conflict-marker, scope, and secret checks run before anything lands.
  Done when: a builder returns one validated patch plus verify commands, and the harness applies it with no model file-edit tools.

- **Move enforcement from per-tool hooks to project-native pre-commit and gate runners** — PERFORMANCE — value 5 — effort M — risk med — category: guard latency
  Why: 368 slow `PreToolUse` hooks, 73 timeouts, and false Bash refusals show the guard is the hot path; deterministic checks belong where the project already runs them.
  Done when: hooks only block high-risk calls, while pre-commit and gate runners own shape, lint, secret, and test checks.

- **Make git trailers, refs, and notes the durable close ledger** — FIX — value 5 — effort M — risk low — category: reboot recovery
  Why: land restarts dropped queued closes, leaving 60 merged lanes open and 10 GB of worktrees; git metadata survives restarts and is inspectable in any repo.
  Done when: every merge, close, and worktree lease is recorded as a git trailer or ref, and `sampo recover` replays it without re-reading briefs.

- **Run lanes in harness-neutral roots outside the repo** — FIX — value 5 — effort L — risk med — category: isolation
  Why: lanes under `<repo>/.claude/worktrees` are refused by headless Claude Code, and shared `.claude` paths also create cross-session trust ambiguity.
  Done when: a lane uses an external writable root with the repo mounted or copied, and no lane path contains the harness’s sensitive directory.

- **Use tool-native cache lockfiles instead of Sampo-owned disk caps** — PERFORMANCE — value 4 — effort M — risk low — category: flake prevention
  Why: cargo caches drove disk to 2.6 GB and two checkouts sharing one cargo target caused a flake blamed on all 16 lanes.
  Done when: each lane pins its native cache root and lockfile, and Sampo reaps only orphaned external directories.

- **Use `git merge-tree` and temporary candidate refs as the pre-land oracle** — PERFORMANCE — value 4 — effort S — risk low — category: merge safety
  Why: one WIP merge committed conflict markers into `cli.py`, turning 77 test classes red; git already has a cheap dry-merge mechanism.
  Done when: every train is tested as a candidate ref with merge-tree, and red or conflict-marker candidates cannot commit.

- **Treat the user’s next sentence as the mission compiler** — FEATURE — value 4 — effort M — risk med — category: zero command
  wild: the model must emit a structured task graph, not a chat reply, and Sampo refuses to launch until the graph has acceptance criteria and a verify command.
  Done when: one user sentence creates a typed plan, brief, and lane without the user running another command.

- **Run a local “policy compiler” that rewrites risky commands into safe equivalents** — SECURITY — value 4 — effort M — risk med — category: guard false refusals
  Why: `awk '{if ($2>m)m=$2}'` was refused because `>` inside a quoted program looked like a state write; a parser can rewrite or sandbox the command instead of denying it.
  Done when: false-deny cases return either a safe rewritten command or a one-line explanation plus an appeal task.

- **Use content-addressed receipts to skip rework across lanes** — PERFORMANCE — value 4 — effort M — risk low — category: token savings
  Why: builders, reviewers, and land repeatedly re-read the same briefs, diffs, and gate outputs; identical work should be free.
  Done when: a stage checks the receipt hash first and reuses prior evidence when the patch, tree, and policy hashes match.

- **Make every stage a bounded job with a typed failure word** — CLEAN — value 4 — effort S — risk low — category: one-shot
  Why: prose reports, retries, and rechecks create rounds; a job that returns `ok`, `red`, `blocked`, or `needs-human` is cheaper and easier to batch.
  Done when: no stage returns free-form prose except a one-line human-readable note attached to the typed verdict.

- **Use local models as syntax and schema compilers, not as reviewers** — PERFORMANCE — value 4 — effort M — risk med — category: cost
  Why: local JARVIS models are free and best at deterministic checks; Claude is wasted on plan-gate wording, close fields, and flake diagnosis.
  Done when: local models validate schemas, JSON, briefs, and close fields, and Claude is invoked only on judgment gates.

- **Run one “owner lane” for each hot module with serialized patch application** — CLEAN — value 4 — effort M — risk med — category: conflict parking
  Why: 11+ lanes parked in `cli.py`, `train.py`, `lanes.py`, `core.py`, and `MASTER.md`; parallel edits to the same hot file create conflicts and marker commits.
  Done when: hot modules have one active writer ref, other lanes emit patch proposals, and conflicts are resolved only by the owner.

- **Turn every guard denial into a self-healing fix task** — FIX — value 3 — effort S — risk low — category: denial loop
  wild: a denial does not merely block; it files a card or patch that makes the next equivalent command pass, then records the counterexample.
  Done when: repeated denials for the same command class decrease to zero without manual edits.

- **Use a “no-lead” shadow run as the release gate** — SECURITY — value 4 — effort M — risk med — category: zero touch
  wild: before enabling a pipeline change, replay a recent task with the lead’s tool calls forbidden and compare cost, wall time, and reds.
  Done when: a task can be landed with zero lead tool calls in the shadow run, and the receipt shows the saving.

Next question: Which one approach should become the default contract — patch-only builders, git-native durable state, or harness-neutral lane roots — so the next round can spec its exact schemas and failure modes?
