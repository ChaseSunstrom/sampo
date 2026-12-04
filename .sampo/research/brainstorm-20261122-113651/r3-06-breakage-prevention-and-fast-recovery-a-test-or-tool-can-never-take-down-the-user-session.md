# Brainstorm — lens: breakage prevention and fast recovery: a test or tool can never take down the user session

- **Protect the user session as an OS-level cgroup target** — SECURITY — value 5 — effort L — risk med — category: session safety
  Why: a mocked Popen pid reached `os.killpg` as 1 and SIGKILLed the user’s desktop session 3 times; load ~40 on 16 CPUs means any runaway test can also starve the interactive session.
  Done when: a CPU/fork-bomb/OOM chaos run inside Sampo’s cgroup leaves the user cgroup responsive and Sampo’s load shed, with zero signals outside its cgroup.

- **Run a user-session canary as a first-class protected target** — SECURITY — value 5 — effort M — risk med — category: session safety
  Why: the desktop session was lost 3 times and the machine rebooted twice, but no standing check treats “the user can still type and run a command” as a Sampo SLO.
  Done when: under a 5-minute chaos run, the canary user process remains responsive and Sampo pauses heavy work within 2 seconds of canary latency crossing a threshold.

- **Journal every lane edit as a durable patch before it can die** — FIX — value 5 — effort M — risk low — category: fast recovery
  Why: two reboots killed the land, every builder, and 19 lanes of unsaved work; recovery forced the lead to re-read briefs from scratch.
  Done when: `kill -9` of a builder mid-edit, followed by reboot and `sampo recover`, restores the exact diff and resumes the same lane without re-reading the brief.

- **Cap red blast radius before it parks the fleet** — PERFORMANCE — value 5 — effort M — risk med — category: red recovery
  Why: one shared cargo-target flake parked 16 lanes; one SyntaxError from a WIP merge turned 77 test classes red; shape tests red on trunk were found hours later.
  Done when: a red that would mark more than 5 lanes red triggers an automatic train pause, one diagnostic replay, and one environment task instead of many lane parks.

- **Detect shared build caches and auto-inject lane isolation** — FIX — value 4 — effort S — risk low — category: flake prevention
  Why: two checkouts sharing one cargo target dir produced a stale binary by mtime and parked 16 lanes.
  Done when: two concurrent lanes with the same default target dir run with separate `CARGO_TARGET_DIR`/test caches automatically, and `sampo doctor` reports no shared mutable cache.

- **Test guard command grammar against shell edge cases** — SECURITY — value 4 — effort M — risk low — category: guard safety
  Why: the Bash guard read `>` inside a single-quoted awk program as a redirect into Sampo state; headless resolver runs were refused because `.claude` paths looked sensitive.
  Done when: a regression farm of at least 100 shell constructs, including awk redirects, heredocs, backticks, subshells, env prefixes, and `.claude` paths, has stable expected verdicts and any guard change must pass it.

- **Fail guard state to the last verified snapshot** — PERFORMANCE — value 4 — effort S — risk low — category: hook latency
  Why: 368 slow PreToolUse hooks, state stage mean 1.2 s, and 73 timeouts skipped notes such as card hints and test-first because the stat walk over 3,500 briefs blew up under load.
  Done when: under load with state-stage p95 > 3 s, hooks return a cached verified verdict and log an async refresh, with zero skipped notes and no unsafe allow.

- **Auto-shed disk pressure without dropping close state** — PERFORMANCE — value 4 — effort M — risk low — category: disk recovery
  Why: disk fell to 2.6 GB free, lane cargo cap ignored 5 GB free while 65 GB of lane folders sat under a 91 GB cap, and land restarts left 60 merged lanes open with 10 GB of worktrees.
  Done when: simulated disk pressure reaps lane caches/worktrees by LRU, keeps all queued closes intact, and resumes builders without a manual land restart.

- **Tombstone every dead lane with a recoverable diff and next step** — FEATURE — value 4 — effort S — risk low — category: fast recovery
  Why: reboots killed 19 lanes of unsaved work; recovery is one `sampo recover`, but the lead must relaunch builders and re-read briefs.
  Done when: after `kill -9` of a builder, `sampo doctor` shows a tombstone within 5 seconds containing the last diff, log tail, resume command, and the exact blocker if any.

- **Shield the session while the user is working** — FEATURE — value 4 — effort M — risk med — category: session safety
  Why: wild: the user wants Sampo to act without commands but also does not want it to interfere; reboots and desktop loss show the system should sense the user’s presence, not assume background freedom.
  Done when: active user input automatically suspends Sampo’s heavy writes/tests within 2 seconds, and Sampo resumes only after an idle window or explicit `sampo go`.

- **Run a standing chaos fuse that breaks Sampo, not the session** — SECURITY — value 4 — effort M — risk med — category: chaos recovery
  Why: wild: the pack records killpg(1), lost desktops, reboots, and corrupted close state, but there is no permanent exam proving the system cannot take down the user.
  Done when: a nightly chaos suite attempts fork bomb, OOM, disk fill, network storm, `kill -9`, and bad-pid kills; CI fails if the user canary dies or recovery takes over 60 seconds.

- **Jail every test, tool, and card in the OS-native sandbox** — SECURITY — value 4 — effort L — risk med — category: portable isolation
  Why: wild: the current confinement is path/cwd keyed and had a hole; the requirement is any repo, any harness, and any model, so the blast boundary must be OS-level, not Sampo-only.
  Done when: on Linux and macOS, a malicious card/test attempting to write outside its lane, signal the user session, or escape its cache is denied, logged, and recorded in the conformance suite.

Next question: Does this Arch box and macOS target allow per-user cgroup OOM priority, PID namespaces, and Landlock/seatbelt without root, and what is the minimum fallback that still proves user-session survival?
Next question: Can the close gate, Board, and doctor all read one generated red-scope receipt (tree hash, resource domain, isolated replay result) instead of hand-kept `select.md`?
