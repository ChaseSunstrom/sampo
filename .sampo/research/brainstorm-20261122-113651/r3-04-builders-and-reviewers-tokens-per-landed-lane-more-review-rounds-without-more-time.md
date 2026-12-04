# Brainstorm — lens: builders and reviewers: tokens per landed lane, more review rounds without more time

- **Distill Claude findings into local reviewer rules** — PERFORMANCE — value 5 — effort M — risk low — category: review learning
  Why: security fixes needed 2-4 rounds and recurring review findings keep burning Claude tokens; assumption: many findings are repeatable classes.
  Done when: replaying the last 20 security lanes shows distilled local rules catch at least 50% of previously Claude-caught findings with zero added Claude tokens.

- **Give builders a self-review contract reviewers must dispute** — FEATURE — value 5 — effort M — risk low — category: builder self-review
  Why: builders return, reviewers find issues, then fix rounds begin; assumption: review rounds and the five accept audits are the lead’s heaviest context re-reads.
  Done when: builder self-review matches at least 50% of round-1 reviewer findings in 10 replay lanes, and matched findings are excluded from the reviewer prompt.

- **Gate Claude review on calibrated local confidence** — PERFORMANCE — value 5 — effort M — risk med — category: confidence gating
  Why: free local models can run extra cheap rounds; assumption: calibrated no-find confidence can safely replace some Claude passes without quality loss.
  Done when: on a held-out lane set, no-find confidence above threshold skips Claude with false-accept rate below the current Claude-only baseline.

- **Run security review as a parallel verdict lane** — SECURITY — value 5 — effort M — risk med — category: security review
  Why: security fixes needed 2-4 rounds; a parallel security verdict avoids a sequential round.
  Done when: security-clean lanes finish security and functional verdicts inside the same gate window without an extra sequential security round.

- **Run post-land review rounds as paid-down debt** — FEATURE — value 5 — effort L — risk med — category: review debt
  Why: wild: user wants more review rounds without more time; lanes wait for gates and land restarts drop work, so land after the minimum safe gate and pay extra review on trunk.
  Done when: a lane lands after the minimum safe gate while a second review starts on trunk; if it finds a bug, auto-revert or hotfix completes without a hand close.

- **Shrink reviewer context with module trust decay** — PERFORMANCE — value 4 — effort M — risk low — category: module trust
  Why: 11+ lanes parked on conflicts in a few giant shared modules; repeated lanes in the same module pay duplicate reviewer context.
  Done when: the second lane touching a module with no new hotfile or security risk receives a reviewer prompt at least 30% smaller than the first lane’s prompt.

- **Feed reviewers AST-diff summaries instead of raw files** — PERFORMANCE — value 4 — effort M — risk med — category: AST diff
  Why: cli.py is over 12k lines and review re-reads large modules; raw files waste tokens on unchanged boilerplate.
  Done when: for a 100-line diff in a 12k-line module, AST-summary reviewer prompt tokens are at least 40% lower than raw-file diff tokens on 10 replay lanes.

- **Generate a local-model question set before model review** — FEATURE — value 4 — effort M — risk med — category: question review
  Why: wild: local models are free and unlimited; asking targeted questions can replace broad model re-reads.
  Done when: a local-model question set covers at least 70% of actual round-1 findings on 10 replay lanes, and builder answers stay under 300 tokens.

- **Predict builder fix diffs and cache the next review** — PERFORMANCE — value 4 — effort L — risk high — category: predicted review
  Why: wild: fix rounds follow predictable patterns from findings and module history; a predicted patch can make the next review mostly cached.
  Done when: in 10 replay fix rounds, predicted fix patches match actual patches in at least 50% of cases, and mismatched reviews use only the delta.

- **Require builders to emit minimal patch output** — PERFORMANCE — value 4 — effort S — risk low — category: patch tokens
  Why: token usage is a target and builders may rewrite large files; minimal patch output directly cuts builder and reviewer tokens.
  Done when: builder output tokens per changed line are at least 50% lower than a full-file edit baseline on 10 replay lanes.

- **Retire low-yield review lenses automatically** — CLEAN — value 4 — effort S — risk low — category: lens ledger
  Why: five audit texts per accept and repeated review lenses imply some ceremony has low yield; assumption: a ledger can measure it.
  Done when: a review lens with fewer than 1 landed finding per 50 replayed lanes is disabled by default and its ledger appears in `sampo doctor`.

- **Cap each review finding with a token envelope** — CLEAN — value 3 — effort M — risk low — category: finding budget
  Why: fix rounds can spiral; per-finding envelopes bound rework tokens.
  Done when: no single review finding exceeds its declared token envelope, and lane model tokens are bounded by the sum of accepted-finding envelopes.

Next question: What first-try builder rate should count as “one-shot” (e.g., 80% zero-fix-round), and which task kinds currently miss it most?
Next question: Which review findings actually block land versus advisory, so expensive rounds can be spent only on blocking doubts?
