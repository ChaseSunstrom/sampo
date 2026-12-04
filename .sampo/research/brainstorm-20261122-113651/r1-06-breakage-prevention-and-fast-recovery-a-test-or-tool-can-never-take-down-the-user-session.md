# Brainstorm — lens: breakage prevention and fast recovery: a test or tool can never take down the user session

- **Refuse merges containing conflict markers or syntax-breaking debris** — FIX — value 5 — effort S — risk low — category: merge safety
  Why: evidence — a WIP merge committed conflict markers into cli.py, causing a SyntaxError that turned 77 test classes red.
  Done when: a test injects `<<<<<<<` or a broken Python block and the land gate rejects it before commit.

- **Classify class-wide reds as environment before blaming lanes** — FIX — value 5 — effort M — risk low — category: flake attribution
  Why: evidence — the shape cull parked 16 of 16 lanes for a class red in every subset tree, with no lane at fault.
  Done when: a red present in all subset trees yields `environment_red` and parks zero lanes.

- **Isolate every lane’s build and test cache** — FIX — value 5 — effort M — risk low — category: hermetic builds
  Why: evidence — two checkouts shared one cargo target dir, a stale binary by mtime flaked and parked 16 lanes.
  Done when: two lanes run the same flaky test concurrently on one machine and neither poisons the other’s target dir.

- **Cap every test and tool process with resource ceilings** — FEATURE — value 5 — effort M — risk med — category: resource safety
  Why: evidence — load ~40 on 16 CPUs, disk fell to 2.6 GB from caches, and slow hooks caused timeouts.
  Done when: a runaway build or test hits its disk, memory, process, or time ceiling without making the desktop unresponsive.

- **Run module-scoped shape canaries before every train** — FIX — value 4 — effort S — risk low — category: shape safety
  Why: evidence — shape tests for hook modules were not run by the lanes that touched them, and trunk reds were found hours later.
  Done when: a lane adding a module-level regex to a hook module fails its canary before train entry.

- **Bound advisory hook latency and allow safe skipping** — PERFORMANCE — value 4 — effort M — risk med — category: hook resilience
  Why: evidence — 368 slow PreToolUse hooks, state-stage mean 1.2 s, 73 timeouts skipped notes, and a stat walk over 3,500 brief files blew up under contention.
  Done when: under load 40, advisory hooks have p99 under 100 ms and never stat the full brief store.

- **Tie cache reaping to live free disk** — FIX — value 4 — effort S — risk low — category: disk pressure
  Why: evidence — 65 GB of lane folders sat under a 91 GB cap while only 5 GB was free, and disk once hit 2.6 GB.
  Done when: with 5 GB free, Sampo reclaims at least 10 GB before starting a lane and never starts one below a 10 GB floor.

- **Journal land closes and worktree leases for reboot replay** — FEATURE — value 5 — effort M — risk med — category: crash recovery
  Why: evidence — two reboots killed the land and builders; 60 merged lanes were left open with 10 GB of worktrees.
  Done when: after a forced reboot, Sampo automatically replays queued closes and reclaims stale worktrees without the lead relaunching builders.

- **Parse command intent as an AST before guard decisions** — SECURITY — value 5 — effort M — risk med — category: parser safety
  Why: evidence — the Bash guard read a `>` inside a single-quoted awk program as a redirect into Sampo state, and a payload-cwd guard hole was later found.
  Done when: a red-team corpus of shell commands with embedded `>`, `$()`, and quoted state paths produces no false state-write denials.

- **Quarantine all test and tool output as untrusted data** — SECURITY — value 4 — effort S — risk low — category: injection fence
  Why: assumption — the pack flags untrusted-text sinks and injection scans; test output reaching hooks or ledgers could trigger state writes.
  Done when: test output containing `sampo task create`, a prompt, or a card call performs no action unless explicitly approved.

- **Track recovery time per breakage class** — FEATURE — value 4 — effort M — risk low — category: recovery SLO
  Why: evidence — flake parks, conflict-marker SyntaxErrors, and reboots all cost hours; there is no measured restore target.
  Done when: the Board shows p95 restore time per class and a release check fails if the worst class worsens by 20 %.

- **Run first-run and high-risk tools in a sacrificial canary clone** — FEATURE — value 5 — effort L — risk med — category: canary containment
  Why: wild — evidence — desktop session lost 3x, a WIP merge broke trunk, and a shared-cache flake parked 16 lanes.
  Done when: a tool injected to kill the user session or corrupt home dies only inside the canary clone and triggers automatic quarantine.

- **Put unattended Sampo work in its own resource domain** — FEATURE — value 5 — effort M — risk med — category: session shield
  Why: wild — evidence — a mocked pid reached os.killpg as 1, load ~40 slowed hooks, and cargo caches consumed disk.
  Done when: an OOM, CPU storm, or disk-filling build kills or throttles only processes in the Sampo domain, with no desktop process affected.

- **Treat user-session health as a live tripwire** — FEATURE — value 5 — effort M — risk med — category: session guard
  Why: wild — evidence — desktop session was lost 3x, load ~40 slowed hooks, and cargo caches consumed disk.
  Done when: Sampo suspends heavy work within 2 seconds if desktop latency, OOM, or process-group signals cross a threshold, while the desktop remains usable.

- **Resume relaunched builders from a compact receipt** — PERFORMANCE — value 4 — effort M — risk low — category: fast recovery
  Why: evidence — after reboots, every builder must be relaunched by the lead, which re-reads its brief from scratch.
  Done when: a relaunched builder resumes with under 5 % of the fresh-brief context and takes the same next action.

Next question: Does the close gate already have one source of truth for red that the shape canary and flake classifier can both write to, or is select.md still hand-kept?
Next question: Which advisory hooks are safe to skip under latency pressure without weakening the safety guard, so the hook fast path can be defined?
