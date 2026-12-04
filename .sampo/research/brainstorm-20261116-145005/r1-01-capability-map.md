# Brainstorm — lens: capability map

- **Build one capability matrix of the six repos and fill the holes** — FEATURE — value 5 — effort L — risk low — category: upstream breadth
  Why: the pack lists each repo's features but never a union-vs-Foreman gap table. A best-in-class harness ships a matrix: every marketplace plugin category (26 db, 53 dev, 12 monitor…), every cookbook pattern, every skill, every hook event, every CC permission mode, marked covered / adapter / gap / refused. The pack shows gaps: LSP plugins, MCP-only plugins, 1M context, /goal, worktree `baseRef`, agent teams `SendMessage`, 17 managed-agent notebooks, 12 finance connectors — none mapped.
  Done when: `fm upstream matrix --csv` emits one row per upstream capability with a coverage column, and a test asserts no row is silently dropped.

- **Turn the CC CHANGELOG into a live feature-gap board with an ingest cadence** — FEATURE — value 4 — effort M — risk med — category: upstream breadth
  Why: the pack read the 1.06M-char CHANGELOG via a summarizer and admits 2.0.x and boundaries are unverified; a "fully featured" harness can't stay current from one manual pass. Ingest by ETag, diff releases, auto-file work items for new flags (`--permission-prompts`, `fallbackModel`, `modelOverrides`) and close them when adapters land.
  Done when: a new CC release produces a diffed changelog entry and an auto-created, deduped work item for each new user-facing flag within one poll.

- **Port the Agent SDK / headless `-p` contract so Foreman drives and is driven** — FEATURE — value 5 — effort L — risk med — category: sdk surface
  Why: the pack flags headless `-p` with JSON/stream output and TS/Python SDKs as top-3 for fm code, and lists a TS+Python SDK as a CC capability Foreman lacks. A complete harness exposes both directions: Foreman drives any CLI as a step, and external SDKs/CI drive Foreman.
  Done when: a Python and a TypeScript one-liner start a Foreman run, stream structured events, and `--output-format json` output is validated against a published schema.

- **Unify runner addressing into one address string with a capability card per runner** — CLEAN — value 4 — effort M — risk low — category: runner breadth
  Why: the pack shows Claude Code, codex, gemini, aider, local models, and gateway providers as separate code paths; "work with anything" needs one address string (`provider://model?effort=`) plus a card (context, tools, prefill, cost, privacy) so routing is data, not branches.
  Done when: adding a new runner touches only its adapter and the card; a test asserts no model name is hardcoded outside the card.

- **Ship the managed-settings layer model (user/project/local/managed) as Foreman's config lattice** — FEATURE — value 4 — effort M — risk med — category: config breadth
  Why: the pack lists CC's 4-tier settings hierarchy, `availableModelsMatch`, `deniedModels`, MDM drop-ins and strict/lax/HIPAA presets as top-15; Foreman currently splits models.json/code.toml. A best-in-class version layers org policy over project over user, tighten-only.
  Done when: a managed drop-in denying a model beats a permissive project file, and a test proves the lattice is tighten-only (no path raises privilege past managed).

- **Implement the full hook event set as Foreman's check/guard seam** — FEATURE — value 5 — effort L — risk med — category: hooks breadth
  Why: the pack enumerates ~20 CC hook events (PreCompact, SessionStart, StopFailure, PermissionDenied, FileChanged, PreModelSwitch…) with `if`/`defer`/`onFailure: block`. Foreman has guards but not the event surface; a complete harness lets any guard or tool attach to any lifecycle point on any runner.
  Done when: a user-defined hook on `FileChanged` and one on `PreModelSwitch` fire on the correct events during a run, with `defer` observable in the journal.

- **Adopt the agent-teams cross-session messaging primitive** — FEATURE — value 3 — effort M — risk med — category: agent breadth
  Why: the pack notes CC's `SendMessage`/`ListAgents` and background agent view; Foreman's workers are fire-and-forget. A fully featured harness lets parallel background steps observe and message each other (coordinator, peer, quorum) — the home-over-every-project model.
  Done when: two background steps exchange a message mid-run and a coordinator step collects both, with the exchange in the run journal.

- **Wire worktree isolation with `baseRef` + sparse paths per step** — FEATURE — value 4 — effort M — risk low — category: concurrency
  Why: the pack flags CC's `--worktree`, `isolation: worktree`, `baseRef`, `sparsePaths` as top-5; Foreman runs parallel steps in one tree and the pack's own user complaints are about clobbering/stale locks. A complete version isolates each parallel step.
  Done when: two parallel steps edit disjoint files in isolated worktrees, merge cleanly, and a test proves no cross-step path leak.

- **Add the `--from-pr` / PR-intake surface for GitHub, GitLab, Bitbucket, GHE** — FEATURE — value 3 — effort M — risk med — category: git breadth
  Why: the pack lists CC's `--from-pr` and `prUrlTemplate` and PR badges; the user's words show heavy git/PR/CI pain (stale index.lock, push-holding hooks, CI red). A best-in-class harness opens a run directly from a PR URL, both directions.
  Done when: `fm code --from-pr <url>` opens a run scoped to that PR's diff across three of the four hosts, and a test covers at least two.

- **Surface 1M-context + auto-compaction + `/context` suggestions for long runs** — PERFORMANCE — value 3 — effort M — risk med — category: context breadth
  Why: the pack lists CC's 1M context, auto-compaction, idle compaction and `/context` with suggestions; the user's PERF asks (sampo cost, context source) show context is already a felt cost. A complete harness compacts and reports context provenance, not just burns it.
  Done when: a run exceeding the window auto-compacts, keeps the plan + skills prefix, and `fm code --context` shows per-source token share matching the journal.

- **Build the org/enterprise controls set (enforce, deny, allowedProviders, gateway)** — SECURITY — value 4 — effort M — risk med — category: policy breadth
  Why: the pack lists `enforceAvailableModels`, `deniedModels`, `allowedProviders`, LLM-gateway `modelOverrides`, `ANTHROPIC_CUSTOM_MODEL_OPTION`. A "fully featured" harness has org policy, not just user config; the user's privacy/autonomy complaints (silent autonomy drop, risk budget) need a policy layer.
  Done when: a managed policy restricting providers blocks a disallowed runner and emits a structured denial the home screen can rank.

- **Wild: Emulate a full CC session replay — record a real Claude Code run, replay it through Foreman's adapters, and diff** — FEATURE — value 4 — effort L — risk high — category: fidelity
  Why: the pack read CC via a summarizer and marks much unverified; the strongest "super enhanced harness" proof is a bit-for-behaviour diff of a recorded CC session (TUI events, tool calls, hooks, permission prompts) against Foreman's run of the same task. Nobody proposed a replay-oracle.
  Done when: a 10-step recorded CC session replays on Foreman and the tool-call + permission sequence matches within a defined tolerance, with the diff printed.

- **Wild: Turn the 17 managed-agent cookbooks into named, runnable "agent archetypes" with a picker** — FEATURE — value 3 — effort M — risk med — category: agent breadth
  Why: the pack notes 17 managed-agent notebooks (plan-big-execute-small, advisor mid-turn, outcome graders, spend caps, repo-picked skills) as a capability Foreman lacks; a best-in-class harness offers these as one-tap archetypes, not raw notebooks.
  Done when: picking the "plan-big-execute-small" archetype routes plan to the strong model and steps to the cheap one, with the split visible in the run report.

- **Wild: Ship a "capability bingo" that auto-fills tiles as each upstream feature lands, gamifying parity** — DELIGHT — value 2 — effort S — risk low — category: delight
  Why: the user's words show they track parity and coverage obsessively (README figures, cost breakdowns, capability matrices already implied). A best-in-class harness makes the gap matrix alive: tiles fill, a pulse fires, and a "next to try" suggests the highest-value remaining tile.
  Done when: adopting one upstream capability fills its bingo tile with animation, and the home screen shows the remaining tiles ranked by value.

- **Wild: Offer a "rival-replay" mode: paste a competitor's session transcript and Foreman re-runs it on your runners, side-by-side** — FEATURE — value 3 — effort L — risk high — category: fidelity
  Why: the pack's recon is built on reading others' (CC's) capabilities; the user has pasted rival-plugin/skill ideas for trial. A fully featured harness can take any transcript (CC, codex, gemini) and replay it on Foreman's runners, reporting cost/latency/quality deltas — turning competitor features into measurable Foreman work.
  Done when: a pasted CC transcript produces a side-by-side report of tool calls, cost and latency on a Foreman runner vs the original.

Next question: which of the six repos' features should be hard-required in the capability matrix versus optional, so the matrix can be "complete" without listing every third-party plugin?
Next question: what is the canonical address-string grammar and capability-card schema that lets a new runner be added with zero core changes?
