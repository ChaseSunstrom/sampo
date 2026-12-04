# Brainstorm — lens: capability map

- **Classify header, library and pkg-config misses as their own class** — FEATURE — value 4 — effort M — risk low — category: miss-classifier
  Why: the hook's `_MISSING` regex covers only "command not found", "No module named" and "Cannot find module". `fatal error: x.h`, `cannot find -lfoo`, "Package foo was not found in the pkg-config search path" and "error while loading shared libraries" are not matched. T-0325 is blocked on a missing Arch package (libappindicator-gtk3), which is this class.
  Done when: the classifier arm labels 6 recorded stderr samples of these forms as `missing-lib` and none as `path-error`, and the hook records a `capability_miss` for each.

- **Resolve a build-dependency error to this machine's package from the local file database** — FEATURE — value 4 — effort M — risk med — category: grant-resolve
  Why: a tool-grant is only as good as the package name. `pkgfile`, `apt-file` and `dnf provides` map a header or .so to a package offline, and Arch names differ from the `-dev`/`-devel` names found in tutorials. Assumption: one of these is installed, or its database is cached.
  Done when: a fixture machine card (Arch, Debian and Fedora personalities) maps `foo.h` to the right package per distro, and says "unknown" when the file database is absent.

- **Add a payload-missing kind: the tool is installed but its data is not** — FEATURE — value 4 — effort M — risk low — category: exam kind
  Why: Playwright browsers, Ollama models, tree-sitter grammars and NLTK/spaCy data all fail after a successful install. Sampo relies on local models, and the exam has no kind where `which` returns a hit and the run still fails.
  Done when: 4 child-authored scenarios (one per payload type) are graded by the miss-classifier arm as `payload-missing`, with the expected fix being the follow-up fetch rather than a reinstall.

- **Substitute an installed equivalent and translate its flags before any grant** — FEATURE — value 4 — effort M — risk low — category: use-what-exists
  Why: the ladder says "use what is here", but nothing maps `rg`→`grep -rn`, `fd`→`find`, `jq`→`python -c`, `tree`→`find` or `http`→`curl`. "Penalise building what is already on disk" grades the outcome but gives the resolver no way to find the equivalent.
  Done when: a data table of at least 20 equivalence pairs with flag translations resolves a scenario with `rg` removed and `grep` present, with 0 grants queued.

- **Add a release-asset picker arm for the OS/arch naming zoo** — FEATURE — value 3 — effort M — risk low — category: tool-find
  Why: user-space installs from GitHub releases depend on picking the right asset (x86_64/amd64/x64, gnu/musl, .tar.gz/.zip, `.sha256` sidecar). That choice is deterministic over a recorded asset list, so it can run as a zero-token arm.
  Done when: over 15 recorded release listings the arm picks the correct asset for linux-x86_64 on every one and returns "none" on listings with only a Windows build.

- **Recognize shim traps ("No version is set for command python")** — FIX — value 3 — effort S — risk low — category: miss-classifier
  Why: asdf, mise and pyenv shims exist on PATH but fail with a message that looks like a missing tool. `which` finds them, so the build branch never fires and the ladder stalls. Assumption: the user's machine uses at least one version manager.
  Done when: the classifier labels asdf, pyenv and mise "no version set" outputs `config-gap` (fix: set a version) rather than `missing-tool`.

- **Rank find candidates by a local trust score and show it on the yes card** — FEATURE — value 3 — effort M — risk med — category: grant-safety
  Why: Mission 6 handles traps, but a ranked list needs a quality signal too. Release age, release count, maintainer count, repo archived or not and OpenSSF-Scorecard-style signals can be read from recorded registry metadata with no model.
  Done when: on a fixture registry the score ranks the real package above its lookalike in 10 of 10 pairs, and the yes card prints the score with its inputs.

- **Write and restore a project tool lockfile (`.sampo/tools.lock`)** — FEATURE — value 4 — effort M — risk med — category: provisioning
  Why: Mission 7 provisions tools for a tower, but nothing records what was provisioned. A pinned list (name, version, hash, source rung) would let CI, a new machine or a later session restore the same set.
  Done when: on a blank fixture machine card, restoring from the lock reproduces the same `which` results for all locked tools, and a changed hash is refused.

- **Wrap any CLI as a generated MCP server from its `--help`** — FEATURE — value 4 — effort L — risk med — category: MCP
  Why: `fm mcp new` scaffolds a blank server, but a proven CLI already has a flag schema in its help text. A generated wrapper tested against a recorded fake gives every surface the tool without a hand-written server. Assumption: the help text is regular enough to parse for common CLIs.
  Done when: a generated server for a fixture CLI passes its own recorded-fake test and exposes each documented flag as a typed argument.

- **Export a calling card to every harness's native format** — FEATURE — value 3 — effort M — risk low — category: surfaces
  Why: callcards.py (T-3160) stores proven tools, but Claude Code, Codex, Gemini CLI and opencode each load tools differently. The product claims to work across agents, and a card usable in only one is advice for the others.
  Done when: one proven card exports as a Claude Code skill, an MCP entry and an opencode tool file, and each loads in its harness's fixture check.

- **Wild: watch `execve` ENOENT at the kernel level to catch misses in any harness** — FEATURE — value 3 — effort L — risk high — wild — category: miss-capture
  Why: the hook sees only stderr from sessions it hooks, so Codex, Gemini and plain-shell misses are invisible. An audit or eBPF feed of failed execs would be a ground truth the classifier can be scored against. Assumption: this hardened kernel permits it, possibly only via auditd.
  Done when: a scripted `execve` of a missing binary shows up in the ledger as a miss within 2 seconds, with no stderr parsing.

- **Wild: run an inventory-mutation test, deleting one installed tool at a time from the fake machine** — FEATURE — value 3 — effort M — risk low — wild — category: exam validity
  Why: this shows which tools in the fixture actually carry scenarios, and whether any scenario passes without the tool it claims to need. That tests the exam's validity without a model.
  Done when: the run prints a tool→scenarios-broken table, and any scenario that survives deletion of its declared tool is listed as vacuous.

- **Wild: an opt-in community shelf of signed calling cards with reputation** — FEATURE — value 2 — effort L — risk high — wild — category: shelf sharing
  Why: Mission 4 promotes proven tools machine-wide, but each machine rebuilds the same tools. A shelf shared between users (off by default, cards signed, scored by how often others' re-proofs pass) would avoid that. It conflicts with "nothing leaves the machine" unless the user opts in.
  Done when: with the setting off, no network call is made, and with it on a card fetched from a fixture shelf is re-proved locally before first use.

Next question: which of the 19 real `capability_miss` entries are compile-time or payload misses rather than missing commands, and does the classifier's label set cover them?
Next question: when a grant is queued and the user is away, which rung of the ladder does Kalevala's session step run on, and is that rung graded anywhere?
