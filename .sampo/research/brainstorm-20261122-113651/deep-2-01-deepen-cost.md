# Brainstorm — lens: deepen: cost

- **Bind every brief to a token contract before launch** — FEATURE — 5 — M — low — cost
  Why: usage is 59% and projected 199%; the target says 10x cheaper but no metered ceiling exists.
  Done when: each task stores input/output token budget, allowed models, and rework allowance, and the launcher refuses or defers any brief that cannot fit.

- **Replace prose reports with a typed cost event bus** — FEATURE — 5 — M — low — cost
  Why: five audit texts per accept, typo close fields, and lead context re-reads show prose is the expensive medium.
  Done when: review, fix, accept, and close complete from structured events with tokens, cause, confidence, and artifact refs, with no prose report required.

- **Cap model-bound results at addressable hunks** — CLEAN — 5 — S — low — cost
  Why: the lead context is ~180k and tool results, logs, diffs, and reports keep being re-read in full.
  Done when: by default no model receives more than 1,000 tokens from a single tool result unless it explicitly requests an artifact address, and full output remains retrievable.

- **Make one-shot the default with typed confidence** — FEATURE — 5 — M — med — cost
  Why: builders return, reviewers find issues, security needs 2-4 rounds, and typo reports fall to hand close; extra rounds multiply tokens.
  Done when: low-risk diffs with high-confidence reviewer verdicts land in one review round, while security and high-risk diffs still require a second independent review.

- **Certify which gates local models can pass per stack** — PERFORMANCE — 5 — M — med — cost
  Why: local models are free and unlimited, yet 0 of ~120 lanes ran locally and cards never fired, so routing is still a guess.
  Done when: a fixture matrix records pass/fail for syntax, shape, test, review, and close gates per repo stack, and the router only sends each gate to a certified model.

- **Auto-factory cards from repeated high-cost chores** — FEATURE — 5 — M — low — cost
  Why: 92 cards exist but only 18 calls ever, while card grow can mine repeats; high-cost lead chores keep being paid in Claude tokens.
  Done when: any chore repeated 3+ times or exceeding a token threshold generates a tested card or script, is admitted after gate verification, and future calls skip the model.

- **Charge rework tokens to causes** — FEATURE — 5 — M — low — cost
  Why: flake parks, conflict parks, plan-gate retries, guard false refusals, and land restarts all burn rework tokens that total spend hides.
  Done when: every rework token is tagged with cause, lane, and gate, and the weekly report ranks the top five causes by tokens.

- **Make guard verdicts a hot cache** — PERFORMANCE — 5 — M — med — cost
  Why: 368 slow PreToolUse hooks, 1.2 s mean state stage, and a stat walk over 3,500 brief files make every tool call pay wall-clock cost.
  Done when: repeated equivalent Bash/edit calls return cached verdicts with P95 under 20 ms under load and zero hook timeouts.

- **Share one train-context fingerprint across lanes** — PERFORMANCE — 4 — M — med — cost
  Why: trains batch many lanes, but each lane re-reads briefs, diffs, test output, and conflict state; 10 GB of worktrees and restart drops show repeated context is hidden cost.
  Done when: lanes in one train reuse a hash-addressed context blob for diff hunks, failing tests, and conflict maps, and per-lane context tokens drop measurably.

- **Preflight predicted cost with a local model** — FEATURE — 4 — M — med — cost
  Why: assumption: before a lane starts, diff fingerprint, test history, and repo state can predict whether it will exceed the token contract. (wild)
  Done when: a preflight local call estimates tokens and failure risk, and lanes predicted over budget are split, scoped, or routed to cheaper models before running.

- **Self-compress canonical context with proof** — FEATURE — 4 — L — med — cost
  Why: assumption: MASTER.md, cli.py, test roles, briefs, and guard rules can be rewritten into smaller canonical forms that preserve behavior. (wild)
  Done when: a local model proposes context rewrites, golden tests prove equivalence, and accepted rewrites reduce lead context tokens by a measured margin.

- **Zero-lead chore loop** — FEATURE — 5 — L — high — cost
  Why: the user wants results without running commands, and the lead still spends most turns on review rounds, re-queueing, flake diagnosis, and disk care. (wild)
  Done when: a full train lands with zero lead tool calls for non-judgment chores, and the lead receives only structured exceptions and final cost summaries.

- **Token fossil replay for expensive runs** — PERFORMANCE — 4 — M — med — cost
  Why: assumption: expensive past lanes leave diff, failure, and fix traces that can be replayed as fixtures to prevent paying the same cost again. (wild)
  Done when: a costly run is saved as a replayable fixture, and future similar lanes replay it on local models, escalating only when hashes or gate outcomes differ.

Next question: Is the hard ceiling 50k Claude tokens per task and 300k per day, given the current 59% weekly usage and the 10x target?
Next question: Is report reading the single most expensive lead chore by token re-reads, and should the event bus kill it first?
