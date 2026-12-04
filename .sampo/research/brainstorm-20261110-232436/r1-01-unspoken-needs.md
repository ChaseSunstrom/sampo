# Brainstorm — lens: unspoken needs

- **Turn every past steer into a gate that runs on the matching claim before it's sent** — FEATURE — value 5 — effort M — risk low — category: pre-empt
  Why: 54 steers were "fixed but not verified"; ~97% of the time the agent already had what it needed; the user asked to "find issues/problems before I do." The user's own complaints are a test suite nobody built.
  Done when: a claim of the same class as a stored steer is blocked and the missing check is run before the reply is sent; repeat-steer rate per 100 messages drops measurably.

- **Make "done" a live claim: re-verify done cells on a schedule and add `sampo proof T-n` that replays the check against the real artifact now** — FEATURE — value 5 — effort S — risk low — category: trust
  Why: the screen was "still broken 10 times in 29 h while replies said it was live." The user's unspoken need is that "done" means "still done," and that they can verify in one step without re-filing.
  Done when: a done cell that fails re-verification flips to "stale" on its own, and `sampo proof T-n` returns the live re-run result.

- **Treat idle as a bug: a heartbeat asks "why am I not working?" and either starts work or says in one sentence why it can't** — FIX — value 4 — effort S — risk low — category: idle
  Why: the session sat idle ~10.5 h after a self-lifting pause; the steer says "keep working the rest of the queue without waiting for a prompt." The user expects continuous progress; idle is a failure state, not a rest.
  Done when: no session idles > N min without a filed self-task or a one-line reason; "continue" messages per session go to zero.

- **Parse mid-turn messages on arrival as interrupts (correction / new ask / status check), not queued events; corrections preempt the current step** — FIX — value 5 — effort M — risk med — category: interrupt
  Why: 56% of the long session's 390 messages and 64% of JARVIS's were typed mid-turn and never counted (T-4161). The user interrupts because the agent is slightly off; the delay makes it worse.
  Done when: a correction typed mid-turn changes the current step before it completes; missed-message rate is near zero.

- **Detect a re-ask as a trust failure and respond with evidence, not a re-answer** — FIX — value 4 — effort S — risk low — category: trust
  Why: answers the left question — a re-ask is not a status poll, it's "I don't believe the last 'done'." The user re-asked the same broken screen 10 times.
  Done when: a repeated ask triggers the live re-verification (idea 2) and the reply leads with the evidence, and the repeat-ask count per item falls.

- **Generalize one steer to its class and show the class: "this is instance 3 of class X"** — FEATURE — value 4 — effort S — risk low — category: memory
  Why: ~70% of steers were repeats of something already said; the user wants "generalise one instruction to its class." The unspoken need: fixing one instance should mean the agent saw the pattern.
  Done when: a steer matching a known class is tagged with the class and the instance count; steers-per-class trend down.

- **Inject the governing standing steer at the moment of the decision it governs, not at session start** — FEATURE — value 4 — effort S — risk low — category: memory
  Why: "standing preferences not applied at the moment of a decision" is a named root cause. The user expects their rules present exactly when a choice is made.
  Done when: a decision that a stored steer governs carries the steer's text at the point of choice; steers restating existing rules fall.

- **Lead the morning card with "caught before you'd have noticed: N," each item showing the steer that would have happened and the fix that preempted it** — FEATURE — value 4 — effort M — risk low — category: pre-empt
  Why: the user asked to find problems before they do; the left question asks what they'd notice first if the card lied — a done item that isn't done. The card's value is proving pre-emption, not reporting.
  Done when: the card's top line is the caught-before count, each item names the preempted steer pattern, and the ratio trends to 1.

- **Make local models the user's free exploration lever: `sampo try N --local` runs a task N times on a local model and keeps the best** — FEATURE — value 4 — effort M — risk med — category: cost
  Why: "use local models… I want it to be cheap… do that for all sessions." The unspoken need: the user wants to spend compute freely the way they can't spend frontier tokens, and to see local approaching frontier.
  Done when: a real S/M task passes on a local model via the verb, and the pass-rate-vs-frontier is recorded per run.

- **Show a live "cost per finished task" number at the top of every reply** — FEATURE — value 3 — effort S — risk low — category: cost
  Why: "I want it to be cheap" and an order-of-magnitude cut are promises the user can't verify without the number. The unspoken need: "cheap" must be observable, not asserted.
  Done when: every reply carries the running cost-per-finished-task and its trend; cost-complaint steers fall.

- **Treat "my agent" as one state across machines: sync preferences and settings, and check sibling machines for the same bug** — FEATURE — value 4 — effort L — risk med — category: parity
  Why: "other machines and sessions not checked" is a named root; the JARVIS box fixed bugs the user reported here twice; "settings drifting from what the user said." The unspoken need: one mental model of the agent everywhere.
  Done when: a setting changed on one machine is consistent on the other within a session, and a fix here auto-files the same check on the box.

- **wild — Fine a local model on the user's 573 messages to predict their next message; if confidence is high, pre-empt it** — FEATURE — value 5 — effort L — risk med — category: pre-empt
  Why: wild; the user asked to "foresee the user's next message" and has 573 real messages of data. The unspoken need: the user's own words are the best predictor of the user's next complaint.
  Done when: a predicted next message above a confidence threshold is pre-empted (fix applied or answer ready) before the user types it; hit-rate and preempted-vs-received are logged.

- **wild — Run the user's entire steer history as a live linter on every outgoing claim; if a pattern matches, withhold, fix, and narrate the near-miss** — FEATURE — value 4 — effort S — risk med — category: pre-empt
  Why: wild; the user asked to find problems before they do, applied to the agent's own output. The unspoken need: the agent should confess its near-misses before the user finds them.
  Done when: a claim matching a stored steer pattern is held, the missing check is run, and the reply notes the pre-empted near-miss; near-miss count per 100 claims is logged.

- **wild — Send a weekly "you didn't have to say that" report: the N times the user repeated something the agent already knew, plus the check that will stop each** — FEATURE — value 4 — effort S — risk low — category: trust
  Why: wild; 70% of steers were repeats and the user said "this is something I shouldn't even need to say." The unspoken need: visible proof that the "I shouldn't have to say" burden is shrinking.
  Done when: the weekly report lists each repeat-steer with the stored check that now catches it, and the count trends down week over week.

Next question: If the agent pre-empts a complaint, what signal does the user send when the pre-emption was wrong ("you got ahead of me"), and should that be a first-class, cheap way to rewind?
Next question: Does the user want the predictive next-message model (idea 12) to be silent (just pre-empting) or visible ("I predict you'll say X")? The wildness and the trust it builds depend on that.
