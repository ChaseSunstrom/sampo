# Brainstorm — lens: approaches

- **Force a preflight before acting and before claiming done** — FEATURE — value 5 — effort M — risk med — category: verification
  Why: largest steer root was “fixed” without checking; existing detectors only print. Approach: one cheap local self-question plus evidence gate; trade-off: one local turn.
  Done when: replay of the broken-screen scenario blocks “done” until command output and goal check exist.

- **Make existing self-checks load-bearing instead of printed** — CLEAN — value 5 — effort M — risk low — category: effectiveness
  Why: user rejects new lists and print-only detectors; the gap is used and effective. Approach: do less; wire checks into next, finish, stop; trade-off: finish latency.
  Done when: no selfcheck, steer audit, or verify path passes without its output consumed by a session gate.

- **Use local models as cheap judges before frontier spend** — PERFORMANCE — value 5 — effort M — risk med — category: local models
  Why: user wants local models measured and cost cut. Approach: reuse local scaffolds; local model verifies evidence, classifies steers, predicts failure; frontier only when confidence low; trade-off: false negatives.
  Done when: a benchmark S/M task completes with local judge pass and zero frontier calls, recording model, cost, pass/fail.

- **Run a User-Ghost simulator after every reply** — FEATURE — value 5 — effort L — risk high — category: forecasting
  Why: wild: user wants issues found before they are said. Approach: local model predicts three likely next messages; if any is a correction, re-plan before sending; trade-off: over-worry.
  Done when: held-out sessions show the ghost predicts a real correction before it is sent and repeat steers fall.

- **Generalize each steer into a class rule at decision time** — FEATURE — value 4 — effort S — risk low — category: steers
  Why: most steers were repeats; preferences sat in memory. Approach: local model writes one class rule and diffs the current queue; trade-off: overgeneralization.
  Done when: one correction produces a class rule, and a replayed batch has no later action violating it.

- **Track promises across turns and verify before the next reply** — FIX — value 4 — effort S — risk low — category: promises
  Why: promises were dropped between steps and session length degraded work. Approach: store every “Next:” or commitment and check it before replying; trade-off: small overhead.
  Done when: a multi-turn script with two promises ends with both started, completed, or explicitly requeued.

- **Benchmark every finished task for cost, time, and local/frontier split** — PERFORMANCE — value 4 — effort M — risk low — category: measurement
  Why: user demands order-of-magnitude improvement and measurable effects. Approach: task ledger records tokens, wall time, retries, steers; scoreboard gates new work; trade-off: metric overhead.
  Done when: task finish writes a machine scorecard and CI fails on unexplained median cost/time regression.

- **Distil frontier traces into small local Sampo brains** — FEATURE — value 5 — effort L — risk high — category: local models
  Why: wild: user wants small models to reach frontier results by distilling traces. Approach: compress successful think-through and verification traces into reusable local scaffolds; trade-off: bad habits.
  Done when: a local model using a distilled scaffold passes a real S/M task that previously failed, with score recorded.

- **Run best-of-N local attempts with a hard verifier** — FEATURE — value 4 — effort M — risk med — category: search
  Why: local models need search over attempts. Approach: generate 3–5 candidate patches, select with tests, lint, and local judge; frontier only if all fail; trade-off: token cost.
  Done when: best-of-5 local passes more held-out tasks than single local pass at no higher frontier cost.

- **Let idle capacity run the local-model improvement loop** — PERFORMANCE — value 4 — effort M — risk med — category: scheduling
  Why: user asked idle work and machine load acting. Approach: free slots plus low load start local lanes; pressure waits and nice-drops; trade-off: PR noise.
  Done when: after 10 idle minutes under the load gate, a local lane starts and lands a verified task or records a measured failure.

- **Make morning cards claim-by-claim verified** — FEATURE — value 4 — effort S — risk low — category: legibility
  Why: earlier question: what would user notice first if the morning card lied? Approach: each claim needs an evidence artifact or is labeled unverified; trade-off: shorter card.
  Done when: a fixture card with a false “fixed” line fails generation unless evidenced or labeled.

- **Turn re-asks into a classified status-or-miss signal** — FIX — value 4 — effort S — risk low — category: steers
  Why: earlier question: does a re-ask mean miss or progress check? Approach: local classifier uses prior reply and task state to answer status or file a miss; trade-off: misclassification.
  Done when: a re-ask after a completed task is status, and a re-ask after a false fix files a miss with evidence.

- **Protect remote boxes from the same blind spots** — SECURITY — value 4 — effort M — risk med — category: remote
  Why: earlier question: do checks run on JARVIS? Approach: read-only checks on child boxes for paused-until-lift, parse refusals, Stop-nag, unshipped; file upstream tasks; trade-off: permissions.
  Done when: a remote box with a pause-until-lift bug triggers an automatic task without user prompting.

- **Replace guessed caps with pressure-derived limits** — PERFORMANCE — value 3 — effort M — risk med — category: limits
  Why: earlier question asks which caps were measured versus guessed. Approach: tune wave size, SESSION_K, breaker thresholds from latency, queue, load, token spend; trade-off: oscillation.
  Done when: caps update from the last 50 runs and a replay shows lower idle time and p95 delay.

- **Replay yesterday’s session to count steers prevented** — FEATURE — value 4 — effort M — risk med — category: time machine
  Why: wild: measure improvement without waiting for the user to suffer. Approach: local replay of recent sessions with current fixes, predicting where the user would have corrected; trade-off: replay noise.
  Done when: replaying a held-out long session finds at least 5 real steer roots and files tasks before repeats.

Next question: Which local model is already installed on the user's machines, and what are its real context, speed, and verifier accuracy before preflight becomes the slow path?
Next question: What held-out corpus of real sessions can be replayed to measure steers prevented without leaking future user messages into the replay?
