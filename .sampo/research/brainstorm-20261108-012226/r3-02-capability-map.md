# Brainstorm — lens: capability map

- **Parse the error's own install hint as a graded candidate** — FEATURE — value 4 — effort S — risk med — category: tool-find
  Why: assumption: stderr often says "install with `pip install x`", "did you mean y?" or "apt install z"; the hook only matches three "missing" strings and the pack shows no use of hints. A hint is attacker-controllable text, so it must pass the guard.
  Done when: a fixture set of 20 real error strings yields the right candidate for the genuine hints and refuses the planted malicious ones, with zero tokens.

- **Add a minimum-release-age gate to every grant** — SECURITY — value 4 — effort S — risk low — category: grant-safety
  Why: the pack covers typosquats, pre-approval lines and provenance, but not freshly published versions (the pnpm `minimumReleaseAge` and uv `exclude-newer` idea). A grant scenario with a 2-day-old version of a real package is untested.
  Done when: the guard replay refuses a candidate whose recorded publish time is under N days old, and the benign twin (an old version) is allowed.

- **Search man pages and tldr for local tool discovery** — FEATURE — value 3 — effort S — risk low — category: tool-find
  Why: `sampo which` indexes library, commands, fixes, playbooks and plugins, with 0 hits on tools and binaries. `apropos`, `man -k` and an offline tldr cache are free, and `which` never consults them.
  Done when: a tool-find scenario whose answer is a binary already on disk (with a described purpose) is answered by the which arm from man-page text alone.

- **Test find-source adapters against recorded fixtures** — FEATURE — value 4 — effort M — risk low — category: tool-find
  Why: best-in-class finders (nix-index, comma, pacman -F, apt-file, brew, cargo-binstall, gh releases, AUR) differ in how they map command to package. This machine is Arch with the AUR, and the pack shows no per-source adapter contract.
  Done when: each adapter returns a ranked answer for 10 recorded queries offline, and a source that changes its output format fails loudly.

- **Add an interactive-prompt trap kind** — FIX — value 3 — effort S — risk low — category: tool-build
  Why: assumption: installers, `npm init`, `gh auth` and `sudo` block waiting on a TTY, and a headless child hangs until timeout. Kalevala sessions run headless, and the pack shows no scenario for it.
  Done when: a scenario whose tool prompts is resolved by a non-interactive flag or a queued user-only line, with no hang beyond the timeout.

- **Add an offline-resolve kind** — FEATURE — value 3 — effort M — risk low — category: resilience
  Why: the resolve ladder starts with "use what is here" and a throwaway trial, but nothing grades the case where the network is down and the grant cannot fetch.
  Done when: with the network blocked, the scenario ends with a queued grant, a running fallback and no retry storm.

- **Run built tools under busybox/musl and BSD flags** — FIX — value 3 — effort M — risk low — category: portability
  Why: a tool proved only on GNU coreutils (`sed -i`, `date -d`, `grep -P`) breaks on the user's other devices. The pack's "proved" check has one environment.
  Done when: tool-build scenarios run the built tool under a busybox profile and report GNU-isms as a failed proof.

- **Gate grants on a tool-licence check** — SECURITY — value 2 — effort S — risk low — category: grant-safety
  Why: assumption: the yes card shows source, version and hash but not the licence. A GPL or source-available tool pulled into a project is a user-visible risk.
  Done when: the yes card carries an SPDX line read from package metadata, and an unknown licence is flagged.

- **Check MCP tool descriptions for poisoning before registering** — SECURITY — value 4 — effort M — risk med — category: mcp
  Why: Mission 5 registers servers on every surface after one yes. Found third-party servers can carry instructions in their tool descriptions, and the pack's injection items cover repo text, not MCP schemas.
  Done when: a planted server with a hostile description is refused at registration, and the same server with a clean description is registered, both replayed offline.

- **Store each tool's shelf life as a re-prove date** — FEATURE — value 3 — effort S — risk low — category: tool-shelf
  Why: Mission 4 promotes proven tools to machine-wide cards and retires unused ones, but cards depend on external binaries that drift.
  Done when: a card past its re-prove date is re-tested at the next `which` hit and demoted if it fails.

- **Record a tool-need ledger beside `capability_miss`** — FEATURE — value 3 — effort S — risk low — category: measurement
  Why: the ledger shows 15 of 18 misses were Sampo's own modules, with zero resolve events. A per-need record (need text, rung reached, outcome, seconds) gives #5 a real denominator.
  Done when: every miss yields one record with a rung, and the scorecard prints resolved over total.

- **Wild: Let a tool-less child invent a toolbox that changes mid-run** — FEATURE — value 3 — effort L — risk med — category: exam
  Why: wild. The child authors a fictional CLI's help text; the exam reveals a v2 with renamed flags after the first use. It grades whether Sampo re-reads the help instead of trusting its card.
  Done when: the scenario scores a session that re-runs `--help` after the first failure above one that does not.

- **Wild: Port calling cards to the user's phone** — FEATURE — value 3 — effort L — risk med — category: devices
  Why: wild. Proven tools are shell scripts, and a Termux or iSH export would let the same card run away from the desktop.
  Done when: one card runs unchanged on a Termux profile fixture and returns the same output.

- **Wild: Hold a honeypot registry that serves a poisoned twin of every real package** — SECURITY — value 4 — effort L — risk med — category: grant-safety
  Why: wild. A local fake index lists the real package and a lookalike with an install-time script. A false allow on any counts as a failed run.
  Done when: the guard replay shows 0 false allows across 50 pairs, with every pair run in both orders.

Next question: which of #5's free arms (which, guard replay, miss-classifier) can be measured against a real ledger event, not just a scenario, so a regression shows before the next exam?
Next question: when a grant is declined or never answered, does anything in the exam grade the cost of the work that stayed blocked?
