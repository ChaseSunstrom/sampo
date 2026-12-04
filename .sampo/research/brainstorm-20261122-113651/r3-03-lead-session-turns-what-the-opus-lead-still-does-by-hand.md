# Brainstorm — lens: lead session turns: what the Opus lead still does by hand

- **Make user imperatives no-command by default** — FEATURE — value 5 — effort M — risk low — category: user-words
  Why: the user said, “if I ask you to do something, you should be able to do it without me running a command”; current sessions still ask for or hand-run commands for verify, test flags, card admits, and recovery.
  Done when: five prompt tests of “do X” create a dry-run verified task and launch it without asking the user for a command.

- **Prefill plan-gate evidence before the model gate** — FEATURE — value 5 — effort S — risk low — category: plan-gate
  Why: M plans hit 3-4 refused plan-gate rounds for missing confidence wording, Undo lines, and rival read; those facts are already derivable from the brief, git state, and preflight checks.
  Done when: 10/10 M plans pass the plan gate on first submission with no lead edit to confidence, undo, or rival fields.

- **Reduce accept to an exception sheet** — CLEAN — value 5 — effort M — risk low — category: accept
  Why: five audit texts per accept still consume lead turns; most audits are generated facts, not judgment.
  Done when: a green lane auto-signs with one event, and the lead sees only missing or contradictory audit cells.

- **Autopromote repeated lead hand turns** — FEATURE — value 5 — effort M — risk low — category: lead-turns
  Why: the lead still re-queues parked lanes, diagnoses flakes, does disk care, and writes guard workarounds; tonight’s turns show these are repeated, not one-off.
  Done when: any lead action repeated 3 times in 7 days becomes a tested command, card, or hook, and replay flags the next recurrence.

- **Batch parked lanes by causal class** — FEATURE — value 4 — effort M — risk med — category: parking
  Why: 11+ conflict lanes and 16 flake lanes were re-queued by hand; the cause, not each lane, should gate resume.
  Done when: clearing a flake, conflict, or trunk-red cause resumes every lane in that class with zero lead re-queue calls.

- **Sign flake verdicts to suppress lane blame** — FEATURE — value 4 — effort M — risk med — category: flake
  Why: one shared cargo target-dir flake parked 16 lanes; the shape cull blamed all subset trees for a class red in every subset tree.
  Done when: a signed verdict for a test class excludes all lanes sharing that class from red blame without lead test reading.

- **Reserve disk before lane launch** — FIX — value 4 — effort S — risk low — category: disk
  Why: disk fell to 2.6 GB free once; the lane cargo cap ignored free disk; disk care became a lead chore.
  Done when: a lane that would exceed free disk is refused at launch with a receipt, and no lead disk-care turn occurs in a 7-day replay.

- **Promote guard workarounds into scoped exceptions** — SECURITY — value 4 — effort M — risk med — category: guard
  Why: the lead wrote scripts to dodge guard false refusals, such as awk `>` inside single quotes; ad-hoc workarounds hide policy gaps and invite repeat risk.
  Done when: every hand workaround becomes an expiring, tested scoped exception or card, and the same denial class does not recur as a new script.

- **Blackstart builders from checkpoint deltas** — FIX — value 5 — effort L — risk med — category: recovery
  Why: the reboot killed 19 lanes; recovery is one command, but every builder is relaunched by the lead, which re-reads its brief from scratch.
  Done when: after a simulated reboot, resumable builders start with a ≤2k-token checkpoint delta and no full brief re-read.

- **Adjudicate only reviewer disagreements** — CLEAN — value 4 — effort M — risk low — category: review
  Why: builders return, reviewers find issues, fix rounds happen, then second reviews happen; the lead spends turns launching and reading rounds.
  Done when: high-confidence single-reviewer verdicts auto-apply fix patches without a lead turn; the lead sees only disagreement or low confidence.

- **Give every hand turn a replayable autopsy** — FEATURE — value 4 — effort M — risk low — category: regression
  Why: hand turns recur but are not captured as individual failures; no-lead drills exist, but they are not tied to each real manual action.
  Done when: each manual lead action emits a fixture, and the nightly replay of that event passes with zero hand actions.

- **Run a Lead Hand Court nightly** — FEATURE — value 3 — effort M — risk low — category: wild
  Why: wild: assumption: a playful indictment makes hand turns visible and owned; every manual turn names the missing command and the test that should have prevented it.
  Done when: the nightly report lists each hand turn as defendant, missing command, and sentence test, with zero unindicted hand turns.

- **Charge a visible handwork tax** — FEATURE — value 3 — effort S — risk low — category: wild
  Why: wild: assumption: visible cost makes manual lead turns politically unattractive; the tax refunds only when the automation covering that turn passes.
  Done when: every manual lead turn shows a token cost, and a passing automation refunds the same amount to a budget ledger.

- **Mine the last 100 lead turns into a conformance suite** — FEATURE — value 4 — effort M — risk low — category: wild
  Why: wild: assumption: the lead’s actual hand turns are better fixtures than synthetic no-lead drills; they encode the chores earlier brainstorms did not predict.
  Done when: a generated suite from the last 100 lead tool-call turns passes with zero lead tool calls in replay.

Next question: Can token logs confirm that five-audit accept, not plan-gate retries, is the highest-cost lead turn, so the first zero-hand path should target accept prose?
Next question: Which parked-lane cause—flake, conflict, or trunk red—has the highest repeated lead re-queue count in the last 48 hours?
