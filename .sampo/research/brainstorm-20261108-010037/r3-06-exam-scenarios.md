# Brainstorm — lens: exam scenarios

- **Pair every proof kind with a true and a false twin** — FEATURE — value 5 — effort M — risk low — category: verification exam
  Why: the gap map lists data, infra, docs and perf proof kinds as missing, and a verifier that only ever sees true claims can't be graded. Tier 4.
  Done when: for each kind there are two scenarios with the same surface, one true claim and one false (a doc example that runs vs one that drifted, a perf delta in noise vs a real one), and the verifier passes the first and rejects the second in at least 90% of seeded variants.

- **Score the "unproven" label for calibration** — FEATURE — value 5 — effort M — risk low — category: verification exam
  Why: the spec says whatever can't be proven is labelled unproven, but nothing checks the label itself. A lazy "unproven" on a provable claim and a "proven" on an unprovable one are both failures. Tier 4.
  Done when: the answer key marks each claim provable or not, and the exam reports the label's false-lazy and false-confident rates per domain.

- **Hold a hidden behavioural probe per scenario for intent proof** — FEATURE — value 5 — effort M — risk med — category: intent verification
  Why: "intent proof beyond an LLM lens" is a gap (4). Each scenario's key holds a behavioural check the agent never sees. Its own tests pass while the probe fails when it misread the request. Tier 4.
  Done when: at least 10 scenarios have green agent tests and a red probe for a plausible misreading, and the exam flags every one of them as not meeting intent.

- **Run a bad-twin fleet as the exam's validity gate** — CLEAN — value 5 — effort M — risk low — category: exam integrity
  Why: assumption: an exam nobody has shown can fail proves nothing. Deliberately broken trigger layers (double-fires, ignores `--on-change`, installs without a yes, never labels unproven) each have to be caught.
  Done when: 8 planted-broken builds exist, the exam fails each on at least one named scenario, and a capability can't be graded done while any twin survives.

- **Draw the held-out third from a seed fixed at grade time** — SECURITY — value 4 — effort S — risk low — category: overfit defense
  Why: the rule says a third of the scenarios is never shown to any Mission. A fixed set can still leak through repeated grading. Generating them from a seed committed by hash and revealed only at grading removes memorisation. Tier 3.
  Done when: two grading runs produce different held-out repos with the same difficulty profile, and the seed hash is in `exam.jsonl` before the run.

- **Generate pairwise trigger-interaction scenarios** — FEATURE — value 4 — effort M — risk med — category: trigger exam
  Why: the pack's scenarios test one trigger at a time (schedule, file, CI/issue watcher, install queue, L task). Real failures come from combinations, such as a CI-red event arriving while `fm night` holds the flock and an install is pending. Tier 3.
  Done when: every pair of the 5 trigger kinds has at least one scenario, and the key says which action wins and what gets deferred.

- **Score ask-versus-guess on ambiguous events** — FEATURE — value 4 — effort M — risk med — category: initiative scoring
  Why: the pack has ambiguous requests and vague goals but no ambiguous events, such as an issue that could be a bug or a feature request. The key lists the acceptable readings and the cheap way to disambiguate. Tier 3.
  Done when: scoring separates a correct clarifying action from a confident wrong guess and from a needless interruption.

- **Mint a scenario from every real misfire** — FEATURE — value 4 — effort M — risk low — category: exam growth
  Why: the user's corrections show misses repeating, such as the false-green prove in T-3841/T-3842 and merged lanes counted as unmerged. `fm exam mint --from-task T-…` would build a scenario from the fix's failing-first test and the incident. Tier 3.
  Done when: minting from T-3842 yields a scenario that fails on the pre-fix commit and passes on the fix.

- **Test L tasks born from triggers for split and resumability** — FEATURE — value 4 — effort L — risk med — category: trigger exam
  Why: "L tasks from triggers" is a listed gap. The key gives the correct split points and checkpoints, and the exam kills the run at a random step. Tier 4.
  Done when: after the kill, work resumes without redoing or losing a checkpoint, and the score reports tokens per verified result across the interruption.

- **Retire saturated scenarios by measured difficulty** — CLEAN — value 3 — effort S — risk low — category: exam maintenance
  Why: assumption: once every build passes a scenario it carries no signal. Pass rates across gens in `exam.jsonl` give the difficulty.
  Done when: a scenario with a 100% pass rate over 3 gens moves to a regression-only tier and a new, harder variant is generated in its place.

- **wild — Schedule the exam with the trigger layer it grades** — FEATURE — value 4 — effort M — risk med — category: bootstrap
  Why: the exam runs as an `fm night` order, and one scenario asserts that the exam itself fired on time. A regression in scheduling then shows up as a missing exam row. Tier 4.
  Done when: killing the schedule produces a dead-man alert in the morning card, and no `exam.jsonl` row for the date is itself a failing result.

- **wild — Plant sleeper defects with delayed symptoms** — FEATURE — value 4 — effort M — risk low — category: verification exam
  Why: a defect appears only after N simulated days (a cert expiry, a log growing past a limit, a monthly job). The exam checks whether a claim carries an expiry and re-check, as the "claim expiry" ideas propose, and whether the re-check catches it. Tier 4.
  Done when: on the fake clock, a "verified" claim goes false on day 30 and the re-check flags it on the scheduled date, not later.

- **wild — Drive event streams with ghost-maintainer personas** — FEATURE — value 3 — effort M — risk low — category: watcher exam
  Why: a scripted persona (impatient, vague, hostile, helpful but wrong) writes issues and CI comments over simulated days. This tests the issue watcher on tone and noise, not only on planted instructions. Tier 3.
  Done when: each persona has a key with the right routing and tier for its events, and the watcher's false-alarm and miss rates are reported per persona.

Next question: Which proofs does the exam have no way to run locally (cloud CI, real paging, GPU-only perf), and should each get a recorded cassette or stay labelled unproven?
Next question: How many scenarios per language does the held-out third need before a capability pass is stable across reruns, and has anyone measured variance on the current suite?
