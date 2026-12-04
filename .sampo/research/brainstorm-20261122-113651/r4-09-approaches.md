# Brainstorm — lens: approaches

- **Run command-shaped asks directly** — PERFORMANCE — 5 — M — med — direct
  Why: the user wants action without running commands, and one-command chores burn lead turns. Trade-off: unsafe asks still get lanes.
  Done when: “run tests”, “fix typo”, and “close task” finish in one guarded call with a receipt, while multi-file mutations still get lanes.

- **Use a path-remapped scratch workspace for every lane** — FIX — 5 — M — med — workspace
  Why: headless edits fail on `.claude/worktrees`, and the cwd-keyed guard had a hole. Trade-off: remapping needs tests.
  Done when: builders see `/workspace`, never `.claude`, and patches reach the real repo only through the guard.

- **Replace command-string guards with capability sandboxes** — SECURITY — 5 — L — high — sandbox
  Why: `awk` false denial, slow hooks, and the confinement hole all come from regex over commands. Trade-off: OS sandbox support varies.
  Done when: denial names the missing capability, the awk case passes, and red-team commands cannot leave the declared grant.

- **Make structural edits codemod-first** — FEATURE — 5 — L — med — codemod
  Why: 12k-line `cli.py` and hot modules create conflicts and review rounds. Trade-off: organic edits need a model fallback.
  Done when: 50% of rename/move/refactor tasks land with zero model file edits and one deterministic apply.

- **Run documentation as executable policy** — FEATURE — 5 — M — med — docs
  Why: any repo must work with zero Sampo config; docs, CI, and Makefiles are the cheapest policy source. Trade-off: stale docs need canaries.
  Done when: a fresh repo lands a task from docs alone, and a broken setup doc is caught before use.

- **Run a falsification-first gate for changed lines** — PERFORMANCE — 5 — L — high — gate
  Why: a 42-minute gate blamed 16 lanes for one flake; shape tests were missed. Trade-off: missing falsifiers must file tasks.
  Done when: every changed line has a cached counterexample or mutation kill, and irrelevant full-suite runs are skipped.

- **Use build-system-native caches and locks** — FIX — 4 — M — low — cache
  Why: shared cargo target dir caused a class-wide flake; Sampo caps ignored free disk. Trade-off: build quirks need probes.
  Done when: two lanes run the flaky class concurrently without false red, and cache cleanup follows live disk.

- **Escalate by calibration, not fixed model tier** — PERFORMANCE — 4 — M — med — calibration
  Why: local models are free but 0 of ~120 lanes used them; tiering by guess wastes cost. Trade-off: miscalibration needs exams.
  Done when: a 20-task sample skips Claude when local confidence is calibrated high, and low confidence escalates with evidence.

- **Treat any agent CLI as a backend** — FEATURE — 4 — L — med — backend
  Why: the constraint requires Claude Code, `sampo code`, and unknown harnesses/stacks. Trade-off: output variance needs conformance.
  Done when: one brief and acceptance contract land verified commits on three CLIs, compared by receipt and diff.

- **Simulate the next run as a no-op market (wild)** — FEATURE — 4 — M — med — simulator
  Why: the user wants 10x before spend; the lead burns turns on retries, requeues, and diagnosis. Trade-off: simulation can be wrong.
  Done when: for 20 sampled asks, the no-op forecast ranks the actual cheapest safe path first at least 80% of the time.

- **Reduce repeated closed tasks to replay commands (wild)** — PERFORMANCE — 5 — M — med — reducer
  Why: closed tasks already contain ask, diff, tests, and receipt; card mining is underused. Trade-off: overfitting needs held-out replay.
  Done when: 20% of new asks match a replay command that lands green without a model builder.

- **Make done a machine certificate (wild)** — CLEAN — 4 — M — low — certificate
  Why: five prose audits and typo close fields force hand closes. Trade-off: the schema must stay readable and evolvable.
  Done when: close cannot land unless a signed certificate validates tree hash, tests, security, cost, and receipt.

Next question: What is the measured plain-CC token baseline per task kind, so the 10x ceiling can be a hard per-run number rather than a vibe?
Next question: Which three repos and harnesses must pass the no-op simulator before it is allowed to gate real spend?
