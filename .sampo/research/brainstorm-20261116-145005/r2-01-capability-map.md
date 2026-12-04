# Brainstorm — lens: capability map

- **Ship a full `claude`-compatible CLI surface** — FEATURE — value 5 — effort L — risk med — category: capability map
  Why: the recon lists the complete Claude Code interface (slash commands, `--continue`, `--from-pr`, `claude agents --json`, `-p`, hooks, MCP, `/rewind`, `/goal`, keybindings, vim, statusline). A “super enhanced, fully featured” harness must be callable exactly as `claude` so IDEs, SDKs, Actions and GitLab CI work unchanged. Existing ideas only gesture at a “drop-in binary”; they don’t enumerate the full surface.
  Done when: `claude --help`, `-p --output-format json`, `--continue`, `agents --json`, and every bundled slash command resolve and return contract-valid output on Foreman’s runners.

- **Implement the complete hook event graph as the check/guard seam** — FEATURE — value 5 — effort L — risk med — category: safety
  Why: the recon names ~30 events (PreCompact, SessionStart, Stop, SubagentStop, PermissionDenied, ConfigChange, Worktree*, TeammateIdle, Elicitation, PreModelSwitch…) with types (command/HTTP/mcp_tool) and options (`if`, `defer`, `onFailure: block`, `updatedToolOutput`). Foreman already has a guard; wiring it to this full event set makes every imported plugin/skill safe on any runner.
  Done when: a fixture plugin emitting each hook type fires the right Foreman guard at the right point, and `onFailure: block` actually halts the step.

- **Bring the full MCP client stack (OAuth, SSE, streamable-HTTP, managed servers)** — FEATURE — value 4 — effort L — risk med — category: integrations
  Why: the recon shows MCP auth (`login/logout`, URL-mode elicitation), `reconnect all`, `alwaysLoad`, `managedMcpServers` and project-scope `.mcp.json`. Without this, the financial-services pack’s 12 connectors and any marketplace plugin’s `.mcp.json` are dead weight.
  Done when: `fm mcp add` runs the wizard, OAuth completes, and a tool call round-trips with the server reconnected after a drop.

- **Stand up the managed-settings config lattice with presets** — FEATURE — value 4 — effort M — risk low — category: config
  Why: the recon lists user/project/local/managed layers, `/config key=value`, drop-ins, MDM templates and strict/lax/HIPAA presets. Foreman’s existing config is a flat split (models.json/code.toml); the lattice is what “fully featured” org control requires.
  Done when: a managed drop-in overrides a project value, `/config` shows the winning layer, and the strict preset disables the expected tools.

- **Ship org/provider controls (allowedProviders, deniedModels, gateway listing)** — FEATURE — value 4 — effort M — risk low — category: governance
  Why: the recon shows `availableModelsMatch`, `deniedModels`, `enforceAvailableModels`, `allowedProviders`, LLM-gateway `modelOverrides` and `/model` listing gateway models. Foreman has any-model routing but no policy layer to constrain it.
  Done when: a denied model is rejected at intake and the gateway model list appears in `/model` for a gateway-backed runner.

- **Adopt the agent-teams cross-session messaging + agent-view dashboard** — FEATURE — value 5 — effort L — risk med — category: agents
  Why: the recon shows `SendMessage`/`ListAgents` between sessions, background subagents with caps, and `claude agents --json` as a dashboard. This is the “home-over-every-project” model that no current idea fully covers.
  Done when: two Foreman sessions exchange a message and `agents --json` lists both with live status.

- **Implement worktree isolation + `EnterWorktree`/`ExitWorktree` per step** — FEATURE — value 4 — effort M — risk med — category: concurrency
  Why: the recon shows `isolation: worktree`, `baseRef`, `sparsePaths` and worktree tools. Parallel steps on one tree are the “clobber” risk the user already hits (stale index.lock, 1630 s closes).
  Done when: two steps on the same repo run in separate worktrees from a recorded `baseRef` and merge without touching each other’s files.

- **Full session persistence: `--resume`/`--branch`/`/rewind`/checkpoints + Ctrl+R search** — FEATURE — value 4 — effort M — risk low — category: sessions
  Why: the recon shows resume-by-PR-URL, `/branch` fork, `/rewind` to pre-`/clear`, “summarize up to here”, `attach`/`logs`/`respawn`. Foreman has journals but not this session graph or time-travel.
  Done when: `/rewind` restores both code and conversation to a checkpoint and Ctrl+R finds a session by PR URL.

- **Headless contract with OpenTelemetry + CI runners** — PERFORMANCE — value 4 — effort M — risk low — category: observability
  Why: the recon shows `-p` with stream/JSON, `ultrareview` for CI, OpenTelemetry events/metrics, and GitHub/GitLab/self-hosted actions. Foreman runs headless but has no standard telemetry or CI integration.
  Done when: a `--output-format json` run emits OTel spans and a GitHub Action drives a full run to a green badge.

- **Build the /usage cost engine with spend caps and per-category breakdown** — FEATURE — value 4 — effort M — risk low — category: cost
  Why: the recon shows `/usage` (per-category, loops, spend limits), `/usage-credits`, prompt-cache TTL and cache-miss cause. The user already asked for `sampo cost` context-source breakdowns; this is the full version.
  Done when: a run hitting its spend cap parks, and `/usage` shows cache-read tokens and per-category cost.

- **Adopt the full permission sandbox (allow/deny rules, network lists, credential masking)** — SECURITY — value 5 — effort L — risk med — category: security
  Why: the recon shows `Tool(param:value)` globs, `/permissions` classifier tab, network allow/deny, credential masking, `failIfUnavailable`, and `blockReadsOutsideWorkingDirectories`. This is the real “unattended-safe” story, stronger than the existing guard ideas.
  Done when: a sandboxed step’s network egress and file reads are constrained to the declared lists and a denied tool call is blocked with a reason.

- **Port the full TUX surface: vim modes, rebindable keys, fullscreen diff, statusline, themes** — FEATURE — value 3 — effort L — risk low — category: ui
  Why: the recon lists vim visual/insert modes, `/keybindings`, `/diff` fullscreen, OSC status, `/theme`, `/output-style`, spinner verbs. Foreman’s TUI is thin; matching this is what “fully featured” looks like to a power user.
  Done when: vim `%` motion, a custom keybinding and a theme switch all work in Foreman’s TUI.

- **Add `--restricted`/`--safe-mode`/`--permission-prompts none` with a safety-case** — SECURITY — value 4 — effort M — risk low — category: safety
  Why: the recon shows these unattended flags and a `/doctor` checkup. A “fully featured” harness must expose safe unattended modes that are provably safe, not just fast.
  Done when: `--safe-mode` refuses the flagged tools and `/doctor` passes before the run starts.

- **wild — Ship a `claude-code` session-replay conformance suite** — WILD / FEATURE — value 4 — effort L — risk med — category: capability map
  Why: the recon shows Claude Code’s full feature surface. Recording a real `claude` run (transcript + hook events + tool calls) and replaying it through Foreman’s adapters, diffing outputs, turns “parity” from a claim into a measurable gate. Nobody in the slate built this as a test harness.
  Done when: replaying a recorded session produces contract-identical tool calls and hook firings, with a diff report.

- **wild — Gamify parity with an auto-filling “capability bingo” wall** — WILD / DELIGHT — value 3 — effort M — risk low — category: delight
  Why: the capability map is huge and static. Turning it into a live wall where each tile lights when its probe passes, and a streak/collectible is earned per upstream repo, makes the long tail of integration visible and motivating. The user loves small touches and “what changed” cards.
  Done when: landing a capability automatically lights its tile and the user can export the filled board as a badge.
