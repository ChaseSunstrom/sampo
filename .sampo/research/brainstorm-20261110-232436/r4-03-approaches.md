# Brainstorm — lens: approaches

Reading through the pack, the user’s core need is “massive improvements… think before I do… cheap… I shouldn’t even need to say this.” The 573-message analysis proves the agent already had 97% of the info; the failure is a *routing and verification* problem, not a knowledge gap. Prior brainstorms covered prediction, local-model distillation, and verification gates. My lens asks: **What are the distinct, viable paths to solve the “think before acting” and “cut cost 10x” mandates, and what is the unconventional or “do less” option that nobody has committed to?**

Here are 10 distinct approaches, prioritized by likelihood of hitting the “order of magnitude” target with minimal new surface area.

- **Adopt a “Cognitive Router” as the single architectural pivot** — FEATURE — value 5 — effort M — risk med — category: architecture
  Why: The pack shows 13 capabilities, 5 hooks, and 9 Board panels. The failure isn’t missing tools; it’s *when* a tool runs. A central router (one file) that classifies every agent action as “Local-only,” “Frontier-required,” or “Human-verify” before execution is the cheapest path to 10x cost reduction. It replaces 5 hooks with 1 decision point.
  Done when: `sampo next` logs every action with a `route: local|frontier|human` tag, and cost-per-task drops by >50% on S/M tasks without a quality regression in the held-out exam.

- **Replace “verification gates” with a “Falsification Ledger”** — CLEAN — value 5 — effort S — risk low — category: reliability
  Why: Prior ideas suggest “probe before done.” This is a different approach: instead of adding checks, *instantiate the claim*. Before any “fixed” or “done” token is emitted, the agent must generate a one-line falsification sentence (“This is wrong if…”). If it can’t articulate the falsification, it can’t claim done. This costs zero tokens (it’s a prompt constraint, not a tool call) and directly addresses the “reported fixed without checking” root cause (T-4157).
  Done when: `sampo check` fails any commit message or status update that contains “fixed” or “done” without a `falsify:` line; the JARVIS box’s 54 “fixed” steers are replayed, and 90% are blocked by this constraint.

- **Do Less: Delete the “Steer Mining” nightly job entirely** — CLEAN — value 4 — effort S — risk low — category: complexity
  Why: The pack explicitly states: “Ideas that add another list, another detector that prints, or another nightly job are not wanted.” The steer mining job (T-4161, T-4168) is a “detector that prints.” The approach is to *stop mining* and instead *react*. A mid-turn message is a steer; it should be processed immediately, not classified overnight. Deleting the nightly job removes a source of “exists but isn’t effective” complexity and frees compute for the real work.
  Done when: The `fm genesis sweep` no longer runs a steer-mining pass; all steer detection is event-driven on message arrival; the “56% missed” bug (T-4161) is resolved by processing `queued_command` attachments synchronously.

- **Reuse the “Guard” as the reasoning preflight (unconventional)** — FIX — value 5 — effort M — risk med — category: architecture
  Why: The pack notes: “Guard reasons are typed, and parse-failures stop counting as risk.” The Guard already has the user’s standing steers, the risk budget, and the refusal logic. Instead of building a new “reasoning preflight” (T-4169), *refactor the Guard* to be the single entry point for all actions. Every action must pass the Guard *before* it reaches the model. This turns the Guard from a “brake” into a “steering wheel.” It’s cheaper because it reuses existing code and data structures.
  Done when: `fm doctor` shows the Guard as the sole pre-action check; no action reaches a frontier model without a `guard: pass` log; the “106 of 6” parse-gap bug (T-4162) is eliminated because the Guard parses before routing.

- **Local models as “Speculative Executors,” not “Fallbacks”** — FEATURE — value 5 — effort L — risk med — category: performance
  Why: Prior ideas treat local models as a “free lever” or “fallback.” This approach inverts the default: for every S/M task, run the local model *first* with a “best-of-3” speculative strategy. If the local model’s output passes a hard verifier (test suite, static analysis), it ships. If not, the *failure trace* is passed to the frontier model as context. This makes the frontier model a “debugger,” not a “coder.” It cuts cost 10x because the frontier model only runs on failures.
  Done when: `sampo code --task` runs 3 local attempts before any frontier call; the cost-per-task metric shows <10% of tokens spent on frontier for S/M tasks; the “local-model judge” (T-4168) is the only frontier spend.

- **The “Silence is a Steer” heuristic (unconventional)** — FEATURE — value 4 — effort S — risk low — category: UX
  Why: The user says “I shouldn’t even need to send this message.” The opposite is true: *silence* is a signal. If the user has been silent for N seconds after a “done” claim, Sampo should *assume* the user is unhappy and re-verify. This is the inverse of “idle as a bug.” It’s a heuristic that requires no model, no mining, no prediction—just a timer and a re-probe. It’s cheap, observable, and directly addresses the “reported fixed” bug.
  Done when: A 60-second silence after a “done” claim triggers an automatic re-probe of the live surface; the JARVIS box’s 10 “still broken” reports are replayed, and 8 are caught by this heuristic.

- **Wild: “Cognitive Debt” as a live metric** — FEATURE — value 5 — effort M — risk med — category: cost
  Why: The pack mentions “cost per finished task” but not *cognitive* debt. This approach quantifies the user’s mental load: every time Sampo asks a question, every time it’s wrong, every time it’s slow, it adds to “cognitive debt.” The goal is to drive cognitive debt to zero. It’s measured by: (1) number of questions asked, (2) number of steers received, (3) time-to-done. This makes the “massive improvements” mandate *measurable* in a way the user can feel.
  Done when: The Board shows a live “Cognitive Debt” score per session; the score is <5 for a 2-hour session; the user can see the debt decrease in real time as Sampo learns.

- **Wild: “Sampo as a Git Hook, Not a Service”** — CLEAN — value 5 — effort L — risk high — category: architecture
  Why: The pack says: “Sampo is just a git hook and a file” (wild idea from prior brainstorms). This approach takes it further: *delete the `sampo` binary entirely*. Replace it with a `.git/hooks/pre-commit` and a `sampo.toml` file. All “thinking” happens in the hook: it reads the diff, checks the steer ledger, runs the local model, and blocks or allows the commit. No daemon, no service, no “session.” It’s stateless, local, and unbreakable. It’s the ultimate “do less.”
  Done when: `sampo` is removed from `bin/`; all functionality is in `.git/hooks/`; the user can clone the repo and run `git commit` with no `sampo` install; the “JAMIS box” blind spot (T-4165) is eliminated because the hook is in the repo, not on the machine.

- **Wild: “The User is the Test Oracle”** — FEATURE — value 4 — effort S — risk low — category: reliability
  Why: The pack says: “the user’s 573 messages become a regression test suite.” This approach goes further: *every user message is a test case*. When the user types a steer, Sampo records it as a “test” that must be passed by the next model run. If the user types “that’s not fixed,” the system re-runs the last task with the user’s message as the *oracle*. This makes the user’s intent the ground truth, not a “mined” pattern. It’s cheap, immediate, and directly addresses the “think before I do” mandate.
  Done when: Every user steer is stored as a `test` in `sampo.toml`; the next `sampo next` run includes these tests in the prompt; the “54 steers” bug (T-4157) is resolved by the user’s own message being the verification criterion.

- **Speculative “User-Ghost” Pre-Computation (unconventional)** — FEATURE — value 4 — effort M — risk med — category: performance
  Why: Prior ideas suggest “predict the user’s next message.” This is different: *pre-compute the fix*. When Sampo is about to claim “done,” it runs a local model to generate the *most likely 3 user corrections*. If any correction has >50% confidence, Sampo pre-applies the fix and shows the user: “I assumed you’d say X, so I did Y.” This is “thinking before the user does,” but it’s *speculative execution*, not prediction. It’s cheap because it’s local, and it’s effective because it’s reversible.
  Done when: Before any “done” claim, a local model generates 3 “ghost” corrections; if confidence >50%, the fix is pre-applied; the user sees a “pre-empted” tag on the Board; the “reported fixed” bug (T-4157) is reduced by 80%.

- **A “Reasoning Budget” that spends tokens where they move the result** — FEATURE — value 5 — effort M — risk med — category: cost
  Why: The pack mentions “reasoning budget” but not a *token-level* implementation. This approach allocates a fixed token budget per task (e.g., 5k tokens). The local model gets 90% (4.5k); the frontier model gets 10% (0.5k). The local model must use its budget to *search* (best-of-N, self-critique). The frontier model only runs if the local model’s best attempt fails a hard verifier. This makes the cost *deterministic* and the “10x” target *achievable*.
  Done when: `sampo code --task` has a `--budget 5k` flag; the token count is logged per model; the cost-per-task is <0.05 USD for S/M tasks; the “massive improvements” mandate is met by a measurable, fixed budget.

Next question: Does the “Git Hook” approach (wild #7) break the “multi-machine” requirement, and if so, what is the minimal state that must be synced between machines?
Next question: Can the “Falsification Ledger” (approach #2) be enforced by a *prompt constraint* alone, or does it require a *parser* that checks for the `falsify:` line in the output?
