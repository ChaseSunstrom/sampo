# Brainstorm — lens: self-modification

- **Hold the rule count constant** — CLEAN — value 4 — effort S — risk low — category: self-edit
  Why: the pack's self-edit ideas cap churn and fence authority, but none stop the table from only growing. Assumption: a trigger table that only grows turns into the alarm-fatigue pile the user would turn off.
  Done when: a self-edit that adds a trigger rule without naming one rule to retire is rejected, and a test with a net +1 edit proves it.

- **Check the fakes against reality** — FIX — value 5 — effort M — risk low — category: exam validity
  Why: the trigger exam runs on a fake clock and fake event bus. Nothing says those fakes still match real systemd calendars, inotify coalescing or GitHub ETag behaviour. A self-edited layer can pass fakes that have drifted.
  Done when: a weekly probe records real behaviour for 5 event classes in a scratch lane, diffs it against the fakes, and fails the exam as "fakes stale" on any mismatch.

- **Close proof gaps by building the probe** — FEATURE — value 4 — effort L — risk med — category: verification
  Why: the spec says whatever can't be proven gets labelled unproven. The label is a dead end today. Assumption: most unproven items need one missing harness, not a new idea.
  Done when: for a planted unproven item (e.g. "reboot survival"), a lane writes the harness, runs it and flips the label to proven. Anything that needs an install is queued for one yes.

- **Open each session with "what changed in me"** — FEATURE — value 4 — effort S — risk low — category: user value
  Why: the user asked for installs to queue for one yes, which implies they should know what the machine now does unasked. Self-edits that land silently erode that.
  Done when: the first reply of a session lists every self-edit since the last one, in under 8 lines. Each line gives the trigger, the effect and a one-key undo. A test with 3 planted edits finds all 3 listed.

- **Cap edit pace at the user's review rate** — SECURITY — value 4 — effort M — risk low — category: self-edit
  Why: churn caps are fixed numbers. The real limit is how many edits the user actually reads. Assumption: morning-card acks are logged.
  Done when: the allowed edits per week equal the trailing ack rate plus 1, and an unread backlog above that blocks new authority-class edits. A test with a zero-ack week lands only data-class edits.

- **Reject edits that raise standing cost** — PERFORMANCE — value 3 — effort S — risk low — category: self-edit
  Why: the hook p95 budget is an open question. A self-edit can add a poll, a watcher or an LLM routing call. Nobody measures the steady-state cost of an edit before it lands.
  Done when: every edit carries a before/after of CPU-seconds and model calls per trigger-day on the replayed log. An edit over +10% without a matching value gain is rejected.

- **Refuse to load an unattested trigger table** — SECURITY — value 5 — effort M — risk low — category: integrity
  Why: edit authority is fenced at write time. Nothing in the pack checks at load time that the running table is the one that passed the exam.
  Done when: the loader compares the table hash with a record of the last passing exam run. A hand-modified table falls back to the last attested one and prints one line saying so.

- **Run a deletion-first proposer** — FEATURE — value 3 — effort M — risk low — category: agents
  Why: the proposer lineage only adds. A specialist whose only move is removal pairs with the net-zero rule above. Assumption: some rules never fire usefully.
  Done when: nightly, it removes each rule in a clone and replays 30 days of events. Rules whose removal changes nothing are proposed for retirement with that evidence.

- **Compile the user's "never" lines into property tests** — FEATURE — value 4 — effort M — risk med — category: developer experience
  Why: steers are mined after the fact. The user has no way to say "nothing starts after 23:00 and nothing touches repo X" once and have every future self-edit held to it.
  Done when: a one-file constitution of plain sentences becomes executable checks, and a planted edit that violates one is blocked with the sentence quoted.

- **Fail an edit whose spec text is stale** — CLEAN — value 3 — effort S — risk low — category: docs
  Why: docs drift is one of the planted defect kinds in the exam. A self-modifying layer produces it constantly.
  Done when: the trigger table's reference page is regenerated from the table on each edit. An edit whose generated page differs from the committed one fails the gate.

- **wild — Merge the winning rules from two rival weeks** — FEATURE — value 4 — effort L — risk med — category: self-edit
  Why: the pack has tournaments of whole tables and blue/green epochs. Whole-table winners throw away the good rules inside the losing table. Assumption: rule-level credit from replay is reliable enough.
  Done when: two clones with different edits run a week against the same events. A merge keeps only rules that beat their counterpart, and the merged table beats both parents on the exam.

- **wild — Try every edit in the user's correction court first** — FEATURE — value 4 — effort M — risk low — category: taste
  Why: fm bench court holds the user's past corrections. Self-edits to when work starts or interrupts are exactly the taste the user has corrected before.
  Done when: an edit is replayed against the court cases tied to its area. Any case where the edit would repeat a past correction blocks it and names that correction.

- **wild — Make the modifier stake tokens on its predictions** — SECURITY — value 3 — effort M — risk low — category: self-edit
  Why: calibration scoring exists, but a wrong prediction costs the proposer nothing. Assumption: a budget that shrinks on losses curbs bad ideas better than a score does.
  Done when: each proposer lineage has a weekly proposal budget that falls on each reverted edit and recovers on each survivor. A lineage with three reverts in a row can no longer propose authority-class edits.

- **wild — Drill the amputation monthly** — FIX — value 3 — effort S — risk low — category: resilience
  Why: an out-of-band rescue exists in the ideas, but a rescue nobody has run is unproven by the spec's own rule.
  Done when: a scheduled drill in a scratch lane corrupts the live trigger layer, restores the golden snapshot with the rescue command alone, and logs the time taken. A failure shows on the morning card.

Next question: Which self-edits can the system apply with no human yes at all, and has anyone listed that set before the exam grades it?
Next question: How does the user find out that a self-edit hurt them, other than by being hurt?
