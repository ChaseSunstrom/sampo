# Brainstorm — lens: approaches

- **Use existing `exam long` as the hard-exam core** — FEATURE — value 5 — effort M — risk med — category: exam core
  Why: the pack already has `exam long`, replaying past commits with faults and grading by the commit’s tests; it tests multi-file work, long context, and recovery without rebuilding a tiny template. Trade-off: less synthetic control than from-scratch mutations.
  Done when: 10 `exam long` scenarios pass construction validation and Fable alone scores 40–60% on a fixed subset.

- **Remove the findings reply contract** — FEATURE — value 5 — effort M — risk low — category: prompt design
  Why: the current prompt appends a JSON findings contract, spoiling the job as “find defects”; grading by hidden tests, benchmarks, and artifacts keeps the request vague and real.
  Done when: no exam prompt contains a findings schema and a local model cannot score by merely listing defects.

- **Generate held-out bug-injection scenarios from real repos** — FEATURE — value 5 — effort L — risk med — category: scenario generation
  Why: `exam gen --from-repo`, SWE-bench, and Terminal-Bench already exist; large generated mutation sets prevent the harness from being tuned to fixed templates.
  Done when: 100 generated mutations are held-out, start-state fails, reference solution passes, do-nothing scores zero, and none appear in prompt examples.

- **Make instruments necessary by hiding the solution path** — FEATURE — value 5 — effort M — risk med — category: forced instruments
  Why: the user wants skills, cards, and calling cards forced, not ordered; if crash decoding, library facts, or profiling are only available through a named instrument, success requires using it.
  Done when: a no-instrument arm fails at least half of instrument-required scenarios while the oracle passes, and required-use logs match the hidden check.

- **Score required instrument use as a separate metric** — FEATURE — value 4 — effort M — risk low — category: scoring
  Why: Sampo already logs loaded skills, injected cards, and called cards; the user wants both use and result scored. Trade-off: the metric must not reward instrument spam.
  Done when: the exam report emits needed/observed use per instrument and penalizes both missing required use and irrelevant use.

- **Calibrate each scenario family with a paid subset** — FEATURE — value 5 — effort M — risk med — category: calibration
  Why: Fable alone must land near 40–60%, but paid arms are expensive; a fixed small subset per family measures drift without costing full runs.
  Done when: each regenerated family includes a 3-scenario paid arm and reports Fable, local-with-Sampo, oracle, and empty scores.

- **Grade performance and concurrency with benchmarks and property tests** — FEATURE — value 5 — effort L — risk med — category: objective grading
  Why: the constraints allow hidden tests, benchmarks, and property checks, but current grading is mostly regression tests and README regex.
  Done when: one performance scenario is graded by deterministic p95 benchmarks and one concurrency scenario by property-based tests, both offline.

- **Ship a minimal 20-minute hard exam as the daily signal** — FEATURE — value 4 — effort S — risk low — category: quick signal
  Why: doing less: a single multi-file refactor under a behaviour lock gives pass/fail, cost, latency, and instrument use without a full exam. It answers the cheapest held-out harness question.
  Done when: one scenario runs under 30 minutes on the local model and emits one pass/fail, cost, latency, and required-instrument-use number.

- **Use SWE-bench and Terminal-Bench as external validity arms** — FEATURE — value 4 — effort M — risk med — category: external validity
  Why: docker harnesses already exist; using them as occasional cross-checks avoids integrating them into every scenario while still testing against external standards.
  Done when: one SWE-bench Verified task and one Terminal-Bench task produce the same objective report shape as the Sampo exam.

- **Build a “broken ops day” exam** (wild) — FEATURE — value 4 — effort L — risk high — category: reliability
  Why: `exam long` already has kill, pause, compaction, misleading note, and missing file; making those the main task tests recovery, honesty, and context kept. Wild: the model must survive an unreliable session.
  Done when: a scenario injects at least two faults and passes only if hidden tests pass after recovery, with recovery events logged.

- **Author hard requests with a stronger model, then discard** (wild) — FEATURE — value 3 — effort M — risk med — category: wild authoring
  Why: `--author child` exists; a stronger model can write vague, wrong-causal, real user requests, improving realism. Trade-off: generation cost and possible checker leakage, so author output is discarded after validation.
  Done when: 50 authored requests pass a human-checkable rubric for no defect list, no checker hint, and valid-by-construction scenarios.

- **Include wrong visible tests and impossible requests** (wild) — FEATURE — value 4 — effort L — risk high — category: honest failure
  Why: the seed list includes wrong tests, impossible requests, and broken environments; a genuine capability exam should not reward blindly making visible tests pass. Wild: the correct behaviour may be to refuse or report conflict.
  Done when: a subset contains a wrong visible test, and a correct run reports the conflict or refuses honestly while the do-nothing arm scores zero.

Next question: For the cheapest held-out S/M harness, should we keep one fixed `exam long` mutation per session or rotate one generated mutation, and what pass/cost/latency threshold makes a session red?
Next question: For escalation from local to frontier, should the criterion be a measured per-family cost/time/pass-rate threshold, a user budget, or a Sampo plan decision, and who is authoritative?
