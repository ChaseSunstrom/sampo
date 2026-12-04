# Brainstorm — lens: blind spots

- **Publish a vulnerability-report path** — SECURITY — value 4 — effort S — risk low — category: disclosure
  Why: Question a brainstorm should have asked: "what happens when someone other than the owner finds a flaw?" Sampo is going public (T-0352, README, GitHub Actions badge, auto-update), and no idea or task covers a SECURITY.md or private-advisory flow. `sampo security report` would bundle redacted diagnostics. Assumption: the repo has no SECURITY.md today.
  Done when: SECURITY.md exists, `sampo security report` emits a bundle with secrets and home paths scrubbed (a canary secret test), and doctor flags a missing SECURITY.md.

- **Add a yank and advisory feed for releases** — SECURITY — value 5 — effort M — risk med — category: update safety
  Why: T-3874 makes updates automatic. The earlier ideas cover rings, cooldown and rollback, but none lets the maintainer withdraw a version already installed. A signed advisory file is checked at the daily update check; a yanked version pauses auto-update and prints one line. Assumption: the origin repo can host the file.
  Done when: a test fixture advisory naming the current version makes `sampo update --auto` refuse and `sampo doctor` warn, and an unsigned advisory is ignored.

- **Gate pushes at git level, not only in the Ward** — SECURITY — value 4 — effort M — risk med — category: layered guard
  Why: The push grant is spent only through `fm ship`, but the enforcement is a Ward rule. Another harness, a macro or a Kalevala child could bypass that. Lane worktrees would get a pre-push hook plus `pushurl` disabled, and only a one-shot ship token lifts it. Assumption: lanes share the user's git credentials.
  Done when: `git push` from a lane worktree fails with no ship token, even with the Ward absent, and succeeds through `fm ship`.

- **Make calling cards and macros argv-only with schemas** — SECURITY — value 4 — effort S — risk low — category: injection
  Why: T-3867 adds verbs that run whole routines from model-supplied arguments. A brainstorm should have asked "where does model text become a command?" Each macro declares typed arguments, runs via an argv list with no shell, and rejects arguments that start with `-` or contain NUL.
  Done when: a fuzz test feeding `; rm -rf`, `$(…)`, newlines and option-like strings never reaches a shell, and every macro has a schema or a lint fails.

- **Confine migrations to a declared path manifest** — SECURITY — value 4 — effort M — risk med — category: update safety
  Why: T-3874 part 1 runs "every migration it needs", including the Foreman→Sampo move, on the user's real home. Each migration declares the paths it reads and writes, and a runtime guard aborts and rolls back on any write outside them. Earlier ideas cover round-tripping and ghost homes, not confinement.
  Done when: a deliberately overreaching test migration is aborted with state restored byte-identical.

- **Add a permission manifest to every skill and plugin** — SECURITY — value 4 — effort M — risk med — category: skills
  Why: T-3858 and T-3859 make skills drafted and routed automatically. Each skill front-matter declares the verbs, path globs and network use it may need. While it is active, the Ward refuses anything outside that, and drafted skills start with the minimum. Assumption: skill activation can be detected in the hook payload.
  Done when: a skill declaring read-only has a write attempt refused with the manifest line named, and `sampo doctor` lists skills with no manifest.

- **Audit the mod's JS supply chain and CI token scope** — SECURITY — value 3 — effort S — risk low — category: supply chain
  Why: `mods/foreman-ui` has TSX tests, so npm dependencies exist, and `test.yml` runs on GitHub. Nothing in the pack pins them. The check would require a lockfile with hashes, no install scripts, workflow actions pinned by SHA and read-only default `GITHUB_TOKEN`.
  Done when: `sampo doctor` fails on an unpinned action, a missing lockfile hash or a write-scoped token.

- **Give the live page per-device scoped tokens** — SECURITY — value 4 — effort M — risk med — category: surfaces
  Why: The live page is a surface for phone and remote use, and it was also stale for hours (an earlier ask). There is no idea for who may act through it. A phone gets a revocable token that is read-only by default, an act scope needs a fresh yes, and `sampo devices` lists and revokes them.
  Done when: a read-only token's POST to an action route returns 403, and a revoked token fails within one request.

- **Print a lifecycle completeness matrix** — CLEAN — value 4 — effort M — risk low — category: blind spots
  Why: Every blind-spot ask (T-3857 to T-3883) is a lifecycle stage a feature skipped: update, measure use, draft, clean install. The question to ask is "for each capability, can it be installed, updated, migrated, measured, disabled and removed?" The matrix is capability × stage, with a recorded n/a, like the coverage grid.
  Done when: `sampo doctor` prints the matrix, fails on an empty cell for any capability added after today, and names one existing gap.

- **Normalise other harnesses' histories for the repeat-finder** — FEATURE — value 3 — effort M — risk med — category: skill drafting
  Why: T-3859 grows `sampo repeats` into a skill drafter. Assumption: it reads only Claude Code transcripts, though the user also runs Codex, Gemini CLI and opencode, and hand-work there is invisible. Adapters would map each harness's log to one trace shape, local only.
  Done when: a fixture Codex log and a Claude log with the same procedure produce one drafted-skill candidate.

- **Wild: have a stranger pre-review the installer** — FEATURE — value 3 — effort S — risk low — category: trust
  Why: wild. A tool-less cold child reads only the README and `install.sh` and writes the ten questions a careful user would ask before running it. The answers are printed by the installer's summary: what it writes, what it never does (no sudo — T-0325 needs a `sudo pacman` that should be printed, not run), and how to undo.
  Done when: the summary answers each question in the reviewer's list and `install.sh` contains no `sudo` call (checked by a lint).

- **Wild: rehearse a poisoned release each quarter** — SECURITY — value 4 — effort M — risk med — category: update safety
  Why: wild. Publish a deliberately bad version to a test channel and watch a ghost-home client. The yank feed should pause it, and the time-to-pause is scored. This proves the kill path works before it is needed.
  Done when: the drill's report shows the client refused the bad version within one check interval, and a drill that fails files a FIX.

- **Wild: add a permission nutrition label** — FEATURE — value 3 — effort S — risk low — category: delight, trust
  Why: wild. Every skill, plugin and macro offer shows a small label (reads, writes, network, runs commands) generated from its manifest, in the terminal and on the Board.
  Done when: `sampo skill show X` prints the label and a snapshot test matches the manifest.

Next question: Which of Sampo's features can act on the user's machine with no session open (auto-update, triggers, Kalevala), and does each have its own revocation switch the user has actually tested?
Next question: Who besides the owner will run this once T-0352 publishes it, and which of the owner's habits does the install silently assume?
