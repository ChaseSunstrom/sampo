# Brainstorm — lens: user value

- **Show a provisional answer now, then the verdict as a diff** — FEATURE — value 4 — effort M — risk med — category: latency feel
  Why: assumption: the user pays for exhaustive thinking in waiting time. The ask is to avoid stopping at the first plausible answer, but the user still wants something to react to while the deeper pass runs.
  Done when: for an M task, a sealed first-instinct plan appears within seconds. The deep pass then ends with "confirmed" or a one-line diff of what changed and why, and the exam logs the flip rate.

- **Keep the runner-up approach warm as a parked lane** — FEATURE — value 4 — effort M — risk low — category: unattended decisions
  Why: the steers say never to interrupt the user mid-run, so unattended calls can't ask. A wrong pick then costs a full redo. Existing parts: `fm lane race/pick`.
  Done when: after an unattended L task picks approach A, a spiked lane for approach B exists for 24h, and one command swaps to it and reports the delta.

- **Speak only on a changed mind** — CLEAN — value 4 — effort S — risk low — category: close legibility
  Why: the user's rule is that an S task must not pay an L task's cost, and ritual lists that all read alike are a known failure. The close receipt should be quiet when the deeper pass only confirmed the plan.
  Done when: a close prints the considered-alternatives block only if the plan changed, a kill probe surprised, or the user asks. Otherwise it prints one glyph, and a test asserts both paths.

- **Learn the user's reading preferences from past disambiguations** — FEATURE — value 4 — effort M — risk med — category: ask less
  Why: the user keeps re-stating intent (the "asked:" history is full of re-asks). Every divergent-readings question they answered once is a labelled pair that is never reused.
  Done when: a stored (phrase class, chosen reading) ledger pre-resolves a repeat ambiguity with a visible "you chose X last time" line. The user can veto it, and the exam's ambiguous kind shows fewer questions at equal accuracy.

- **Preview the readings at capture, with a default that stands** — FEATURE — value 3 — effort S — risk low — category: intake
  Why: assumption: wrong readings are cheapest to fix before a brief is filed. `sampo think --draft "<ask>"` lists 2–3 readings with consequences and marks one as the default.
  Done when: filing a brief whose readings differ in blast radius prints a two-line fork card. Silence for the configured window means the default stands, and the choice is recorded in the brief.

- **Run probes for vague complaints before asking what they meant** — FEATURE — value 4 — effort M — risk med — category: vague asks
  Why: the user's asks are often feelings ("lean context where the tokens go", "never learns a skill that landed late"). An exhaustive pass should expand each reading and test it.
  Done when: for "X feels slow/heavy/off", Sampo lists readings, runs one cheap measurement per reading, and reports which reading the data supports and which it refuted, before proposing work.

- **Add `sampo rethink <task|decision>` as a user-triggered escalation** — FEATURE — value 3 — effort S — risk low — category: user control
  Why: assumption: the user senses "that was too quick" before any metric does. It re-runs only that decision one tier deeper, on a different model, and prints the delta.
  Done when: the verb returns "same answer" or a changed plan with its cause, and the extra spend is booked to the task.

- **Allocate a weekly depth budget by regret across the queue** — FEATURE — value 3 — effort M — risk med — category: cost
  Why: the 12-billion-token cache-read bill shows depth spend matters. Today depth is scaled per task, not across tasks.
  Done when: a weekly pool is split in proportion to estimated regret (blast radius × reversibility), and `sampo scorecard` shows the pool, the spend per tier, and whether the top-regret tasks got their share.

- **Pin the thinking depth per area in the user's words** — FEATURE — value 3 — effort S — risk low — category: dial
  Why: the standing-rule pipeline already turns steers into checks. "Never overthink docs" or "always think hard in the Ward" should become the same kind of rule.
  Done when: such a phrase is stored as an area-keyed override, applied to the next task in that area, and shown in the receipt's reason line.

- **Offer think-only tasks that deliver a decision memo by morning** — FEATURE — value 4 — effort M — risk low — category: thinking as product
  Why: assumption: many of the user's open items (T-0788 to T-0799 "Later from…") are decisions, not code. The deliverable is a one-page map of readings, approaches with kill probes, and a recommendation, with no edits.
  Done when: a task of kind THINK ends with a memo file, no diff, and a done-when checked by a cold read.

- **Wild: Make the decision fan steerable on the Board** — FEATURE — value 4 — effort L — risk med — category: web UI
  Why: wild. Branches grow and dim as they are pruned. Tapping one says "dead because X" or "look here", and the user's domain knowledge becomes a cheap prune that the search honours.
  Done when: a live task shows its tree, a user veto is recorded as the kill reason, and the search does not revisit the branch.

- **Wild: Highlight ambiguity inside the user's own sentence** — FEATURE — value 3 — effort M — risk low — category: intake delight
  Why: wild. In the brief view, each ambiguous phrase underlines itself, and hovering shows the readings in the user's own words with the default marked.
  Done when: a seeded ambiguous brief shows the underline and readings, and picking one writes the clause into the brief.

- **Wild: Run a plain-words explainer check on the chosen plan** — FEATURE — value 3 — effort S — risk low — category: clarity
  Why: wild. A tool-less child must restate the plan and the reason for its rejected alternatives in three sentences to a newcomer. A muddled restatement is a cheap signal that the plan itself is muddled.
  Done when: the restatement's mismatch with the plan is flagged for L tasks only, and the exam shows it catches a seeded vague plan.

Next question: Which of these ideas does the exam's current scoring fail to reward, since it measures readings against an answer key and not the waiting time, questions asked, or the user's overrides?
Next question: How much of the thinking spend is paid for tasks whose plan never changed, and is that measured per tier today?
