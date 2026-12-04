# Brainstorm — lens: bold bets

- **Invert the burden: Sampo ships only what it can replay** — FEATURE — value 5 — effort L — risk med — verification
  Why: “fixed” without a live probe is the largest steer root (54 steers; one screen broken 10×). Every prior idea adds a *detector*; none makes the *claim* falsifiable by construction. Done-claims carry a replay command; the merge train blocks until the replay passes on the real surface (web UI, JARVIS box).
  Done when: `sampo proof T-n` replays the claim against the artifact and the merge train refuses a land with no passing replay.

- **Make the user’s 573 messages the regression suite** — FEATURE — value 5 — effort M — risk low — measurement
  Why: The pack names the measured dataset (573 msgs, 70% repeats). Every new mechanism must pass “would it have prevented steer #k?” on a random 20-ster sample before it ships. This turns the user’s pain into a CI gate, not a report.
  Done when: `fm exam steer --replay` fails any merge that regresses >5% of the sampled steers.

- **Distill frontier traces into a local “reasoning compiler”** — FEATURE — value 5 — effort L — risk high — local-model
  Why: User asked explicitly: “use local models… measure… keep improving… do that for all sessions.” Prior ideas run local models as actors; none compiles *how* the frontier model thinks (decomposition, verification, backtracking) into a reusable local scaffold. Best-of-N + hard verifier is the executor; the compiler is the engine.
  Done when: a local model + distilled scaffold passes ≥90% of S/M tasks the frontier model passes, at <10% cost.

- **Sampo self-simulates the user before every reply** — FEATURE — value 4 — effort M — risk med — agent
  Why: 97% of the time the agent already had what it needed. A local model, primed with the reply’s claims and the user’s steer history, predicts the 3 most likely corrections. If confidence >80%, the reply is revised *before* sending. This is the “think before the user has to” mechanism, collapsed to one cheap probe.
  Done when: the “you didn’t have to say that” counter ticks down ≥50% in 7 days.

- **The Board becomes a live reasoning trace, not a status dashboard** — FEATURE — value 4 — effort M — risk low — web UI
  Why: The 9-panel Board is a museum. The user wants to *see* Sampo think. The “Sampo’s state” panel shows the current pre-reply probe: what it predicted, what it verified, what it withheld. Motion: the panel pulses when a probe fires; it dims when the claim lands.
  Done when: a new user can watch Sampo prevent a steer in real time, without reading logs.

- **wild — Sampo files its own “I was wrong” task the moment a contradiction appears** — FEATURE — value 5 — effort S — risk low — reliability
  Why: The user reported a screen broken 10× while replies said “live.” Sampo should detect the contradiction *itself* (a “fixed” claim + a user message saying “still broken”) and file a task with the evidence, before the user types the 11th time.
  Done when: a user correction to a “fixed” claim auto-files a task with the contradicting message and the original claim.

- **wild — “Trust decay” detector: 3 steers of the same class in 7 days = meta-task** — FEATURE — value 4 — effort S — risk low — reliability
  Why: A mechanism that stops a steer once is good; one that fails 3 times is broken. Sampo should file a *meta-task* to investigate why the existing mechanism failed, not just add another detector.
  Done when: a steer-class repeated 3× in 7 days auto-files a task with the mechanism name and the 3 instances.

- **wild — Sampo runs a “chaos session” nightly on its own repo** — FEATURE — value 5 — effort M — risk med — unattended
  Why: The pack’s standing rules demand self-advancement. Sampo replays yesterday’s session on a local model, counts steers prevented by its own mechanisms, and files a task for any steer that *would have* happened. This is the “keep improving” loop, made concrete.
  Done when: a nightly run produces a report with “steers prevented: N, steers that would have happened: M,” and a task for M > 0.

- **wild — “The user’s silence is a steer”** — FEATURE — value 4 — effort S — risk low — agent
  Why: The user said “I shouldn’t even need to send this message.” If the user is *not* sending messages, Sampo should assume it’s working. If the user *is* sending messages, Sampo should ask “should I have known?” A local model classifies silence as “on track” or “stuck” and adjusts.
  Done when: a session with no user messages for 30 min triggers a “should I have known?” probe that either starts work or says why it can’t.

- **Collapse the 13-capability grid into 3 load-bearing ones** — CLEAN — value 4 — effort M — risk low — scope
  Why: The pack lists 13 capabilities + 2836 research files. The user wants “genuinely good, groundbreaking,” not a museum. The 3 that matter: (1) think before acting, (2) verify before claiming, (3) improve from every steer. Everything else is noise.
  Done when: `coverage.md` has 3 rows, each with a live measurement, and the Board shows only those 3.

- **One verb: `sampo next` owns the entire loop** — CLEAN — value 4 — effort M — risk med — scope
  Why: The user is typing 573 messages because Sampo has 20 verbs. `sampo next` starts a task, verifies it, lands it, reports it, and learns from the steer. No other verb is needed for the common path.
  Done when: a new user can finish a task with one verb and no documentation.

- **wild — Sampo predicts the cost of a task before starting it** — FEATURE — value 4 — effort S — risk low — cost
  Why: The user wants “speed, efficiency, cost.” A local model, primed with the task’s diff and the repo’s history, predicts the cost (tokens, time, gates) before the frontier model starts. If the prediction exceeds the budget, Sampo refuses or routes to a local model.
  Done when: `sampo next --cost` shows a prediction before any tokens are spent, and the merge train blocks tasks that exceed the budget.

- **wild — “Fresh eyes” mode: Sampo clears context on a new task** — FEATURE — value 4 — effort S — risk low — agent
  Why: Session length degrades work. Sampo should explicitly clear its context when a new task starts, not just when the session ends. This is the “forget on purpose” mechanism, made concrete.
  Done when: a new task starts with a clean context, and the Board shows “fresh eyes: ON” for the first 10 min.

- **wild — Sampo explains itself in one sentence when it errors** — FEATURE — value 3 — effort S — risk low — web UI
  Why: The user wants “genuinely good,” not a stack of guards. When Sampo errors, it should say in one sentence: “I can’t do X because Y, and I’ll try Z instead.” No stack trace, no guard list.
  Done when: an error message is ≤30 words and names the next step.

- **wild — “The user never types a verb again”** — FEATURE — value 5 — effort L — risk high — agent
  Why: The ultimate goal: Sampo infers the verb from the user’s message, the repo state, and the steer history. The user types “the screen is still broken”; Sampo runs `sampo proof T-n`, files a task, and ships the fix. No verb, no prompt, no check.
  Done when: a user message with no verb triggers the correct action, and the Board shows “inferred: proof” before the action runs.

Next question: What is the *minimum* set of capabilities a new user needs to see Sampo “think before acting” in the first 5 minutes, and which of the 13 capabilities can be hidden until they’re needed?
Next question: How do you measure “trust” as a first-class metric, and what does a “trust score” of 0 vs 100 look like on the Board?
