# Brainstorm — lens: grid

- **Add a "trust dial" that explains every autonomous act in plain language** — FEATURE — 5 — M — low — reliability
  Why: The Board shows state, not *why*. The user's core complaint is "it didn't think through the problem." A live dial (green/yellow/red) that narrates "I’m shipping T-4116 because the gate is green and the last steer was 2h ago" turns opacity into trust. *wild*
  Done when: Every autonomous action (ship, merge, lane-start) logs a one-sentence human-readable reason to the Board’s "latest decision" cell.

- **Build a "lie detector" that replays every "done" claim against live repo state** — SECURITY — 5 — M — low — reliability
  Why: 54 steers came from "fixed" without checking. This is a *failure mode* (wrong) crossed with *agent* actor. A background probe re-runs the verification command for any task marked done in the last hour.
  Done when: `sampo proof --recent` returns 0 discrepancies on a fresh test run.

- **Create a "steer-class" index that generalizes each user correction** — FEATURE — 5 — L — med — agent
  Why: The user repeats 70% of steers. Instead of logging each message, Sampo clusters them into classes (e.g., "verify before done," "don’t ask under autonomy") and injects the class rule at the *decision moment*. *wild*
  Done when: A new steer matching an existing class is auto-recognized and the class rule is cited in the agent’s reasoning trace.

- **Add a "local-model judge" that scores frontier-model outputs before they ship** — PERFORMANCE — 4 — M — low — cost
  Why: The user wants local models to reach frontier capability. A cheap local model can verify syntax, test-pass, and style *before* the frontier model spends tokens on refinement.
  Done when: `samo code --local --judge` reduces token spend by >30% on S/M tasks without lowering pass rate.

- **Build a "promise ledger" that tracks "Next:" across turns** — FIX — 5 — S — low — reliability
  Why: Promises are dropped. A simple ledger stores each "Next: X" and checks if X was started on the next turn. If not, it injects "You said X next" into the context.
  Done when: 0 promises are dropped in a 10-turn session without manual intervention.

- **Add a "idle-as-bug" heartbeat that asks "why am I not working?"** — FEATURE — 4 — S — low — unattended
  Why: Sampo waits for "continue." A 10-minute idle trigger asks the agent to start a ready task or say why it can’t.
  Done when: No session stays idle >10 min with ready tasks in the queue.

- **Create a "remote-probe" sync that checks JARVIS box for the same bugs** — SECURITY — 4 — M — med — agent
  Why: The JARVIS box fixed bugs the user reported here. A cross-machine diff of recent fixes and steers surfaces blind spots.
  Done when: `sampo sync --remote` flags a bug present on this machine but fixed on JARVIS within 1 hour.

- **Build a "cost-per-task" live counter on the Board** — FEATURE — 4 — S — low — user value
  Why: The user wants cost/efficiency improvements. A live number ($/task, min/task) at the top of the Board makes regressions visible.
  Done when: The Board displays a real-time cost-per-task average over the last 10 tasks.

- **Add a "self-matching refusal" cache that stops re-hitting the same guard** — FIX — 5 — S — low — security
  Why: 106 lines of self-matching pgrep/pkill refusals. A cache stores the refused command and its named rewrite, so the agent never re-hits it.
  Done when: 0 self-matching refusals in a 1-hour session.

- **Build a "pause-lift" mechanism that clears `sampo pause --until` automatically** — FIX — 4 — S — low — CLI
  Why: The user had to lift the pause manually. A timer clears the pause when the time is reached, unless the user explicitly blocks it.
  Done when: `sampo pause --until 1am` lifts itself at 1am without user action.

- **Create a "forecaster" that predicts the user’s next steer** — FEATURE — 4 — L — high — wild
  Why: *wild* A small local model trained on the user’s 573 messages predicts the next 3 likely steers. If confidence >80%, Sampo pre-stages the fix.
  Done when: The forecaster predicts the user’s next steer with >70% accuracy over 10 sessions.

- **Build a "chaos-on-idle" loop that attacks Sampo’s own codebase** — PERFORMANCE — 4 — L — med — wild
  Why: *wild* When idle, Sampo runs fuzz tests, mutation testing, and security scans on its own repo, filing issues as tasks.
  Done when: Sampo files 3 new bugs in its own codebase during a 2-hour idle period.

- **Add a "trust dial" to the morning card** — FEATURE — 4 — S — low — reliability
  Why: The morning card should lead with "caught before you’d have noticed: N." Each item shows the steer that would have happened and the fix that preempted it.
  Done when: The morning card includes a "preempted steers" count and 3 examples.

- **Build a "settings-reconcile" check that live-updates config from user steers** — FIX — 5 — M — low — reliability
  Why: Settings drift from what the user said. A nightly pass reconciles live settings to the user’s stated preferences.
  Done when: 0 setting mismatches between the user’s steers and the live config after a nightly run.

- **Create a "local-model actor" that builds S/M tasks in parallel lanes** — FEATURE — 5 — L — med — performance
  Why: The user wants local models to do real work. A lane system routes S/M tasks to local models, with a frontier quality gate.
  Done when: 50% of S/M tasks are built by local models with <10% quality regression vs. frontier.
