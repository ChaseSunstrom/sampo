# Brainstorm — lens: lead and agent economy: turns, tokens and cost per role (lead, builder, fixer, reviewer, scout, research, cards)

- **Gate every cost cut on cost per escape** — FEATURE — value 5 — effort M — risk low — category: economy metrics
  Why: The steer is "cost down without quality down", but no check enforces it. Sampo spent USD 5,614 over 531 landed lanes with 163 escapes, so a cut can look like a win while escapes rise. assumption: escapes per landed lane can be counted from the ledger.
  Done when: A replayed cost-cut change that raises escapes per landed lane is rejected by the check, and one that lowers cost at equal escapes passes.

- **Cap what any tool returns to a lead turn** — PERFORMANCE — value 5 — effort S — risk low — category: lead context
  Why: Each lead call re-reads about 130k of context, and tool outputs are about 10k of it. The steer names long outputs pasted back into the lead.
  Done when: In a replay of 20 lead sessions, no tool result over 2k tokens enters the lead transcript, and the full output is reachable by path.

- **Auto-correct refused lead commands inside the hook** — FIX — value 4 — effort S — risk low — category: lead turns
  Why: 1,868 refused commands in 323 sessions each cost a full re-read turn. The refusal names the rule, but the lead still pays a turn to act on it.
  Done when: The five most common refusal shapes return the corrected command from the hook, and replay shows zero extra lead turns for them.

- **Rotate the lead when re-read cost crosses break-even, not at compaction** — PERFORMANCE — value 4 — effort M — risk med — category: lead context
  Why: Compaction summaries cost 100.9M, and 3,360 lead turns in 24 h each read a median 110k. assumption: a fresh session seeded from the state file costs less in total than the rising re-read.
  Done when: Replay shows rotation firing at the measured break-even, and lead input tokens per landed lane fall over the 8-day sample.

- **Escalate models by failure class, not round count** — FEATURE — value 4 — effort M — risk med — category: fix rounds
  Why: 913 of 941 fix rounds ran no test, and 723 of 955 were followed by another changes_asked. The standing rule says Sonnet after a red, but the trigger is the round number.
  Done when: A red test in a fix round routes that fix to the mapped tier, a lint-only red stays on Haiku, and the telemetry row names the tier and the reason.

- **Set a per-lane lead-turn budget from its class median** — FEATURE — value 4 — effort S — risk low — category: lead cost
  Why: The top 20 lanes hold 34% of cost, mostly lead share, and no lane has a turn budget.
  Done when: A lane past 2x its class median lead turns gets a runner decision (park, split or cap) before its next lead turn, and the decision is written to the lane record.

- **Write cards incrementally, keyed by source hash** — PERFORMANCE — value 3 — effort S — risk low — category: cards
  Why: Cards and research record no USD, so their cost is unmeasured (a blind spot in the pack). assumption: most card rewrites happen on unchanged source.
  Done when: A card pass on an unchanged tree makes zero model calls and writes a usage row with USD 0.

- **Let the lead submit a checked script the runner executes as one turn** — FEATURE — value 5 — effort L — risk med — category: lead turns
  Why: 19,273 of 20,934 turns were started by a tool result, so every step in a deterministic sequence costs one full re-read.
  Done when: A six-step sequence (land, verify, close, ship) completes in one lead turn in replay, with the same final state and the same audit rows.

- **Wild: Price the lead's next turn before it happens** — FEATURE — value 4 — effort M — risk low — category: cost visibility
  Why: Wild. The lead can't see what a turn costs, so an expensive route and a cheap one look identical. The hook would show the expected re-read and dollar cost of each proposed command, and the lead must name a cheaper route to proceed above a threshold.
  Done when: A turn above threshold shows its cost, and the logged choice records the cheaper alternative the lead rejected or took.

- **Wild: Let a queued lane inherit a warm prefix from a finished lane with the same footprint** — PERFORMANCE — value 3 — effort L — risk med — category: cache reuse
  Why: Wild. Prefix sharing today is keyed to trunk. Keying it to the footprint would reuse a warm cache across lanes that touch the same files, which the cache-bust count (747 in one session) suggests is lost.
  Done when: A second lane with a matching footprint starts with a cache hit on the shared prefix, measured in its first lead turn.

- **Wild: Compile the lead's repeated turns into rules overnight** — FEATURE — value 4 — effort M — risk med — category: learning
  Why: Wild. Each night the runner replays the day's lead turns and finds those with identical inputs and identical outputs. Each becomes a deterministic rule filed as a card for review, so the lead stops spending turns on them.
  Done when: A replay of one week's lead turns files a rule for every repeated identical decision, and a reviewer accepts or rejects each one.

Next question: Which lead turns re-read state that has not changed, and how many of the 3,360 daily turns would a state-diff gate have skipped without changing an outcome?
Next question: What do builders and reviewers spend per landed lane once the lead is excluded, and does the per-lane meter count retries and denied reads?
