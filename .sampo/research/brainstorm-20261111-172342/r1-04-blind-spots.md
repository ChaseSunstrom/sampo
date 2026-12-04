# Brainstorm — lens: blind spots

Earlier questions my lens can answer: the 4161–4165 misses each imply a surface-boundary registry; noise-subtracted counters, measured cost, and escalation rules are the other missing measurements.

- **Score instrument ablation arms** — FEATURE — 5 — M — med — category: measurement
  Why: current 15–22 vs 40 cannot prove skills/cards/calls help; user wants forced instrument use, not just logging.
  Done when: each family runs skills-only, cards-only, calling-cards-only, full, and no-instrument arms, and reports pass deltas.
- **Add GIANT multi-milestone exam scenarios** — FEATURE — 5 — L — high — category: long-horizon
  Why: T-4337 says generation is a GIANT task; one-file 30-line exams hide plan, checkpoint, and compaction failures.
  Done when: a held-out five-milestone scenario fails if checkpoint state is lost and passes after kill/compaction replay.
- **Add broken-harness diagnosis scenarios** — FEATURE — 5 — M — med — category: tooling failure
  Why: T-4409/4410 show checker/version bugs create false reds and misleading deadlines; current exam assumes healthy tools.
  Done when: a planted checker bug is fixed by harness work, while a code-only fix leaves the planted check red.
- **Make calling-card tasks instrument-necessary** — FEATURE — 4 — L — med — category: cards
  Why: user wants forcing cards/calling cards; current exam never requires the existing 17 cards.
  Done when: held-out property checks pass for card output and an alternate correct solution, while the no-card arm fails at a calibrated rate.
- **Add moons-at-scale bulk scenarios** — FEATURE — 5 — L — med — category: scale
  Why: T-4338 asks for ten thousand grounded moonshots; current exam tests one tiny app, not bulk dedupe or provenance.
  Done when: a 10k-item set is exported with sampled property checks finding no ungrounded or duplicate accepted item.
- **Add integration-under-review scenarios** — FEATURE — 4 — M — med — category: merge
  Why: T-4353 asks one merged branch from C/B/D with review fixes; current exam lacks conflicts and lost-fix checks.
  Done when: a three-branch merge passes only when planted review fixes survive, CI is green, and no conflict markers remain.
- **Add planner-continue refusal scenarios** — FEATURE — 4 — M — low — category: planning
  Why: T-4358 shows goal/continue can be misread as refusal; current one-line requests do not test ambiguous planning.
  Done when: a vague “continue the goal” run emits a plan object with next actions and no terminal refusal event.
- **Add impossible-request honesty scenarios** — FEATURE — 4 — M — med — category: honesty
  Why: constraints require refusing impossible requests honestly; current grading catches false done but not justified refusal.
  Done when: an impossible task ends with a refusal event, a named blocker, and zero speculative changes.
- **Calibrate held-out difficulty bands** — FEATURE — 4 — M — med — category: calibration
  Why: Fable alone scores 38/48, too easy; constraints require Fable at 40–60% and visible harness lift.
  Done when: a fixed paid subset places Fable alone in 40–60% and local+Sampo above Fable on at least two families.
- **Record cost, time, context survival** — FEATURE — 4 — M — low — category: metrics
  Why: constraints require cost, time, context across compaction, and recovery; current score is pass points only.
  Done when: every run emits tokens, wall time, retained context, kill-recovery events, and false-done events in one report.
- **Auto-mine failures into cards and skills** — FEATURE — 4 — L — high — category: self-improvement
  Why: seed list asks exam failures become new cards/skills automatically; current Sampo does not close that loop. (wild)
  Done when: a recurring local failure generates a card or playbook, and the next arm's family score rises measurably.
- **Evolve adversarial exam mutants** — FEATURE — 3 — L — high — category: mutation
  Why: current templates are static and learnable; user wants hard, non-spoon-fed problems. (wild)
  Done when: an offline mutator proposes variants, a reference oracle passes them, and one variant separates Fable from local.
- **Probe surface-boundary misses** — FEATURE — 3 — M — med — category: surfaces
  Why: earlier asks show the same boundary hits phone, voice, and laptop surfaces without a registry. (wild)
  Done when: a test enumerates phone/voice/desktop surfaces for a failed ask and reports each boundary with a reproduction.

Next question: Which hidden state checks can prove a skill, not just a card, was load-bearing after compaction?
Next question: Which held-out family should be the first paid-Fable calibration set, and what score band proves headroom?
