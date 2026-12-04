# Brainstorm — lens: cost floor (tokens per landed lane, by factors)

- **Reprice the ledger in dollars, not tokens** — FIX — value 4 — effort S — risk low — category: metering
  Why: tokens per lane stayed flat (±5%) after dozens of cost fixes. Cache-read, cache-write and output tokens differ roughly 10-50× in price, and a count that mixes them can hide wins and losses. Assumption: most of the 1.5M is cache read.
  Done when: `sampo cost` reports per-role price-weighted units split into read/write/output, and the ratchet gates on that number.

- **Charge dead-lane tokens to landed lanes** — FIX — value 4 — effort S — risk low — category: metering
  Why: the 1.5M per lane counts only landed lanes. Parked, killed, resolver-gave-up (18 today) and hand-closed (~49) lanes spend tokens the number omits. Assumption: that spend is material.
  Done when: the Board shows tokens per landed lane with abandoned-lane spend added, and the waste fraction is a named target.

- **Alarm on tokens per diff line, not per lane** — FEATURE — value 4 — effort S — risk low — category: efficiency
  Why: lane size varies widely (briefs ≤8k vs >16k). A per-lane median hides a 3-line fix costing 1.2M tokens. Assumption: the tail is heavy.
  Done when: every landed lane gets a tokens ÷ changed-lines ratio, and any lane above 30× its brief-plus-diff size opens an autopsy task.

- **Replace data-file lanes with a `sampo patch` verb** — FEATURE — value 5 — effort M — risk med — category: lane-less fixes
  Why: T-6024 is a one-line REVIEWED/state_write_pins.json removal, yet it takes a full lane (builder, 7 lenses, accept, close). Many follow-ups are pure data edits. Assumption: they make up 10-20% of lanes.
  Done when: a pin/inventory/allowlist edit lands through a verb with a schema check and one-lens review, at under 50k tokens, and the Ward still guards it.

- **Add a repo oracle that answers builder lookups in 200 tokens** — FEATURE — value 5 — effort L — risk med — category: builder context
  Why: builders at 778k per lane mostly re-read files across turns. A local index plus LAN model could answer "where is X, who calls Y, what does this signature take" as a tool call, where a whole-file read costs ~5k tokens and persists in context. This differs from the static pre-sliced working set, which cannot answer questions the brief didn't predict. (wild-adjacent; assumption: lookups are a large share of reads.)
  Done when: on 20 replayed lanes, builder file-read tokens drop ≥50% with an equal first-pass land rate.

- **Cut quadratic context cost with stateless per-hunk edit workers** — FEATURE — value 5 — effort L — risk high — category: builder shape
  Why: cache-read cost grows as turns × context, so long builder sessions cost quadratically. A lead-written edit spec could be executed as N fresh-context workers of ≤4 turns each, plus one verify pass. This replaces the single long session. Assumption: most lanes touch ≤5 disjoint hunks.
  Done when: on 20 replayed multi-file lanes, total tokens fall ≥3× at an equal first-pass land rate.

- **Set the lead's thinking effort by turn kind** — PERFORMANCE — value 4 — effort S — risk low — category: lead cost
  Why: the lead runs Opus at extra-high effort on every turn, but most turns are relays, polls and hand closes (4,686 turns/24h). Output and thinking tokens are the priciest class. Assumption: effort is switchable per turn or via a spawned lead profile.
  Done when: relay and poll turns run at low effort, and lead output tokens per lane drop ≥40% with no rise in refused plans.

- **Schedule lead wakes around the cache TTL** — PERFORMANCE — value 4 — effort M — risk low — category: lead cost
  Why: a lead turn after the cache expires rewrites ~180k tokens at the write price, and the lead idles between builder returns. Assumption: a meaningful share of lead turns are cold-cache.
  Done when: the Board shows the cold-cache turn share, wakes are batched or kept warm within the TTL (or use a 1-hour TTL), and the cold share falls under 10%.

- **Enforce a prompt-weight ratchet on fresh sessions** — CLEAN — value 3 — effort S — risk low — category: fixed overhead
  Why: every one of ~100 agents pays plugin skills, tool schemas, CLAUDE.md and hook preamble before turn one, and that prefix is re-read every turn. Assumption: it is tens of thousands of tokens.
  Done when: CI measures first-turn tokens per profile (lead, builder, reviewer) and fails on growth past a stored ceiling.

- **Budget hook-injected context per lane** — PERFORMANCE — value 3 — effort S — risk low — category: fixed overhead
  Why: hooks run on every tool call, and anything they inject persists in context for all later turns. No metric covers it. Assumption: a few hooks emit notes on most calls.
  Done when: tokens injected by hooks are logged per hook per lane, and the top three emitters are cut or made on-demand.

- **Govern turn density in builders** — PERFORMANCE — value 3 — effort M — risk med — category: turn count
  Why: each serial one-call turn pays a full cache read. Independent reads and edits could share a turn.
  Done when: tool-calls per turn is metered per builder, and a nudge or hook lifts the median from ~1.2 to ≥2.5 with no rise in fix rounds.

- **Wild: Evict stale tool results at batch boundaries in headless children** — PERFORMANCE — value 3 — effort M — risk med — category: context
  Why: results read 40 turns ago still ride in every later turn. Clearing them in one batch costs one cache rewrite, then saves reads on every turn after. Headless runs only, because the lead in Claude Code cannot do this. (wild)
  Done when: a replayed 60-turn builder with eviction at turn 20 and turn 40 uses ≥30% fewer cache-read tokens.

- **Wild: Inline lane for diffs under 20 lines** — FEATURE — value 4 — effort M — risk high — category: ceremony
  Why: a trivial fix pays builder, seven reviewers, accept and close — ~1.5M tokens for a one-line change. An inline path would let the lead or a cheap model edit, run verify and get one adversary lens. Assumption: the hook edit gate and Ward can be satisfied by a task-scoped inline grant. (wild)
  Done when: a ≤20-line change lands at under 150k tokens end to end, with every close gate still passing.

- **Wild: Sleep-lane time-shifting to idle local models** — FEATURE — value 3 — effort M — risk low — category: scheduling
  Why: lanes without a deadline (docs, cleanup, test-only) don't need Claude at peak load. The LAN box could draft them overnight with Claude reviewing only the diff. Assumption: ≥15% of lanes are non-urgent. (wild)
  Done when: tagged non-urgent lanes wait for local idle, and their Claude tokens fall ≥70% with no loss in first-pass landing.

Next question: What does the split of the 1.5M tokens by price class (cache read, cache write, output) look like per role, and which single line item is the real cost floor?
Next question: What fraction of landed lanes are trivially small (data-file, docs or one-line edits), since that sets how much a lane-less path can save?
