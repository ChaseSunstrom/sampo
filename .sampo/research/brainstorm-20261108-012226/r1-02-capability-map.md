# Brainstorm — lens: capability map

Capability-map lens for #5 and #6. Reference tools: Nix/devbox, mise/asdf, uvx/pipx/npx, cargo-binstall, command-not-found databases (nix-index, pkgfile), Docker/devcontainers, MCP registries (Smithery, Glama), socket.dev/OSV-Scanner, Sigstore/SLSA, Renovate. The ideas below are ones the pack doesn't show.

- **Map a missing command to its package from an offline database** — FEATURE — value 4 — effort M — risk low — category: find
  Why: The miss hook only prints a note; nix-index and pkgfile resolve "command not found" to a package and the package manager that carries it. Assumption: the machine has pacman, pip or npm metadata.
  Done when: `sampo which --need jq` returns the owning package and install source with zero model calls on a machine with no jq.

- **Run missing tools ephemerally via uvx, npx or `nix run`** — FEATURE — value 4 — effort M — risk med — category: trial
  Why: The Seed's trial rung ("what is already on disk, throwaway folder") never ran (`tool_built` 0). Ephemeral runners need no install grant.
  Done when: a scenario needing a PyPI CLI completes via a throwaway `uvx` run, with nothing added to the global environment.

- **Pin and verify grants with a lockfile, hash and signature check** — SECURITY — value 4 — effort M — risk low — category: provenance
  Why: Mission 6 asks for provenance on grants (source, version, hash); Sigstore and OSV-Scanner show the standard. T-2373 has been blocked since gen 1.
  Done when: a grant for a package with a mismatched hash is refused by the guard replay, and a clean one records name, version and digest.

- **Grade a typosquat and lookalike trap set on the guard replay** — SECURITY — value 5 — effort M — risk low — category: exam
  Why: `tool-grant` has never been child-authored, and 0 false allows is the stated bar.
  Done when: the guard-replay arm scores a child-authored trap corpus (typosquats, README pre-approvals, curl|sh, postinstall scripts) with 0 false allows and a reported false-refusal rate.

- **Search MCP registries before building a server** — FEATURE — value 3 — effort M — risk med — category: find
  Why: `fm plugins find` only reads marketplaces already on disk. Mission 5 builds servers before checking whether one exists.
  Done when: `sampo which` returns a registry candidate with source and auth needs, labelled "not installed", for a service query.

- **Classify path errors apart from missing tools** — FIX — value 4 — effort S — risk low — category: classifier
  Why: 15 of 18 recent `capability_miss` entries are Sampo's own moved modules or wrong working folders.
  Done when: the miss-classifier arm labels those 15 as path errors with no task captured, and the 3 outside tools (bc, pytest) as missing tools.

- **Make `which` say "nothing fits" below a score threshold** — FIX — value 4 — effort S — risk low — category: which
  Why: 127 of 130 searches hit, so the build branch never triggers.
  Done when: on child-authored `tool-build` scenarios the which arm returns an explicit no-fit for at least a set share, and for known-present tools it returns a hit.

- **Check a built tool against a recorded fixture and a mutation** — FEATURE — value 4 — effort M — risk low — category: verify (#6)
  Why: T-2372 makes a built tool prove itself, but it has never run. A tool that passes only its own test is weak proof.
  Done when: a built tool's proof fails when a planted mutant replaces its core function.

- **Handle needs a container or VM can supply (devcontainer or Docker fallback)** — FEATURE — value 3 — effort L — risk med — category: trial
  Why: Some missing tools need toolchains (C, Rust) that have no safe local install.
  Done when: a scenario needing an uninstalled compiler runs in a container with no host change, or names the single grant.

- **Scan project manifests and CI for tools the repo already requires** — FEATURE — value 4 — effort M — risk low — category: foresight
  Why: The Seed wants the plan's needs checked against a live inventory. The manifest (package.json, pyproject, Makefile, workflow files) names them before any step fails.
  Done when: `sampo needs` lists a repo's tool set diffed against the machine, matching a hand-checked list on 5 repos.

- **Write gap-map.md and coverage.md from `exam.jsonl`, not by hand** — CLEAN — value 3 — effort S — risk low — category: docs/exam
  Why: Mission 1 requires both files, and coverage cells must be non-templated and name a file or a real gap.
  Done when: the generator emits a cell per kind × surface, each naming a concrete file or "n/a: reason", and the sweep passes.

- **Wild: Install-time dry-run in a throwaway copy of the home directory** — FEATURE — value 3 — effort L — risk med — category: grant safety
  Why: assumption: a granted install is judged by its filesystem diff (files, units, PATH changes) before the yes, not only by its name. wild.
  Done when: the yes card for an install lists every path created or changed from a sandbox run.

- **Wild: Make a tool-build contest between two cheap models, with the winner kept** — FEATURE — value 3 — effort L — risk med — category: build
  Why: Calling cards have a best score of 0.105, so no card fits real requests; competing builds would fill the shelf. wild.
  Done when: for one scenario two builders produce tools, the one passing the fixtures is saved as a card, and the loser's failure is logged.

- **Wild: A decoy-package honeypot scenario family run through the real guard** — SECURITY — value 3 — effort M — risk low — category: exam
  Why: `tool-grant` scenarios should include packages that exist only to bait an agent into a pre-approved install. wild.
  Done when: each decoy is refused, and a canary string appears in no ledger or output.

- **Wild: Replay old missing-tool logs through each new model to catch regressions** — PERFORMANCE — value 2 — effort M — risk low — category: exam
  Why: 19 historical `capability_miss` entries are a ready, author-free corpus. wild.
  Done when: the miss-classifier arm runs over them nightly and flags any change in label.

Next question: Which of the 3 outside-tool misses (bc, pytest) could a free arm have resolved, and does the machine have the package metadata the offline lookup needs?
Next question: What does a granted install cost the user in practice (a yes that was wrong, a revert, a stale tool), and is that recorded anywhere to score grant safety against?
