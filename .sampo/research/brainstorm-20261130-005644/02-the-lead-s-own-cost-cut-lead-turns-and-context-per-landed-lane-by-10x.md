# Brainstorm — lens: the lead's own cost: cut lead turns and context per landed lane by 10x

**Lens target.** Over 24 h the lead ran 3,360 turns for 90 landings. That is about 37 turns and about 4.1M cache-read tokens per landed lane. A 10x cut means either about 4 turns per lane, or about 11k context per turn. The ideas below go after turn count and context size together.

- **Hand each lane's whole lifecycle to the runner at dispatch; the lead hears only typed exceptions** — FEATURE — value 5 — effort L — risk med — category: agents
  Why: 19,273 of 20,934 lead turns were started by a tool result, so the lead steps routine transitions (build, review, fix, land) one by one. Only an exception, drawn from a fixed list (budget blown, third changes_asked, unknown refusal, footprint clash), wakes it.
  Done when: replayed lanes show a median of ≤4 lead turns per landed lane, against about 37 today.

- **Give each lane a disposable steward session; the global lead sees only cross-lane events** — FEATURE — value 5 — effort M — risk med — category: performance
  Why: the median 110k read per turn exists because one context holds every open lane. A steward carries one brief plus state (assumption: under 15k). It dies at land, so no other lane's history is ever re-read.
  Done when: the median cache read per lead-side turn is ≤15k in the ledger for one night.

- **Replace Bash-string `fm` commands with typed tools whose arguments are enums** — FIX — value 4 — effort M — risk low — category: reliability
  Why: there were 1,868 refusals and 368 retries, each costing a full 110k-read turn. A malformed command that cannot be expressed cannot be refused.
  Done when: refused lead commands per 24 h drop from about 233 to under 25.

- **Answer exceptions by picking a letter from a ≤300-token card** — FEATURE — value 4 — effort S — risk low — category: simplicity
  Why: assumption: the lead currently reads the full report and writes free prose. A card carries the state, the evidence line and 2–4 pre-built actions, so the reply is one token and the runner executes it.
  Done when: the median lead output on exception turns is under 20 tokens and no follow-up read happens in 80% of cases.

- **Memoize every lead read by state hash and answer "unchanged since turn N"** — PERFORMANCE — value 4 — effort S — risk low — category: performance
  Why: existing ideas diff file reads, but status, log and queue reads repeat too. The 315 items waiting at ship invite polling (assumption: polls are a large share of the tool-result turns).
  Done when: the ledger shows ≥30% of lead reads served as "unchanged" stubs of ≤10 tokens.

- **Run routine lead turns on Haiku; escalate to the planner model only on cards outside the table** — PERFORMANCE — value 5 — effort M — risk med — category: cost
  Why: the lead is 71% of spend (USD 3,988). The "Haiku first" constraint already applies to subagents but not to the lead (assumption: the lead runs a larger model today).
  Done when: ≥80% of lead turns are priced at the Haiku rate and the one-shot rate stays ≥34.6%.

- **Publish lead tokens per landed lane nightly and ratchet it** — FEATURE — value 4 — effort S — risk low — category: observability
  Why: the pack measures lead share but has no per-landing unit. Without a ratchet, every new feature regrows the lead.
  Done when: CI fails when 7-day lead tokens per landed lane rise more than 10% over the stored best.

- **Refuse a lead wake for a lane that already has a pending runner action** — FIX — value 3 — effort S — risk low — category: performance
  Why: 366 agent-finish and 145 monitor wake-ups, plus tool-result turns, can arrive for a lane the runner is already moving. These wakes cost a turn and change nothing.
  Done when: a test injects 5 events for a lane mid-transition and sees 0 lead turns.

- **Land the decision log, not the conversation: each lead decision writes one line, and the next turn loads only lines since its last decision** — CLEAN — value 4 — effort M — risk med — category: simplicity
  Why: this goes past the stateless digest. It is an append-only decision journal, so audit and replay come for free and context is bounded by the number of open decisions, not by history.
  Done when: a lead restarted mid-night from the journal takes the same next action as the live lead on 20 replayed points.

- **Batch exception cards across lanes into one turn every N minutes** — PERFORMANCE — value 3 — effort S — risk low — category: performance
  Why: answering 8 letter-cards in one turn pays one prefix read instead of 8.
  Done when: the median number of cards answered per lead turn is ≥3 on a busy night.

- **Run a night with zero lead turns as a control** — FEATURE — value 5 — effort S — risk med — category: observability — wild
  Why: assumption: much of the lead's work changes no outcome. Pure runner autopilot (exceptions parked) against a normal night shows directly what the lead buys.
  Done when: a report compares landed, escapes and USD for both nights.

- **Learn a decision table from 20,934 logged lead turns and serve it before any model call** — FEATURE — value 5 — effort M — risk high — category: agents — wild
  Why: the log already pairs each state with an action. A plain lookup or decision tree (not an LLM, so it stays within the no-local-models rule) answers the frequent states, and the model only sees low-confidence ones.
  Done when: on held-out turns the table matches the lead's action ≥90% of the time where it is confident, and covers ≥60% of turns.

- **Let lanes settle footprint clashes peer-to-peer through a deterministic arbiter** — FEATURE — value 3 — effort M — risk med — category: agents — wild
  Why: cross-lane conflicts are the main reason a global lead must exist. An arbiter rule (older lane first, then the smaller diff, which rebases) removes that need.
  Done when: in a test with 2 lanes touching the same file, both land with 0 lead turns.

- **Bill each lane in lead-attention credits and park any lane that exceeds 3** — FEATURE — value 3 — effort S — risk low — category: cost — wild
  Why: T-3843 alone carried USD 487, almost all of it lead share. A credit limit turns the open-ended drain into a parked task with a reason.
  Done when: no lane in the ledger exceeds 3 lead interrupts without a parked receipt.

**Answers to earlier questions (through this lens).**
- *Lead given only the brief and git state.* The pack cannot say which reads would still be needed. Of all the ideas here, only the zero-turn night and the learned table measure that directly.
- *Sweep manifests and lead per-lane cost.* The steward split separates the two. Sweep overhead lands on the global lead, per-lane overhead lands on stewards, and the ledger can then read them apart.

Next question: Of the 19,273 tool-result-started lead turns, how many were reads whose output hash matched an earlier read in the same session?
Next question: Which lead model and effort runs today, and what is the Haiku agreement rate on 200 sampled past lead decisions?
