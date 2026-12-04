# Brainstorm — lens: builders and reviewers: tokens per landed lane, more review rounds without more time

- **Require a machine-checkable readiness receipt before any review** — FEATURE — value 5 — effort M — risk low — category: builder hygiene
  Why: Evidence: reports with a typo in a close field fall to a hand close; plan-gate retries miss confidence wording and Undo lines; review rounds re-discover mechanical defects. A local pre-review receipt can carry close-field schema, verify-command exit, conflict-marker scan, and changed-file shape results.
  Done when: zero review rounds in a 30-day sample are caused by a defect that the receipt could have caught.

- **Scope reviewer context to the changed dependency closure** — PERFORMANCE — value 5 — effort M — risk med — category: review tokens
  Why: Evidence: cli.py is over 12k lines and several hot modules park lanes; per-lane cost is the target. AST/tree-sitter can send changed hunks, touched symbols, related tests, and a 500-token repo map instead of whole files.
  Done when: median reviewer input tokens per landed lane fall by at least 50% in a 50-lane replay with unchanged acceptance rate.

- **Turn the second review into a delta review over a fix ledger** — FEATURE — value 5 — effort M — risk low — category: review convergence
  Why: Evidence: builders return, reviewer finds issues, fix round, second review; security fixes need 2-4 rounds. A typed ledger of open/closed findings means the second prompt sees only new lines, prior finding hashes, and changed tests.
  Done when: security-fix lanes average no more than 2 review rounds and no already-closed finding reappears by hash in a 30-day sample.

- **Run deterministic pre-review reds before any model review** — FIX — value 5 — effort S — risk low — category: breakage prevention
  Why: Evidence: a WIP merge committed conflict markers into cli.py, turning 77 test classes red; shape tests for hook modules are found hours later; close-field typos need hand close. A submit gate can catch syntax, conflict markers, close schema, and changed-file shape reds for free.
  Done when: no lane enters model review with a syntax error, conflict marker, close-field typo, or changed-module shape red in a 30-day sample.

- **Publish a per-lane token receipt for builder, review, and land** — FEATURE — value 5 — effort S — risk low — category: cost observability
  Why: Evidence: the target is a tenth of plain Claude Code, yet the weekly limit is 59% used and projected 199%; current metrics do not isolate builder tokens, review-round tokens, and land tokens per landed lane.
  Done when: `sampo doctor` reports p50 and p95 tokens per landed lane by stage for the last 100 lanes and flags any lane over its budget.

- **Let reviewers emit minimal patch proposals, not only findings** — FEATURE — value 5 — effort M — risk med — category: review velocity
  Why: Evidence: review rounds force the builder to interpret prose and redo work; security fixes take 2-4 rounds. A structured reviewer patch for mechanical fixes can be applied locally and re-checked without another full review.
  Done when: at least half of mechanical findings in a 50-lane sample are resolved with zero additional reviewer round.

- **Race review rounds against a frozen trunk snapshot** — PERFORMANCE — value 4 — effort M — risk med — category: parallel review
  Why: Evidence: lanes parked at train start wait for land 30-60 min, and review rounds serialize behind gates. Freezing the trunk snapshot at submit lets multiple review rounds run concurrently; only trunk drift touches re-verification.
  Done when: median builder-return-to-first-verdict time drops by 50% while acceptance rate is unchanged in a 30-day sample.

- **Inject top known fix-round failures into every builder brief** — FEATURE — value 4 — effort S — risk low — category: one-shot
  Why: Evidence: plan-gate retries repeatedly miss confidence wording, Undo lines, and rival reads; review rounds rediscover the same security and close-field defects. A mined list of recent fix-round failures becomes a required self-check in the builder prompt.
  Done when: repeat findings for the same failure class in a 30-day window drop by at least 70%.

- **Build a one-shot landing oracle before builder submit** — FEATURE — value 5 — effort L — risk high — category: speculative review
  Why: wild assumption: a headless oracle can run the pre-review reds, a local-model review, a merge simulation, and a land gate on a draft diff, returning every blocking finding in one call. Evidence: 2-4 review rounds, land restarts, conflict parks, and hours of recovery.
  Done when: a 50-lane replay shows the oracle finds at least 60% of final blocking findings before submit and total review rounds per landed lane fall by half.

- **Duel local-model reviewers and let Claude arbitrate only disagreement** — FEATURE — value 4 — effort M — risk med — category: model economics
  Why: wild: JARVIS local models are free and unlimited, while Claude is the cost bottleneck. Security and style reviews can run in parallel on local models; Claude is called only when verdicts conflict or when a policy says risk is high.
  Done when: on 30 security-sensitive lanes, local duel finds all mechanical findings and Claude review tokens per lane fall by at least 70% with unchanged acceptance rate.

- **Compile recurring review findings into executable builder constraints** — FEATURE — value 5 — effort M — risk low — category: self-improvement
  Why: wild: the review loop can write its own guards. Evidence: missing confidence wording, Undo lines, rival reads, close-field typos, and repeated security findings are all checkable before merge.
  Done when: no reviewer round is needed for a finding that already exists as an executable constraint, and the constraint suite grows from zero to at least 20 in 30 days.

- **Require builders to ship a counterexample test for risky changes** — FEATURE — value 4 — effort M — risk med — category: one-shot
  Why: wild assumption: many review rounds are caused by subtle behavior regressions that the builder did not test. If the builder must add or update a failing-first test for high-risk diffs, reviewers can rely on evidence instead of re-deriving the risk.
  Done when: high-risk lanes have a counterexample test in 95% of cases and post-merge regressions for those lanes drop by at least 50% over 30 days.

Next question: What is the hard per-lane token ceiling, covering builder plus review plus land, that the user will accept as “a tenth” for a landed lane?
Next question: Which review-round chore—reading the diff, re-reading the brief, re-running tests, or writing audit prose—consumes the largest share of reviewer tokens on a 50-lane sample?
