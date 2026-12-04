# Brainstorm — lens: deepen: reliability

- **Bind every done claim to a live check and falsifier** — FEATURE — value 5 — effort M — risk low — category: reliability
  Why: 54 steers came from “fixed” without looking at the real thing; a claim must carry a check and a sentence saying when it is wrong.
  Done when: a closed task lacking a live evidence check or falsifier fails audit and reopens.

- **Turn re-asks into verdicts that open self-correction tasks** — FEATURE — value 5 — effort M — risk low — category: reliability
  Why: about 210 of 573 messages were steers/repeats, 70% repeats; a repeat should decide miss versus status and quote the prior claim.
  Done when: a synthetic repeated same-noun message within 2 h files an I-was-wrong task instead of prompting again.

- **Run a one-shot pre-action rehearsal before acting** — FEATURE — value 5 — effort M — risk med — category: reliability
  Why: the user’s diagnosis is that Sampo did not think the problem through, and 97% of messages had the needed signal already.
  Done when: 20 sampled tasks have rehearsal notes and at least half of predicted objections are checked, asked, or filed before acting.

- **Route S/M tasks through a local-model thinking budget** — FEATURE — value 5 — effort L — risk high — category: cost
  Why: T-4168 and the user’s words ask local models to do real work and be measured against Claude, cheaply.
  Done when: 10 real tasks pass their tests through a local plan-falsify-verify-retry lane at comparable quality and lower cost.

- **Publish a cross-machine truth ledger before claims** — FEATURE — value 5 — effort L — risk med — category: reliability
  Why: other machines and sessions are not checked; JARVIS fixed bugs the user had already reported, so remote state matters.
  Done when: a synthetic sibling contradiction suppresses a done claim on the main box and shows the conflicting evidence.

- **Break the circuit when a steer class repeats** — FEATURE — value 4 — effort M — risk low — category: reliability
  Why: repeated steers mean the existing mechanism is ineffective; the trust-decay idea needs a real consequence, not another report.
  Done when: the third same-class steer in 7 days pauses that mechanism and files a meta-task with the steer as evidence.

- **Backfill mid-turn messages in an idle lane** — FIX — value 4 — effort M — risk low — category: reliability
  Why: T-4161 shows 56–64% of human messages arrived as mid-turn queued_command attachments and were missed by steer mining.
  Done when: a test session with mid-turn messages counts them automatically and updates the steer ledger with no manual correction.

- **Make pause, stop, and hold a live-condition state machine** — FIX — value 4 — effort M — risk low — category: reliability
  Why: T-4165 needed a user to lift a pause and sat idle; T-4163 shows Stop nagging while the producing gate is still running.
  Done when: pause --until lifts only at its condition, and the Stop hook stays quiet while an evidence gate is running.

- **Keep a promise ledger that auto-resumes dropped promises** — FEATURE — value 4 — effort M — risk low — category: reliability
  Why: promises dropped between steps were a named failure; session length should not degrade work.
  Done when: a reply’s Next: not started on the next turn is shown, and a second miss files a task with the promise quoted.

- **Separate guard parse-gaps from risk and auto-file pattern fixes** — FIX — value 4 — effort M — risk low — category: reliability
  Why: T-4162 shows parse gaps counted as risk; 98 of 146 blocks were parse gaps, not dangers.
  Done when: a synthetic parse gap moves the parse-gap counter, not the risk budget, and files a pattern-fix task.

- **Use local models to replay steers and score mechanisms** — FEATURE — value 4 — effort L — risk med — category: reliability
  Why: wild: the 573 messages become an oracle; local replay can measure which mechanisms prevent steers without frontier-model turns.
  Done when: a nightly replay of one real session reports prevented-steer count, false-alarm rate, and cost per prevented steer.

- **Simulate the user’s next message before sending** — FEATURE — value 4 — effort M — risk med — category: reliability
  Why: wild: if Sampo can predict the likely objection or repeat, it can check or ask before the user has to type it.
  Done when: an A/B on held-out sessions reduces repeat steer rate without increasing unnecessary asks.

- **Make the Board show open falsifiers, not just green tests** — CLEAN — value 4 — effort M — risk low — category: reliability
  Why: the gap between exists, used, and effective is visible only when claims, checks, and missing evidence are one surface.
  Done when: the Board renders each claim’s check, falsifier, and expiry, and one open falsifier fails the live demo.

- **Treat zero steers on risky work as suspicious** — FEATURE — value 3 — effort S — risk low — category: reliability
  Why: the absence of a steer is a signal when a task class historically generated steers; silence may hide a missed verification.
  Done when: a clean finish on a historically steer-generating task class triggers a cold review and records its verdict.

- **Let Sampo dry-run the user’s steers before shipping** — FEATURE — value 4 — effort M — risk med — category: reliability
  Why: wild: a local model can adopt the user’s past steers and attack a proposed change before it lands, turning future complaints into tasks now.
  Done when: a pre-ship dry run catches at least half of replayed future steers on a held-out change set.

Next question: Which re-asks in the 573-message sample were progress checks rather than misses, and what local classifier threshold separates them without creating noise?
Next question: Which JARVIS-box failure classes would the cross-machine truth ledger catch first, and which checks can run there without new setup?
