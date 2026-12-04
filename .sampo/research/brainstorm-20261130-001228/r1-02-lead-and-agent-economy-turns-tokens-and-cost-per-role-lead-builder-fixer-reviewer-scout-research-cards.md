# Brainstorm — lens: lead and agent economy: turns, tokens and cost per role (lead, builder, fixer, reviewer, scout, research, cards)

- **Charge each lead reply only to the lane it served** — FIX — value 5 — effort S — risk low — category: cost attribution
  Why: `cost.py` per_lane charges every lead reply to every lane open at the time, so long-lived lanes absorb lead turns they didn't cause. Top 20 lanes hold 34% of spend, mostly lead share (T-3843 USD 487, T-2981 USD 270). The per-lane figures are wrong today, which hides where the 3.75x overrun comes from.
  Done when: the sum of per-lane costs equals the ledger total within USD 0.01, and opening an unrelated lane leaves an existing lane's cost unchanged.

- **Circuit-break a lane at 3x its class's median spend** — FEATURE — value 4 — effort S — risk low — category: cost control
  Why: 136 lanes over USD 10 hold 79% of spend, and p99 is USD 64. Nothing pauses a lane that is burning money. Assumption: a lane class's median spend is stable enough to use as a trip point.
  Done when: a replayed lane that crosses 3x median pauses, posts one receipt, and resumes only on an explicit go-ahead.

- **Load tool schemas on first use, not on every call** — PERFORMANCE — value 5 — effort M — risk med — category: context size
  Why: 62k of the 127k re-read per main-thread call is system prompt and tool schemas. 19,273 of 20,934 session turns were started by a tool result, so that block is paid again on almost every turn. Assumption: the harness can defer schema loading behind a discovery stub.
  Done when: the tokens per main call fall by at least 30% on a replayed session, and the same lanes still land.

- **Drop stale thinking blocks from the lead's history** — PERFORMANCE — value 4 — effort S — risk med — category: context size
  Why: main-thread thinking re-reads total 223.6M over 8 days, the largest lead-side part after the schemas. Earlier reasoning is re-read on every later turn even though its decisions are already in the lane state.
  Done when: main-thread re-read bytes fall by at least the thinking share on a replay, and the lead's refusal and retry counts don't rise.

- **Make context edits append-only so the cache prefix survives** — PERFORMANCE — value 4 — effort S — risk low — category: cache hits
  Why: 740 of 747 cache busts in the session came from context edits, about 89.6M input-equivalent tokens lost. Edits that rewrite earlier content invalidate the prefix that was cached.
  Done when: context-edit cache busts drop to zero on a replayed session, and the edits are still visible to the model.

- **Unload skill bodies once their use is done** — PERFORMANCE — value 4 — effort M — risk med — category: context size
  Why: the invoked_skills attachment re-reads 292.7M over 8 days. Skill bodies stay in context after use and are paid again on every later turn.
  Done when: the invoked_skills bytes per session fall by 80% or more on replay, and a skill reloads on demand when it is called again.

- **Filter the skill listing to the lane kind's skills** — PERFORMANCE — value 3 — effort S — risk low — category: context size
  Why: skill_listing re-reads 134.4M over 8 days, and a builder doesn't need the lead's full listing. Assumption: each lane kind uses only a small subset of skills.
  Done when: each role's listing shows only its own skills, and the listing bytes per builder call fall by at least half.

- **Set effort per role from measured first-pass value** — FEATURE — value 4 — effort S — risk med — category: thinking budget
  Why: low effort landed 85% first pass on S work (18 launched, 14 landed). High effort on M work landed 0% first pass (6 launched, 2 landed). Confounded by class, but the data shows no sign that high effort pays for itself.
  Done when: an effort table is fitted per lane class from the ledger, and median thinking tokens per builder fall without the one-shot rate dropping.

- **Serve big files as an outline first, with bodies on request** — PERFORMANCE — value 4 — effort M — risk med — category: read cost
  Why: Read outputs total 294.8M inside subagents, grep 106.7M and sed 106.0M. Repeats are rare (12 of 10,662), so the cost is size per read, not repeated reads.
  Done when: subagent Read output bytes fall by half on a replay, and no builder's final report cites a body the outline hid.

- **Publish the Write-confine table into the brief** — FIX — value 4 — effort S — risk low — category: wasted turns
  Why: 1,186 guard refusals on Write confine occurred in 285 sessions, and 146 workaround scripts were written around them. The lead learns the rule only after a refusal, one wasted turn at a time.
  Done when: Write-confine refusals per session fall by 90% on the next replayed week, and no lane is held for a path that the table allowed.

- **Coalesce lead wake-ups into batches of settled events** — PERFORMANCE — value 4 — effort M — risk low — category: wake-ups
  Why: each tool result starts a new lead turn that re-reads the full context, so one event costs one full context read. Monitor events and agent completions wake the lead one at a time.
  Done when: lead turns per landed lane fall by at least 30% on a replay, and no landing is delayed past the batch window.

- **Measure which lead turns changed an outcome, then cut the rest** — CLEAN — value 4 — effort M — risk low — category: lead economy
  Why: the lead runs 3,360 turns in 24 hours at a median 110k cache read each. Nobody has measured how many of those turns changed a decision, so the spend has no counterweight.
  Done when: each lead turn is tagged as changed-decision or not, and a report lists the tag share per turn type on the last 8 days of sessions.

- **Wild: Draft the lead's next tool call with a small local model** — FEATURE — value 4 — effort L — risk high — category: speculative turns
  Why: wild. The lead's calls are low-entropy and repeat per lane kind. A local model can propose the next call; Claude is invoked only to correct it.
  Done when: at least 60% of drafted calls are accepted unchanged on replay, and Claude cost per lane halves with no change in landed outcomes.

- **Wild: Price every prompt change on recorded sessions before it ships** — FEATURE — value 4 — effort M — risk low — category: offline eval
  Why: wild. Recorded transcripts can be replayed offline, so a prompt or tool-set change can be scored on predicted turns and cache-read tokens before merge, instead of after the bill arrives.
  Done when: a change to the system prompt reports predicted turns and cache-read tokens against 20 recorded sessions before it merges.

- **Wild: Put the lead to sleep between lanes and wake it from the state files** — FEATURE — value 3 — effort L — risk med — category: session lifetime
  Why: wild. Between lanes the lead holds a full context it doesn't use. A fresh session that mounts only the lane state files would pay a small fixed cost per lane.
  Done when: a lead resumed from state files alone makes the same landing decisions as the live lead on 20 replayed lanes, at a lower cache-read cost.

Next question: How many of the lead's 62k schema tokens and 134M of skill listing are needed by the lane kinds that actually ran in the last eight days, and which tools has the lead never called?
Next question: Does any lead turn that followed a tool result change a landing outcome, or do the lead's most expensive turns only relay what the lane state already says?
