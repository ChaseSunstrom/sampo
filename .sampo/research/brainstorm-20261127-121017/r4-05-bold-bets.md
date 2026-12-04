# Brainstorm — lens: bold bets

- **Fork a decision, not just a lane** — FEATURE — value 4 — effort L — risk med — category: decision branching
  Why: rewind exists for lanes, but the lead's early choices (plan splits, ceremony, which reading to build) can't be replayed, and each of the 53 unlanded returns rests on one of them. Assumption: decisions are logged well enough to re-run downstream. wild
  Done when: `sampo fork <decision-id>` re-runs the later plan on a shadow copy and prints verdict differences against the original.

- **Pre-mortem every brief before a builder starts** — FEATURE — value 4 — effort M — risk low — category: planning
  Why: 52 lanes needed hand closes and 26 refused closes were never retried. A tool-less cold model writes the most likely failure for each brief, and the brief must answer it before launch.
  Done when: a fixture of 10 past stalled lanes gets pre-mortems that name the real blocker in at least 6.

- **Spike-and-kill the backlog overnight** — FEATURE — value 3 — effort L — risk med — category: planning
  Why: idle local models sit unused while queued items wait for builders. Each item gets a throwaway prototype on a scratch branch, and the result is a cost-to-land estimate. Assumption: local models can prototype small items. wild
  Done when: each queued task carries an estimate, and the actual cost of its landed lane falls within 20% of it on a test set.

- **Sign every receipt with a hardware-bound key** — SECURITY — value 3 — effort M — risk med — category: trust
  Why: landing receipts and close fields are plain text, so a receipt can be edited after the fact with no trace. Assumption: the user has a hardware key or a TPM.
  Done when: `sampo verify <receipt>` passes a genuine receipt offline and rejects a receipt with one byte changed.

- **Prove egress stays inside the allowlist** — SECURITY — value 4 — effort M — risk low — category: privacy
  Why: the rule that benchmarks use local models only is enforced by policy and not by the network. The privacy area is also thin in the pack.
  Done when: a run under a network namespace publishes an egress log showing zero connections outside the allowlist, and a planted disallowed call fails the run.

- **Keep an intent file and fail on drift** — FEATURE — value 4 — effort M — risk med — category: intent
  Why: steers are stored as prose and reread, so they drift from the code they govern. Assumption: intent clauses can be linked to tests or code paths.
  Done when: editing a clause in `intent.md` without a matching code or test change fails a check that names the stale clause.

- **Run a stranger's install in a clean container** — FEATURE — value 3 — effort M — risk low — category: docs
  Why: the pack lists docs as thin, and the quick start is only ever run by the maintainer. A cold agent with no repo context follows the README on a fresh image.
  Done when: each failed step becomes a discovered task with the exact command and its output.

- **Edit the plan as a document** — FEATURE — value 4 — effort L — risk med — category: interface
  Why: the user has to ask the lead for every queue change. Sampo should accept direct edits to the plan file and show the resulting queue changes before applying them. Assumption: the user reads and edits plain text.
  Done when: deleting one line in the plan file cancels only that queued item, and only after a preview is confirmed.

- **Give each agent a passport of its record** — FEATURE — value 2 — effort M — risk low — category: agents
  Why: routing picks by model and role, but not by which agent has failed on this kind of task recently. Assumption: outcome history is recorded per agent.
  Done when: after a recorded failure streak, the same task kind routes to a different agent in a test.

- **Land a cross-repo change as one linked pair** — FEATURE — value 3 — effort L — risk high — category: landing
  Why: a change that spans two repos can land one half and leave the other red. Assumption: the user has repos that depend on each other.
  Done when: forcing a failure on the second repo leaves both halves held, and neither lands alone.

- **Cost-check every landed lane against a native baseline** — PERFORMANCE — value 4 — effort M — risk low — category: cost
  Why: the standing rule is about one tenth of native cost, but it's only checked by hand. Every task should report its own tokens against a measured native run.
  Done when: a lane whose cost exceeds its baseline fails the train with the cost line shown.

Next question: Which decisions does the lead log today, and does each record the inputs needed to re-run it?
Next question: How often do two repos change together in the user's own history, and would a cross-repo landing ever have been wanted?
