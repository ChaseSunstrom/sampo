# Brainstorm — lens: one-shot: first try right, fewer round trips

- **Immune every gate: turn each rejection into a standing pre-check** — FEATURE — value 5 — effort M — risk low — category: one-shot
  Why: 3–4 refused plan rounds (missing confidence wording, Undo lines, rival read), 2–4 security fix rounds, and the WWHY-NOT-CAUGHT close typo are all *format-level, recurring* rejections that should be structurally impossible after the first occurrence. No idea covered "the same bounce never happens twice."
  Done when: replay the last 30 days of logged rejections; each class is caught pre-submit by its new checker and rework for that class is 0 going forward.

- **Make every gate a linter the actor loops on before submit** — FEATURE — value 5 — effort M — risk low — category: one-shot
  Why: review→fix→re-review (2–4 rounds) and plan retries exist because the actor learns the rules only when bounced. Inverting to draft→loop-to-green→submit-once removes the bounce, not just speeds it. Existing "pre-flight" ideas target one gate; this is all gates, pre-submit.
  Done when: over 20 sampled lanes, 100% of first submissions are green on deterministic criteria; reviewer first-pass rejections on checkable items = 0.

- **Verify the trunk is a green starting line before any lane launches** — FEATURE — value 5 — effort M — risk low — category: one-shot
  Why: 11+ lanes parked on conflicts in cli.py/train.py, one flake parked 16, shape reds found hours later — all *predictable at plan time*. The new move: pre-clear conflict/flake/shape on the trunk and shed the train to first-try-likely lanes, before a builder spends a token.
  Done when: next 30 days, <5% of launched builders land in a conflict/flake/shape park (vs ~50%+ now), because the oracle pre-blocked them.

- **Fix the headless first-edit: golden-path conformance for the apply path** — FIX — value 5 — effort M — risk low — category: one-shot
  Why: 9/16 resolver runs refused, 0/4 committed; the fix's cwd-keyed confinement hole was found by review (a round trip). The first production headless run should be green.
  Done when: a fresh headless run edits+commits first-try across Claude Code, `sampo code`, and a second agent CLI with zero guard refusals; the cwd hole has a regression test.

- **Hand the plan author a filled template from the last accepted plan** — FEATURE — value 4 — effort S — risk low — category: one-shot
  Why: 3–4 refusals per M plan are for fixed fields (confidence line, Undo lines, rival read). Fill-the-shape beats schema-check.
  Done when: M-plan first-try pass at the plan gate ≥90% over 20 plans, zero confidence/Undo-line refusals.

- **Ship the diff plus a machine-checkable witness per criterion** — FEATURE — value 5 — effort L — risk med — category: one-shot *(wild)*
  Why: re-checking is the cost of 2–4 review rounds. A witness (command+output+tree-hash per acceptance criterion) makes review O(1) instead of O(diff); a valid witness skips the fix round. The one-shot unit becomes "diff + proof."
  Done when: a reviewer accepts a sampled lane by checking only witnesses (no diff re-read), and rework rounds ≤1.

- **Meter rework-tokens, not just total-tokens, per lane** — CLEAN — value 4 — effort S — risk low — category: one-shot
  Why: the lead's most turns are rework (retries, re-queueing, flake diagnosis, dodge-scripts) — invisible in a total meter. This makes one-shot measurable and gives the scheduler a number to shed.
  Done when: each receipt shows a rework-tokens field; weekly total trends down with a named owner per spike.

- **Generate close fields from typed lane events so a typo is impossible** — CLEAN — value 4 — effort S — risk low — category: one-shot
  Why: a close-field typo (WWHY-NOT-CAUGHT) fell to a hand close — a round trip. No hand-typed prose = nothing to typo.
  Done when: zero close fields hand-typed; a deliberate typo in a source event yields a schema refusal, not a landed typo.

- **Guard returns the exact corrected command on every denial** — FIX — value 4 — effort M — risk med — category: one-shot
  Why: `awk '{if ($2>m)m=$2}'` was misread as a state write; the lead then wrote dodge-scripts (a round trip + hole). Quote/AST-aware parsing + one corrected command makes the first retry right.
  Done when: the awk case passes unrefused; every denial in 30 days ships an executable fix; zero dodge-scripts written.

- **Skip the second review when the fix re-verifies green** — FEATURE — value 4 — effort S — risk low — category: one-shot
  Why: fix→second-review is the standing pattern; security took 2–4 rounds.
  Done when: sampled fix rounds passing their re-checker skip the second review; mean review-rounds/lanes drops.

- **Hide the submit action until the pre-check is green** — FEATURE — value 4 — effort M — risk med — category: one-shot *(wild)*
  Why: the user's words — "minimizing recheck and redo." Redo is possible because invalid submissions are accepted then bounced. Make invalid submission physically impossible.
  Done when: a scripted invalid plan/close is refused at the action boundary (never reaches the gate); no invalid submission hit a gate in 30 days.

- **Return the user's ask with its own proof inline** — FEATURE — value 4 — effort S — risk low — category: one-shot
  Why: "if I ask you to do something, you should be able to do it without me running a command." The missing piece is the *user-side* one-shot: no "and again, run it to check."
  Done when: the user sees pass/fail + command + output on the next turn; zero "run it to confirm" follow-ups in 30 days.

- **Auto-resume parked lanes from a compact checkpoint, no re-read** — FIX — value 4 — effort M — risk med — category: one-shot
  Why: re-queueing parked lanes is a lead chore; reboot recovery re-reads the brief from scratch; 16 lanes sat on one flake.
  Done when: a parked lane resumes with 0 lead tool calls and 0 brief re-read once its blocker clears; "re-queue" leaves the lead's loop.

- **Pay out a rework dividend: immortalized rejections fund local runs** — FEATURE — value 3 — effort M — risk med — category: one-shot *(wild)*
  Why: local models are free; Claude is 59% of weekly limit. The Claude tokens saved by each standing pre-check (idea 1) convert into JARVIS budget — the system buys its own one-shot-ness with its own waste.
  Done when: the ledger shows dividend payouts; ≥1 local-model run/week is dividend-funded, not base-budget-funded.

- **Detect the "and again" re-ask and return the existing receipt** — FEATURE — value 3 — effort S — risk low — category: one-shot
  Why: the user re-asks and re-runs ("and again, super recursive brainstorm"). A UserPromptSubmit hook turns the user's re-ask — a round trip — into a one-shot reference to the done receipt.
  Done when: a scripted re-ask of a completed action returns "already done at <tree-hash>" + proof, no re-execution, over 30 days.

Next question: Which gate (plan, review, accept, close, guard) has the highest rework-per-lane in the last 30 days, so the immune-system pre-checks (idea 1) are built in that order rather than guessed?
Next question: What is the current measured first-try landing rate per task kind — the baseline the landing oracle (idea 3) must beat and the number the scheduler sheds against?
