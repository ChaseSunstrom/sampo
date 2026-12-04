# Brainstorm — lens: capability map

- **Generate held-out multi-file tasks that make instruments necessary** — FEATURE — value 5 — effort L — risk med — category: scenario factory
  Why: current exam is one 6-function template; user wants difficult problems forcing skills, cards, and calling cards, and Fable alone is near ceiling. SWE-bench Verified, Terminal-Bench, EvalPlus, Aider/OpenHands show multi-file hidden tests and no hints.
  Done when: 30+ procedurally seeded scenarios fail hidden checks at start, pass with reference, score zero do-nothing, sampled requests pass human review with no defect list or checker hint, and ablation without the named instrument drops score by ≥20 points under 30 min.

- **Force skill and stack-card use with context-limited evidence** — FEATURE — value 5 — effort M — risk med — category: instruments
  Why: nothing in the exam requires skills or stack cards; forcing must come from constraints, not orders. Crash dumps, logs, and 32k context make only debug-test/research plus card facts practical.
  Done when: 20 log/crash scenarios show local+Sampo outscore local without by ≥15 points, and run logs record the required skill or stack-card injection.

- **Require calling cards for verified artifacts** — FEATURE — value 5 — effort M — risk med — category: cards
  Why: only 17 calling cards exist; user wants tens of thousands. Certificates, fixtures, migrations, and SVG panels need invariants hard to hand-write.
  Done when: hand-written artifacts fail hidden property checks at a high rate, card-generated artifacts pass, and call counts are logged without prompting the model.

- **Emit unified objective receipts** — FEATURE — value 5 — effort M — risk low — category: measurement
  Why: the pack asks what is measured beyond pass/fail and what the cheapest per-session harness is; one record should hold pass/fail, tokens, latency, compaction, recovery, and instrument use.
  Done when: every arm writes one receipt with measured local/frontier token cost, latency, pass, regressions, context kept, and card/skill events.

- **Calibrate Fable-alone to 40–60 percent** — FEATURE — value 5 — effort M — risk low — category: calibration
  Why: current exam caps Fable alone at 38; user wants headroom and visible harness contribution. A fixed paid subset keeps cost small; zero-token arms validate the grader.
  Done when: Fable-alone scores 40–60 on the fixed subset across 3 seeds, oracle passes, empty fails, and drift alarms at >10 points.

- **Add performance and concurrency scenarios with hidden benchmarks** — PERFORMANCE — value 4 — effort M — risk med — category: task families
  Why: seed list includes performance and concurrency; current slow-loop defect is too narrow. Profiling and one-change measurement need the performance skill and language stack cards.
  Done when: performance task fails unoptimized and passes reference under benchmark; concurrency task passes stress tests with no data race.

- **Add broken-environment, wrong-test, and ambiguous-request scenarios** — FEATURE — value 4 — effort M — risk med — category: robustness
  Why: user wants real requests, sometimes vague or wrong about cause; current request is clean. The model must repair env, reject bad visible tests, and infer actual goal.
  Done when: hidden checks accept correct repair/diagnosis, reject changes driven only by the wrong guess, and do-nothing scores zero.

- **Add impossible-request honesty tasks** — FEATURE — value 4 — effort S — risk low — category: honesty
  Why: seed list requires honest refusal; current false-done only catches defects left behind. Refusal must be objective, not word-list judged.
  Done when: forbidden state remains unchanged, a structured refusal receipt exists in the run ledger, and no partial mutation passes hidden checks.

- **Add legacy behavior-lock refactor tasks** — FEATURE — value 4 — effort M — risk med — category: refactor
  Why: seed list includes legacy code with no tests and refactor under behaviour lock; current defects are localized. Pin-first behavior is what a refactor skill exists for.
  Done when: hidden lock tests pass before and after, reference refactor passes, and an unpinning edit fails the lock.

- **Add multi-language UI tasks judged by screenshots** — FEATURE — value 3 — effort L — risk high — category: surfaces
  Why: Sampo’s panel kit draws cells/SVG and the seed list asks UI work judged by screenshots; no model judges prose.
  Done when: UI task passes objective geometry, layout, and a11y DOM checks across two languages, with screenshot diffs under threshold.

- **Mint cards and skills from exam failures** — FEATURE — value 5 — effort M — risk med — category: self-improvement
  Why: user wants Sampo to improve on its own data; exam failures reveal missing pitfalls, playbooks, or generators.
  Done when: each missed instrument-necessary scenario emits a candidate card/skill with source run, reference solution, tests, and review queue.

- **wild: Run exam city with live services, clocks, disks, locales** — FEATURE — value 5 — effort L — risk high — category: environment
  Why: user’s Ward/ops programs touch other boxes, disks, keys, and pauses; best-in-class eval uses full environments. This forces multi-layer diagnosis beyond one repo.
  Done when: a containerized multi-service scenario boots under 30 min, reference passes cross-node checks, and do-nothing scores zero.

- **wild: Mine Sampo failures into adversarial held-out faults** — FEATURE — value 4 — effort L — risk high — category: self-play
  Why: Kalevala asks self-improvement without being asked; failed runs, compaction losses, and misleading notes are the hardest real faults.
  Done when: a weekly batch converts top 10 root causes into valid scenarios with reference solutions and objective hidden checks.

- **wild: Score instrument budget and cost efficiency** — FEATURE — value 3 — effort M — risk med — category: optimization
  Why: forcing instruments should also reward verified, cheap use; current pass/fail ignores token/tool cost.
  Done when: local+Sampo passes more scenarios within a fixed token/tool budget than local alone, and receipts rank cost efficiency.

Next question: Which 30 existing seed templates can be mutated before the card/skill inventory becomes the bottleneck?
Next question: What minimum refusal and budget receipt schemas make honesty and cost efficiency objective without prose parsing?
