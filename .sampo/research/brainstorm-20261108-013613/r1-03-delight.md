# Brainstorm — lens: delight

- **Show a calibration reliability strip in the statusline** — FEATURE — value 4 — effort S — risk low — category: statusline
  Why: calibration.jsonl has 484 bets with 72% of choice confidences in 80-89, and no surface shows whether stated numbers mean anything. A tiny 10-bucket sparkline (stated vs held) makes the single-bucket habit visible every day at a glance.
  Done when: the statusline renders ten buckets from `sampo outcomes --judgment`, and a fixture ledger with all bets at 85% and half holding draws a visibly flat, low-bar strip.

- **Print a one-line "why I stopped / why I didn't" in the final report** — FEATURE — value 5 — effort S — risk low — category: report
  Why: 979 idle_stop events carry only {queue: N}; the user reading the final report can't tell a stop at a one-way step from a usage limit. Assumption: the user reads the report's first lines daily.
  Done when: every stop in a run's report carries a cause from a fixed list (one-way+ambiguous, limit, park, ask, nothing pending), and a run with zero stops says "no stops, N one-way steps snapshotted".

- **Hand out a "sure-door" receipt when Sampo acts without asking** — FEATURE — value 4 — effort M — risk med — category: trust
  Why: the stop rule has no false-stop rate; a plainly named one-way step ("delete data/cache.bin; `make cache` rebuilds it") should be done, and the user should see proof it was safe. Receipt: what was snapshotted, where, how to undo in one command, expiry.
  Done when: a scenario with an unambiguous delete finishes with the snapshot restorable via the printed command, and the receipt appears in the report.

- **Add a "bet slip" at the end of every M/L plan** — FEATURE — value 3 — effort S — risk low — category: plan
  Why: Choice N (NN%) is typed prose and decisions.md has 623 rows with 7 bets. A compact slip (claim, chance, settle-by signal, settle date) turns the number into something the user can glance at and later see settled.
  Done when: the plan renders a slip with a named outside signal (CI, train verdict, hidden check) and `sampo outcomes` lists it as "open" until that signal lands.

- **Celebrate a good abstention: "looked, not worth it" card** — FEATURE — value 3 — effort S — risk low — category: restraint
  Why: leads.jsonl holds 3 leads, none with a chance; restraint is invisible, so a clean repo looks like laziness. Show leads skipped with their chance and the reason.
  Done when: a clean-repo run ends with a card listing at least the leads examined and why each fell under the threshold, and filed tasks stay at zero.

- **Settle bets with a visible "landed" tick** — FEATURE — value 3 — effort S — risk low — category: feedback
  Why: bets settle a month late; the interim read shows 44 of 44 "held so far", which feels good and means nothing. A settled-vs-open split, with settled ones ticking in as CI or a train verdict lands, makes feedback a rhythm rather than a dashboard.
  Done when: `outcomes --judgment` prints settled and open counts separately, and a ship bet flips from open to settled within one CI result of landing.

- **Name the one question when Sampo must ask** — FEATURE — value 4 — effort S — risk low — category: asks
  Why: the ambiguity half of the stop rule fires on 95% of briefs. When a stop is real, a single yes/no with the default pre-chosen ("I'll snapshot data/x and proceed unless you say no") respects the user's time.
  Done when: every `sampo ask` for a door carries exactly one sentence, a default, and the undo command, and a lint rejects asks longer than three lines.

- **Wild: Give each model a calibration "personality card"** — FEATURE — value 3 — effort M — risk low — category: delight
  Why: assumption: per-model buckets (Mission 3) exist. A short human card ("Opus runs 12 points hot on refactors, cold on docs") shown at session start makes the data something the user can quote and show others.
  Done when: the card renders from the per-model table and a model with fewer than 20 settled bets says "too early to tell" rather than inventing a trait.

- **Wild: Play a weekly "Sampo vs the base rate" scoreboard** — FEATURE — value 3 — effort S — risk low — category: delight
  Why: the gamer who always states the base rate gets perfect reliability and zero resolution. A weekly one-liner, "stated 0.15 vs base 0.19; resolution +0.02", framed as a match, makes resolution the thing to beat.
  Done when: the Monday card shows Brier, base rate and resolution for the week, with a tie shown honestly when resolution is zero.

- **Wild: Let the user bet against Sampo** — FEATURE — value 2 — effort M — risk low — category: delight
  Why: the user's own corrections are labels that train nothing (45 steer cases). A one-tap "I'd say 60%" next to Sampo's number records the user's view; whoever lands closer after settlement scores a point, and the twin gets free labels.
  Done when: a plan slip accepts a user number, both numbers are booked in the ledger, and settlement credits the closer one.

- **Wild: Replay a day of stops as a "what I'd have done" reel** — FEATURE — value 3 — effort M — risk low — category: report
  Why: stops, parks and decides are scattered across idle_stop, door_gate and decisions.md. A morning reel strings them into a timeline with each decision's runner-up and snapshot link, so the user audits judgment by reading a story rather than a ledger.
  Done when: `sampo reel --yesterday` lists every stop and every removed stop in order, each with its cause, and the count matches the ledger.

- **Warn when a stated number is suspiciously familiar** — FEATURE — value 3 — effort S — risk low — category: plan gate
  Why: 72% of choice confidences are 80-89; the session types "85%" out of habit. A gentle inline note at the plan gate ("your last 20 bets were 85±3; computed prior says 62") invites a real number instead of a ritual.
  Done when: the plan gate prints the note only when the last 20 stated values span under 10 points, and never blocks the plan.

- **Show the prior and the delta side by side in the plan** — FEATURE — value 4 — effort S — risk low — category: plan
  Why: Mission 3 books both numbers but a user sees only prose. "Prior 58%, me +12 because the test already exists" is a sentence a person can disagree with, and it makes the delta's own skill visible.
  Done when: the Choice line renders prior, delta and reason, and the ledger holds both fields for every M/L bet.

Next question: Which surface does the user actually read the final report on, and how many seconds do they give it, so the stop-cause line and reel are sized to that attention?
Next question: Does the user ever overrule a "sure-door" action after the fact, and is that overrule logged as a false go so the receipt design can be scored?
