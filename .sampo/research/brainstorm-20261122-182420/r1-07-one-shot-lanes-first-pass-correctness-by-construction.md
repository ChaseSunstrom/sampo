# Brainstorm — lens: one-shot lanes (first-pass correctness by construction)

- **Prove every criterion red on base before a builder launches** — FEATURE — value 5 — effort S — risk low — category: intent contract
  Why: Replaces "builder discovers a vacuous or wrong `:: verify`" and much of the intent lens. Pack shows 1.64 review rounds and fix rounds the lead relays; assumption: many are intent or verification misses. Each `verify` runs on the base worktree and must fail (or name why it can't). The brief carries the red receipt, and the builder's job becomes "turn these red lines green". Target: intent-lens findings → near 0.
  Done when: a task whose verify passes on base is refused at `lane brief`, and a 7-day cohort shows intent-lens MEDIUM+ findings per lane down at least 60%.

- **Decompose plans to the 8k-char brief ceiling** — FEATURE — value 5 — effort M — risk med — category: planning
  Why: Briefs ≤8k land first time 93% vs 48% above 16k. Replaces one monolithic lane per task with a lane DAG where each node's brief is capped at 8k chars, with leases declared per node. Beats today by moving the 16k-brief population from 48% to about 90%.
  Done when: a lane brief over 8k chars cannot be launched, and the over-16k share of launched lanes is 0 with first-pass rate ≥88% over 100 lanes.

- **Replay recorded hook traffic as a differential oracle** — PERFORMANCE — value 5 — effort M — risk med — category: verification
  Why: Hooks fire on every tool call and the call logs are JSONL, so real inputs exist. Replaces the minutes-long self-gate hook bench and most edge/operator lens reading for hook/guard/lib diffs. Run old vs new code over the last N recorded invocations; any output diff must be explained by the lane's criteria or it blocks. This also gives security changes a free round-1 regression check on real command forms.
  Done when: a seeded guard regression (a previously denied credential path form now allowed) is caught pre-review in under 60 s on 10k replayed calls.

- **Probe the brief with a cold comprehension read before building** — FEATURE — value 4 — effort S — risk low — category: ambiguity
  Why: Builders burn 778k tokens (assumption: some of it wrongly guessing intent). A cheap cold model sees only the brief and emits the predicted file set, test list and open questions (about 20k tokens). Divergence from scope or criteria means the brief is rewritten, not built. Replaces mid-build guessing and the fix round it causes.
  Done when: briefs with probe divergence show a measurably higher fix-round rate than those without (the probe predicts), and flagged briefs are rewritten before launch.

- **Race two cheap builders and take the first all-green** — FEATURE — value 4 — effort M — risk med — category: execution
  Why: Replaces the sequential build → review → relayed fix round with parallel attempts on free LAN or Haiku capacity, against the red receipts. Where the two diffs behave differently on any shared test, flag the brief as ambiguous instead of landing. Assumption: LAN models can clear the acceptance bar on simple lanes.
  Done when: on a 50-lane sample, race first-pass rate beats single-builder rate and Claude tokens per lane fall at least 40%.

- **Give builders an oracle line instead of the lead** — FEATURE — value 4 — effort M — risk low — category: lead turns
  Why: Lead turns are mostly relaying and re-planning. Builders get `sampo ask-oracle "<q>"` answered by a cold cheap model holding the steer ledger, the repo index and the brief, with the answer logged on the lane. Replaces SendMessage round trips and guess-and-fix.
  Done when: builder-originated lead turns per lane drop to 0 on a 30-lane cohort with no rise in review rounds.

- **Run the diff lenses on the plan as round 0** — FEATURE — value 4 — effort M — risk med — category: review
  Why: Replaces a diff-stage fix round with a cheaper plan-stage objection. The Approach and criteria are a few KB, and adversary/edge/security lenses on them cost roughly 10× less than on a diff. Today's rival read only fires at <80% choice or one-way steps.
  Done when: security-lens MEDIUM+ findings at diff review fall at least 50% on lanes that passed round 0.

- **Gate builder tests by mutation-kill** — FEATURE — value 3 — effort M — risk low — category: test quality
  Why: Replaces the edge/adversary lens's job of noticing weak tests. Generate small mutants of the diff (flip a condition, drop a branch); the builder's tests must kill at least X%. CPU cost is bounded by running only touched-function tests.
  Done when: a lane with a vacuous test is bounced pre-review, with mutant-run CPU under 10 CPU-s per lane.

- **Generate every child prompt, parser and closing line from one schema** — FIX — value 3 — effort S — risk low — category: reliability
  Why: Two prompts demanded contradictory output formats and lost every pilot verdict for hours (T-6028, T-6011). Replaces hand-written prompt text with a compiler that emits the prompt, parser and closing from one typed spec, plus a CI round-trip over golden replies.
  Done when: a unit test fails if any prompt's demanded format isn't accepted by its parser.

- **Share a frozen lane-kind prefix image across builders** — PERFORMANCE — value 3 — effort M — risk low — category: tokens
  Why: Builders are 778k tokens per lane, flat after dozens of cost fixes (assumption: mostly re-read context). Replaces per-lane assembled context with a byte-identical per-task-kind prefix (conventions, lessons, top cards) so the cache hits.
  Done when: builder cache-read share rises over 90% and tokens per lane fall at least 30%.

- **Commit the report before the code (wild)** — FEATURE — value 4 — effort M — risk med — category: close gates
  Why: ~49 lanes wait for hand closes over missing audit lines or docs-impact wording. The builder files CHANGELOG/TITLE/LESSON/docs-impact as a commitment, so the close gate passes from minute zero. A cheap model then checks the finished diff against the commitment.
  Done when: hand closes for gate-wording reasons drop to 0 over 7 days.

- **Quorum of blind test authors (wild)** — FEATURE — value 3 — effort M — risk med — category: ambiguity
  Why: Three cheap models each write the acceptance test from the user's raw words only. Where they disagree on any input, that is the real ambiguity, and it is resolved from steer memory before any build.
  Done when: disagreement predicts later fix rounds with precision above 60% on 40 lanes.

- **Seed bugs to calibrate reviewers (wild)** — FEATURE — value 3 — effort M — risk low — category: review cost
  Why: Reviewers cost 293k tokens per lane, and there's no measure of which lenses catch real defects. Plant a mutant in a copy of 1 in 10 diffs; a lens that misses it loses its slot and a lens that catches it cheaply is promoted.
  Done when: each lens has a measured recall number on the Board, and the lowest-recall lens is dropped without raising escaped defects.

Next question: Of the 1.64 review rounds per lane, what share of findings were intent misses vs weak tests vs gate wording? That decides which of these first.
Next question: Which task kinds have a stored acceptance bar against which a local builder race can be trusted?
