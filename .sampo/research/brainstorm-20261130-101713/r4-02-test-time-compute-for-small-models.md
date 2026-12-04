# Brainstorm — lens: test-time compute for small models

- **Measure the 27B's oracle pass@16 on the 88 exam scenarios before building any selector** — FEATURE — value 5 — effort S — risk low — category: measurement
  Why: the pack gives pass@1 = 4/88 but no coverage number. Every selection idea above depends on candidates actually containing a correct answer. CodeMonkeys shows coverage sets the ceiling. If oracle@16 is about 8/88, best-of-N is dead here and decomposition is the only lever. The run is local only, so it is allowed.
  Done when: the ledger holds pass@1, @4 and @16 (oracle) per scenario class for the 27B, plus GPU-seconds for each.

- **Stop sampling when candidates collapse into one behaviour** — PERFORMANCE — value 4 — effort S — risk low — category: budget
  Why: more samples only help when they differ. Sample 3, cluster them by test behaviour and diff AST. If they agree and still fail, extra samples will not help, so redecompose or escalate at once instead of spending the remaining 13.
  Done when: on replayed shadow lanes, the probe cuts GPU-seconds per lane by at least 30% with oracle coverage within 1 point.

- **Turn open decisions into scored choices** — FEATURE — value 4 — effort M — risk low — category: decoding
  Why: small models rank better than they generate, and the 89.1% parse rate shows free generation is the weak spot. Decisions like which file, which approach and which test to edit can be enumerated deterministically (from fm map or grep). The 27B then scores each option in one prefill by log-prob, with no JSON to break.
  Done when: localization accuracy on landed diffs as a choice beats free generation at the same or lower token count.

- **Probe the code by running it at plan time** — FEATURE — value 4 — effort M — risk med — category: grounding
  Why: a 27B model reasons worse than a frontier model but executes just as well. Before editing, it writes 2–4 throwaway snippets in the sandbox that call the target function and print what it actually does. Output costs tokens once, and replaces reading many files. "Runtime traces" exist only for fix rounds today.
  Done when: shadow lanes with probes show a higher first-pass rate on the exam slice and fewer read turns.

- **Check the plan's assumptions with grep and exec probes before the first edit** — FEATURE — value 4 — effort S — risk low — category: verify
  Why: assumption: many changes-asked rounds trace back to a wrong belief about the repo (an API shape, an existing helper). The plan lists its assumptions in a typed form, and each one becomes a deterministic check. A false one triggers a replan, which costs seconds rather than a fix round.
  Done when: past rejected first drafts replayed through this step show at least one false assumption caught in at least 20% of them.

- **Water-fill LAN-box compute across the whole queue by marginal gain** — PERFORMANCE — value 4 — effort M — risk low — category: scheduling
  Why: the per-task pass@N curves already proposed say where the next sample pays most, but nothing allocates across tasks. The scheduler gives each next sample to whichever queued task has the highest Δp(pass) per GPU-second.
  Done when: in a simulation over ledger arrivals, expected landed tasks per GPU-hour beat a uniform-N allocation.

- **Show failed siblings to the next sample** — FEATURE — value 3 — effort S — risk low — category: sampling
  Why: the negative-memory idea works across lanes, not within one batch. In sequential rounds, the next sample gets a one-line summary of each failed sibling ("approach X broke test Y") and must try something different. This gives diversity without raising temperature.
  Done when: the number of unique behaviour clusters per 8 samples rises, and coverage rises with it.

- **Draft at low precision, verify at high precision** — PERFORMANCE — value 3 — effort S — risk low — category: decoding
  Why: assumption: jarvis can hold a Q4 copy beside a higher-precision copy of the same 27B. Generation is the volume step and verification is the precision step, so the cheaper weights do the drafting.
  Done when: candidates per hour roughly double at equal selection accuracy on replay.

- **Score local candidates against what the frontier lane already paid for** — FEATURE — value 3 — effort S — risk low — category: reuse
  Why: the real lane's tests, review findings and accepted diff are already bought. Shadow candidates get ranked by them as a free rubric. That ranking also yields labelled parity data for whether the 27B could have done the work, with no new Claude tokens.
  Done when: every shadow lane records a rubric score and parity verdict with zero added Claude calls.

- **Grow one shared test pool across sampling rounds** — FEATURE — value 3 — effort S — risk low — category: verify
  Why: tests generated per candidate are thrown away. Instead, keep every generated test that fails on trunk and passes on at least one candidate. Later rounds and siblings must pass the whole pool, so the oracle gets stronger as compute is spent.
  Done when: the size of the pool correlates with selection accuracy across rounds on replay.

- **Contrastive decoding against a tiny sibling model** — FEATURE — value 3 — effort M — risk med — category: decoding — wild
  Why: the 27B's logits minus a 1–2B model's logits damp generic, low-effort continuations. Published work shows reasoning gains at almost no cost, because the tiny model is nearly free and can double as the speculative draft model.
  Done when: the exam pass@1 on the 27B rises at a latency increase under 10%.

- **Write an executable Python spec model as a cross-language oracle** — FEATURE — value 4 — effort L — risk high — category: verify — wild
  Why: small models are strongest in Python. For any repo language, the 27B first writes a tiny Python reference of the intended behaviour, then runs it differentially against candidates on generated inputs. This is a spec oracle that works in any repo.
  Done when: on non-Python exam tasks, the spec model's agreement predicts the landed outcome with precision above 0.8.

- **Learn a test-time-compute controller from shadow-lane traces** — FEATURE — value 4 — effort L — risk med — category: policy — wild
  Why: there are now dozens of test-time-compute knobs: resample, revise, extend thinking, probe, escalate, stop. A small offline-trained policy (a bandit or tree model over trajectory features) picks one action per step by Δoutcome per GPU-second.
  Done when: on a temporal holdout, the controller beats the best fixed recipe on cost per landed task.

- **Let a candidate interrogate its own plan before building** — FEATURE — value 2 — effort S — risk med — category: reasoning — wild
  Why: assumption: a second 27B sample, prompted only to ask the 3 questions most likely to sink the plan, surfaces gaps. Each question is answered by a repo probe (grep or exec), never from the model's memory.
  Done when: the replan rate rises while fix rounds per landed shadow task fall.

Next question: What is the 27B's semantic diversity at N=8 per task class? Is low coverage caused by identical wrong answers or by scattered wrong answers?
Next question: Which of the 84 exam failures are parse or harness faults rather than reasoning faults? That split decides whether test-time compute or tooling fixes come first.
