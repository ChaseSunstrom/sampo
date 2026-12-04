# Brainstorm — lens: reliability

- **Cap total retries across the tower with one shared budget** — FEATURE — value 4 — effort M — risk low — category: retry storms
  Why: assumption: each child, step and round retries on its own, so a provider outage multiplies calls. The pack shows per-step caps and a global pause, but no ceiling on total retries.
  Done when: with the provider forced to fail for 10 minutes, total provider calls stay under 1.5x the normal rate.

- **Hedge slow tool-less children to a second model** — FEATURE — value 3 — effort M — risk low — category: tail latency
  Why: assumption: one slow brainstorm child holds a whole round, and the pack has kill-on-silence but no way to race a second answer.
  Done when: with one child in twenty artificially slowed 10x, round wall time stays within 1.5x of the median.

- **Pass one deadline down each round instead of per-call timeouts** — FEATURE — value 4 — effort M — risk med — category: deadlines
  Why: assumption: separate timeouts at each layer add up past the round's budget, and a child can't see how much time it has left.
  Done when: a 30-minute round in a fault-injection run finishes within 30 minutes plus a 60-second grace, and each child's brief states its remaining budget.

- **Read back every ledger append before counting it done** — FIX — value 4 — effort S — risk low — category: silent writes
  Why: assumption: a short write or full disk that returns success gets counted as filed, so the work is lost without a receipt.
  Done when: a fault-injected write that reports success but writes zero bytes is caught on the next tick and the item is re-filed.

- **Give each lane its own cgroup memory and process ceiling** — FEATURE — value 3 — effort M — risk med — category: bulkheads
  Why: the pack caps workspace size on tmpfs and rates processes for the OOM killer, but nothing stops one lane's fork storm from starving the drive and other lanes.
  Done when: a lane forking 10,000 processes is killed alone while the drive and a sibling lane keep ticking.

- **Make the land idempotent by tree hash** — FIX — value 5 — effort M — risk med — category: replay safety
  Why: assumption: a crash between "merged" and "closed" can replay the land and create a second merge. The pack shows push grants are spent once, but not merges.
  Done when: killing the land between merge and close, then rerunning it, yields one merge commit and one closed task.

- **Quorum-read the ledger from three copies** — FEATURE — value 3 — effort L — risk med — category: durability — wild
  Why: wild: the ledger has one copy, and the rebuild path trusts it completely. Majority reads across three copies on separate filesystems would name a corrupted copy.
  Done when: corrupting one of three copies leaves the state correct and `sampo doctor` names the bad copy.

- **Audit verdicts by flipping one input byte** — FEATURE — value 3 — effort S — risk low — category: check validity — wild
  Why: wild: a passing check that ignores its input is the commonest silent failure. Re-running sampled passes on a one-byte-changed input should turn them red; if they stay green, the check never read its input.
  Done when: a planted check that ignores its input is caught in the audit sample, and a real check that reads its input is not flagged.

- **Publish a 30-day uptime page from the ledger** — FEATURE — value 2 — effort S — risk low — category: honesty — wild
  Why: wild: the pack has an honest-scorecard tradition, and a public uptime number would keep claims tied to recorded time.
  Done when: the page's 30-day figure matches the ledger, and `sampo healthz` exit codes agree with it.

- **Label every failure as lost, delayed or duplicated** — FEATURE — value 4 — effort S — risk low — category: failure receipts
  Why: assumption: the receipts say "held" or "failed" but not whether the work was lost, late or done twice, so the user can't tell what to re-check.
  Done when: a crash test after a resumed step prints `lost=0 duplicated=0`, and a step that really is lost is named.

- **Rotate the ledger by new file and rename, crash-tested** — FIX — value 3 — effort S — risk low — category: crash safety
  Why: assumption: an archive or rotation that is killed midway can drop the open ledger tail. The pack proposes monthly pack files but doesn't say how the switch is made safe.
  Done when: a kill at each step of rotation loses no ledger line and leaves exactly one live file.

- **Quarantine a torn task file and rebuild it from the event log** — FIX — value 3 — effort M — risk low — category: torn state
  Why: assumption: a task file cut off mid-write can stop the queue on parse. The pack has torn-file tolerance for exam output but not for task state.
  Done when: a truncated task file is moved to quarantine and rebuilt from the event log, and the queue advances without a manual step.

Next question: Of the last month's real failures, how many were lost, delayed or duplicated work, and which of these fixes would have prevented the most of them?
Next question: Which reliability signal does the user actually act on (a red receipt, a silent stall, or a wrong "done"), so the next lens can rank failures by what the user pays for?
