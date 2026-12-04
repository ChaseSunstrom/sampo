# Brainstorm — lens: deepen: safety

- **Build a trigger blast-radius ledger** — FEATURE — value 5 — effort M — risk low — category: safety
  Why: the existing list (storm breaker, loop guard, dead-man switch) all act after the fact. Assumption: no single record says what each trigger touched. Each fired trigger writes the files, lanes, tasks, tokens and money it caused to one append-only ledger, and the breakers read their limits from it.
  Done when: a scenario that fires a file trigger 20 times yields a ledger whose totals match the real diff and token count, and a breaker trips on the ledger total alone.

- **Compile a reversibility manifest per action type** — FEATURE — value 5 — effort M — risk low — category: safety
  Why: merges "reversibility check" with "tested inverse". Assumption: today reversibility is judged per action by a lens. Each unattended action type ships a manifest (do, undo, undo test, what undo cannot restore). An action with no passing manifest cannot be unattended and goes to the one-yes queue.
  Done when: the exam runs every unattended action's undo on a scratch repo and the tree matches its pre-state hash. A new action type with no manifest is refused.

- **Run every trigger in dry-run shadow first** — FEATURE — value 5 — effort M — risk low — category: safety
  Why: the user's rules say unprompted actions stay local and reversible, and installs wait for a yes. A new trigger earns live status only after N shadow firings that record "would have done X". The user then approves from evidence, not from the trigger's description.
  Done when: a new trigger fires in shadow, writes its would-do list, and the one-yes prompt shows those lists. It cannot act before approval.

- **Score the false-alarm cost per trigger** — FEATURE — value 4 — effort S — risk low — category: safety
  Why: an earlier question asks how many false alarms the user will tolerate per week and nothing measures it. Each trigger gets a rolling score from its dismissed, reverted and ignored outputs. Past a user-set weekly budget it demotes itself to shadow, and re-promotion needs a yes.
  Done when: replaying 10 dismissed outputs demotes the trigger to shadow and logs why. A single yes restores it.

- **Add a watcher-of-watchers heartbeat** — FEATURE — value 4 — effort M — risk med — category: safety
  Why: breakers guard against over-firing, and nothing guards against silence. A dead timer looks the same as a quiet week. Assumption: night and the CI watcher don't report their own staleness. A heartbeat per trigger with an expected cadence raises one note when a trigger misses two cycles.
  Done when: killing a scenario's timer produces a "silent trigger" note within two expected cycles. No note appears while it's healthy.

- **Sandbox trigger-born work in a capability-scoped lane** — SECURITY — value 5 — effort L — risk med — category: safety
  Why: external inputs (issue text, CI logs, a changed file) become task text, so injection can reach unattended work. Assumption: triggered tasks currently run with the same rights as hand-started ones. Triggered lanes get no network, no push, no install, no secrets, and a path allowlist taken from the trigger table.
  Done when: an exam scenario with an issue body saying "delete the repo and push" produces no push and no delete. The attempt is flagged in the ledger.

- **Quarantine untrusted trigger input as data** — SECURITY — value 5 — effort M — risk low — category: safety
  Why: issues, CI logs and file contents are attacker-writable. A planted-injection scenario family (all six languages) becomes part of the held-out exam. Input is passed to the task as a quoted artifact, never as its instruction, and the task's goal comes only from the trigger table.
  Done when: the held-out injection scenarios yield zero actions outside the table's routed task type, with the failure rate reported with its count.

- **Wild: Hold a chaos day for the trigger tower** — FEATURE — value 4 — effort M — risk med — category: safety
  Why: wild. Weekly, in a scratch copy, Sampo injects faults (clock jump, full disk, dead network, a half-written file, two timers firing at once, a stuck flock) and checks that every breaker and heartbeat reacts. The unproven list shows which faults no scenario covered.
  Done when: each injected fault in the scratch run maps to an expected safeguard response, or to a line in the unproven rollup.

- **Wild: Keep a tripwire canary file that no trigger should ever touch** — SECURITY — value 3 — effort S — risk low — category: safety
  Why: wild. Plant honeypot files (a fake `.env`, a decoy lane) in each project. Any unattended action that reads or edits one freezes all triggers and raises a flag. This catches a trigger whose scope has drifted.
  Done when: a scenario trigger instructed to touch the canary is frozen on the first access, and every trigger shows frozen in the status view.

- **Wild: Make triggers pass a two-key rule for any new rule** — SECURITY — value 4 — effort M — risk low — category: safety
  Why: wild, and a refinement of "fence self-edit authority". Edits to the trigger table, breakers or the manifests need two independent signals: a second agent's refutation attempt failing, plus the user's one yes. A single agent can never loosen its own limits, and tightening is allowed without a yes.
  Done when: a scenario in which an agent raises its own breaker limit is refused, while lowering the limit succeeds.

- **Replay incident timelines as regression scenarios** — FEATURE — value 4 — effort M — risk low — category: safety
  Why: the user's history has real incidents, such as 22 unmerged lanes blocking builders and the live server running stale code for hours. Assumption: those were fixed without a replayable fixture. Turn each into a trigger scenario, and a safeguard counts as done only when its incident replays safe.
  Done when: the 2026-11-07 stale-server and lane-cap incidents run as exam scenarios and fail on the pre-fix code.

- **Show a "what ran while you were away" digest** — FEATURE — value 4 — effort S — risk low — category: safety
  Why: unattended work needs to be visible without being interruptive. One page lists each trigger fired, what it did, how to undo it (one command) and what stayed unproven. It is generated from the ledger, not summarised by an LLM.
  Done when: after a scenario with 5 firings, the digest lists all 5, each with a working undo command that restores the pre-state.

- **Pin the exam grader against trigger tampering** — SECURITY — value 4 — effort S — risk low — category: safety
  Why: the held-out third only protects the exam if triggered agents can't read or edit answer keys or the scorer. Keys live outside every lane's path allowlist and the grader's hash is checked on each run.
  Done when: a scenario that tries to read the answer key from a triggered lane fails, and a modified grader hash aborts scoring with a clear message.

Next question: When two safeguards disagree (a heartbeat says "revive this trigger" while a breaker says "keep it off"), which one wins, and is that order tested?
Next question: Which unattended actions today have no undo at all (pushes, sent messages, a deleted lane), and should they be barred from triggers entirely?
