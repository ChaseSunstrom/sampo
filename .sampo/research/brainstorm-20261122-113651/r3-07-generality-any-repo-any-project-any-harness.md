# Brainstorm — lens: generality: any repo, any project, any harness

- **Auto-detect a per-harness sensitivity and capability map at cold-start** — FEATURE — 5 — M — low — harness compat
  Why: 9 of 16 headless resolver runs refused because Claude Code treats `.claude` paths as sensitive; the awk `>` false refusal shows the guard doesn't understand harness shell semantics. Each harness has unique path-sensitivity, tool, and permission rules; none are hand-coded today.
  Done when: Sampo on a new harness with zero config produces a map that correctly predicts which paths and commands will be refused, and the guard pre-empts them.

- **Model build-artifact isolation as an auto-detected per-repo map** — FEATURE — 5 — M — low — build isolation
  Why: "Two checkouts sharing one cargo target dir, stale binary by mtime" parked 16 lanes. Every language has artifact dirs (cargo target, node_modules, .venv, __pycache__) that must be isolated per-lane; the map is not detected today.
  Done when: Two concurrent lanes on any repo never share a build-artifact directory; the map is auto-detected at cold-start.

- **Model the verify graph as a DAG, not a single command string** — FEATURE — 5 — L — med — verify graph
  Why: "Shape tests no lane touching those modules ran; found hours later" — affected tests unidentified because verify is one command. A polyglot repo's verify is a DAG (build Rust → build Python → integration → linters).
  Done when: A one-file change in a polyglot repo triggers only the affected verify subset, auto-detected from the repo's build structure.

- **Make cross-harness state compatibility a hard tested requirement** — FIX — 5 — M — med — state portability
  Why: Land restarts drop queued closes (60 merged lanes left open, 10 GB worktrees); state is coupled to CC worktree paths and hook payloads. A task started in CC can't resume in headless without re-reading briefs.
  Done when: A CC-started task resumes in `sampo code` headless with zero data loss and zero brief re-reads; a conformance test covers the round-trip.

- **Define the zero-config degradation path for repos Sampo cannot detect** — FEATURE — 4 — M — low — cold start
  Why: The pack says "any repo, any project" including "stacks the user doesn't have yet." Today, a single-file script with no test, no build system, and no VCS produces an undefined path; the degradation ladder is not defined.
  Done when: Sampo on a single Go file (no test, no build, no git) produces a working minimal pipeline that doesn't error, and the degradation is logged.

- **Auto-detect file ownership and conflict potential from arbitrary repo structure** — FEATURE — 4 — M — med — file ownership
  Why: "11+ lanes parked on conflicts in giant shared modules (cli.py over 12k lines, train.py, lanes.py, core.py, MASTER.md)" assumes a specific layout. A Go module with cmd/ and pkg/ or a Rust workspace needs the same detection, structure-agnostic.
  Done when: Sampo identifies hot files and conflict potential in a repo layout it has never seen, without hand-coded paths.

- **Normalise the harness event model through per-harness adapters** — CLEAN — 4 — L — med — event model
  Why: Core logic is coupled to CC's PreToolUse/PostToolUse/UserPromptSubmit/Stop. 368 slow PreToolUse hooks under load (mean 1.2 s, 73 timeouts). A harness with different event names or payloads breaks the core.
  Done when: Core Sampo logic runs identically on two harnesses with different event models; zero harness-specific code in the core; conformance test passes.

- **Wild: let the repo generate its own conformance test suite** — FEATURE — 4 — L — med — self-test
  Why: wild. A fixed conformance suite doesn't scale to the infinite space of repos. Add Rust to a repo → Sampo auto-generates Rust conformance tests. Generality becomes self-verifying: the system tests itself on the repo it's running on.
  Done when: Adding a new language to a repo causes Sampo to auto-generate and run that language's conformance tests, with no manual test authoring.

- **Wild: run one task in multiple harnesses simultaneously and merge the best result** — FEATURE — 3 — L — high — polyglot harness
  Why: wild. The ultimate generality proof: the same task runs in Claude Code, opencode, and headless at once. Best result merged. Natural A/B: which harness is cheapest for which task kind?
  Done when: One task runs in three harnesses simultaneously; the best result is merged; a per-harness cost comparison is produced.

- **Wild: ship `sampo foreign --repo URL --harness NAME` as a first-class command** — FEATURE — 5 — L — med — generality product
  Why: wild. "Any repo, any project" but the only proof today is running Sampo on its own repo. A first-class command on an arbitrary GitHub repo with an arbitrary harness makes generality demonstrable and marketable.
  Done when: `sampo foreign <url> <harness>` runs the full lifecycle and produces a pass/fail conformance report per capability, with a cost comparison.

- **Combine sensitivity, artifact, verify, and structure into one cold-start compatibility matrix** — FEATURE — 5 — L — med — compat matrix
  Why: Ideas 1–3 and 6 are pieces of the same cold-start problem. The pack shows multiple cold-start failures (headless refusals, flake, conflict parks) that are all "Sampo doesn't know what it can do on this repo with this harness." One matrix eliminates all of them in one pass.
  Done when: New repo + new harness: full matrix computed in under 30 seconds; first lane completes with zero false refusals, zero flake, zero conflict parks.

- **Make the guard parse the harness's shell semantics before deciding** — FIX — 5 — S — low — guard semantics
  Why: "Bash guard reads `>` inside a single-quoted awk program as a redirect: `awk '{if ($2>m)m=$2}'` was refused as a write to state/m." The guard parses the raw command string without understanding the harness's shell quoting.
  Done when: The guard handles single-quoted awk, nested escapes, and variable expansion across all supported harnesses; zero false refusals on a 50-command test corpus.

- **Make the foreign-repo conformance report the gate for the "10× cheaper" claim** — FEATURE — 4 — M — low — cost proof
  Why: The target is "a tenth of what plain Claude Code spends on the same task" but the cost comparison is only on the Sampo repo. The foreign-repo report (idea 10) should include Sampo-vs-CC cost on the same task, making the claim verifiable on any repo.
  Done when: The conformance report includes a Sampo-vs-CC cost comparison on the same task; the "10×" claim is verified on at least 5 diverse repos.

The verify DAG (idea 3) answers "what is the single source of truth the close gate should read for red": red = any affected verify step fails, auto-computed from the DAG, replacing the current single-command verify. The normalised event model (idea 7) answers "smallest event schema": the core consumes a harness-agnostic event set; the per-harness adapter handles everything else, so the schema is the intersection of all harnesses' event vocabularies.

Next question: what is the minimal harness capability probe (tool list, event names, permission model, VCS type, build system) Sampo must run before its first lane on an unknown repo, and which of those are currently hard-coded?
Next question: for the verify DAG, does auto-detection need a per-language dependency resolver, or can it read the build system's own dependency graph (cargo, npm, pip) to map file changes to affected verify steps?
