# Brainstorm — lens: builders and reviewers: tokens per landed lane, more review rounds without more time

- **Run a "shadow reviewer" that pre-writes the fix patch from a frozen trunk snapshot** (wild) — FEATURE — value 5 — effort M — risk med — category: review/one-shot
  Why: Evidence shows builders return, reviewer finds issues, fix round, second review; security fixes need 2-4 rounds. If a shadow reviewer (local model or Claude) runs *in parallel* with the primary reviewer on the same diff, it can pre-draft a patch for each finding. The primary reviewer then arbitrates, and the builder receives *one* merged patch proposal instead of a list of findings. This collapses 2-4 rounds into 1.
  Done when: A lane with 3+ review findings lands in ≤2 builder-fix cycles, with the shadow reviewer’s patch covering ≥70% of the findings.

- **Gate review on a "delta diff" against the last accepted state, not the full lane** — FEATURE — value 5 — effort S — risk low — category: review/tokens
  Why: Evidence: "second review" and "recheck and redo" are the dominant cost. If the reviewer’s context is scoped to the *delta* between the builder’s last submit and the previous accepted snapshot (plus the dependency closure), token usage drops by 60-80%. The reviewer only sees what changed since the last round, not the entire lane.
  Done when: Reviewer token usage per round is ≤50% of the current full-diff baseline, measured over 10 lanes.

- **Compile recurring review findings into executable "constraint cards" injected into the builder brief** — FEATURE — value 4 — effort M — risk low — category: review/one-shot
  Why: Evidence: "recurring review findings" and "rework-tokens" are key costs. If the top 10 most frequent review findings (e.g., "missing confidence wording," "Undo lines absent") are compiled into deterministic constraint cards, they are injected into the builder’s brief *before* the builder writes code. The builder self-corrects; the reviewer rarely finds these issues. This is "shift-left" for review.
  Done when: The top 10 review finding classes drop by ≥50% in frequency after 3 weeks of constraint-card injection.

- **Duel local-model reviewers and let Claude arbitrate only disagreement** (wild) — FEATURE — value 5 — effort M — risk med — category: review/cost
  Why: Evidence: "59% of the weekly limit used, projected 199% by Wednesday." Local models (Qwen 27B/35B) are free and unlimited. Run two local-model reviewers in parallel; if they agree, their verdict is final. If they disagree, escalate to Claude for arbitration. This routes ~70% of reviews to free local models, saving tokens and reducing latency.
  Done when: ≥70% of review rounds are resolved by local-model consensus, and the average token cost per review round drops by ≥60% compared to the current Claude-only baseline.

- **Emit a "reviewer shadow self-audit" before sending to human review** — FEATURE — value 3 — effort S — risk low — category: review/one-shot
  Why: Evidence: "reports with a typo in a close field (WWHY-NOT-CAUGHT) fall to a hand close." A lightweight local-model check (or deterministic lint) of the reviewer’s *own output* (patch proposal, verdict, close fields) catches typos, missing fields, and malformed patches before they reach the builder or land. This prevents "rework" due to reviewer errors.
  Done when: ≥95% of reviewer outputs pass the self-audit lint, and the frequency of "hand close" due to reviewer typos drops to zero.

- **Pre-warm the next reviewer with a "cold-start pack" mined from the last 5 accepted lanes** (wild) — FEATURE — value 4 — effort M — risk low — category: review/speed
  Why: Evidence: "Lane pilot starts only at land end" and "5 lanes parked at 09:23 train start wait for the land to finish." If the next reviewer is pre-warmed with a compact context pack (top 5 recent accepted diffs, common patterns, constraint cards) while the current lane is still in review, the next reviewer starts instantly when the current one finishes. This reduces idle time and parallelizes review.
  Done when: The time from "lane submit" to "first review finding" drops by ≥30% compared to the current baseline.

- **Make the reviewer’s verdict a typed event, not prose, with a mandatory "confidence" field** — FEATURE — value 4 — effort S — risk low — category: review/one-shot
  Why: Evidence: "plan-gate retries (3-4 refused rounds per M plan: missing confidence wording)." If the reviewer’s verdict is a structured JSON object (e.g., `{verdict: "pass", confidence: 0.9, findings: [...]}`), it can be validated deterministically before reaching the gate. Missing or malformed fields are rejected instantly with a one-line fix instruction, not a full review round.
  Done when: Plan-gate retries due to missing/malformed fields drop to zero over 3 weeks.

- **Run "deterministic pre-review reds" before any model review** — FEATURE — value 4 — effort S — risk low — category: review/speed
  Why: Evidence: "deterministic pre-review reds" and "shape tests" are key failure modes. If a lightweight, fast, deterministic check (lint, shape tests, cap checks) runs *before* the model reviewer is invoked, it catches obvious issues (syntax errors, cap violations, missing fields) without spending tokens. The model reviewer only runs if the deterministic checks pass.
  Done when: ≥50% of review rounds are skipped entirely because deterministic checks caught the issue, and the average token cost per *completed* review round drops by ≥20%.

- **Give every lane an isolated test sandbox by default** — FEATURE — value 5 — effort M — risk med — category: review/reliability
  Why: Evidence: "Flake parks: one flaky class (two checkouts sharing one cargo target dir, stale binary by mtime) parked 16 lanes." If every lane has an isolated, hermetic test sandbox (separate cargo target, separate node_modules, etc.), flakes caused by shared state are eliminated. This reduces "rework" due to flaky tests and makes review more reliable.
  Done when: The frequency of flake-caused rework drops by ≥80% over 3 weeks, and the average time to "green" on a lane drops by ≥20%.

- **Let reviewers emit minimal patch proposals, not only findings** — FEATURE — value 4 — effort S — risk low — category: review/one-shot
  Why: Evidence: "fix round, second review" is the dominant cost. If the reviewer’s verdict includes a *patch proposal* for each finding (not just a description), the builder can apply it directly without re-reading the diff or re-implementing the fix. This reduces the "rework" cycle and makes the builder’s job easier.
  Done when: ≥70% of review findings include a valid patch proposal, and the average time to "fix" a finding drops by ≥40%.

- **Inject top known fix-round failures into every builder brief** — FEATURE — value 3 — effort S — risk low — category: review/one-shot
  Why: Evidence: "recurring review findings" and "rework-tokens." If the top 5 most frequent fix-round failures (e.g., "forgot to update the index," "missing test") are injected into the builder’s brief as a "watch out for these" list, the builder self-corrects. This is a lightweight form of "constraint cards" focused on the builder, not the reviewer.
  Done when: The frequency of the top 5 fix-round failure classes drops by ≥30% over 3 weeks.

- **Run a "reviewer shadow" on a frozen trunk snapshot to pre-compute the merge conflict** (wild) — FEATURE — value 4 — effort M — risk med — category: review/speed
  Why: Evidence: "Conflict parks: 11+ lanes parked on conflicts in a few giant shared modules." If a shadow reviewer (local model) pre-computes the merge conflict against the *current* trunk (not the frozen snapshot) while the lane is in review, it can flag potential conflicts early. The builder can then adjust the diff to avoid the conflict, reducing "parked" lanes.
  Done when: The frequency of conflict-caused lane parks drops by ≥50% over 3 weeks, and the average time to "resolve" a conflict drops by ≥30%.

- **Track "rework-tokens" as a first-class metric, not just total tokens** — FEATURE — value 4 — effort S — risk low — category: review/cost
  Why: Evidence: "rework-tokens, not just total tokens" is already an idea, but it’s thin. If "rework-tokens" (tokens spent on fix rounds, not first-pass) is tracked and metered per lane, the team can see which lanes are "rework-heavy" and target them. This is a measurement improvement, not a feature.
  Done when: "Rework-tokens" are reported per lane on the Board, and the average rework-token ratio (rework-tokens / total-tokens) drops by ≥20% over 3 weeks.

- **Validate close fields deterministically before submission** — FEATURE — value 3 — effort S — risk low — category: review/one-shot
  Why: Evidence: "reports with a typo in a close field (WWHY-NOT-CAUGHT) fall to a hand close." If close fields are validated by a deterministic lint (e.g., regex for valid task IDs, required fields present) before the lane is submitted for close, typos are caught instantly. This prevents "hand close" and reduces "rework."
  Done when: ≥95% of close fields pass the deterministic lint, and the frequency of "hand close" due to field typos drops to zero.

- **Run a "reviewer duel" where two local models compete to find the most critical flaw** (wild) — FEATURE — value 3 — effort M — risk med — category: review/cost
  Why: Evidence: "local models are free and unlimited." If two local models review the same diff in parallel, and the one that finds the most critical flaw (by a deterministic scoring function) wins, the other’s findings are discarded. This is a "best-of-2" review, which is more robust than a single reviewer and still cheap.
  Done when: ≥60% of critical flaws are caught by the local-model duel, and the average token cost per review round drops by ≥40% compared to the current Claude-only baseline.
