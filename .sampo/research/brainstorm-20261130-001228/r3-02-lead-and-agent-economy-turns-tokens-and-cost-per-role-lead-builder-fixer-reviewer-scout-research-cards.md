# Brainstorm — lens: lead and agent economy: turns, tokens and cost per role (lead, builder, fixer, reviewer, scout, research, cards)

- **Preflight every paid review against its known skip conditions** — PERFORMANCE — value 5 — effort S — risk low — category: paid waste
  Why: The pack lists five paid-then-skipped classes, about USD 180 since 11-22: tip moved mid-review (49 runs, USD 34.16), "not awaiting a merge" after paying (107 runs, USD 18.98), no outcome row (183 runs, USD 72.33), no JSON answer (44 runs, USD 13.35), and lane already past its verdict (97 runs, USD 42.40). Each can be checked from state before any model call.
  Done when: replaying the last 30 days of the review queue through the preflight starts zero paid runs whose tip has moved, whose lane is not awaiting merge, or whose verdict already exists.

- **Backfill spend from transcripts now, before the usage rows ship** — FEATURE — value 4 — effort S — risk low — category: measurement
  Why: Builders, fixers, the lead, research, cards and moons record no USD, but every session transcript already holds its per-turn usage. A one-off backfill prices eight days of work today instead of waiting for T-8635. Assumption: transcripts keep usage fields for every turn.
  Done when: a per-role table covers every builder, fixer and lead session in the last eight days, and its token totals match the transcripts within 5%.

- **Time lead wake-ups inside the prompt-cache window** — PERFORMANCE — value 4 — effort M — risk med — category: cache economy
  Why: The lead's median turn reads 110k from cache, and 747 cache busts (about 89.6M input-equivalent) hit this session. Assumption: a wait longer than the cache TTL turns a cheap read into a full rewrite. The runner should hold the wake while a builder is due inside the TTL, or rotate the lead deliberately while rotation is still cheap.
  Done when: replayed sessions show at least 30% fewer cache-write tokens on lead turns, with the same lanes landed.

- **Fail doctor when a role's fixed prefix exceeds its budget** — CLEAN — value 4 — effort S — risk low — category: prefix budget
  Why: Each main-thread call carries 62k of system prompt and tool schemas, and each subagent starts at 55k. Per-role budgets are enforced at hook time, but nothing checks the static prefix at build time, so growth goes unseen.
  Done when: `fm doctor` prints fixed-prefix tokens for each role and fails when one exceeds its budget. The first run sets the budgets, and a later prompt addition that crosses one fails the check.

- **Cap lead reply length by turn kind and reject padded replies** — PERFORMANCE — value 3 — effort S — risk low — category: output tokens
  Why: The pack records long outputs pasted back into the lead, and output tokens are billed at the highest rate. Status-only turns have no reason to run long.
  Done when: the hook rejects lead replies over the per-kind cap, and the median lead output tokens fall at least 30% with no refused decisions in the next week.

- **Stop thinking once a subagent's answer is checked** — PERFORMANCE — value 3 — effort M — risk med — category: thinking spend
  Why: Subagent thinking re-read is 451.3M of 2,437.7M, the largest single part. Assumption: much of it re-reads reasoning that already reached an answer the lane's own check confirmed.
  Done when: thinking tokens per scout and reviewer call fall at least 25%, and the held-out cold-read verdicts match the baseline.

- **Charge the lead a rent on every context block it keeps** — FEATURE — value 4 — effort M — risk med — category: context economics
  Wild: Each block in the lead's context pays a per-turn rent, and it is evicted once it has not changed a decision for N turns. This generalises unload-after-use to everything, not only skill bodies. Evidence: invoked_skills attachment 292.7M and compact summaries 100.9M are re-read long after they changed anything.
  Done when: after 50 lead turns, per-turn input falls below baseline, and replaying recorded decisions with evicted blocks removed changes none of them.

- **Plan tomorrow's lanes in an overnight batch** — FEATURE — value 3 — effort M — risk low — category: batch planning
  Wild: Lane planning does not need interactive latency. A batch job reads the grid and backlog overnight and writes a plan file, so daytime lead turns only react to events. Assumption: batch pricing is cheaper per token than interactive turns.
  Done when: each morning a plan file exists before the first lead turn, and the next day's lead turns that only read the plan cost less than the trailing seven-day median.

- **Fork the lead as copy-on-write context** — FEATURE — value 4 — effort L — risk high — category: forking
  Wild: Forks of the lead share one cached prefix and pay only for their diverging tail, instead of each re-reading 127k from scratch. Evidence: the pack shows fork decisions already, and each fork today re-reads the full prefix.
  Done when: a fork's first turn reads no more than 10% of the prefix from uncached input, measured on a recorded session.

- **Price each review round in reverted work** — FEATURE — value 3 — effort S — risk low — category: waste attribution
  Why: The pack says user reverts exist, but their spend is not charged back to the role that produced the reverted change, so the waste has no owner.
  Done when: each reverted lane shows its paid spend by role, and the Board ranks roles by reverted spend.

Next question: How much of each role's paid spend goes into work a user later reverts or a later FIX rewrites, and which role owns that waste?
Next question: Does the cache TTL the runner assumes match the TTL observed in transcripts, and of the 747 busts, how many fell in a wait that a deliberate rotation would have avoided?
