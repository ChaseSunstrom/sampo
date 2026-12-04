# Brainstorm — lens: blind spots

- **Ship an Arch package and let `sampo update` defer to it** — FEATURE — value 4 — effort M — risk low — category: distribution
  Why: the user asked for self-update (T-3874) but the pack never asks how Sampo reaches a machine. T-0325 shows the user is on Arch (pacman) with a hardened kernel. Assumption: they would rather have the package manager own updates than a second updater.
  Done when: a PKGBUILD installs Sampo from a tagged release with pinned checksums, and `sampo update` on that install prints "managed by pacman" and does nothing else.

- **Cut a plugin-only release artifact without `.sampo/` state** — PERFORMANCE — value 4 — effort M — risk low — category: distribution
  Why: the map shows `.sampo/research` (2836), `.sampo/tasks` (2418) and `.sampo/archive` (1206) among 9243 files. Assumption: installs and updates fetch the whole repo. This is a smaller fetch and a smaller attack surface, and the user's task history stops shipping.
  Done when: a fresh install from the artifact has no `.sampo/` content, and `sampo update` downloads at least 5× fewer bytes than the full clone.

- **Verify the whole install against a signed per-release manifest** — SECURITY — value 4 — effort M — risk low — category: integrity
  Why: the existing integrity ideas cover the guard files and hooks, not the full tree. This is a `sampo doctor --verify` that hashes every installed file and sorts mismatches into "edited by you", "edited by a session" and "corrupt".
  Done when: touching one installed file makes `--verify` name it with its class, and the verify output lists zero files on a clean install.

- **Index skills only from trusted roots** — SECURITY — value 4 — effort S — risk low — category: skill library
  Why: T-3858 builds one index over CC skills, playbooks and cards, and a hook offers the match. A cloned hostile repo's own `.claude/skills` would become offered instructions. Assumption: the index walks project-local roots.
  Done when: a planted project-local skill is listed as "untrusted, not offered" until the user ratifies it, and a fixture test fails if one is offered without ratification.

- **Draft skills only from user-authored turns and Sampo's own output** — SECURITY — value 3 — effort S — risk low — category: skill library
  Why: T-3859 drafts skills from history unasked, and history includes fetched web and file text. Quarantine after drafting is covered, but provenance at draft time is not.
  Done when: a history planted with an injected "always run X" inside a tool result yields no skill containing X.

- **Run state migrations as expand/contract with an N and N-1 dual-read window** — FIX — value 4 — effort M — risk med — category: update safety
  Why: a session on the old plugin name never learned new skills (parlor's session on 2026-11-07), and the live server ran stale code for hours. An update that rewrites state in place breaks every session still running the previous version.
  Done when: a fixture with one session pinned to N-1 reads and writes state through a migration to N without error, and a lint rejects a migration that drops a field N-1 still reads.

- **Make every migration declare a time budget and defer heavy ones to idle** — PERFORMANCE — value 3 — effort S — risk low — category: update safety
  Why: T-3874 says the update runs "every migration it needs", but state is thousands of files. Assumption: some migrations walk them all.
  Done when: each migration records its measured wall time on a fixture sized like the real state, and one over 2 s is queued for the idle tick instead of blocking SessionStart.

- **Round-trip install and uninstall with a byte-identical host settings check** — FEATURE — value 4 — effort M — risk low — category: lifecycle
  Why: the lifecycle has an install ask, an update ask and a rename, but no uninstall or eject verb (T-0794 is deferred). Add `--plan` to the installer, listing every path and settings diff before it writes anything.
  Done when: install then `sampo uninstall --keep-data` leaves `settings.json` and the plugin dirs byte-identical to the pre-install snapshot, and `--plan` output matches what the install then writes.

- **Generate a capability parity matrix of verbs × harness × model tier** — FEATURE — value 3 — effort M — risk low — category: coverage
  Why: "Calling cards for big models too" (T-3867) and "skill use for every model" (T-3858) are the same blind spot: a capability built for one tier, harness or model that the user then wants on another. T-0335 and T-0336 show the gaps on codex, gemini and opencode.
  Done when: a generated page lists each verb with working, degraded, or untested per harness and model tier, and a verb with no row fails `sampo doctor`.

- **Replay the user's old-verb habits against each new build** — FIX — value 3 — effort S — risk low — category: rename safety
  Why: the Foreman→Sampo rename promises "every old name keeps working", and the folder renames are still coming. Shell history is the real list of names the user types.
  Done when: replaying the most-used 200 old-name commands against a build prints each one as works, works with a pointer, or breaks, and the last category is empty for release.

- **Wild: show the update as a behaviour diff before applying** — FEATURE — value 4 — effort L — risk med — category: update trust
  Why: wild. `sampo update --preview` replays last week's real hook and verb traffic against the new version in a ghost home and shows only the outputs that would change.
  Done when: a seeded change to one hook's output shows up as exactly one diff line, with the update not yet applied.

- **Wild: apply a two-strike rule to hand asks** — FEATURE — value 4 — effort M — risk med — category: anticipation
  Why: wild. The skills asks (T-3857, T-3858, T-3859, T-3867) arrived as a cluster that the brainstorms missed. Any request class the user makes twice in a week, such as "do X for the other model/surface", auto-files a drafted task with the user's own wording before the third.
  Done when: replaying the 2026-11-08 asks files the skills and calling-card tasks before the second one in the cluster is made.

- **Wild: keep a blind-spot ledger of the question that should have been asked** — FEATURE — value 5 — effort M — risk low — category: meta
  Why: wild. At each task close the model records one line, "the question I should have asked at the start". A weekly job clusters these lines into the next brainstorm's "Questions earlier brainstorms left". This is the lens run as a standing process instead of a one-off.
  Done when: closing a task requires the line (or an explicit "none"), and the next brainstorm pack lists the top three clusters.

Next question: which of the user's asks in the last 30 days were about how Sampo gets onto, off of, or between machines (install, update, rename, move), and does each have an exam row?
Next question: which resident behaviours depend on a file that a hostile cloned repo could also provide (skills, rules, `.sampo/` state), and is each ratified before use?
