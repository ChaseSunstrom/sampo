# Brainstorm — lens: bold bets

- **Run Sampo as its own first customer, nightly, on its own repo** — FEATURE — value 5 — effort M — risk med — category: self-proof
  Why: The pack is Sampo's own repo. Every feature (lanes, gates, merge train, local-model queue) should run on Sampo itself as the canonical regression: a nightly `sampo run --self` that files, plans, builds, proves, and ships one real Sampo task unattended, scored against the frontier model. The user's words "find issues before I do" are strongest when the product finds its own bugs. This is the held-out benchmark the standing rules demand but no task owns end-to-end.
  Done when: a nightly job files a real Sampo task, lands it green through the merge train, and the scorecard records cost/time vs the frontier baseline, with the number trending down.

- **A "reasoning budget" that spends frontier tokens only where they move the result** — FEATURE — value 5 — effort L — risk high — category: cost
  Why: User wants 10x cheaper, and local models measured against Claude. The bold move: every task opens with a one-line frontier "is this trivial?" gate; trivial → local-only with best-of-N; non-trivial → frontier but with early-exit the moment the local verifier agrees twice. Measure by the frontier-token share per finished task, reported live. This directly attacks "cost per finished task by an order of magnitude."
  Done when: the Board shows frontier-token share per task, and the fleet average drops ≥5x from baseline without a pass-rate regression.

- **Distill a per-task "scaffold" from frontier traces into a cached local prompt** — FEATURE — value 5 — effort L — risk high — category: local-model
  Why: "Distilling the frontier model's traces into the small model's context" is named but unowned. Bold version: after any frontier run passes, extract the decision points (not the whole transcript) into a compact scaffold; store per-task-class; the local model replays the task with that scaffold. Measure by local-vs-frontier agreement rate climbing across generations, no human in the loop.
  Done when: for a held-out task class, local-model pass rate with scaffold exceeds local-only by a measured margin, recorded in the scorecard.

- **wild — Sampo predicts and pre-stages the user's next steer, then shows the forecast on the Board** — FEATURE — value 4 — effort M — risk med — category: forecast
  Why: The user repeated things "already said" ~70% of the time. A small local model, fine-tuned on the 573 messages, predicts the next message with confidence; above threshold Sampo pre-stages the fix and surfaces "I think you'll say X, so I did Y." If wrong, it costs one cheap line. The wildness: making the forecast itself visible turns trust into a dial the user can watch.
  Done when: the Board shows the live forecast + confidence, and the "steers prevented" counter increments when a pre-stage matches a later message.

- **wild — A "trust dial" the user turns, not a config file** — FEATURE — value 5 — effort M — risk med — category: autonomy
  Why: The session sat idle 10.5h on a self-lifting pause; autonomy was binary and brittle. The bold bet: one knob (0–100) that maps to concrete behaviors (may-act-without-ask, may-ship, may-pull-other-boxes), with Sampo *explaining* what it will and won't do at the current setting, and self-dialing down only on a *measured* near-miss (not a parse-gap). This answers "find issues before I do" at the process level: the dial is the interface to the risk budget.
  Done when: the Board shows the dial, the current setting's plain-language policy, and a log of every self-adjustment with the measured trigger that caused it.

- **Turn the merge train into a self-correcting feedback loop** — FEATURE — value 4 — effort M — risk med — category: reliability
  Why: The train lands work but doesn't learn. Bold version: each landed commit that later causes a regression files a *causal* task ("commit X broke Y, root Z"), and the planner deprioritizes the Z-class. Measure by the regression-per-landed-commit rate trending down. This is "find issues before I do" applied to Sampo's own ship path.
  Done when: regressions auto-file causal tasks and the regression-per-land metric drops over a week.

- **A "lie detector" gate that replays every "done" claim against live repo state** — FEATURE — value 5 — effort M — risk low — category: reliability
  Why: The largest steer root (54) was "fixed" reported without checking the real thing; one screen was reported broken 10x while replies said it was live. Before any "done" is emitted, a cheap local probe re-runs the *named* verification (the real artifact, the real endpoint), not the log line. This is the single highest-leverage fix in the pack.
  Done when: no "done" passes without a fresh probe result attached, and the "reported-fixed-but-still-broken" count is zero in a test session.

- **Make the frontier model's decision traces a versioned, replayable artifact** — FEATURE — value 4 — effort M — risk low — category: local-model
  Why: Distillation needs the raw material. Bold version: every frontier run writes a compact, structured trace (decisions, not tokens) to disk; the local-model improvement loop and the nightly self-run replay these. This makes "keep improving" a concrete pipeline rather than a hope, and is cheap (writes, no extra frontier calls).
  Done when: traces exist per task, are replayable, and the local-model loop consumes them without manual extraction.

- **Idle-time "chaos drill": Sampo attacks itself when nothing else runs** — FEATURE — value 3 — effort L — risk med — category: reliability
  Why: "Background work runs on need and idle." Bold version: during genuine idle, Sampo replays its own past failures (planted compaction, killed session, misleading test) and files any new break it finds. This is the long-horizon tier's value without the cost, and it finds issues before the user does, unattended.
  Done when: an idle run executes the planted-fault replay and files at least the regressions it discovers, recorded in the outcomes log.

- **wild — Sampo explains its own cost and risk in real time, on every reply** — FEATURE — value 4 — effort S — risk low — category: transparency
  Why: The user keeps asking for cost/efficiency without a number. Bold and simple: one line per reply — "this task: Xs, Y tokens, Z% frontier, risk W." No dashboard, always present, so the user *feels* the improvement. Cheap (arithmetic on existing telemetry) and directly answers "efficiency, cost" with a live signal.
  Done when: every reply carries the cost/risk line and the numbers are auditable against the scorecard.

- **A held-out "steer-forecast oracle" scorecard** — FEATURE — value 4 — effort M — risk med — category: measurement
  Why: The standing rules require every improvement be measured. Bold version: a frozen set of real past steers; each generation, Sampo runs its pre-action foresee checkpoint against them and records how many it now prevents. This is the single number that proves "find issues before I do" improved, and it is held out so it can't be gamed.
  Done when: the scorecard reports steers-prevented on the held-out set per generation, with the trend visible in the tower.

- **One state machine for pause/stop/hold that can only clear itself on a real condition** — FIX — value 4 — effort S — risk low — category: reliability
  Why: `sampo pause --until` needed the user to lift it and left the session idle 10.5h. Bold in its simplicity: a single state machine where "clear" requires a named condition (time, task-done, user-ack), and the machine *proves* the condition before lifting. Eliminates the entire class of "sat idle waiting for me."
  Done when: a `--until` pause lifts on its own when the condition holds, and no pause can lift on a parse-gap or timer alone.

- **Cross-machine "same bug" detector: check sibling sessions before deciding** — FEATURE — value 4 — effort M — risk med — category: reliability
  Why: "Other machines and sessions not checked" is a steer root; the JARVIS box fixed bugs the user reported here twice. Bold version: before finalizing a decision or "done," Sampo probes sibling machines/sessions (cheap local) for the same symptom and reconciles. This generalizes one finding to its class *across machines*, which no earlier idea covered.
  Done when: a decision checks siblings and files a cross-machine task when the same symptom is found, with the check logged.

Next question: What is the single held-out scenario where Sampo currently *claims* success but the artifact is broken, so the lie-detector and self-customer runs have a concrete first target?
Next question: Which of the 573 messages are "hard" steers (would break a build or ship wrong work) versus "soft" (preferences), so the forecast oracle and reasoning budget weight them correctly?
