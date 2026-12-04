# Brainstorm — lens: one-shot: first try right, fewer round trips

Thinking through the "one-shot" lens means focusing on eliminating the round-trips that currently eat turns and tokens. The evidence is stark: the lead spends most turns on chore retries (plan-gate refusals, re-queuing, flake diagnosis, guard false refusals). The goal is to make the *first* submission pass, or at least make the failure mode instant and self-correcting without a full round trip.

The biggest friction points are:
1. **Plan-Gate Refusals:** 3-4 rounds per plan due to missing wording, Undo lines, or rival reads.
2. **Guard False Refusals:** Bash/awk commands are rejected due to over-strict parsing or state-stage latency.
3. **Review Round Trips:** Builder returns, reviewer finds issues, fix round, second review.
4. **Reboot/Restart Loss:** Lanes are killed, leading to re-reading briefs and re-queuing.

Ideas should target these specific friction points.

- **Title: Pre-validate Plan Gates with a Local LLM Linter** (FIX) — value 5 — effort S — risk low — category: planning
  Why: Evidence shows 3-4 refused rounds per M plan due to "missing confidence wording, Undo lines, rival read." A local 5B model can check the plan structure against a strict JSON schema and a rubric in <1s, returning a typed "fix this" error before the expensive Opus turn. This turns a 4-round trip into a 1-pass correction.
  Done when: Plan-gate refusal rate drops by 80% in the next 50 plans.

- **Title: Guard AST Pre-compiler** (FIX) — value 4 — effort M — risk med — category: guard
  Why: The `awk '{if ($2>m)m=$2}'` refusal shows the guard parses string literals as redirects. A pre-compilation step that converts the user's command into an AST (using a parser like `shlex` + a simple shell parser) and checks the AST against the guard policy *before* the hook fires eliminates false refusals. This prevents the "dodge the guard" script writing.
  Done when: Zero false-positive guard refusals on standard shell utilities in the test suite.

- **Title: Speculative Review Patch** (FEATURE) — value 5 — effort M — risk med — category: review
  Why: Reviewers find issues, then builders fix them. If the reviewer (Sonnet) is allowed to *emit* a minimal patch proposal alongside the finding (not just a report), the builder can apply it in the same turn if it passes a quick sanity check. This collapses the "review -> report -> fix -> re-review" loop into "review -> patch -> verify".
  Done when: 50% of review findings result in a direct patch application without a new builder turn.

- **Title: Idempotent Lane Resumption** (FEATURE) — value 5 — effort L — risk med — category: resilience
  Why: Reboots kill 19 lanes, and recovery requires the lead to re-read briefs and re-queue. Implement a durable checkpoint (state token + diff hash) at every lane step. On restart, `sampo recover` should be able to resume a lane from its last *verified* step without re-reading the entire brief, using a "receipt" that proves the state is consistent.
  Done when: A rebooted lane resumes from its last commit in <5s without a lead tool call.

- **Title: One-Shot Acceptance Criteria Generator** (FEATURE) — value 4 — effort S — risk low — category: planning
  Why: The lead writes acceptance criteria, which are then checked. If a local model generates the acceptance criteria from the task description and the repo's existing test patterns *before* the builder starts, the builder knows exactly what "done" looks like. This prevents the "builder finished but criteria were ambiguous" round trip.
  Done when: 90% of new tasks have machine-verifiable acceptance criteria generated within 1s of task creation.

- **Title: Wild — The "First Try" Oracle** (wild) — value 5 — effort M — risk high — category: prediction
  Why: A "landing oracle" that predicts whether a lane will pass on the first try based on the diff, the history of that builder, and the current trunk state. If the confidence is low, the system *pre-emptively* runs the most likely failing tests in a sandbox before the builder even starts, so the first "try" is actually the second, but the user sees one seamless flow.
  Done when: The "first try" success rate for lanes is >95% without user intervention.

- **Title: Wild — Guard "Sandbox Preview"** (wild) — value 4 — effort M — risk med — category: guard
  Why: Instead of refusing a command that *looks* dangerous (like `awk` with `>`), the guard runs it in a hermetic, read-only sandbox for 500ms. If it succeeds and doesn't touch protected paths, it's allowed. This eliminates the "false refusal" round trip entirely for standard tools.
  Done when: No user reports of "my command was refused" for standard shell utilities.

- **Title: Wild — The "Zero-Turn" Reviewer** (wild) — value 5 — effort L — risk high — category: review
  Why: Replace the LLM reviewer with a deterministic "reviewer" that checks the diff against a list of "known bad patterns" (compiled from past review findings). If it passes, the lane is accepted immediately. If it fails, the LLM reviewer is *only* called for the specific diff hunk that triggered the pattern. This reduces 90% of reviews to zero LLM tokens.
  Done when: 80% of lanes pass review without an LLM turn.

- **Title: Plan-Gate Schema Validation** (FIX) — value 4 — effort S — risk low — category: planning
  Why: The plan-gate currently rejects plans for "missing confidence wording." A strict JSON schema with required fields (`confidence`, `undo`, `rival_read`) enforced at the *input* stage prevents invalid plans from ever reaching the model.
  Done when: Zero plan-gate refusals due to structural issues.

- **Title: Cache-First Flakiness Detection** (PERFORMANCE) — value 3 — effort M — risk low — category: testing
  Why: Flake diagnosis parks lanes for hours. If the test runner caches the *result* of a test for a given commit hash, and a flake is detected, the system can immediately check if the *same* test flaked in the *last* 3 commits. If so, it's a known flake, and the lane is auto-retried with a fresh checkout, not parked.
  Done when: Flake diagnosis time drops from hours to minutes.

- **Title: Wild — The "Self-Healing" Brief** (wild) — value 4 — effort L — risk high — category: planning
  Why: If a builder fails on a specific file, the system automatically generates a "patch brief" that includes the specific diff, the error, and the last known good state, and restarts the builder with *only* that context. This eliminates the "re-read the entire brief" round trip for local failures.
  Done when: Local failure recovery time drops by 90% without user intervention.

- **Title: Guard Policy Hot-Reload** (CLEAN) — value 3 — effort S — risk low — category: guard
  Why: Guard policy changes currently require a restart. Hot-reloading the policy allows users to test new guard rules immediately, reducing the "try -> fail -> restart -> try" loop.
  Done when: Guard policy changes take effect in <1s without a process restart.

- **Title: Wild — The "Parallel Verify"** (wild) — value 4 — effort M — risk med — category: verification
  Why: Run the acceptance criteria tests *in parallel* with the builder's final commit. If the tests pass, the lane is accepted immediately. If they fail, the lane is parked *before* the review round trip. This overlaps the two most time-consuming steps.
  Done when: Total time from "builder finished" to "lane accepted" is reduced by 40%.

- **Title: One-Shot Context Injection** (FIX) — value 3 — effort S — risk low — category: context
  Why: Instead of injecting the full repo context, inject only the *diff* and the *relevant* file contents (based on the AST) into the builder's prompt. This reduces the context size, leading to faster first tries and fewer hallucinations.
  Done when: Builder prompt size is reduced by 50% without impacting success rate.

- **Title: Wild — The "Chore Compiler"** (wild) — value 5 — effort L — risk high — category: chore
  Why: Compile the lead's recurring chores (review, accept, close) into a deterministic DSL. The DSL is then executed by a local model or a simple state machine, eliminating the LLM turn entirely for these chores. The LLM is only called for *novel* chores.
  Done when: 90% of lead chore turns are eliminated, replaced by deterministic state machine steps.
