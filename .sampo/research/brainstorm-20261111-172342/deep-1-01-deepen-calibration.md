# Brainstorm — lens: deepen: calibration

- **Calibrate difficulty with item response models across arms** — FEATURE — value 5 — effort M — risk med — category: calibration
  Why: twelve scenarios and coarse scores cannot show Fable-alone 40-60 or harness gain; estimate per-scenario difficulty and arm ability from pass rates, then split, drop, or mutate items that fail to separate arms.
  Done when: a report gives per-scenario difficulty, Fable-alone mean 40-60, and arm scores with confidence intervals.

- **Make instrument necessity a scored invariant** — FEATURE — value 5 — effort M — risk med — category: calibration
  Why: user wants skills/cards/calls forced by difficulty, not prompt order; nothing today logs or grades their use. Compare runs with and without the named instrument and require a measurable score drop plus logged use.
  Done when: every named-instrument item has a necessity index, and ignoring the instrument scores below reference.

- **Version a paid drift guard for held-out families** — FEATURE — value 5 — effort S — risk low — category: calibration
  Why: Fable is near the ceiling now; paid arms cost about $0.50 per small scenario, so keep a fixed held-out subset per family to detect saturation and drift cheaply.
  Done when: weekly paid runs put Fable-alone in 40-60 and alert after three runs move more than 10 points.

- **Auto-mutate scenarios until construction invariants hold** — FEATURE — value 4 — effort M — risk med — category: calibration
  Why: valid-by-construction is required: start fails hidden checks, reference passes, empty scores zero, and no over-rejection. Fixed templates are too easy to tune.
  Done when: 100 percent of generated items pass those checks, and mutations that remove instrument necessity are rejected.

- **Calibrate the grader by mutation and differential tests** — SECURITY — value 5 — effort M — risk med — category: calibration
  Why: offline grading must be objective; a grader bug can reward cheating. Test reference, empty, oracle, and alternative correct fixes, then mutate the grader to catch false signals.
  Done when: mutation testing finds no false pass for empty or broken states and no false fail for reference or two correct fixes.

- **Rotate learnability canaries and holdout sets** — FEATURE — value 4 — effort S — risk low — category: calibration
  Why: scenarios must not be learnable; current fixed languages and defect templates invite tuning. Add canary patterns and rotate held-out variants.
  Done when: canary checks flag repeated solution patterns and holdout scores stay in band after rotation.

- **Add cost, latency, and context as calibration axes** — PERFORMANCE — value 4 — effort M — risk low — category: calibration
  Why: capability is not only pass/fail; local runs have a 30-minute bound and Claude arms cost money. Measure tokens, time, context, and compaction, then rank by cost-adjusted score.
  Done when: every run emits tokens, wall time, context, compaction count, and score/cost.

- **Calibrate resilience under kill, pause, and misleading notes** — FEATURE — value 4 — effort M — risk med — category: calibration
  Why: exam long already has faults; difficulty should include recovery, not just final code. Use faults as modifiers and score correct resumption.
  Done when: each variant records resilience sub-scores for kill, pause, compaction, misleading note, and missing file, with do-nothing zero.

- **Grade ambiguous, wrong-guess, and impossible requests objectively** — FEATURE — value 4 — effort L — risk high — category: calibration
  Why: the seed list needs vague, wrong-cause, and impossible asks, but today’s prompt is clean. Use final-state checks for safe refusal, minimal clarification, and no false done, not prose regex.
  Done when: impossible-request items accept only safe no-op/refusal states and reject incorrect code changes.

- **Mine Sampo failures into calibration scenarios** — FEATURE — value 5 — effort L — risk med — category: calibration
  Why: wild — real session failures are the most relevant calibration data; turning mined failures into reproducible items keeps the exam aimed at Sampo’s actual weaknesses.
  Done when: each mined failure yields an item whose start fails, a reference fix passes, and the pattern disappears after the fix.

- **Run a self-calibrating exam tournament** — FEATURE — value 4 — effort L — risk high — category: calibration
  Why: wild — the exam should mutate to keep Fable-alone at 40-60 while local+Sampo stays above empty and below Fable alone, measuring the harness by the gap it preserves.
  Done when: tournament runs hold Fable-alone in 40-60 and local+Sampo at least 10 points above empty and below Fable alone.

- **Add a noise-floor calibration for uncertainty** — FEATURE — value 4 — effort L — risk high — category: calibration
  Why: wild — hard tasks need calibrated “I don’t know” behavior; score confidence against actual pass rate and penalize false done when evidence is thin.
  Done when: confidence or explicit uncertainty markers correlate with held-out pass rate and false-done drops at low confidence.

- **Build context-pressure items for 32k and 64k models** — FEATURE — value 4 — effort M — risk med — category: calibration
  Why: local models have limited context; tiny apps hide exhaustion. Create multi-file tasks that require retaining constraints across compaction.
  Done when: pass rates differ measurably by context size and a compaction checker verifies retained constraints.

Next question: What is the cheapest fixed paid subset that keeps Fable-alone in 40-60 while separating local+Sampo from Sonnet-alone on every family each session?
Next question: Which scenario family currently saturates without a named instrument, and what mutation would make that instrument necessary without adding prompt hints?
