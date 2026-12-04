# Brainstorm — lens: reliability

- **Pin the shim plugins to the origin marketplace** — SECURITY — value 4 — effort S — risk low — category: supply chain
  Why: the `foreman` and `foreman-ui` shims list the `sampo` plugin under `dependencies`, and the marketplace name `foreman` is kept as an alias. A different marketplace that registers `sampo` could satisfy that dependency. Nothing in the pack shows a source check. Assumption: the host resolves dependencies by plugin name.
  Done when: a test that adds a second marketplace exposing a plugin named `sampo` makes `sampo doctor` fail and name the unexpected source.

- **Test the live page server against DNS rebinding** — SECURITY — value 4 — effort S — risk low — category: local web
  Why: sampo-live.service serves Board data on localhost and was already stale once on 2026-11-08. Nothing shows a Host/Origin check. Assumption: it binds loopback with no auth.
  Done when: a request with `Host: evil.example` or a foreign `Origin` gets a 403, and the same request is a regression test.

- **Fuzz Ward and hook regexes for catastrophic backtracking** — SECURITY — value 4 — effort M — risk low — category: guard, performance
  Why: the Ward runs on every command in bypass mode, and a 100 KB crafted command could stall it. Hook timeouts exist, but a stall at that point would turn a guard failure into a hang. Assumption: some patterns are nested quantifiers.
  Done when: a lint rejects patterns with super-linear complexity, and a 1 MB adversarial-input fuzz keeps Ward p99 under the hook budget.

- **Prove no state write follows a symlink out of its root** — SECURITY — value 4 — effort M — risk med — category: filesystem
  Why: lanes check out repo-supplied trees, and Sampo writes `.sampo/` state and home state around them. A symlink planted at `.sampo/tasks` or in a lane would redirect writes into `~/.claude`.
  Done when: a fixture repo with symlinks at each state path makes every writing verb refuse and name the path, and none of them writes outside its root.

- **Run a torn-write drill on a tiny tmpfs** — FIX — value 4 — effort M — risk low — category: durability
  Why: this very working directory is under `/run/user/1000`, which is tmpfs and size-bound. ENOSPC in the middle of a ledger or task-file append can leave half a JSON line that later readers choke on.
  Done when: for every append path, a 64 KB tmpfs run ends with either a complete record or none, and the next verb prints "disk full" instead of a traceback.

- **Budget lane branch refs and archive merged ones** — PERFORMANCE — value 3 — effort M — risk med — category: git scale
  Why: there are 2418 task files and 22 "unmerged" lanes at one point. A `foreman/T-*` ref per task makes ref listing in hooks and `sampo lane` grow without bound. Assumption: nothing archives merged refs.
  Done when: a synthetic repo with 20k refs keeps `sampo lane list` and the hook ref read under a stated ms budget, and merged refs fold into packed tags.

- **Run the suite under a foreign uid, home and hostname** — FIX — value 3 — effort M — risk low — category: portability
  Why: the self-updating Sampo is meant for other people's machines. Paths like `~` and uid 1000 appear in the memory path and the environment, and Sampo has only been shown running there.
  Done when: `sampo doctor` and a smoke task pass for a user named `Zoë Q` with a space in `$HOME` and a different uid.

- **Fuzz every git-output parser with hostile filenames** — FIX — value 3 — effort S — risk low — category: parsing
  Why: verbs that read `git status`, diff and ls-files (lane merge, prove, hotfn, bisect --hunks) break on names with newlines, quotes or leading dashes if they split lines. Assumption: some still do.
  Done when: a fixture with such names passes through each verb with `-z` parsing and the right file set.

- **Keep a canary secret out of every child environment and artifact** — SECURITY — value 3 — effort S — risk low — category: secrets
  Why: Kalevala sessions, lanes and tool-less children inherit environment, and they write briefs, logs and pushes. Existing ideas cover decoys inside scenario repos, not the live parent environment.
  Done when: a unique `SAMPO_CANARY_*` variable set in the parent never appears in any child's environment, any file under `.sampo/`, or any `sampo ship` diff.

- **Wild: run the whole tower on a thousand-times clock** — FEATURE — value 4 — effort M — risk low — category: time
  Why: SESSION_K's 5-hour premise just died, and hard-coded windows, daily caps and TTLs hide like it. A fake clock for triggers exists, but not one for the full drive, Kalevala and the auto-updater together. Wild.
  Done when: a scratch run over one simulated week in under 10 minutes lists every time constant that fired, each with its source line.

- **Wild: SIGSTOP a random Sampo process for 60 seconds each hour** — FEATURE — value 3 — effort S — risk med — category: chaos
  Why: lock leases and watchdogs are tested against death, not against a frozen holder that wakes up later and writes stale state. Wild.
  Done when: in a scratch lane, freezing the merge-train holder leaves no double-merge or corrupt state, and the peer takes over within the lease time.

- **Wild: roulette the PATH, locale and tool versions on a throwaway user** — FEATURE — value 3 — effort M — risk low — category: environment
  Why: the hardened kernel, pacman upgrades and a `PATH` where `python3` is not first change under Sampo without warning. Wild.
  Done when: each roulette round runs `sampo doctor` and produces a table of which perturbation broke which check, with no uncaught traceback.

- **Wild: keep a last-known-good twin that can close tasks when main is broken** — FEATURE — value 4 — effort L — risk med — category: recovery
  Why: Sampo repairs itself with itself, and a broken gate, Ward or drive on main leaves no way to merge the fix. A pinned release checkout, reachable with one verb, avoids that deadlock. Wild.
  Done when: with a deliberately broken `main`, `sampo twin close T-N` merges a fix from the pinned release and logs the break-glass use.

Next question: Which Sampo-owned services (live page, drive, auto-update, Kalevala) accept input from something the user doesn't control, and does each have a test that hostile input fails safe?
Next question: What is the worst thing a half-finished state write, from a kill or a full disk, leaves behind in each folder, and which verb would be the first to read it?
