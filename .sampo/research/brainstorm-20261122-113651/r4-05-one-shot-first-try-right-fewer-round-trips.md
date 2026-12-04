# Brainstorm — lens: one-shot: first try right, fewer round trips

- **Forbid reviewer follow-up questions** — FEATURE — value 5 — effort M — risk low — category: one-shot
  Why: builders return, reviewer finds issues, fix round, second review; close-field typos like WWHY-NOT-CAUGHT fall to hand closes.
  Done when: 100 closed lanes have zero reviewer follow-up asks; any reviewer ask fails a conformance test and auto-files a builder precheck.

- **Convert every second model round into a precheck** — FEATURE — value 5 — effort M — risk low — category: one-shot
  Why: security fixes needed 2–4 rounds; plan-gate took 3–4 refusals per M plan; rework is the dominant token and wall-clock cost.
  Done when: every lane needing a second model round emits a schema-validated precheck spec and replay test; repeat classes fall below 1% after 30 days.

- **Lock edit intent at AST nodes before builders start** — FEATURE — value 5 — effort M — risk med — category: one-shot
  Why: 11+ lanes parked on conflicts in cli.py, train.py, lanes.py, core.py; a conflict-marker commit made a SyntaxError park a lane for hours.
  Done when: two lanes with overlapping AST-node intent are rejected at plan time; zero conflict-marker commits in 100 lanes.

- **Give class-wide reds zero blame until proven** — FIX — value 5 — effort M — risk low — category: one-shot
  Why: one flaky class parked 16 lanes; shape cull blamed every lane for a class red in all subset trees.
  Done when: a class red in all subset trees auto-runs isolated replay, signs an environment/flake verdict, and parks at most one candidate lane.

- **Require security evidence before review, not after** — SECURITY — value 5 — effort M — risk low — category: one-shot
  Why: security fixes needed 2–4 rounds, so security review is a round-trip factory.
  Done when: every security-scoped lane attaches scanner results, rule IDs, and counterexample tests before review; reviewers can only reject for missing or failed evidence.

- **Turn guard false-denials into grammar vaccines** — FIX — value 5 — effort M — risk low — category: one-shot
  Why: awk `>` inside a single-quoted program was refused as a state write; lead wrote scripts to dodge guard false refusals.
  Done when: every guard denial emits the command AST, corrected command, and regression test; after two denials of a class, a scoped exception is auto-filed and that class’s false-deny rate is zero.

- **Execute user asks with safe defaults, not commands** — FEATURE — value 5 — effort M — risk med — category: one-shot
  Why: user said: “if I ask you to do something, you should be able to do it without me running a command”; trigger-budget asks already point to natural-language grants.
  Done when: 90% of user sentences produce done, one exception, or one missing datum with no second user turn; only protected-core or egress actions require one tap.

- **Budget round trips, not just tokens** — PERFORMANCE — value 4 — effort M — risk low — category: one-shot
  Why: lead spends most turns on review rounds, plan-gate retries, re-queuing, and flake diagnosis; Claude usage is projected 199% by Wednesday.
  Done when: `sampo doctor` reports model-rounds per stage and fails a golden task if any stage exceeds one model round without a local repair path.

- **Publish self-documenting first-try runbooks** — FEATURE — value 4 — effort S — risk low — category: docs
  Why: docs are thin, and the user had to file guard, close, flake, land, and cargo-cap asks that repeated failures should explain.
  Done when: every repeated denial, red, or second round generates a one-page runbook with repro, cause, precheck, and no-command fix; `sampo why` links to it.

- **Warm first-try prechecks during idle, not after submit** — PERFORMANCE — value 4 — effort S — risk low — category: performance
  Why: 368 slow PreToolUse hooks under load; idle cost was 44 ms; timeouts skipped card notes and test-first behavior.
  Done when: shape, AST, schema, flake, and conflict prechecks are warm by builder submit; p95 submit-to-review latency is under 2 min at load 40.

- **Wild: make builders defend against the user’s past corrections** — FEATURE — value 4 — effort L — risk med — category: wild
  Why wild: steers, drops, and corrections are a corpus of first-try failures that no current brief fully reuses.
  Done when: every S/M lane passes a generated prosecution of 10 questions or attacks mined from past corrections before review; zero human round is needed for caught classes.

- **Wild: add a first-try-only mode that parks, not retries** — CLEAN — value 4 — effort M — risk med — category: wild
  Why wild: retry loops hide incomplete briefs and prechecks; the user wants quick, not hours of back-and-forth.
  Done when: with `first-try=on`, any task needing a second model round is parked with a one-line reason and an auto-filed precheck, on every harness.

- **Wild: make asking a bug in ask-free autopilot** — FEATURE — value 5 — effort L — risk high — category: wild
  Why wild: the user’s repeated need is no commands and no round trips; current sessions still poll, re-ask, and hand off prose.
  Done when: after a user ask, the lead emits no follow-up question; safe defaults execute, exceptions appear as one-tap items, and any emitted question is recorded as a defect.

Next question: What is the smallest typed event set — ask, finding, patch, verdict, close — that makes review and close one-shot, and which prose fields must be banned?
Next question: Which single round trip should be forbidden first in the no-ask contract: reviewer follow-up, plan-gate retry, or close-field typing?
