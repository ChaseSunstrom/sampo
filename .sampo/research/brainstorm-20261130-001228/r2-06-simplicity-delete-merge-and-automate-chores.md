# Brainstorm — lens: simplicity: delete, merge and automate chores

- **Merge the four close gates into one pass that reports every failure at once** — CLEAN — value 5 — effort M — risk med — category: close gates
  Why: close:audit (1,582 refusals) and close:fields (586) each cost a lead round trip, and each lead turn re-reads about 110k of cache. A lane that fails two gates today learns about them one at a time. Assumption: the four gates can be evaluated on the same tree in one call.
  Done when: replaying the 169-task ledger, every close attempt that fails more than one gate yields one refusal naming all of them, and refusals per close attempt fall below 1.

- **Auto-expire every blocked state that carries no reason id after 2 h** — FIX — value 4 — effort S — risk low — category: lane state
  Why: 102 blocked intervals (2,435 h) have no recorded reason, and nothing re-triages stale blocks. Blocked is 14.4% of finished-task hours.
  Done when: after the change, no blocked interval lacks a reason id, and a block older than 2 h either names a reason or returns the lane to ready.

- **Give each gate a table of the lane kinds it applies to, so docs lanes skip code gates** — FIX — value 4 — effort S — risk low — category: gates
  Why: gates refusing legitimate work (T-8614) and docs/CHANGELOG findings (2,964 round-2+ findings) suggest code-only gates run on docs-only lanes. Assumption: some gates are code-only, which the table would confirm.
  Done when: a replayed docs-only lane produces zero code-gate refusals, and every gate has a row in the table that `fm doctor` checks.

- **Run gates as a pipe that stops at the first red and streams each verdict to the Board** — PERFORMANCE — value 4 — effort S — risk low — category: gates — wild
  Why: 64 tasks hold 72% of 4,730 gate refusals, each repeating on retry. Order the cheapest, most-refusing gates first and stop early, so a doomed lane never pays for the slow ones.
  Done when: median time from lane start to first refusal drops on a replay of the 169 finished tasks, with the same set of refusals reached.

- **Let a lens drop out of re-review after it passes two rounds on an unchanged file set** — PERFORMANCE — value 4 — effort S — risk med — category: review cost
  Why: 381 paid re-reviews ran all five lenses for USD 322.82. This is per-lens retirement, which differs from the open delta re-review (T-8420), which works per diff.
  Done when: on a replay of 100 reviewed tasks, re-review spend per round falls and no finding that a later FIX confirmed is missed.

- **Merge blocked and deferred open work into one parked state with a wake condition** — CLEAN — value 3 — effort S — risk low — category: backlog
  Why: the open-work list mixes blocked, deferred and "Later from T-0760" buckets, and several entries lack a wake condition (T-0325 needs a package, T-0335 waits on CLI support). Assumption: one state with a wake field covers all of them.
  Done when: `fm next` shows only parked items that have a wake condition, and no open item is bare "deferred".

- **Retire the speed gate on child processes and read timings from the lane's own timing record** — CLEAN — value 3 — effort S — risk med — category: close gates
  Why: the speed gate refused accepts for 212 h. Assumption: it duplicates timing data the lane already records.
  Done when: on 50 replayed accepts, the timing record gives the same verdict as the speed gate, or the gate is deleted with the mismatches recorded.

- **Reject a new steer whose check already exists, at `fm decide --check` time** — CLEAN — value 3 — effort S — risk low — category: standing rules
  Why: the steer record holds 69 entries, many restating one rule, and each keeps its own check. A duplicate check adds maintenance and no coverage.
  Done when: `fm decide --check` rejects a second check with the same predicate, and `fm doctor` reports zero duplicate checks.

- **Drop the plan gate and let the first lane's diff serve as the plan** — FEATURE — value 3 — effort S — risk high — category: planning — wild
  Why: plan_gate_refused fired 303 times and "isn't planned enough" 84 times, which suggests the gate costs more than it prevents. Assumption: first-pass rate doesn't depend on the plan gate. This is unverified.
  Done when: a 30-task A/B shows first-pass rate no lower than the 34.6% baseline; otherwise the gate returns, with the result recorded.

- **Expire inbox asks unread for 14 days into a closed receipt** — CLEAN — value 2 — effort S — risk low — category: inbox — wild
  Why: the open-work and inbox lists keep growing (T-0034 through T-0793 are still open), and stale asks are read as live work. Assumption: unread means unwanted.
  Done when: after 14 days, an unread ask closes with a receipt that names the date and reason, and `fm next` no longer shows it.

Next question: Which of the 13 close, gate and review refusals in the ledger would still fire if the lane had been merged earlier, and does its refusal text show the rule that would have prevented it?
Next question: For each gate, how often does a refusal lead to a change in the diff, rather than a retry with the same diff? Those gates are the ones to order first or delete.
