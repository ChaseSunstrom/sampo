# Brainstorm — lens: lead session turns: what the Opus lead still does by hand

- **Strip normal-ops tooling from the Opus lead profile** — SECURITY — value 5 — effort M — risk med — category: lead controls
  Why: This lens answers the earlier question: plan-gate retries, five accept audits, re-queuing, flake diagnosis, disk care and guard-dodging scripts are the hand-turn sources to meter first. If the lead lacks default Read/Bash/Grep during normal ops, those chores become routed exceptions, not hand turns.
  Done when: a standard task lands with zero lead tool calls under the normal-ops profile, and any attempted tool call emits a task/event instead of executing.

- **Turn plan-gate retries into a pre-filled evidence contract** — FIX — value 5 — effort M — risk low — category: plan gate
  Why: 3–4 refused rounds per M plan come from missing confidence wording, Undo lines and rival read; the lead currently hand-writes and retries prose. A local card should assemble the contract from diff, test receipts and accepted-plan history before submission.
  Done when: replayed M plans pass plan-gate on first submission with no lead-written confidence, Undo or rival-read text.

- **Make clean accepts audit-free with standing exception checks** — CLEAN — value 5 — effort M — risk low — category: acceptance
  Why: Five audit texts per accept consume lead turns, and close-field typos fall to hand close. Make the five audits into standing deterministic checks that only need lead sign-off when one fails.
  Done when: a clean lane closes with zero free-form audit texts and zero lead audit turns; only a failed check creates an exception card.

- **Issue scoped guard exception tokens instead of lead workaround scripts** — FIX — value 5 — effort M — risk med — category: guard friction
  Why: The lead writes scripts to dodge guard false refusals; the awk `>` case and 73 timeout skips show denials create manual work. If a safe command is denied, the guard should issue a one-shot scoped permit or sanitized equivalent, logged.
  Done when: the recorded awk refusal and similar cases complete via a logged exception token, with no lead-authored script in the replay.

- **Give parked lanes machine-evaluable wake conditions** — FIX — value 5 — effort M — risk med — category: parked lanes
  Why: The lead re-queues parked lanes; conflicts parked 11+ lanes and one flake parked 16. Each parked lane should emit a machine condition such as trunk-green@hash, free-disk>10GB or flake-verdict=environment.
  Done when: after a synthetic blocker clears, 16 flake-parked lanes resume without lead turns and no manual re-queue.

- **Run a process supervisor that owns builder relaunch after reboot** — FIX — value 5 — effort M — risk med — category: recovery
  Why: Reboots killed every builder; recovery is `sampo recover`, but the lead relaunches each builder and re-reads its brief. Durable launch receipts plus a local supervisor should restart from compact checkpoints.
  Done when: after a simulated reboot, all lanes resume with no lead turns and no full brief re-read, verified by transcript.

- **Add a local lead interpreter that returns typed decisions before Opus sees raw state** — PERFORMANCE — value 5 — effort M — risk med — category: lead context
  Why: Opus reads reports, land summaries, park reasons and flake diagnosis. JARVIS local models can classify events into typed decisions — resume, block, exception, cost-overshoot — with evidence hashes.
  Done when: in a replayed day, Opus receives fewer than 10 interpretation events, each typed, and no lead turn parses raw log prose.

- **Gate review rounds on a typed fix ledger, not lead hand relaunch** — FIX — value 5 — effort M — risk low — category: review
  Why: Builders return, reviewers find issues, fix rounds happen, and security fixes need 2–4 rounds; the lead currently launches reviewers and reads findings. Structured findings plus a fix ledger can run the loop unattended.
  Done when: a replayed lane with two review rounds lands with zero lead turns between rounds, and reviewer findings are structured events.

- **Charge a visible hand-turn tax and auto-file an antibody for every manual chore** — FEATURE — value 5 — effort M — risk med — category: self-improvement
  Why: The lead still does repeated chores by hand. Every manual lead turn in a chore class should be metered, priced, and after two occurrences auto-converted into a card, command or test with a replay.
  Done when: a replayed session where the lead manually re-queues or runs disk care produces an auto-filed macro test that passes next time, and the Board shows the hand-turn tax.

- **Run the lead in court mode: it can only approve, veto, or escalate** — FEATURE — value 4 — effort M — risk high — category: lead control
  Why: wild. The user wants work done without running commands; hand chores should be structurally impossible. In court mode, any tool call from the lead becomes a filed appeal handled by local models/cards; the lead only rules.
  Done when: a full task lands with zero lead tool calls, and a simulated lead tool attempt creates an appeal event rather than executing.

- **Prosecute manual labor after every run** — CLEAN — value 4 — effort M — risk med — category: accountability
  Why: wild. A post-run prosecutor agent should file a hand-turn crime for each avoidable lead chore turn, requiring an antibody — card, command or test — before the run can be marked clean.
  Done when: a run with an avoidable lead hand turn fails a conformance check until a linked auto-fix is added.

- **Start each lead run with a hands-off budget that revokes tools when spent** — PERFORMANCE — value 4 — effort S — risk med — category: lead discipline
  Why: wild. Make hand turns scarce and measurable: default N hand turns per run; each spent turn reduces budget; at zero, tools are revoked and remaining work must route to pipelines or local models.
  Done when: a default replayed task completes with unspent budget, and a forced block at zero produces an exception sheet instead of more lead tool calls.

Next question: What is the measured hand-turn cost of plan-gate retries versus accept audits in the last 100 runs, so we kill the biggest source first?
Next question: Which lead tool calls does the user truly want Opus to keep, so the capability-stripped profile is not too aggressive?
