# Brainstorm — lens: generality: any repo, any project, any harness

- **Make lane isolation pluggable and keep it outside harness-sensitive paths** — FEATURE — value 5 — effort L — risk med — category: portability
  Why: lanes under `<repo>/.claude/worktrees` are refused in headless runs across every repo, and 10 GB of worktrees accumulate; a pluggable backend removes the `.claude` assumption.
  Done when: selecting worktree, clone, or container backend lets `sampo code` edit files and pass the same gate without any `.claude` path.

- **Adopt a harness-neutral task and apply contract** — FEATURE — value 5 — effort M — risk low — category: harness
  Why: the constraint is any harness, including agent CLIs not authored by Sampo, while current hooks, cards, and reports are Claude-Code-shaped.
  Done when: a synthetic CLI implementing only brief, apply, verify, and gate events completes the same task as `sampo code` and Claude Code.

- **Detect repo verification and scope from zero config** — FEATURE — value 5 — effort M — risk low — category: repo detection
  Why: the user asked for project-profile test commands instead of hard-coded `python3`, and the system must work for stacks the user does not yet have.
  Done when: a fresh pytest, npm, or cargo repo with no Sampo files returns the correct test command, file scope, and shape-test set from `sampo doctor`.

- **Handle monorepo and nested-repo scoping automatically** — FEATURE — value 5 — effort M — risk med — category: generality
  Why: conflicts and reds pile up in giant shared modules, and arbitrary projects may be monorepos, workspaces, or nested repos with per-package tests.
  Done when: running in a monorepo subpath scopes the verify command and conflict detection to the affected package without root-level configuration.

- **Validate verify commands portably before task creation** — FIX — value 5 — effort S — risk low — category: correctness
  Why: a dropped task used `typed:` as a verify command that `sampo task finish` ran as bash with exit 127; this will recur in every shell and repo.
  Done when: `sampo task new` rejects missing interpreters, shell-dependent syntax, and path-specific commands with a portable fix before the task exists.

- **Abstract guard policy over a normalized event schema** — SECURITY — value 5 — effort L — risk med — category: harness
  Why: PreToolUse hooks are Claude-Code payloads, but the same guard must confine other harnesses and any repo; the pack already found a cwd-keyed confinement hole.
  Done when: identical guard rules pass replay tests on Claude Code, `sampo code`, and synthetic payloads with no harness-specific branches.

- **Publish environment capability probes for every machine** — FEATURE — value 4 — effort M — risk low — category: environment
  Why: this box has no local models while JARVIS has free models, and any harness must work without assuming CPU, GPU, git, sandbox, or network.
  Done when: `sampo doctor` lists model, git, sandbox, LSP, and network capabilities, and the scheduler never offers a lane or card that fails a probe.

- **Generate stack-specific checker cards from installed toolchains** — FEATURE — value 4 — effort M — risk med — category: generality
  Why: cards must cover every possible stack, not only the user’s current repos; hard-coded language packs will miss unfamiliar projects.
  Done when: adding cargo, npm, or pytest to a clean image auto-generates matching checker cards that catch a seeded bug without repo-specific config.

- **Make non-git and read-only projects first-class** — FEATURE — value 4 — effort M — risk med — category: portability
  Why: current lanes assume git worktrees, but any repo may be a read-only drop, a vendor tarball, or a non-git workspace.
  Done when: a non-git directory can run a task using a plain-copy lane and close with typed evidence, without a git repo being created silently.

- **Build a portable repo-map cache keyed by commit and toolchain** — PERFORMANCE — value 4 — effort M — risk low — category: performance
  Why: hook latency blew up from walking 3,500 brief files, and that state is repo-specific; caches should be reusable across harnesses on the same tree.
  Done when: a second harness on the same commit reuses the first harness’s repo-map and the state stage stays under 50 ms idle.

- **Run a zero-config portability canary farm** — FEATURE — value 5 — effort L — risk med — category: portability
  Why: wild; current evidence is mostly Sampo and kith, while the user requires every possible repo, project, and stack to work.
  Done when: nightly CI clones ten popular OSS repos and Sampo completes a simple task on each with no repo-specific patches.

- **Generate a harness shim for any agent CLI** — FEATURE — value 4 — effort L — risk high — category: harness
  Why: wild; “any harness” includes future or third-party CLIs that do not know Sampo, and hand-written adapters will not scale.
  Done when: `sampo harness make <cli>` emits the adapter files needed for a new agent CLI to pass a five-task conformance run.

- **Mine public repos for repo-agnostic failure patterns** — FEATURE — value 4 — effort L — risk med — category: generality
  Why: wild; to be cheap and one-shot for every possible project, Sampo must learn breakage patterns from repos the user does not own.
  Done when: cards distilled from public git history catch a synthetic bug in an unseen repository at least 90% of the time.

Next question: Which non-Claude agent CLI should be the first conformance target, and what are its minimal tool, file-edit, and permission semantics?
Next question: What is the smallest unforgeable set of repo signals—lockfile, test runner, manifest, CI config—that zero-config detection should trust in an adversarial or weird repo?
