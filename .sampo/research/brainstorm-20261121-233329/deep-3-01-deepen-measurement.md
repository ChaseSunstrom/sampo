# Brainstorm — lens: deepen: measurement

- **Write the call ledger first, then gate every new card on it** — FEATURE — value 5 — effort S — risk low — category: ledger
  Why: no calls.jsonl exists; 92 requests and 73 cards were added with zero recorded real use. Exists ≠ used ≠ effective.
  Done when: every `sampo card call`, offer (rank/pick), and MCP card-tool call appends one line (card, session, task, outcome type, tokens, ms, caller model), and `sampo doctor` fails if a card was added with no ledger entry in 7 days.

- **Log offered vs called vs passed vs saved as a four-step funnel per card** — FEATURE — value 5 — effort M — risk low — category: funnel
  Why: pick() ranks cards and files misses, but nothing records whether the ranked card was shown to the builder, called, or ignored. Without the funnel you can't tell "not surfaced" from "not useful".
  Done when: `sampo card scoreboard` prints per-card offered/called/applied/checker-pass counts and the first drop-off stage, sorted by offered-but-never-called.

- **Settle a card against the free arm on every closed task (counterfactual duel)** — FEATURE — value 5 — effort L — risk med — category: duel
  Why: standing rule says a capability whose free arm beats the session arm is a top gap; `sampo card bench` exists only for local models and only on demand.
  Done when: closing a task that called a card replays the step with cards off on a held-out cheap model (or from the recorded transcript), stores a paired cost/turns/pass delta, and a card with a negative delta over n≥10 is flagged.

- **Retire cards automatically by half-life, with an undo** — CLEAN — value 4 — effort S — risk low — category: pruning
  Why: 36 authored css/html/json audits likely overlap with each other and with linters. Unused stock inflates pick() ranking noise.
  Done when: a card with 0 applied calls in 30 days and a negative or absent duel result moves to `cards/retired/` with a manifest line, `sampo card restore NAME` brings it back, and the retirement list prints in the weekly report.

- **Measure saved agent turns, not call counts** — FEATURE — value 5 — effort M — risk low — category: value
  Why: the user's recent asks are about cost, time and turns (chores that cost agent turns, builders re-running shape modules). A card that saves 4 turns matters more than one called 40 times.
  Done when: each ledger row carries turns/tokens the same step cost in the cards-off baseline (median of the kind), and the scoreboard ranks by turns saved per week.

- **Break results out by caller tier (Claude vs local) to show which cards lift small models** — FEATURE — value 4 — effort S — risk low — category: segmentation
  Why: the ask is cards big models use that local models can also use. The ledger needs a caller-model column so the scoreboard shows which cards help Opus, which help a 7B, which help both.
  Done when: `sampo card scoreboard --by model` shows pass rate and turns saved per caller tier, and a "lifts local, ignored by Claude" list is printed.

- **Mine the transcripts for card-shaped work nobody carded (demand map)** — FEATURE — value 4 — effort M — risk low — category: demand
  Why: 92 requests exist but come from misses and writers, not from observed repetition. Repeated read-edit-verify sequences in real transcripts are the true demand.
  Done when: `sampo card mine` clusters repeated tool-call sequences across the last 200 sessions, prints the top 20 by turns spent, and files each as a card request with its measured turn cost as the priority.

- **Show a card health row in the Board, with one red cell per dead card** — FEATURE — value 3 — effort S — risk low — category: visibility
  Why: the Board already has a card and moon library panel; the standing coverage rule says capabilities must be reached by a real session path.
  Done when: the Board's library panel shows each card's offered/called/applied sparkline and colours never-called cards red after 14 days.

- **Wild: Run a "no-card Friday" drill that randomly withholds cards from sessions to measure true lift** — FEATURE — value 4 — effort M — risk med — category: experiment
  Why: observational stats confuse cards with easy tasks. Randomised holdout (say 10% of sessions get cards hidden) gives causal lift, matching the rule to use signals Foreman didn't author. wild
  Done when: a holdout flag hides cards for a random 10% of eligible task sessions, and the scoreboard shows treated vs holdout pass rate and turns with a confidence interval.

- **Wild: Let cards bid for the task, and pay out by measured savings** — FEATURE — value 3 — effort L — risk med — category: market
  Why: pick() ranks by static similarity. A credit score per card (earned from verified savings, decayed on ignored offers) makes ranking self-correcting. assumption: enough call volume exists after the ledger ships. wild
  Done when: pick() orders candidates by a running savings score, and a card whose score falls below zero stops being offered until re-tested by `sampo card test`.

- **Wild: Publish a "card, hand, or model" receipt on every close** — FEATURE — value 3 — effort M — risk low — category: receipts
  Why: close-out legibility (T-0795) is deferred, and users can't see what a card did. A one-line receipt like "py-callers saved ~3 turns, 12k tokens vs hand" makes value visible and also builds the dataset. wild
  Done when: every task close prints one line per card used with its measured delta, and the line is stored with the task evidence.

- **Gate card authoring on measured demand and a pre-registered success bar** — CLEAN — value 4 — effort S — risk low — category: gating
  Why: `card grow` accepts any draft whose tests pass, so tests-pass is the only bar; it says nothing about whether anyone calls it.
  Done when: a draft joins the store only when it names its expected call site and a target (e.g. ≥5 calls in 14 days); at the deadline it's auto-retired if unmet.

- **Audit the measurement itself with a cold reviewer for metric gaming** — SECURITY — value 3 — effort S — risk low — category: integrity
  Why: standing rule requires cold reads for metric-gaming; a card could be called trivially to inflate use-rate (e.g. a no-op fact card).
  Done when: a cold-read check flags cards whose calls return `facts` unchanged by the next step's behaviour, and the scoreboard excludes them from "saved".

Next question: Which of the card calls in a real session path (builder brief, MCP tools, hooks) would a big model actually choose unprompted, and how do we measure that before building the MCP card tools?
Next question: What is the minimal sample size per card before a duel verdict is trustworthy, given the low call volume this project will see in its first weeks?
