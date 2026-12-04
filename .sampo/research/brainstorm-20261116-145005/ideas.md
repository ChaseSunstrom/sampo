# Ideas by round (deduplicated titles; details in the lens files; "near T-…" names a finished task that shares most of an idea's words)
Ideas: 42 distinct (the bullets under Round, Deepened and Cross-bred; the tallies below are counts, not ideas)

## Round 1
- Build one capability matrix of the six repos and fill the holes
- Turn the CC CHANGELOG into a live feature-gap board with an ingest cadence
- Port the Agent SDK / headless `-p` contract so Foreman drives and is driven
- Unify runner addressing into one address string with a capability card per runner
- Ship the managed-settings layer model (user/project/local/managed) as Foreman's config lattice
- Implement the full hook event set as Foreman's check/guard seam
- Adopt the agent-teams cross-session messaging primitive
- Wire worktree isolation with `baseRef` + sparse paths per step
- Add the `--from-pr` / PR-intake surface for GitHub, GitLab, Bitbucket, GHE
- Surface 1M-context + auto-compaction + `/context` suggestions for long runs
- Build the org/enterprise controls set (enforce, deny, allowedProviders, gateway)
- Wild: Emulate a full CC session replay — record a real Claude Code run, replay it through Foreman's adapters, and diff
- Wild: Turn the 17 managed-agent cookbooks into named, runnable "agent archetypes" with a picker
- Wild: Ship a "capability bingo" that auto-fills tiles as each upstream feature lands, gamifying parity
- Wild: Offer a "rival-replay" mode: paste a competitor's session transcript and Foreman re-runs it on your runners, side-by-side
- Treat the six repos as a reference implementation, not a dependency
- Adopt only the Agent Skills SKILL.md format as the one exchange
- Use the prompt tutorial as a test oracle, not a prompt library
- Extract the evaluator-optimizer loop from the cookbook as the only retry mechanism
- Make the financial-services repo a "prompt template pack," not a data pipeline
- Treat the Claude Code CHANGELOG as a feature-requirements document, not a changelog — near T-0692 (done): Milestone: Intelligence — Planning and decomposition (2)
- Wild: Write a fake `claude` binary that forwards to Foreman's multi-model router
- Wild: Run the six repos' own test suites against Foreman as a conformance suite
- Wild: Turn the "1630 s of a 1685 s close" complaint into a cache-hit bench
- Wild: Let the user's "dropped" requests become a spec for what not to build
- Reduce the six-repo integration to one HTTP GET and one JSON parse
- Wild: Make the "super recursive" loop itself a skill — near T-1479 (done): Super recursive brainstorm and improve foreman, way more sk…
- Wild: Use the "discernment-nudge" skill as Foreman's own self-check

## Round 2
- Ship a full `claude`-compatible CLI surface
- Implement the complete hook event graph as the check/guard seam
- Bring the full MCP client stack (OAuth, SSE, streamable-HTTP, managed servers)
- Stand up the managed-settings config lattice with presets
- Ship org/provider controls (allowedProviders, deniedModels, gateway listing)
- Implement worktree isolation + `EnterWorktree`/`ExitWorktree` per step
- Full session persistence: `--resume`/`--branch`/`/rewind`/checkpoints + Ctrl+R search
- Headless contract with OpenTelemetry + CI runners — near T-0014 (done): Headless remote forever mode: fm serve runs Claude Code Rem…
- Build the /usage cost engine with spend caps and per-category breakdown
- Adopt the full permission sandbox (allow/deny rules, network lists, credential masking)
- Port the full TUX surface: vim modes, rebindable keys, fullscreen diff, statusline, themes
- Add `--restricted`/`--safe-mode`/`--permission-prompts none` with a safety-case — near T-3704 (done): Agents never need rm for Sampo's own bookkeeping, and docto…
- wild — Ship a `claude-code` session-replay conformance suite
- wild — Gamify parity with an auto-filling “capability bingo” wall

## New ideas per lens
- capability map: 29
- approaches: 13

## Coverage (ideas per category)
- scoping 3
- safety 3
- upstream breadth 2
- agent breadth 2
- concurrency 2
- fidelity 2
- delight 2
- reliability 2
- performance 2
- capability map 2
- sdk surface 1
- runner breadth 1
- config breadth 1
- hooks breadth 1
- git breadth 1
- context breadth 1
- policy breadth 1
- strategy 1
- simplification 1
- capability 1
- simplicity 1
- meta 1
- integrations 1
- config 1
- governance 1
- agents 1
- sessions 1
- observability 1
- cost 1
- security 1
- ui 1
Thin (0-1 ideas): user value, security, privacy, ui, devices, agents, simplicity, developer experience, observability, docs
