# Brainstorm — lens: learning from Sampo's own ledger

Answers to earlier questions, through this lens:
- **The 381 unreturned reports:** the ledger can answer salvage value only if it joins lane commits to test runs at exit. Idea 4 makes that join.
- **Haiku agreement on 200 lead decisions:** this is the same replay harness as idea 6. It is runnable now on the logged decision inputs.
- **Normalised site shapes:** not recorded. Idea 9 adds a shape hash per site so cluster savings can be measured.

- **Train a ledger verifier and use it to pick among shadow-lane candidates** — FEATURE — value 5 — effort L — risk med — category: selection
  Why: the ledger already labels trajectories by outcome (accepted first time, changes asked, red train, reverted). SWE-Gym's verifier trained on the agent's own trajectories lifted 20.6% to 32.0%, and LoRA beat full fine-tuning. CodeMonkeys lost 12 points to selection, not generation. Plugs into select, before review. Cost: one LoRA on the LAN box, plus a cheap scoring pass that runs off the critical path.
  Done when: on held-out ledger lanes, the verifier ranks first-time-accepted diffs above the rest with AUC ≥ 0.75. Kill it if AUC is below 0.65.

- **Predict "changes asked" at brief time and spend effort only where the risk is** — FEATURE — value 5 — effort M — risk low — category: routing
  Why: changes rounds have a p90 of 9 and fix rounds a p90 of 14. First-pass quality is the biggest sink. Routing today is fixed (Haiku, then Sonnet after a red). A gradient-boosted model on brief features (files touched, task type, past failure rate of those paths, test count) can pick Haiku, Sonnet, or Sonnet with a pre-review. No LLM cost. Assumption: brief features are recoverable from archived tasks.
  Done when: replaying the past 30 days with this router cuts simulated fix rounds per landed task by ≥ 20% at equal or lower token spend.

- **Mine reviewer findings into pre-flight checks** — FEATURE — value 5 — effort M — risk low — category: lessons
  Why: five-lens reviews produce change requests, and the same findings recur. Examples in the pack: the SAMPO_ env guard, verify commands naming the wrong test file, and the ANDON.md file left in the lane. Cluster the findings by text and diff shape. Turn the top clusters into grep or AST checks the builder runs before it reports. A check costs seconds, while a review round costs a full session.
  Done when: the top 10 finding clusters each have a check, and the recurrence of those clusters in reviews drops by ≥ 50% over 2 weeks.

- **Record builder exit cause and committed-but-green state** — FIX — value 4 — effort S — risk low — category: ledger hygiene
  Why: 381 reports never returned and all of them read as no_report or uncommitted (T-8695). Unlabelled outcomes poison every learned model on this list.
  Done when: every lane exit row carries one of turn_limit, api_error, killed, timeout or done, plus a tests_green_at_exit flag.

- **Calibrate lesson confidence from outcomes** — FEATURE — value 4 — effort S — risk low — category: lessons
  Why: T-0217 has been deferred. The ledger can show whether recalling a lesson preceded a first-time pass. Lessons whose recall hurts or doesn't help get dropped from briefs, which shrinks the context (it grows from 3k to 40k tokens over a lane).
  Done when: each lesson shows a lift number, and briefs drop lessons with lift ≤ 0. The median brief gets shorter with no fall in first-pass rate.

- **Replay harness: re-run past decisions against cheaper models** — FEATURE — value 4 — effort M — risk low — category: routing
  Why: this answers the Haiku-agreement question. Store the inputs of lead and reviewer decisions, replay them on Haiku or the local 27B, and score against the outcomes. Where agreement is ≥ 95%, move that decision class down a tier.
  Done when: a report lists the agreement rate per decision class, and at least one class is routed cheaper with no outcome regression.

- **Build an exam from real ledger failures** — FEATURE — value 4 — effort M — risk med — category: eval
  Why: T-0035 has been deferred. The exam has 88 scenarios. Lanes that got changes asked or a red train are uncontaminated, repo-real cases, which avoids the "SWE-Bench Illusion" problem. A standing rule requires held-out scenarios from a child that never sees the code, so redact the cases.
  Done when: 50 or more redacted failure cases run under `fm exam`. The local and Haiku arms produce scores that track first-pass rate on live lanes.

- **Mine fix-round diffs as the 27B's tool-call training data** — FEATURE — value 4 — effort M — risk med — category: local model
  Why: the 27B's parse rate is 89.1% against a 95% gate. The ledger holds thousands of well-formed act turns from Haiku and Sonnet. A LoRA on the house tool schema targets the exact failure. The earlier "small-model mode" gain (9/129 against 8/129) came from prompt changes only; this one changes weights.
  Done when: the 27B's parse rate is ≥ 95% on the held-out act turns.

- **Shape-hash every change site** — CLEAN — value 3 — effort S — risk low — category: ledger hygiene
  Why: earlier brainstorms asked for this and the data is not recorded. Normalised AST shapes let sweeps reuse a single verified fix, and let the verifier generalise.
  Done when: sweep rows carry the shape hash and a per-site pass or fail.

- **Predict train reds before landing** — FEATURE — value 3 — effort M — risk low — category: land
  Why: there were 95 lane_train_red. Learn from the ledger which file pairs co-fail, then run only the tests implicated by those pairs before the train. This stays inside the "no full suite per train" constraint.
  Done when: 70% or more of historical reds would have been caught by the predicted test subset.

- **Distil the ledger into a repo-specific "house critic" model (wild)** — FEATURE — value 5 — effort L — risk high — category: bold
  Why: wild. Hybrid verifiers beat either verifier alone (R2E-Gym: 51% against 42-43%). Combine the ledger-trained critic with the test runner. Within this repo, a critic trained on years of its own reviews can know the house conventions better than any frontier model does.
  Done when: the critic's findings match the human-accepted review findings at ≥ 70% precision on held-out lanes.

- **Reinforcement learning on the 27B using ledger outcomes as reward, run overnight (wild)** — FEATURE — value 5 — effort L — risk high — category: bold
  Why: wild. DeepSWE trained Qwen3-32B with reinforcement learning on real repos to 42.2% pass@1. Sampo has real repos, tests and outcome labels, and the LAN box sits idle at night. Training stays local and never runs on Claude models.
  Done when: the 27B's solo exam score moves from 4/88 to ≥ 15/88.

- **Counterfactual ledger: "what would Haiku have done?" shadow lanes on every landed task (wild)** — FEATURE — value 4 — effort M — risk med — category: bold
  Why: wild. Today's shadow lanes measure parity. Instead, record pairs where the cheap arm failed and the expensive arm passed. Those pairs are preference data for both the router and the verifier: the ledger becomes self-growing training data.
  Done when: 500 or more preference pairs are collected and the router trained on them beats the fixed routing on replay.

Next question: What share of the ledger's lanes have complete, joinable records (brief, diff, review text, outcome)? Every learned idea above dies if that share is under about 60%.
Next question: Are the ledgers from other repos usable for training without leaking their code, and does the user want cross-repo learning at all?
