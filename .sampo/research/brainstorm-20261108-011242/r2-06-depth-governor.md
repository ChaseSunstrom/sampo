# Brainstorm — lens: depth governor

- **Price depth in cache-read tokens, not output tokens** — FEATURE — value 4 — effort M — risk low — category: depth cost
  Why: cache reads are about 70% of all tokens, and the median first-reply context is 278k. A reading pass in the main thread therefore costs far more than the same pass in a fresh child, and the "tokens per verified result" metric hides this.
  Done when: the depth ledger records a per-pass cost split into cache-read, input and output, and a test shows the same 3-reading pass priced higher in a 278k-context session than in a clean child.

- **Run extra readings in tool-less children and keep the main thread at one pass** — PERFORMANCE — value 4 — effort M — risk med — category: depth routing
  Why: the brainstorm children already run tool-less and cheap. The governor can send reading k≥2 to a small-context child and return only the new failure modes. Assumption: a child can produce readings from the brief plus the pack alone.
  Done when: on 9 held-out `ambiguous` scenarios, the child route finds at least as many answer-key readings as the in-thread route at less than half the cache-read tokens.

- **Compute a marginal-yield stop from overlap between consecutive passes** — FEATURE — value 5 — effort M — risk med — category: stop rule
  Why: the current design stops at a fixed list length or on the first plausible answer. Define yield as the number of new, non-duplicate failure modes per 1k tokens, using a zero-model similarity check against earlier passes. Stop after two consecutive passes fall below a per-tier floor.
  Done when: a replay of 27 scenarios shows the stop point moves with scenario difficulty (an S trap stops at pass 1, an L ambiguity at pass 3 or later), and the floor lives in a data file, not in code.

- **Fit each tier's yield floor from closed-task reopen rates** — FEATURE — value 4 — effort M — risk med — category: calibration
  Why: S, M and L tiers already exist, and closed tasks carry reopen and FIX-follow-up history (`sampo outcomes`). Regress "later FIX touched the same area" against the depth spent. Raise the floor where deeper thinking never reduced reopens, and lower it where it did. Assumption: outcome data is joinable to the task's depth ledger.
  Done when: `sampo depth fit` prints a floor per tier with its n and a lower confidence bound, and refuses to change any floor below n=20 closed tasks.

- **Share a readings cache across sibling briefs of one Mission** — PERFORMANCE — value 3 — effort M — risk low — category: reuse
  Why: Missions fan out S/M briefs in parallel lanes that each re-derive the same readings of the same parent request. That is the "S task paying an L task's cost" failure, multiplied by the number of lanes.
  Done when: two sibling briefs under one Mission reuse the parent's reading list (shown in the ledger as "inherited: N"), and the second brief's pass cost drops by at least 50%.

- **Let a probe surprise buy more depth, and nothing else** — FEATURE — value 4 — effort S — risk low — category: escalation
  Why: depth is currently set up front by tier. Instead start every task at the cheapest depth and raise it only when a cheap probe contradicts the leading reading. This replaces the guess about blast radius with an observation.
  Done when: a scenario with a hidden second caller starts at depth 1 and escalates exactly once after the `graph blast` probe disagrees, and an S control never escalates.

- **Count the Approach section's distinct failure modes, not its length** — FIX — value 3 — effort S — risk low — category: ritual detection
  Why: several earlier ideas lint wording, but length is the cheaper proxy that models game. The check is the count of failure modes that appear in no other approach's list. A long list with 0 or 1 unique modes is padding.
  Done when: an Approach section of 5 approaches sharing identical failure modes is flagged "depth 1, not 5" by a zero-model check.

- **Budget depth from the Kalevala spend cap per round** — FEATURE — value 3 — effort M — risk med — category: unattended depth
  Why: Kalevala runs four sessions a round with a spend cap, and the cap is booked at timeout. A session with no governor can burn its cap on thinking and file nothing, which a "session that files nothing failed" rule then marks as failed.
  Done when: a session's thinking spend is capped at a configured fraction of its cap, the remainder is reserved for filing, and a test shows a session that hits the fraction still files.

- **Wild: Bill depth like a loan with a repayment test** — FEATURE — value 3 — effort M — risk med — category: accountability (wild)
  Why: assumption: extra depth should have to repay itself. Each reading beyond the first is "borrowed" tokens, repaid only if that reading changed the plan or a probe result. Unrepaid loans lower that tier's allowance next week.
  Done when: the ledger shows per-reading "changed plan: yes/no", and a week of all-no readings measurably cuts the next week's allowance for that tier.

- **Wild: Run a depth thermostat with a counterfactual twin** — PERFORMANCE — value 4 — effort L — risk med — category: calibration (wild)
  Why: assumption: the only honest value measure is the answer without the depth. For about 5% of eligible tasks, idle hardware silently reruns at depth 0 and compares the plan. If the answers agree, that tier's depth was wasted, and the thermostat lowers it.
  Done when: `sampo depth twin` reports an agreement rate per tier, and a tier with agreement above 90% over 20 samples gets proposed for a lower allowance.

- **Wild: Show a depth gauge that fills as yield falls** — FEATURE — value 2 — effort S — risk low — category: legibility (wild)
  Why: users who ask for exhaustive thinking cannot tell whether it stopped from saturation or from a cap. A one-line receipt "stopped: yield 0.2 < floor 0.5 after 3 passes" or "stopped: cap" makes both visible.
  Done when: every close receipt carries a stop reason from a fixed set of three (saturated, capped, trivial), and the Board shows the counts.

- **Wild: Pay for depth only where the past shows variance** — PERFORMANCE — value 3 — effort M — risk med — category: allocation (wild)
  Why: assumption: some areas of the repo have a history of reopens and others have none. Allocate the depth budget by per-area reopen variance from `sampo hotfn` data, so quiet files get depth 1 and churny files get more.
  Done when: two tasks of equal tier, one in a high-churn area and one in a stable area, get different allowances, and the reason is printed.

- **Gate the S-tier on a "why not deeper" one-liner** — FEATURE — value 2 — effort S — risk low — category: S-task discipline
  Why: S tasks must not pay L costs, but skipping silently hides under-thinking. One line naming the single risk that would have justified depth, plus its probe result, costs under 100 tokens.
  Done when: S closes without the line are refused by a zero-model check, and an S whose probe turns up a surprise is automatically re-tiered.

Next question: Are the depth ledger's yield units comparable across task kinds, or does each need its own definition of "new failure mode"?
Next question: Does a deeper reading pass reduce the user's later corrections, as opposed to the reopen rate that outcome data measures?
