# Brainstorm — lens: reliability

- **Rehearse the pending pacman upgrade before it lands** — FEATURE — value 4 — effort M — risk low — category: host drift
  Why: assumption: the box is Arch (pacman note in T-0325, hardened kernel), so a Python or libc bump can break hooks and `.pyc` caches overnight. The pack shows live code drifting from its start state (stale page server, stale plugin names). A `checkupdates` diff against watched packages (python, git, systemd, sqlite) would flag those before `-Syu`.
  Done when: with a faked `checkupdates` listing a python minor bump, `sampo doctor` prints a "rehearse first" line naming the package, and a test pins it.

- **Run the suite nightly on the next Python with deprecations as errors** — PERFORMANCE — value 3 — effort S — risk low — category: forward compat
  Why: assumption: the stdlib-only Python code base is exposed to removals. Idle hardware exists, and the suite is already split by affected module.
  Done when: a seeded `import imp`-style use in a fixture makes the nightly job file one task with the module name.

- **Rank processes for the OOM killer so the Ward and drive outlive lanes** — FIX — value 4 — effort S — risk low — category: resilience
  Why: assumption: the 22-lane pile-up and heavy local models can trigger OOM, and the default victim is the largest process. Setting `oom_score_adj` in lane spawn and systemd units protects the guard and the drive.
  Done when: a test spawns a lane and a drive and reads back `/proc/<pid>/oom_score_adj` with lane > drive > Ward.

- **Watch model-ID sunsets and test the fallback chain** — FEATURE — value 4 — effort M — risk med — category: provider drift
  Why: the pack records Claude Code dropping its 5-hour window, which changed SESSION_K, so provider facts rot. IDs such as `claude-sonnet-5-5` are hard-wired into Kalevala steps. A weekly probe of each configured ID, plus a forced-failure run of the fallback, would catch a retired ID.
  Done when: with a configured ID stubbed as "not found", a Kalevala step runs on the declared fallback and the receipt names it.

- **Tell a provider outage from a Sampo fault before it counts as a strike** — FIX — value 4 — effort M — risk med — category: failure taxonomy
  Why: the commits show timeouts booked at the cap and "held after two failures". An outage or network blip shouldn't hold a tower or trip a breaker. Classify as network down, 5xx/overload, quota or local fault (tiny probe plus error text), and book only local faults as strikes.
  Done when: a replayed 529 burst leaves every tower unheld, and a replayed local crash twice does hold it.

- **Sweep orphan-spend after a parent dies** — SECURITY — value 3 — effort M — risk low — category: cost safety
  Why: assumption: `claude -p` children can outlive a killed drive, and the spend cap bounds only live sessions. Each child is tagged with a parent id and a per-hour reconcile kills and books unparented ones.
  Done when: SIGKILL of a fixture drive leaves zero children after one sweep and the orphan's spend appears in the ledger.

- **Probe the isolation primitives that the jail ideas assume** — SECURITY — value 4 — effort S — risk low — category: sandbox honesty
  Why: the boxes run `linux-hardened`, which often restricts user namespaces. Many ideas rely on read-only jails, offline probes and mirror clones. The doctor should test `unshare`/`bwrap`/landlock and say "jail unavailable, fallback X" rather than silently running unjailed.
  Done when: with user namespaces forced off in a fixture, the offline-probe feature refuses to claim "proven offline" and names the fallback.

- **Make notification payloads lock-screen-safe** — SECURITY — value 3 — effort S — risk low — category: privacy
  Why: the pack plans phone pages, voice briefs and morning cards, and a notification is published content that may be cached by a push relay. Send "2 things need you" plus an id, and keep repo names, finding text and secrets on the local page.
  Done when: a payload linter fails any outbound notification containing a path, a token-shaped string or a finding title.

- **Show a stale-forecast state on every predictor card** — FEATURE — value 3 — effort S — risk low — category: UI trust
  Why: the live page showed old code for hours without telling anyone. Each forecast card should carry generator-last-ran, grey out past twice its cadence, and say "not updated since 14:02" instead of a calm green.
  Done when: a screenshot test with a frozen clock shows the grey state and the age text at 2× cadence.

- **Watch child streams for silence, not only wall time** — FIX — value 3 — effort M — risk low — category: hang detection
  Why: Kalevala sessions are booked as timeouts at the cap, which hides a hang at minute one. A child silent for N minutes while the process is alive is killed early, with its partial output kept.
  Done when: a fixture child that goes silent after one line is killed within the silence window and its line is filed.

- **Cap child workspace size on tmpfs** — PERFORMANCE — value 3 — effort S — risk low — category: capacity
  Why: children live under `/run/user/1000`, a RAM-backed mount. A runaway child can fill memory-backed space and starve the Ward. A pre-spawn free-space check and a per-child quota with a clear refusal would prevent that.
  Done when: a fixture writing past the quota is stopped with a named reason, and the Ward still answers.

- **Wild: Run a scheduling-jitter canary as the box's pulse** — PERFORMANCE — value 3 — effort S — risk low — category: load sensing
  Why: wild. A tiny low-priority loop measures how late it wakes. Rising lateness means the user's machine is struggling, so lanes admit fewer builders. This is a direct signal that PSI-style stats only approximate.
  Done when: under an injected CPU hog, the canary's p95 lateness crosses its threshold and lane admission drops by a stated amount.

- **Wild: Restart long-lived processes by their own mortality table** — FEATURE — value 3 — effort M — risk med — category: rejuvenation
  Why: wild. Record how long each process class (drive, page server, watchers) lives before leaks, stale code or wedging. Restart at the empirical hazard peak, in a quiet moment, instead of waiting for the hand restart.
  Done when: a simulated class with a known 20-hour leak is restarted before hour 20 without losing a queued task.

- **Wild: Heartbeat between the user's machines through a git ref** — FEATURE — value 3 — effort M — risk med — category: peer watch
  Why: wild; assumption: the user has more than one machine. Each pushes a timestamp-only ref, and the other raises a plain-text "box B hasn't ticked in 6h" at session start, with no new service and no content shared.
  Done when: a fixture remote with a 7-hour-old ref makes the other side print the warning, and the ref contains no file content.

Next question: Which Sampo processes have died unexpectedly in the last 30 days, and which of those would an external pulse have caught earlier than the user?
Next question: Which host-side facts (Python, pacman, model IDs, Claude Code behaviour) changed under Sampo in the last quarter, and does any check watch for the next one?
