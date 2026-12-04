# Brainstorm — lens: bold bets

- **Push the green watermark, not HEAD** — PERFORMANCE — value 5 — effort M — risk med — category: ship
  Why: no push for 2 days. Each ship re-judges ~20 commits for ~66 min, waits for the suite slot, then hits its 2 h cap. Replaces: the push pipeline's own hold and suite, which run against whatever trunk HEAD is. New shape: post-merge verify stamps a green receipt on each tested sha. A pusher fast-forwards origin/main to the newest green-receipted ancestor every few minutes, with no suite of its own. Self-gate verdicts are stored on the receipt. Expected: done→pushed from hours to ≤15 min. The ship suite (7200 s cap) is removed. Cheapest experiment: a script that pushes the newest verify-green sha and compares it with the real ship's timing over one day.
  Done when: origin/main lags the newest green sha by ≤15 min at p95 over 48 h, with zero ship-owned suite runs.

- **Make brief size a type: split at intake, not after failure** — FEATURE — value 5 — effort M — risk low — category: intake
  Why: briefs ≤8k chars land first time 93%; >16k only 48%. Replaces: free-size briefs. New shape: `lane brief` refuses over a size budget and returns a split into a dependency DAG of lanes, each under budget with its own criteria. Expected: >16k lanes move from 48% toward 90% first-time, so fewer fix rounds and less rework. Experiment: replay the last 100 >16k briefs through a splitter and count the pieces.
  Done when: no lane launches with a brief over the budget, and first-time landing for formerly large work is ≥85% over a week.

- **Let builders act through one script per turn** — PERFORMANCE — value 5 — effort L — risk high — category: builder loop
  Why: builders spend 778k tokens per lane, and most of that is cache reads that scale with turn count. Replaces: one-tool-call-per-turn loops. New shape: the builder emits a `sampo do` script (read, edit, test and commit steps with branches) that runs in one turn under the Ward's parse-or-refuse tokenizer. Expected: turns per lane drop 3–5x, so builder tokens fall ~50%. Risk: the guard must cover scripts, and headless local models must handle the format. Experiment: replay 20 old builder transcripts, collapse the turns by hand, and count the savings.
  Done when: median builder turns per lane fall ≥3x with no Ward test regressions.

- **Write the acceptance tests with a separate actor before the builder starts** — FEATURE — value 4 — effort M — risk med — category: quality
  Why: review rounds are 1.64 per lane against a 1.5 target, and the intent lens is one of seven. Replaces: the builder writing both tests and code, and the intent-lens review. New shape: a cheap actor turns `text :: verify cmd` criteria into failing tests from the brief alone. The builder's job is to turn them green. Assumption: most "changes needed" findings are intent or edge gaps, which independent tests catch early.
  Done when: for the lanes that use it, intent-lens findings fall ≥60% and review rounds are ≤1.3.

- **Review hook and guard changes as a golden-traffic behavior diff** — FEATURE — value 4 — effort M — risk med — category: review
  Why: the Ward is security-critical, the hook code is deterministic, and the call logs hold real tool-call traffic. Replaces: reviewers reading 600-line diffs for hook, lib and guard lanes. New shape: replay the last N thousand recorded hook inputs against base and lane. The reviewers, including the security lens in round 1, get only the verdicts that changed. Expected: reviewer tokens on guard lanes fall ~70% and credential-path regressions like T-6019 are caught mechanically.
  Done when: a lane that changes any guard verdict lists it in a table, and an injected regression is flagged with no model call.

- **Move verify and ship suites to the LAN box** — PERFORMANCE — value 4 — effort M — risk med — category: test infra
  Why: the machine runs at 15.5/16 load and spends 69.5 CPU-s per lane, and the ship waits behind a niced verify for a single suite slot. Replaces: one machine-wide suite slot. New shape: the LAN box is a suite worker with its own slot, so ship and verify never contend. Assumption: the LAN box has the CPU and can mirror trunk.
  Done when: no ship waits on a verify slot, and local load during verify drops ≥30%.

- **Generate every child prompt's output format from its parser schema** — FIX — value 4 — effort M — risk low — category: reliability
  Why: two prompts with contradictory formats lost every pilot verdict for hours, and the lead found it, not Sampo. Replaces: hand-written format paragraphs. New shape: one schema per child kind renders the prompt tail, forces structured output, and is the only thing the parser reads. A startup canary round-trips a stub child per kind.
  Done when: a test fails if any prompt and parser disagree, and the canary runs at start.

- **Fork all review lenses from one cached diff prefix** — PERFORMANCE — value 3 — effort M — risk low — category: review cost
  Why: seven cold children each re-read the same diff, which is where the 293k reviewer tokens per lane come from. Replaces: independent cold reads. New shape: one cached prefix (diff, brief, repo map) launched once, with lens-specific tails resumed within the cache TTL. Independence stays because each tail is an adversarial prompt over the same evidence.
  Done when: reviewer tokens per lane fall ≥40% with the same lens verdicts on a replay of 50 lanes.

- **Demote the hook bench and compile smoke from a train gate to a continuous monitor** — PERFORMANCE — value 3 — effort M — risk med — category: land
  Why: every one of 78 trains runs one bench and one smoke. Replaces: a per-batch gate. New shape: a rolling statistical regression detector samples the bench on trunk, and an auto-bisect names the culprit lane and reverts it. Compile errors stay in the gate, which is cheap.
  Done when: train wall time falls ≥20% and an injected 30% hook slowdown is bisected to its lane within an hour.

- **Replace per-call hook processes with a resident guard daemon** — PERFORMANCE — value 4 — effort L — risk med — category: hooks
  Why: hooks run on every tool call across ~100 agents on a saturated 16 cores. Assumption: interpreter startup is a meaningful share of the CPU. Replaces: a fork and import per call. New shape: a tiny client talks to a daemon over a socket and falls back to the in-process path when the daemon is down.
  Done when: hook p95 falls ≥5x and the Ward test suite passes unchanged against both paths.

- **Wild — Race cheap builders and let the verify command pick the winner** — FEATURE — value 4 — effort L — risk med — category: builder
  Why: assumption: the free LAN models are good enough for the ≤8k-brief lanes that land first time 93% of the time. Replaces: one builder per lane. New shape: three local builders run in parallel worktrees, and the first diff to pass the criteria and the affected tests goes to a single Claude review. Losers cost nothing. Nothing passes → escalate to a Sonnet builder.
  Done when: ≥30% of ≤8k lanes land with zero Claude builder tokens.

- **Wild — Plant bugs to measure reviewer recall** — FEATURE — value 3 — effort M — risk low — category: assurance
  Why: assumption: nobody knows which lenses catch real defects, and the parse failure showed they can fail silently. A local model nightly plants realistic bugs in recent landed diffs on a clone and runs the pilot. The result is a per-lens escape rate that drives retire-or-keep decisions and flags a dead pilot.
  Done when: a dashboard shows per-lens recall, and a pilot that answers nothing alerts within an hour.

- **Wild — Delete code that real runs never execute** — CLEAN — value 3 — effort M — risk low — category: simplicity
  Why: 197k lines and 711 test files drive the conflicts, the 69.5 CPU-s per lane and the large briefs. Only 13 of 123 cards were ever used. Replaces: a growing code base. New shape: week-long function-level coverage from real runs yields deletion lanes for dead code, with its tests removed.
  Done when: code and test CPU per lane fall ≥15% in a month with no regressions.

Next question: what share of the ~1.5M tokens per lane is cache reads versus fresh tokens, by role? Every turn-count idea above depends on that split.
Next question: which of the 18 daily merge-conflict give-ups and ~49 hand closes share a root cause that one gate change would remove?
