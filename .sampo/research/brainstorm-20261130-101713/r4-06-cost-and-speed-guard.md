# Brainstorm — lens: cost and speed guard

Earlier questions: this pack holds none of the needed data. Lead model and Haiku agreement, repeat-read hashes and salvage counts all need ledger queries, which ideas 6 and 11 below would record.

- **Price local compute honestly in cost per landed task** — FEATURE — value 5 — effort S — risk low — category: accounting
  Why: the constraints treat jarvis as free. But cold calls take 168–235 s, shadow lanes compete for the box, and power plus hardware cost real money. Without a price, "local best-of-16" always looks profitable. Assumption: GPU power draw can be read (for example with nvidia-smi).
  Done when: each ledger row carries `local_usd` (kWh × tariff plus amortised hardware per GPU-second), and the cost-per-landed-task report includes it.

- **Price wall-time inside the cost function, at zero on the review wait** — FEATURE — value 5 — effort S — risk low — category: speed
  Why: quality lost at first pass costs hours (review-to-accept p90 is 65 h), not only tokens. A single cost function lets a mechanism trade seconds for dollars explicitly. Work done while a lane waits for review costs no time; work on the builder's path does.
  Done when: `sampo select` and the ROI board rank mechanisms by `usd + λ·critical_path_seconds`, with λ in settings, and a test shows a review-wait mechanism priced at 0 s.

- **Gate mechanisms on the p90 of cost, not the mean** — FIX — value 4 — effort S — risk low — category: guard
  Why: fix rounds have a p90 of 14. A verifier that trims the mean but sometimes triggers extra rounds fattens the tail, and the tail is where hours and dollars go.
  Done when: the payback meter and the holdout arm report p50, p90 and p99 cost per landed task, and a mechanism that raises p90 by more than 10% auto-retires.

- **Enforce the one-tenth target as a live SLO** — FEATURE — value 4 — effort M — risk med — category: guard
  Why: the stated goal is one tenth of plain Claude Code's cost per task, but nothing in the pack watches it continuously. Assumption: a bare-session cost per task class can be estimated from exam arms already run.
  Done when: a rolling 7-day ratio appears in `fm doctor`, and a breach above 0.1 for 3 days opens a task naming the top three spenders.

- **Escrow a budget per task at brief time** — FEATURE — value 4 — effort M — risk med — category: guard
  Why: the burn-rate kill reacts only after money is spent. Escrow reserves the predicted cost (from the task's shape) and lets each stage draw it down. Overspend needs an escalation with a written reason, which is what T-8884's fix-round cap asks for in general form.
  Done when: every lane in the ledger shows escrowed, drawn and refunded amounts, and an overdraft without a reason line is refused.

- **Hand off to a fresh session at the context knee** — PERFORMANCE — value 4 — effort M — risk med — category: speed
  Why: context grows from 3k to 40k tokens over a lane, so later turns cost more and run slower. The rolling-summary idea compresses continuously; this one learns from the ledger the turn where cost per turn bends upward. At that turn it restarts the session on the typed blackboard.
  Done when: median input tokens per turn after turn 20 drop by 30% or more, with first-pass rate unchanged on the holdout.

- **Run local work during usage-limit waits** — FEATURE — value 4 — effort S — risk low — category: scheduling
  Why: the steer says a real usage limit is waited out, so those hours are dead. Jarvis can pre-review, localise and draft tests during them without dropping any work, which respects the steer.
  Done when: the ledger tags local jobs as `during_limit_wait`, and these hours appear in the weekly report.

- **Gate `fm ship` on a Haiku cost canary** — FEATURE — value 4 — effort S — risk low — category: regression
  Why: bisecting cost regressions finds them after they land. A fixed set of 5 scenarios on Haiku (allowed without asking) runs at ship time instead. Assumption: about $0.10 per run.
  Done when: a ship that raises canary tokens per task by more than 10% is refused, and the refusal prints the per-stage delta.

- **Inject latency on jarvis to prove nothing waits on it** — CLEAN — value 4 — effort S — risk low — category: reliability
  Why: "no slow local call on the critical path" is checked today only by hook benches. Add 30 s of delay to the LAN endpoint in an e2e run, and the builder start and hook timings must not move.
  Done when: `roundtrip.py --jarvis-delay 30` passes, with builder-start p50 within 5% of the undelayed run.

- **Meter tokens spent on Sampo's own scaffolding per turn** — PERFORMANCE — value 3 — effort S — risk low — category: accounting
  Why: 79+ steers, cards and recall all ride in prompts. The token-delta idea only fires when a prompt changes, not on the standing load each turn carries.
  Done when: every call logs scaffold tokens and task tokens separately, and `fm doctor` warns if the scaffold share exceeds 40%.

- **Record a per-stage time budget and alarm on drift** — FEATURE — value 3 — effort S — risk low — category: speed
  Why: T-8885 shows the throughput alarm can't name a cause. Each stage (brief, build, review-wait, review, fix, train) gets a ledger-fitted p90. The alarm names the stage that drifted, not just the total.
  Done when: the watchdog message names the stage and its delta against its p90.

- **wild — Prompt diet: let the 27B delete paragraphs overnight** — PERFORMANCE — value 4 — effort M — risk med — category: cost
  Why: this is ablation by deletion only. Unlike the rewrite tournament, it can only shrink a prompt. Each deletion that holds exam pass on local and Haiku arms is kept as a proposal.
  Done when: a nightly PR lists the deletions, the tokens saved and the exam pass rate unchanged.

- **wild — Report a "cost weather" forecast before each mission** — FEATURE — value 3 — effort M — risk low — category: delight
  Why: this goes past pricing a mission. It forecasts cost and landing time ranges from the queue simulator plus jarvis load, then scores the forecast after the run. A bad forecast is itself a signal.
  Done when: each mission report shows its forecast and the actual figures, with calibration tracked over 30 missions.

- **wild — Give mechanisms a carbon-and-dollar budget the user sets once** — FEATURE — value 3 — effort M — risk med — category: guard
  Why: a single monthly figure (for example "$40 and 20 kWh") is split across mechanisms by their proven ROI. Losers get starved automatically, so no one has to tune each knob by hand.
  Done when: the allocation table updates weekly, and a mechanism whose ROI is below 1 gets a zero allocation.

Next question: What is jarvis's real cost per GPU-hour (power, wear) and its duty cycle today? Without that, every local-compute idea is mispriced.
Next question: What share of today's cost per landed task is fix rounds versus first builds, by task class? That says where any verifier can possibly pay back.
