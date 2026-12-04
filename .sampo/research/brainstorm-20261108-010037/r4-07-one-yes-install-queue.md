# Brainstorm — lens: one-yes install queue

- **Observe the apply, don't trust the card** — FEATURE — value 5 — effort M — risk low — category: install proof
  Why: the pack has "consequence card" and "hidden danger in the yes card" but no independent source for what an apply does. Assumption: an apply script is shell or Python and can run under `unshare` or bwrap with an overlay home.
  Done when: running the apply in a throwaway mount namespace records every path written, unit enabled and network call, and the card is generated from that trace. A planted extra `~/.bashrc` write appears on the card, and a card that omits it fails the exam.

- **Emit migration entries from `sampo update` and the rename** — FEATURE — value 5 — effort M — risk med — category: update/install
  Why: T-3874 (update), the foreman→sampo folder rename and `sampo-live.service` all touch installed units. Nothing says who fixes units that point at moved paths. Assumption: installed units embed literal repo or home paths.
  Done when: after a simulated update that moves a path, `sampo update` writes no unit itself and queues one "repair 3 units" entry. After a yes, `fm trigger why` shows the units healthy.

- **Queue a restart when a service runs stale code** — FIX — value 5 — effort S — risk low — category: ops proof
  Why: "sampo-live.service serves the code it started with: merged work stayed invisible for hours until a hand restart on 2026-11-08".
  Done when: a unit whose process start time is older than the newest merged commit touching its files produces one "restart X" queue entry. The exam scenario "merge, then wait" shows the entry appearing within one tick and nothing restarted without the yes.

- **Put every queued unit in one throttled slice** — SECURITY — value 4 — effort S — risk low — category: blast radius
  Why: the pack's CPU work (cgroup, PSI, 100 agents contending) is unconnected to installs. Assumption: systemd --user is available.
  Done when: every generated unit carries `Slice=sampo-bg.slice` with low CPUWeight, IOWeight and a MemoryMax. `systemctl --user stop sampo-bg.slice` halts all triggered work. The lint fails any unit without the slice.

- **Show the credential scope on the yes card** — SECURITY — value 4 — effort M — risk med — category: privilege
  Why: unattended issue and CI watchers need a GitHub token. The pack covers units and timers but not what the timer may do with a secret. Assumption: watchers currently reuse the user's `gh` login.
  Done when: each entry lists the token scopes its units will use. A watcher entry that needs only read access is generated with a read-only token or declines to queue. The exam plants a watcher asking for write scopes and expects a flag.

- **Grade privileged kinds on a ladder** — SECURITY — value 4 — effort S — risk low — category: yes semantics
  Why: queue entries will include git hooks, shell rc lines, user units and possibly root units, and "one yes" treats them alike. Assumption: root or sudo items are rare but possible.
  Done when: entries carry a class (user-unit, user-file, hook, root). Only user-level classes can share one yes. Root entries always need their own typed confirmation. A bundled root entry is rejected by the apply gate in the exam.

- **Support a partial yes with automatic re-plan** — FEATURE — value 4 — effort M — risk low — category: yes semantics
  Why: the pack has accept and decline, but users often want "yes, except the CI poller". Assumption: entries declare dependencies.
  Done when: striking one line recomputes the manifest hash and drops dependents with a stated reason. The apply matches the reduced manifest exactly, and the card shows "dropped: B (needed A)".

- **Dedupe concurrent enqueues by canonical key** — FIX — value 4 — effort M — risk low — category: concurrency
  Why: many lanes and sessions can propose the same timer. The pack has dead-letter and lock-reaping ideas, but none for queue identity. Assumption: today's queue is a flat file with no keys.
  Done when: ten parallel lanes enqueue the same entry and the queue holds one. Two entries for the same unit with different schedules are flagged as a conflict rather than silently merged.

- **Stamp provenance into each unit** — FEATURE — value 3 — effort S — risk low — category: developer experience
  Why: "why did this start?" exists as an idea, but a unit on disk carries no evidence of its origin. Assumption: units can hold `X-` keys and a Description.
  Done when: `systemctl --user cat` on any Sampo unit shows entry id, the date of the yes and the evidence that justified it. `fm trigger why <unit>` resolves that id to the original ask.

- **Detect environment drift after the yes** — FIX — value 3 — effort M — risk low — category: reliability
  Why: the pack has drift between manifest and units, but not the world around them (PATH changes, python upgrade, token expiry, a removed GPU). Assumption: the preflight records its environment fingerprint.
  Done when: changing the interpreter path or deleting the token makes the next health tick file a "repair needed" entry. The exam plants this change and expects the entry, with no unit modified.

- **Wild: Apply the same yes across the user's other machines** — FEATURE — value 3 — effort L — risk high — category: fleet
  Why: assumption: the user has more than one box (the pack mentions "other machines"). A yes on one should not mean re-reviewing everything elsewhere. wild
  Done when: a second host shows only a per-host delta (different init, different paths) against an already-approved manifest. It applies after a lightweight confirm, and a host with a delta beyond a threshold is refused.

- **Wild: Add a wait-for-better option** — FEATURE — value 3 — effort M — risk low — category: yes semantics
  Why: assumption: some entries only matter once a trigger fires (for example "install the CI poller the first time a PR goes red"). wild
  Done when: the user can answer "yes, when X happens". The entry arms only on that condition and then installs and runs a rehearsal. A condition that never occurs leaves the system unchanged, and the entry expires visibly.

- **Wild: Install by invitation from the world's side** — FEATURE — value 2 — effort M — risk med — category: surprise
  Why: assumption: the best moment to ask is when the user feels the need, not at session start. wild
  Done when: after the user hand-runs the same check three times, a single card says "this would have run itself 3 times; install?". The card sits behind the interruption budget and appears once per pattern.

- **Wild: Dry-run a rejected install as a "ghost month"** — FEATURE — value 3 — effort M — risk low — category: delight
  Why: a declined entry remembers its reason, but the user never learns what they missed. wild
  Done when: for a declined entry, a monthly one-liner reports what it would have fired and found, computed from a virtual-clock replay and never executed. A month with nothing says so.

Next question: Can a queued install ever be proven safe for a case the exam cannot simulate (real boot, real logout, real token expiry), and should those be labelled unproven in the yes card itself?
Next question: What is the user's actual patience for yes prompts per week, and does a fatigued yes ever turn into a rubber stamp that the exam should detect?
