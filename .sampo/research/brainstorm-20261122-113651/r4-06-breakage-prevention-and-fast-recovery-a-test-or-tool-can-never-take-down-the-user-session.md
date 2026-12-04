# Brainstorm — lens: breakage prevention and fast recovery: a test or tool can never take down the user session

- **Isolate every tool in a PID namespace** — SECURITY — value 5 — effort M — risk med — category: process isolation
  Why: a mocked Popen pid reached `os.killpg(1)` and killed the user’s desktop session 3x; a PID namespace makes the namespace leader the only killable PID 1.
  Done when: a canary tool inside the namespace runs `kill -1`, the real user-session canary survives, and the tool is quarantined.

- **Protect the user session with an activity-aware QoS slice** — FEATURE — value 5 — effort M — risk med — category: session QoS
  Why: load ~40, 2.6 GB free, slow hooks and reboots show Sampo can starve the machine; the user’s words mean “do not make me wait or risk my session while I work.”
  Done when: a stress lane hits its CPU/memory/IO limits and a user typing or GPU app causes Sampo to pause within 2 s while session latency stays under threshold.

- **Require a blast-radius manifest for every test and tool** — FEATURE — value 5 — effort M — risk med — category: test contract
  Why: a shared cargo target and stale binary parked 16 lanes; conflict markers turned 77 classes red; awk `>` was misread as a state write. Undeclared usage should be a hard breakage.
  Done when: a test writing an undeclared cache, env var, port or file is killed, filed with the exact path, and its lane is not blamed.

- **Seal every failure into a one-command recovery packet** — FEATURE — value 5 — effort M — risk low — category: fast recovery
  Why: reboots killed the land, 19 builders and the card loop; recovery exists, but the lead still relaunches and re-reads briefs. A packet should make recovery a command, not a diagnosis.
  Done when: after a crash or reboot, `sampo recover --packet ID` reaps orphans, restores worktree state, and prints the next step without another user command.

- **Reap Sampo orphans before they hold user resources** — FIX — value 4 — effort M — risk low — category: process hygiene
  Why: a land restart left 60 merged lanes open and 10 GB of worktrees; reboots killed builders. Detached Sampo trees can hold locks, ports and caches long after their owner died.
  Done when: killing a supervisor or lane leaves zero Sampo orphans, zero held lock files, and zero abandoned worktree leases within 5 s.

- **Keep a cache ownership ledger** — FIX — value 5 — effort M — risk low — category: cache isolation
  Why: two checkouts sharing one cargo target produced a stale binary; lane folders held 65 GB while free disk was 5 GB. Owner-keyed cache paths stop cross-lane contamination.
  Done when: two lanes attempting the same cache path get one owner and one refusal, and stale artifacts are identified by owner and tree hash, not mtime.

- **Diff and revert env/config changes outside the job** — SECURITY — value 4 — effort M — risk low — category: environment safety
  Why: headless runs were refused on sensitive `.claude` paths and the guard misread shell syntax; tools that mutate PATH, shell rc, git config or package config can break the user’s environment more than code.
  Done when: a test changing `PATH`, `~/.gitconfig`, npm/cargo config or shell rc outside its workspace is reverted and produces an incident naming the file.

- **Issue session-immunity certificates for unattended tools** — FEATURE — value 5 — effort L — risk med — category: safety proof
  Why: kill-site bugs and security gates show static guards are not enough; unattended tools should prove they cannot signal the user session or write outside their declared blast radius.
  Done when: a tool with an unsigned kill path or undeclared user-session write is refused in unattended mode and the missing certificate section is named.

- **Reserve GPU and interactive I/O for the user** — FEATURE — value 4 — effort M — risk high — category: device QoS
  Why: JARVIS and the GPU box run free local models while the user edits, watches video or copies files; heavy runs can consume the resources the session needs.
  Done when: launching a GPU app or starting a copy while a local model runs makes Sampo yield GPU/CPU/IO within 3 s without killing the user process.

- **Run high-risk tools in a sacrificial session ghost** — FEATURE — value 4 — effort L — risk med — category: wild sandbox
  Why: wild — the user’s session was lost 3x, so the fastest safe way to learn what a tool will break is to let it break a disposable session, not the real one.
  Done when: a tool that kills the ghost leaves the real user session alive and produces a ghost crash packet naming the failing command and resource.

- **Treat the user session as a paid tenant with a visible SLA** — FEATURE — value 4 — effort M — risk med — category: wild autonomy
  Why: wild — the user’s words demand speed, cheapness, no commands and no hours of breakage; making the session a tenant turns “do not hurt me” into a measured level whose breaches lower autonomy.
  Done when: a synthetic session-latency breach appears on the Board as an SLA breach and the next run’s autonomy dial is automatically reduced.

- **Add a time-machine panic key for safe resource state** — FEATURE — value 3 — effort L — risk high — category: wild recovery
  Why: wild — reboots, dropped closes and a 2.6 GB disk show recovery is slow; a panic key should restore the last known-good resource state without rebooting or touching user files.
  Done when: during a runaway test, one panic key returns CPU, disk usage and user-session latency to baseline in under 5 s and leaves no Sampo process holding resources.

Next question: If the per-run ceiling is zero user-session incidents plus a 2-minute recovery SLO, what exact session-latency, CPU-steal, disk and GPU thresholds should force a pause?
Next question: Which OS abstraction should be the primary session-immunity boundary: PID namespace, cgroup/systemd slice, OS sandbox, or a per-OS job-object/launchd adapter?
