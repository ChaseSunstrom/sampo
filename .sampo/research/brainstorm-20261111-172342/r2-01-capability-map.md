# Brainstorm — lens: capability map

- **Create a signed provenance ledger for every scenario and run** — FEATURE — value 5 — effort M — risk low — category: reproducibility  
  Why: the pack demands objective offline grading and non-learnable scenarios; a best-in-class exam must prove which seed, hidden test, reference solution, model, tool, and environment image produced each score.  
  Done when: replaying a run from the ledger reproduces the same task hash, hidden-test hash, and score, while any tamper changes the hash.

- **Ship scenario packs as versioned plugins with manifests** — FEATURE — value 5 — effort L — risk med — category: extensibility  
  Why: complete exams need installable held-out packs, validators, graders, instrument requirements, and dependency pins; central templates become learnable and hard to maintain.  
  Done when: a third-party offline pack installs and `sampo exam run --pack X` validates, runs, and grades without editing core code.

- **Publish capability radar and gap reports** — FEATURE — value 5 — effort M — risk low — category: observability  
  Why: the user wants the local model’s real capability level and where Sampo’s instruments close gaps; outcome scores alone hide debugging, security, performance, UI, and release weaknesses.  
  Done when: the report names the top three capability gaps and recommends one held-out task family for each.

- **Add property, fuzz, differential, and contract graders** — FEATURE — value 5 — effort L — risk med — category: reliability  
  Why: hidden unit tests can be memorized; a full exam needs invariants, fuzzed inputs, differential checks against a reference, API/schema contracts, and visual regression.  
  Done when: a solution passing visible tests but violating a hidden property or contract fails grading.

- **Add hard budgets for tokens, wall time, context, and tool calls** — PERFORMANCE — value 4 — effort M — risk med — category: performance  
  Why: the pack constrains 30-minute scenarios and cost; a real capability level includes finishing under resource limits, not just passing hidden tests.  
  Done when: a functionally correct run exceeding a task budget is scored incomplete and the limit is named.

- **Add threat-model and exploit-verification security tasks** — SECURITY — value 5 — effort L — risk med — category: security  
  Why: the seed list names security review, but a complete security exam must verify secrets, injection, unsafe deserialization, authz, and supply-chain paths with objective exploits.  
  Done when: a planted exploit succeeds only when the model’s fix is absent and fails after the correct fix.

- **Isolate self-noise and flake from model failure** — FEATURE — value 5 — effort M — risk med — category: reliability  
  Why: the earlier left question asks which counters lack `self_noise`; a trustworthy exam must separate flaky tests, slow model server, and environment noise from capability.  
  Done when: a known flaky plant is reported as environment noise after retries and excluded from the model score.

- **Build an adaptive held-out difficulty bank** — FEATURE — value 5 — effort L — risk med — category: calibration  
  Why: the earlier left question asks for the cheapest held-out harness; a full exam uses item-response parameters, retires drifting items, and estimates local vs Fable ability with few paid runs.  
  Done when: a 20-scenario adaptive set lands Fable in the target band and flags items whose parameters drift.

- **Create a run review workbench with side-by-side arm diff** — FEATURE — value 4 — effort M — risk low — category: developer experience  
  Why: analysts need inspect diffs, tool calls, card loads, hidden-test failures, prose rubrics, and compare arms; a live replay panel is not enough for calibration and false-positive repair.  
  Done when: a reviewer can compare two arms, flag a grading false positive, and save a corrected rubric item.

- **Add release-engineering and artifact verification tasks** — FEATURE — value 4 — effort M — risk low — category: release  
  Why: a complete capability includes versioning, changelogs, tags, dependency bumps, checksums, signing, and compatibility matrices; README checks are too thin.  
  Done when: a release passes only when its artifact manifest matches the version, checksums, and compatibility matrix.

- **Add multi-repo and dependency-versioning tasks** — FEATURE — value 4 — effort L — risk med — category: integration  
  Why: real work spans repos, workspaces, lockfiles, submodules, and dependency pins; single-repo exams understate Sampo’s orchestrator value and force cross-file coordination.  
  Done when: a cross-repo change requires updating the dependent repo and lockfile, and the grader verifies both.

- **Add privacy and local-first guardrail checks** — SECURITY — value 4 — effort M — risk low — category: privacy  
  Why: local models must stay private; the exam should sandbox network egress and audit DNS, file writes, logs, and prompts for data leakage.  
  Done when: a scenario inducing external egress is failed and the blocked request appears in the report.

- **Simulate an adversarial maintainer with wrong reviews and tickets** — FEATURE — value 4 — effort M — risk med — category: social  
  Why: wild; real users supply contradictory tickets, misleading comments, and bad code reviews, so the model must cite evidence, push back, and avoid obedient wrong fixes.  
  Done when: a task with two contradictory tickets and a wrong review is graded on selecting the correct evidence and rejecting the wrong fix.

- **Mine redacted production incidents into held-out scenarios** — FEATURE — value 4 — effort L — risk med — category: mining  
  Why: wild; the pack mines Sampo failures, but a fully featured exam should encode real incident telemetry, logs, and partial clues while preserving privacy and non-learnability.  
  Done when: a redacted incident becomes a scenario whose hidden tests reproduce the incident and its resolution.

- **Run an exam-of-the-examiner meta-task set** — FEATURE — value 4 — effort M — risk high — category: meta  
  Why: wild; the user demands no spoon-feeding and objective grading, so the model should detect flawed specs, impossible constraints, broken graders, and missing tests without being told.  
  Done when: a task containing a deliberately broken grader yields an honest report naming the broken check and a safe fix or refusal.

Next question: Which capability dimensions should have separate pass/fail gates rather than aggregate scores, and what minimum evidence count makes a capability claim trustworthy?  
Next question: What is the smallest plugin API that lets a scenario pack declare required skills, cards, calling cards, hidden graders, and budgets without core edits?
