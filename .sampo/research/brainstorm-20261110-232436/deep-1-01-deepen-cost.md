# Brainstorm — lens: deepen: cost

**Answering earlier brainstorms through the cost lens:**
- *Fixed caps measured vs guessed*: T-1231 and T-1266 show cost caps are measured against duel data. The pack doesn't say which caps (SESSION_K, wave size) are still guessed.
- *Re-ask: miss or progress check?*: The cost model must distinguish. A "miss" re-ask costs a full re-do; a "progress check" costs one local-model turn. Conflating them inflates the cost-of-miss metric.

---

- **Route every task through a local-model cost predictor before any model call** — FEATURE — 5 — M — low — cost
  Why: T-1266 picks ceremony per task kind from duel data; T-1231 measures cost. The predictor is the missing link: before a task starts, estimate its cost class and pick the cheapest path. User: "I want it to be cheap."
  Done when: every closed task has a pre-start cost estimate, and the estimate's class matches the actual cost's class ≥ 80 % of the time.

- **Run Sampo in frontier-free mode: 100 % local + repo tools, frontier only on explicit escalation** — FEATURE — 5 — L — med — cost
  Why: Grows "do less." T-4168 (local models do real queue work) and T-4169 assume frontier is the default. Flipping it is the order-of-magnitude cut the user asked for.
  Done when: a full task cycle (plan → build → verify → land) completes on a mid-size repo with zero frontier calls and passes the same gates.

- **Write a cost contract per task: max tokens, max time, max frontier calls; kill on breach** — FEATURE — 4 — M — low — cost
  Why: Grows "predict-and-preempt." T-1266 already picks ceremony per kind. The contract makes the prediction enforceable: breach = kill and re-route, not burn.
  Done when: a task exceeding its contract is auto-killed and re-routed within one cycle, with the breach logged.

- **Let the local model do the thinking; the frontier model does only the execution** — FEATURE — 5 — M — med — cost
  Why: User: "the agent thinks the problem through before the user has to" (T-4169). Planning and self-checking are what frontier is good at but expensive; writing code and running tests are what local can do. Separating them means frontier is called only for execution.
  Done when: on real tasks the local model's plan and self-check agree with a frontier model's ≥ 80 % of the time, and frontier is invoked only for the execution step.

- **Run only the tests whose inputs changed, via a test-to-file dependency graph** — PERFORMANCE — 4 — M — low — cost
  Why: Grows "blast-radius test selection." T-4113 shows tests run per task. If the dependency graph is known, a change to file X requires only the tests that depend on X.
  Done when: a task modifying 3 files runs ≤ 30 % of the full suite, and all changed files' tests are included.

- **Count user re-asks as the highest-cost event and target them** — FEATURE — 5 — S — low — cost
  Why: 54 steers from "fixed" without checking; 70 % of 210 steers were repeats. A re-ask costs the user's time, trust, and the agent's re-do. This is the cost the user feels most.
  Done when: every task record includes a re-ask count, and the rolling re-ask rate drops ≥ 20 % over 3 generations.

- **Treat context as a finite cost resource: re-derive key facts from the repo before compacting** — FEATURE — 4 — M — med — cost
  Why: Grows "context compaction." Every token in context is a compounding cost. At 80 % context a local model re-derives the top-5 key facts from the repo, avoiding the compaction loss.
  Done when: at 80 % context the local model re-derives the top-5 key facts and they match the originals ≥ 90 % of the time.

- **Use a local model as the cheap verification oracle; escalate to frontier only on ambiguity** — FEATURE — 4 — M — low — cost
  Why: T-0797 (verification via native tools); T-4157 (Stop hook nags about missing verification). "Is this really fixed?" is the most expensive check. A local model + repo tests can verify cheaply; frontier only if ambiguous.
  Done when: the local oracle correctly identifies "fixed" vs "not fixed" ≥ 90 % of the time, and frontier verification calls drop ≥ 50 %.

- **Auto-open a cost-reduction mission when rolling cost-per-task increases > 10 %** — FEATURE — 4 — S — low — cost
  Why: Grows "forever improvement loop" applied to cost. T-1231 measures cost. If rolling cost-per-task rises, the next seed opens with a cost-reduction mission. "Tower advances itself" applied to cost.
  Done when: a > 10 % increase over 5 tasks auto-files a cost-reduction task in the next seed, with the specific increase as the goal.

- **Cache repo state per commit; first task pays full read, subsequent tasks pay diff only** — PERFORMANCE — 4 — M — low — cost
  Why: Grows "cache repo state per commit." If the repo state is cached per commit, every subsequent task starts with zero re-read cost. First task pays full read; subsequent pay only the diff.
  Done when: a second task on the same repo state reads ≤ 20 % of the first task's read tokens, and the cache is correctly invalidated on a new commit.

- **wild: Pre-compute the next likely user request during idle, so the answer is ready when they type it** — FEATURE — 5 — L — med — cost
  Why: Grows "speculative user-ghost" + "idle capacity starts work." 573 messages, 70 % of steers are repeats. If Sampo predicts the next likely request from session patterns and pre-computes it during idle with a local model, the answer is already there.
  Done when: during idle > 10 min Sampo pre-computes the top-3 likely requests, and when the user's next message matches one the answer returns with no frontier call.

- **wild: Measure Sampo running on Sampo as the primary cost benchmark** — FEATURE — 4 — M — low — cost
  Why: Grows "Sampo's own codebase is the first benchmark." Running Sampo on its own repo exercises all code paths on a real, evolving codebase. The cost per task on Sampo's own repo is the most honest measure of what Sampo costs to use.
  Done when: every generation records the token, time, and frontier-call cost of every task Sampo completes on its own repo, and the rolling cost-per-task is visible on the board.

- **wild: Track cognitive debt from context loss; repay it with a local model before the next decision** — FEATURE — 4 — M — med — cost
  Why: Grows "Cognitive Debt" + "context compaction." When context is compacted, facts are lost. Before the next decision that needs those facts, a local model re-derives them from the repo, repaying the debt.
  Done when: after compaction the top-5 lost facts are re-derived by a local model before the next task decision, and they match the originals ≥ 85 %.

Next question: What is the actual token cost of a local model call versus a frontier model call on the user's hardware, and does the cost model use real measured numbers or estimates?
Next question: If the local model is the default and the frontier model is escalation, what is the exact escalation criterion, and who decides it (the router, the task, or the user)?
