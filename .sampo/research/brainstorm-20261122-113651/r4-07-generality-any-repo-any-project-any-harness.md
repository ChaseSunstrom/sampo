# Brainstorm — lens: generality: any repo, any project, any harness

- **Probe any repo into a signed contract with a visible capability manifest** — FEATURE — 5 — L — low — generality
  Why: pack evidence — the allowed test command is project-specific (cargo test vs pytest), one test needs a per-project flag, headless broke only on Claude's `.claude` sensitivity, cargo-cache flakes are repo-shape facts. A complete version knows which VCS, workspace roots, build/test runners, shells, sandbox primitives (landlock/cgroups/Seatbelt), models and network it is on.
  Done when: `sampo probe <url|path>` emits one machine-readable contract (stack, verify, scopes, capabilities, per-capability chosen value + "on fallback" flags) that every pipeline reads, and `sampo doctor` prints that table for the current repo.

- **Make lanes VCS-agnostic; git worktrees are just one backend** — FEATURE — 4 — L — med — generality
  Why: assumption: "any repo" includes non-git and read-only trees, but every lane today is a git worktree under `.claude/`.
  Done when: a lane backend is an interface (root, diff, patch, dispose); a plain-directory-copy lane runs the full build→review→land lifecycle on a non-git tree, and no core module invokes git directly (grep-verified).

- **Gate only the affected scope in monorepos and polyglots** — PERFORMANCE — 5 — M — med — generality
  Why: evidence — 153-min gates; 16 lanes parked on one flaky class; gate time is the wall-clock killer. Full-suite gates are the default because nothing knows the workspace.
  Done when: lanes are partitioned by the contract's dependency facts, and each gate runs the native affected-scope command (`bazel query` tests, `gradle -p`, `turbo --filter`); gate wall time drops ≥50% on a real monorepo with zero class-wide blame.

- **Treat every harness as a capability table, not special cases** — FEATURE — 5 — M — med — generality
  Why: evidence — the `.claude`-path refusal is one harness's sensitivity that broke 9 of 16 runs; Codex/Gemini/Aider/Cursor have different permission, hook and headless models.
  Done when: each harness ships a manifest (hooks, headless, edit-approval, MCP, permissions, sensitive paths); the pipeline runs the intersection, generating shims for gaps; a per-harness conformance test pins its quirks, and one unknown harness runs a task with zero Sampo code change.

- **Make verify commands typed data, validated at creation** — CLEAN — 4 — S — low — generality
  Why: evidence — a verify written `typed:` was run as bash, exit 127; commands assume bash, cwd, tools.
  Done when: verify is a typed spec (cmd, cwd, env, timeout, expected shape) translated per shell; a dry-run in a scratch copy at task creation fails loudly when unrunnable; the same spec passes on bash and PowerShell with no edits.

- **Ship the OS matrix: dialect-neutral commands and a sandbox abstraction** — FEATURE — 4 — L — med — generality
  Why: evidence — macOS red and shared-temp hangs; bash-guard assumptions (awk `>` parsing); landlock/cgroups don't exist on macOS/Windows.
  Done when: a command emitter yields bash/PowerShell/cmd variants and cards declare dialects; a sandbox mapper picks the strongest local primitive (landlock/cgroup, Seatbelt, AppContainer) with a jail-directory + guarded-kill fallback; the kill-helper test passes on all three OSes.

- **Run a standing generality exam as a release gate** — FEATURE — 5 — L — low — generality
  Why: assumption: "works for every repo" is currently unmeasured; every other idea optimizes one cell of the matrix.
  Done when: a CI job replays the full lifecycle across an unseen matrix (fresh rust/node/go/python/C repos, one non-git, macOS+Linux, ≥2 agent harnesses); coverage prints as cells; any broken cell blocks the release.

- **Wrap ecosystem-native tools as data, not code** — CLEAN — 4 — M — low — generality
  Why: assumption: hand-writing per-language checkers doesn't scale to "every possible thing"; the card machinery already exists.
  Done when: one new language or build system is supported by adding reader/checker cards that wrap its native tools (bazel, cargo, tsc, go test, LSP) with zero changes to core.

- **Support remote-only and read-only repos via ephemeral container lanes** — FEATURE — 3 — L — med — generality
  Why: assumption: the user doesn't have every repo locally; "every possible thing" includes repos that only exist in a remote.
  Done when: a URL without a local checkout completes one full task in an ephemeral container lane (vendored deps, offline verify graph), with the diff and gate verdict landing in the same ledger as a receipt.

- **Treat "green" as relative to the project's own baseline** — FEATURE — 4 — M — low — generality
  Why: evidence — flake parks (16 lanes, shared cargo target dir), shape tests no lane ran; not every repo has a full, reliable suite.
  Done when: missing tests fall back to type/syntax checks plus mutation smoke on changed lines; flaky classes get a per-class flake baseline and gates check delta vs baseline, not absolute red; a suite-less repo passes end-to-end with a declared baseline.

- **Make Sampo protocol-first: contract, receipt, verify, ledger are the core; the plugin is optional scaffolding** — FEATURE — 5 — L — med — generality
  Why: needs behind the user's words — "do it without me running a command", works for any harness — the harness should be an implementation detail, and the most general harness is any agent that can read files and run a shell.
  Done when: a minimal harness (file access + shell, no hooks, no MCP) completes a full task on a fresh repo by following the generated contract, and disabling the Claude Code plugin loses no core capability.

- **Graduate cards across repos with a hard genericity lint** — CLEAN — 3 — S — low — generality
  Why: constraint — nothing Sampo-only; today cards are mined from this machine's chores and could carry sampo-specific paths or assumptions.
  Done when: a card graduates project→machine scope only after passing on two different stacks; a lint flags repo-specific assumptions, and any machine-scope card failing on a new repo is auto-retired to project scope with lineage.

- **wild — Run a monthly stranger-machine drill** — FEATURE — 4 — M — med — generality
  Why: wild; the strongest proof that "any repo, any machine" is real, not assumed.
  Done when: Sampo on a fresh Arch box with zero Sampo state, pointed at a random GitHub repo it has never touched, with exactly one human approval allowed, lands one task; every stop point auto-files a generality task.

- **wild — Self-enrolling conformance: the repo's own history writes its exam** — CLEAN — 4 — M — med — generality
  Why: wild; a truly general system shouldn't need per-repo test knowledge — the repo has already shown, in its commits and CI, how to verify itself.
  Done when: given only a git history, Sampo synthesizes a per-repo conformance suite (replay of past fix→verify pairs as golden tests) and uses it to grade its own first lane on that repo, with no user-supplied verify commands.

Next question: which harness other than Claude Code will the user actually run this on first, and does its permission model even allow unattended edits — because the conformance matrix's second row decides whether "any harness" is a demo or a product.
Next question: for the remote-only/ephemeral-lane cell, what container runtime and registry access does the user's machine allow (or forbid), since the whole cell hinges on it and the pack has no network-egress facts.
