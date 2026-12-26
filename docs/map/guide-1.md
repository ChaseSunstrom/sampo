# Sampo map: guide (part guide-1)

Full text of [MASTER.md](../../MASTER.md) sections 1 (what Sampo is), 2 (how to prompt it), 4 (interaction diagram), 5 (lifecycle walkthrough), 6 (source of truth), 7 (integrations), 8 (relationship to BUILD_PROMPT.md and the repo), 10 (known limitations) and 11 (deviations from BUILD_PROMPT.md). MASTER.md keeps each heading and links here, so the index stays under its cap with room for new entries (T-4562).

### 1. What Sampo is

Sampo is a local discipline layer for coding agents: a small state CLI `sampo` and one hook dispatcher, packaged as a Claude Code plugin (hooks, skills, always-on rules, read-only agents) and wired into Codex, Gemini CLI (legacy: Code Assist Enterprise/API keys; individuals moved to Antigravity `agy`) and opencode by `sampo agents install`, with `sampo smith` running the same loop on any model. It runs every request, however terse, through one loop:

**capture → expand → ground → plan → execute → verify → reflect → record**

It keeps one central, current record per project (what's active, what's queued, what was decided, what was learned), refuses "done" without recorded evidence, captures new ideas instead of chasing them, resumes at the exact step after `/compact`, `/clear` or a new session, blocks dangerous commands in bypass mode, audits finished work through independent lenses before it counts as done, asks for consent in plain chat (never by making you run a command), brainstorms open-ended requests, and keeps working through the queue ("drive", optionally in full autonomy) until it's empty or it needs you. It's cheap: ~62 always-on instruction lines and ~1.3k tokens of skill/agent descriptions; hooks run at p50 ≈ 29 ms, p95 ≤ 33 ms (no `traceback` or `dataclasses` on the hook path: `fmcore.record` stands in for `@dataclass`, tracebacks load only on errors; `tests/test_core.py` keeps it that way).

**Rune towers.** Several Rune towers can share a project: `sampo genesis --tower NAME <verb>` works on `research/genesis/towers/NAME` (own gen-0, docs, steers.md, exam lines); moons, exam scenarios and the user's steers stay shared at the root; `sampo genesis towers` lists them; publish, export and live stay root-only (T-3053).

### 2. How to prompt it

A plain one-line request gets the full treatment: Claude classifies it ("Treating this as FIX, tier S."), writes a brief, plans to the tier, executes, verifies with evidence and records.

```
fix the login timeout on slow wifi                       ← one-liner: classified and planned
FIX: login times out after 30s on slow networks          ← tagged
FEATURE: export report as CSV @src/reports #T-0012       ← @scope, depends on T-0012
CLEAN!: collapse the three date helpers into one         ← ! urgent (preempts)
PERF?: dashboard first paint takes 4s                    ← ? explore: options + recommendation, no code yet
SECURITY: review the upload endpoint
CONTEXT: Django app; don't touch migrations              ← applies to every item in the block
NEVER: push to main                                      ← CONSTRAINT / MUST / NEVER
DONE-WHEN: all tests pass and the CSV opens in Excel     ← block acceptance
SKIP: mobile layout                                      ← non-goal
```
Tags: CLEAN (REFACTOR, TIDY) · PERFORMANCE (PERF) · SECURITY (SEC) · FIX (BUG) · FEATURE (FEAT, CAPABILITY, CAP, ADD) · RESEARCH (SPIKE, INVESTIGATE) · CONTEXT (NOTE) · CONSTRAINT (MUST, NEVER) · DONE-WHEN (ACCEPT) · SKIP (OUT).

Order: BASELINE → RESEARCH → CLEAN → PERFORMANCE → SECURITY → FIX → FEATURE → FINAL VERIFY → REFLECT. Dependencies override it; a baseline-breaking FIX and critical security findings are hoisted.

Override words: `NOW:` (checkpoint, switch, offer to resume) · `PAUSE` / stop / hold on (checkpoint; drive pauses) · `RESUME` · `STATUS` · `FULL AUTO` / `STANDARD AUTONOMY` (whole message) · "that's for the current task" (your last message was a steer, not new work). Anything new while a task is active is captured, not started.

Plain words work too: Claude runs every command itself ("is sampo ok?" → doctor, "clean up" → tidy, "this repo is sensitive" → `sampo sensitive on`). Open-ended ("super improve it"), exhaustive ("limitless", "every possible …") and broad ("a ton of …") requests go to `/sampo:brainstorm` (eight lenses, capability map and approaches among them; every idea cluster grounded and shown to you); a repo-wide cleanup goes to the `clean/repo-sweep.md` playbook. When Claude needs your consent for a guard category it runs `sampo ask`, and Claude Code shows you its own permission prompt saying exactly what would be granted; approving grants it (only an approved prompt for that very call can), refusing refuses it, and nothing you type in chat cancels it. For ongoing work on Sampo itself, `sampo ask ID core --standing` asks once for a standing yes that covers Sampo's own code, rules and evals for every later task (settings, state and the guard file still ask; like trust, it covers a finding that names one file by its real path, a relative shell write included, never a tree write or a target not known before it runs: T-0180); `sampo standing` shows it and `sampo standing off` revokes it. `/fm-trust on`, typed by you (the mod checks the prompt came from you), also lets Claude edit the guard and Claude Code settings until `/fm-trust off` or `sampo trust off`; `sampo trust` shows it, and Claude can never turn it on. Other questions come as an AskUserQuestion prompt. In full autonomy nothing is asked mid-run; what only you can grant is asked at the end.

Slash commands (Claude can start all but capture, tidy, doctor, design-extract, genesis and initiative itself): `/sampo:intake` · `/sampo:brainstorm` · `/sampo:next` · `/sampo:resume` · `/sampo:status` · `/sampo:capture <text>` · `/sampo:tidy` · `/sampo:doctor` · `/sampo:reflect` · `/sampo:improve` · `/sampo:playbooks` · `/sampo:debug-test` · `/sampo:release` · `/sampo:research` · `/sampo:refactor` · `/sampo:performance` · `/sampo:security-audit` · `/sampo:write-docs` · `/sampo:directions <sentence>` · `/sampo:ui-design` · `/sampo:design-extract [ui root | seed]` · `/sampo:build` · `/sampo:initiative` (user-only: map, find, prove and fix a repo's proven findings, stopping at a receipt, T-2123) · `/sampo:genesis` (user-only: drives `sampo rune step` from gen-0 to the report).

CLI (on the Bash tool PATH): `sampo init|state|queue|next|resume|watch|ui [--json --follow]|projects [--json --follow]|session start|list|tail [--follow]|send|stop|rm|agents|claude list [--all --follow]|show ID [--agent A --follow]|agents|image|files|file|send|serve status --json|intake|capture [--from-file PATH|-]|task new [--interpretation --approach]|show|set|step|ac|evidence [--run CMD [--background]]|wait|finish|prove [--run CMD|--hunks|--vacuous|--same CMD]|audit|log|done|block|drop [--done-in ID|--mistake]|defer [--until DATE]|packet ID [--out PATH]|focus|checkpoint|sentinel|log|ask|decide [--kind costly,outward --reverses T --revisit TRIGGER --revisited T --cites REF --check CMD --review] [--ask Q --default A|--options … --urgent] [--digest] [--answer N]|taste [adopt|decline N]|looks [rank|keep|revert|not|calibrate|learn]|surprise TEXT|vetoes [rm N]|rule [list|add PATTERN [--on bash|path] [--block|--warn] [--why T]|add --from-veto N|rm N]|task assume ID add [--check CMD]|verify N|research add [--from-agent FILE]|list|show NAME|ideas [--rounds N --dry K --deepen K]|recall [--corrections] [TEXT|--task ID]|map [--rebuild]|impact PATH|outline PATH|why FILE[:LINE]|instruments|sym PATH:NAME|fail [FILE]|logs FILE [--since-good FILE]|data FILE|trace [FILE]|pr ID|tour ID|second plan|debate|session|export agents [--out PATH --force]` and
`sampo landscape [--if-due]|deps [--research N]|replay [--days N --accept] [--cmd TEXT --cwd DIR]|bench build [--judged]|run|show|compare|gate|models|duel PLUGIN|versions REV|court|soak|lane new|list|rm|brief ID|gates [TYPE TIER]|quiet -- CMD|cost [--days N]|usage [--prune]|wiring|digest|proof [--days N --json]|share on/off|evals add ID|notify CMD|compact-output [on|off|status]|models [status|newest on|off|pin NAME|off [--codex]]|orders [add --every P|--on-change PATH TEXT|rm N|run]|sensitive on|off|drive on|off|posture [lite|full]|autonomy [standard|full]|ideas|serve [start|status|stop] [PATH]|run [--models S=…,L=…] [--stall MIN]|check [add|rm|list] [--evidence ID] [--repeat N]|audit prep ID [--note TEXT]|audit scan [--base REV]|repeats [dismiss KEY]|triggers [--days N --json]|sync [on|off|status|import|export]|plugins find|check|install|enable|disable|add-marketplace|forget|docs [--strict]|tidy|doctor [--full|--restore-state|--repair]|sweep FIX [--grep TEXT --dry-run]|adopt|inbox gh [--repo R]|canary [--if-changed]|machine [--name NAME]|install-user|uninstall-user` — see `fm --help`.

The procedure is enforced by the harness, not recalled: each task's stage (captured → planning → ready → executing → verifying → auditing → closing) is derived from its brief; `sampo next` and every prompt, session start and Stop note name the one next required action and its procedure (`fmcore.SKILL_FOR`: the skill or playbook that fits, named once a session per hint, T-1697); `sampo focus` refuses a brief that isn't planned for its tier; file edits inside a Sampo project are refused while no task is active (`sampo task new … --ac … --step … --focus` starts a small one in one command).

### 4. Interaction diagram

```mermaid
flowchart TD
    U[Your prompt] --> UPS[UserPromptSubmit hook<br/>intake tags, override words,<br/>PAUSE/RESUME → meta]
    UPS -->|factual note ≤ 400 chars| C[Claude + rules/sampo.md + skills]
    C -->|sampo intake / capture / task / focus / evidence| FM[sampo CLI<br/>atomic writes + lock + ledger]
    FM --> ST[(state/projects/slug<br/>briefs · STATE · INBOX · ledger)]
    C -->|Bash / Write / Edit| PTU[PreToolUse hook<br/>guard: deny + how to authorize<br/>scope note]
    PTU -->|allowed| T[Tool runs]
    T --> POST[PostToolUse: sync for writes, async otherwise<br/>write validators block<br/>touched files → ledger<br/>timeline → events.jsonl]
    C -->|turn ends| STOP[Stop hook<br/>evidence gate: block once per step<br/>drive: continue while work remains that the lead can do now,<br/>while only background waits are open (agents, a train or land, monitors): the turn ends, a builder's notification or the wait timer wakes it (a train or land sends no notification: the timer sees its lock end),<br/>a queued item the lead can start or plan still blocks once: work on it, then wait,<br/>end the turn once when this session's dev-mods changed]
    STOP -->|block reason| C
    TC[TaskCompleted hook] -->|refuse step without evidence| C
    PC[PreCompact hook] -->|sampo checkpoint --auto| ST
    SS[SessionStart hook<br/>startup · resume · clear · compact] -->|reads| ST
    SS -->|state summary ≤ 2000 chars| C
    ST --> SL[statusline · foreman-ui band/pane · sampo watch]
```

### 5. Lifecycle walkthrough (a `FIX:` line to an archived task)

1. You type `FIX: login times out on slow wifi`. **UserPromptSubmit** (`plugin/hooks/hook` → `fmhooks.user_prompt_submit`) injects "Message has 1 intake item (FIX). No active task." and updates `meta.json` (session heartbeat).
2. Claude follows `rules/foreman.md` → `/sampo:intake`: `sampo intake` creates `tasks/T-0012-login-times-out-on-slow-wifi.md` (status captured) from `templates/brief.md`, appends `intake` to `ledger.jsonl`, and regenerates `STATE.md`, `INBOX.md`, `state.line`, `badge.txt`.
3. R1–R4: `sampo task new … --from T-0012` (planned), `sampo task set --section …` (T-1886: a captured task that gets criteria and steps from set, ac add or step add turns planned, unless set names a status), `sampo task ac add` (T-3372: `ac ID list` prints the criteria, `ac ID rm N` removes one unless it or a later one has evidence, and a lone lowercase word is refused as a mistyped verb; and `sampo task ac ID edit N "TEXT :: CMD"` (T-6027: the text after N, as ac add takes it; `--verify CMD|--text TEXT` also work) to fix one; T-0985: a criterion locks once a run of its check has evidence, but a run that never reached the check — exit 127, or a missing file or module the command itself names — is marked `(never ran: …)` and doesn't lock it, so a wrong verify path is edited instead of the task being dropped and redone), `sampo task step add` (T-1959: `sampo task step ID edit N "<text>"` and `rm N`, renumbering the rest; refused once evidence sits at or after that step, since evidence is keyed by step number); grounding reads the code; a tier-M plan compares two approaches. Adjacent ideas go to `sampo capture --source followup` (new briefs).
4. `sampo log baseline …`, then `sampo focus T-0012` (status active). **PreToolUse** runs the guard on every Bash/Write/Edit (`lib/fmguard.py`), notes out-of-scope edits and adds a stack card's pitfalls to a file's first edit (T-0949); a one-line note it already gave since the session's last start or compaction is dropped (`_said_once`, `sessions/<sid>.said`, T-1258), and `test_context_tax` replays a session against per-event byte budgets; a separate, never-blocking Read entry answers the first full Read of a 600+ line file with its outline (T-0724), and in bypass mode answers that read and a subagent's whole read over 8 KB with the first 250 lines and a trailer naming `sampo outline` (T-5597, `_big_read_rewrite`); a repeat Read of a range the same session and agent already read gets a short denial naming the earlier read ("unchanged since your read #N"), or, when the file changed a little, only the changed hunks with the file's line numbers (T-6064, `_read_dedupe` checks in PreToolUse and `_read_record` keeps the read in PostToolUse, so a Read that failed is never kept; `core.read_hunks`; store `state/sessions/<sid>.readseen-<agent>.json`, 0600 in a 0700 folder, written under a lock, text kept only for the newest ranges of a file under 40 KB and never for a credential or secret-named file; the ask right after a note goes through; a compaction or another agent starts from a full read, deliberately: what was shown before it is shown once more; the lead's reads are under it too, and `FOREMAN_READ_DEDUPE=off` (or `SAMPO_READ_DEDUPE=off`) answers every repeat whole, hooks and headless loop alike; the headless loop's `smith.seen_read` answers a changed file with the same hunks); **PostToolUse** records `touched` files and the timeline (`state/events.jsonl`), and validates each write (T-0947). The reply badge `[T-0012 FIX · 2/4 · 14:02]` comes from **MessageDisplay** (screen only).
5. Each step: `sampo task step T-0012 done N --evidence "<cmd>" "<result>"` (refused without evidence). Steers go in with `sampo task log`. If Claude claims "done" without evidence, the **Stop** hook blocks once (`gate.json`); if work remains, **drive** continues it.
5b. Resuming: `claude --continue` with drive on, full autonomy and open work starts its own first turn (SessionStart `initialUserMessage`). A driven turn that changed this session's hot-reloaded mods (`~/.claude/dev-mods/<session>/`) ends on purpose, since Claude Code reloads a mod only when a turn really ends; the Stop hook records `resume_after_reload` in meta and the reloaded foreman-ui submits "Continue the Foreman drive" once (`sampo ui --json` carries the record for 10 minutes; the next prompt clears it).
6. `/compact` mid-task: **PreCompact** writes the auto resume block into the brief; **SessionStart(compact)** re-injects the focus and resume notes.
7. Audits (`references/audit.md`): tier M → `intent` plus the riskiest other lens, each a `sampo:reviewer` run with its own context slice; findings are reproduced, fixed test-first or captured, then `sampo task audit T-0012 <lens> …`. `sampo task ac T-0012 check N --evidence …`, `sampo task done T-0012` (refused unless every step and criterion has evidence and the tier's audits postdate the last edit). `/sampo:reflect`: `sampo decide …` → `decisions.md`; learnings → auto memory; Sampo ideas → `sampo capture --self`.
8. 14 days later `sampo tidy --apply` moves the brief to `archive/YYYY-MM/`, rolls old ledger months into `archive/ledger-YYYY-MM.jsonl`, and records `last_tidy`.

### 6. Source of truth and precedence

| Information | Lives in | Loaded into context |
|---|---|---|
| Sampo operating rules | `~/.claude/rules/foreman.md` (symlink) | every session |
| Your stable preferences | `~/.claude/CLAUDE.md` | every session |
| Project conventions and commands | project `CLAUDE.md` | every session in that project |
| Path/topic-specific rules | `.claude/rules/*.md` with `paths:` | when matching files are read |
| Procedures | skills (`plugin/skills/`) | on demand |
| Current focus and next step | `STATE.md` (generated from briefs) | injected at startup/resume/clear/compact |
| Task specs, progress, evidence | `tasks/T-*.md` | on demand |
| Unplanned requests | briefs with status `captured` (`INBOX.md` is a view) | count + titles injected |
| Why things were decided | `decisions.md` | on demand |
| Durable learnings and gotchas | native auto memory (`MEMORY.md` + topic files) | startup window, then on demand |
| History | `ledger.jsonl` | never wholesale; via `sampo` |
| Pending consent | `meta.json` `pending_approvals` (written by `sampo ask`, decided only by your next prompt typed at an interactive Claude Code; T-1226: a prompt from a `-p`/`--print`/stream-json/SDK process, or a CronCreate/ScheduleWakeup/RemoteTrigger prompt starting with a yes, never decides it) | reported by the prompt hook |
| In-session checklist | the brief's Steps (built-in task tools are off on current models; the TaskCompleted gate is ready if enabled) | via `sampo resume` |
| Knowledge graph | none installed | — |

### 7. Integrations

| Plugin / tool | Stage | How |
|---|---|---|
| context7 (MCP) | GROUND | library/API docs during R2 |
| clangd-lsp, rust-analyzer-lsp | GROUND, VERIFY | diagnostics |
| ponytail | CLEAN, all | minimal-code discipline; `/ponytail:ponytail-audit`, `-debt`, `-review` for CLEAN (injects ~5.7k chars at SessionStart and into every subagent) |
| security-guidance | SECURITY | continuous edit warnings + async Stop/commit reviews (non-blocking; coexists with the Stop gate) |
| code-review | FINAL VERIFY (L) | `/code-review`; `sampo:reviewer` for an independent read-only review |
| skill-creator, `claude plugin eval` | REFLECT / improve | author and evaluate skills; eval referee |
| claude-md-management | REFLECT | content revision on demand; mechanical CLAUDE.md lint is owned by `sampo tidy` |
| frontend-design | FEATURE (UI) | on demand |
| claude-hud | visibility | rendered inside the Sampo statusline wrapper |
| plugin-dev | build only | disabled after the build |
| ECC | disabled | ~41k always-on tokens, sync hooks on every tool call, competing memory/planning, transcript sent to a model at compaction; useful procedures ported to `/sampo:playbooks` |
| superpowers | disabled | competing orchestrator; debugging, TDD and verification ported into intake references |
| pyright-lsp, typescript-lsp | disabled | language servers not installed (re-enable after installing them) |
| playwright, chrome-devtools-mcp | disabled at user scope | enable per web repo: `claude plugin enable <id> --scope local` |
| design, figma (synced) | turned off locally | not doing design work |
| Grafana/InfluxDB/telegraf | history | `plugin/observability/`; enable once the collector endpoint is known |

`sampo next` also names up to three installed skills that fit a task's stage (T-0205); the rules are in [ops-1](ops-1.md).

#### General-purpose agents and integration platforms

Research for T-10490 (2026-12-10). The product the user calls "grokbot" is most likely xAI's Grok Bot (docs.grok.com/grok-bot), a persistent named agent with its own cloud computer, connectors, and an approval model. A separate MindStudio "Grokbot" app also exists; the identity is unverified. The full survey with sources is the research note `general-agent-platforms` (2026-12-03), which read the official Grok Bot and OpenClaw pages and also covers n8n and Zapier. The statuses below are against the connector layer as it stands now (built since that note, T-10529 to T-10533), so they supersede the note where they differ. The sources marked here are the note's sources, not a fresh read.

Status is against Sampo as built today: **built** = in the tree and working, **partial** = a piece exists or is in flight, **new** = nothing in the tree. Each row names the file or task that grounds it, and the Configure column names the command that sets the feature up (`none yet` when there is no setting).

| Area | Feature | Seen in | Sampo | Configure | Grounded in |
|---|---|---|---|---|---|
| Research, writing | general tasks beyond code (research, drafting, documents) | Grok Bot, OpenClaw skills | partial | none; skills are picked by stage (`sampo next`) | plugin skills (`sampo:write-docs`, `sampo:research`); no general writing workflow outside the repo |
| Scheduling | recurring run every period (30m, 6h, 1d, 1w) | Grok Bot routines, OpenClaw cron | built | `sampo orders add --every PERIOD` | `plugin/lib/sampo/orders.py` (`--every`) |
| Scheduling | calendar or cron schedules with time zones | OpenClaw cron and calendar skills | new | none yet | `orders.py` takes periods only |
| Triggers | act when a file changes | OpenClaw workflows | built | `sampo orders add --on-change PATH TEXT` | `orders.py` (`--on-change PATH`) |
| Agents | persistent named agent with its own workspace | Grok Bot (own cloud computer) | new | none yet | `sampo serve` and the Factory hub run work remotely (T-6407); no per-agent workspace |
| Agents | bot-to-bot handoff | Grok Bot | partial | none yet | `plugin/lib/sampo/factory/collab.py` (threads, inbox); wiring not in the tree yet |
| Connectors | generic service call with a host allowlist | Grok Bot custom MCP, OpenClaw | built | `sampo connect add` with kind `http`, token by secret ref | `plugin/lib/sampo/connectors/http.py` (`get`, `post`, allowlist, private addresses refused) |
| Connectors | named apps (mail, chat, calendar, shop, ads) | Grok Bot connectors (Shopify, Google Ads) | new | none yet | only `fake`, `cmd` and `http` kinds; T-10540 (docs, storage, CI) is active |
| Connectors | data queries across services | Grok Bot | new | none yet | no data connector kind registered |
| Connectors | 10,000+ apps and a visual workflow builder | n8n, Zapier | new | none yet | none in the tree; sources in the research note |
| Connectors | MCP servers as connectors | Grok Bot, OpenClaw | partial | none yet | `connectors/cmd.py` names `sampo.connectors.mcpclient` (c7), module not in the tree; T-10535 active |
| Connectors | sign-in with OAuth; tokens kept by the platform | Grok Bot connectors | partial | secret refs by name only: `sampo connect add`; no sign-in flow | secret refs by name only (`connectors/registry.py`); no OAuth flow |
| Permissions | allow, ask or deny per action and per actor | Grok Bot per-command allow, ask, never | built | `sampo connect allow|deny NAME ACTION --for ACTOR`; `sampo connect who` shows them | `connectors/perms.py` (`sampo connect allow`, `deny`, `who`) |
| Approvals | call held for a person; yes or no per call, plus allow rules per action | Grok Bot approval card | built | `sampo connect add NAME --kind KIND --set mode.ACTION=MODE` (off, ask, notify or auto; reads default to auto; acts and sends to ask) | `connectors/gateway.py` (modes off, ask, notify, auto; `pending.json`) |
| Approvals | held request expires into pause, deny or proceed (stages only; a held connector call waits until a person answers) | Grok Bot (about 10 min, third-party) | partial | `sampo gate set STAGE MODE --timeout S --on-timeout pause, deny or proceed`; connector calls take no timeout | `plugin/lib/sampo/hitl.py` (`ON_TIMEOUT`, default 1800 s) covers stage holds; `connectors/gateway.py` keeps a held call in `pending.json` with no expiry |
| Approvals | human in the loop at each stage | OpenClaw approvals; co-planning in open UIs | built | `sampo gate set STAGE auto, ask, notify or off` | `hitl.py` stages intake, plan, build, review, land, ship, outward; modes auto, ask, notify, off |
| Approvals | independent reviewer allows, blocks or escalates a risky action before it runs | Grok Bot Auto Review | partial | none yet | the `reviewer` agent runs lenses after work, not before connector `act` or `send` calls |
| Audit | every call logged, secrets redacted | Grok Bot (plan details) | built | none; one ledger event per call, always on | one ledger event per call; redaction in `gateway.py` |
| Spend | cap on what runs | Grok Bot plan tiers | built | `sampo budget` | `sampo budget` |
| Messaging | tell a person when a stage finishes | OpenClaw, Grok Bot notifications | partial | the `channels` field of a stage in `sampo gate show` | `hitl.py` stores a `channels` field per stage; the delivery path was not traced here |
| Computer | the bot operates a desktop or browser | Grok Bot computer, OpenClaw | new | none yet | none in `plugin/lib` |

Gaps filed from this survey: calendar and cron schedules went to T-10548's follow-ups (the capture names `orders.py`, so it folded in); T-12630 named service connectors (under T-10492); T-12631 OAuth sign-in (under T-10492); T-12632 a pre-action reviewer for connector calls (under T-10494); T-12633 a persistent per-agent workspace with handoff and computer use (under T-6407, L). The four task files (T-12630 to T-12633) are in Sampo's state, not this repo: `sampo show T-12630` and so on.

### 8. Relationship to BUILD_PROMPT.md and the repo

`BUILD_PROMPT.md` is the origin spec; this repo is how Sampo travels between machines (`install.sh` one-liner). Changes to Sampo itself go through intake as tasks against `~/.claude/foreman/plugin` (Sampo's own project), and MASTER.md is updated in the same commit; `sampo doctor` fails if the file map drifts from disk. Self-improvements are bounded and eval-gated (`/sampo:improve`): built in an `improve/<date>` worktree, compared with `claude plugin eval`, and merged only with your approval. The guard blocks agent writes to protected core (all Sampo code in `plugin/lib`, `bin` and `hooks`, the rules, evals, BUILD_PROMPT.md, settings), including writes from interpreter code, and agents can't grant themselves `core`: Claude runs `sampo ask <ID> core` and your yes grants it. The same holds for `remote` (starting `sampo serve`) and `plugin` (installing, enabling or changing plugins, MCP servers or Claude Code config, writes under `~/.claude/plugins`, and new skill, agent or command files; the guard's list: docs/map/ops-2.md), and `~/.claude.json` (workspace trust, MCP servers) counts as core; user systemd unit files count as `system`. `confine` (T-0234) is never grantable: in a builder's worktree (its task carries `builder`), every write outside the worktree is refused but scratch, and the project's main checkout never counts as scratch. `confirm` (T-0289) is user-only too: a request `sampo second session` found in an old transcript is worked only after `sampo ask ID confirm` and the user's yes — not `approved=true`, `explore=false`, batching or full autonomy.

### 10. Known limitations

- A task's own changes are measured from a snapshot of the working files taken when it is first focused (T-0078). When it is paused (focus moves, block, defer) the files are snapshotted again, and on re-focus, if they changed meanwhile, the start point moves to the files as they are with the task's own changes taken back out (T-0136), so another task's or the user's work isn't counted as its own; when both changed the same lines the start point stays and the brief's log says so.
- Edit attribution comes from the Edit/Write hooks and, for Bash (T-0086), from `git status` after each call: a file whose mtime falls inside the call is the active task's touch and gets the same scope note (a file another process changes during a long command is counted too; tripwires still see only Edit/Write targets, which are known before the edit); `sampo cost` attributes tokens to the task of the newest ledger event, an approximation when sessions interleave; the pre-audit and sensitive-change checks are regex heuristics that point reviewers, not proofs.
- The guard is a speed bump, not a sandbox: shell text can be obfuscated… [→ ops-3](ops-3.md)
- Hints vs gates: the next action injected each turn is a hint the model can ignore; the gates are enforced by code (no edits without an active task — since T-0308 the guard's `brief` category, so a shell write into the project (redirect, `sed -i`, `cp`, `tee`, python `open()`) counts as much as Edit/Write; scratch, state, `~/.claude/projects` and checkout-wide git writes are exempt, and `FOREMAN_QUIET` sessions skip it — `sampo focus` plan gate — by content since T-2269: an M/L Interpretation names 2+ readings (or the one ruled out) and its Approach lists 3+ options and a choice, each option with a likely outcome or failure mode, one use-what-exists and one do-less option, near-copy options or readings counting once, the two from different options, a ruled-out reading with a reason after it (T-2335), an L adds Risks and rollback, a `(low)` assumption needs `research/NAME`, `spike T-NNNN` or a verified tag, and a started task isn't re-gated (a plan Sampo's harness wrote, sampo smith's or a hook's, carries `--harness-plan` and is exempt; unstarted M/L briefs written before this gate show stage "planning" and need re-planning before a lane takes them) since T-2277 an M/L focus with literal scope files also writes one `Blast radius (sampo graph blast):` line into Risks and rollback — top co-change neighbours and past FIXes, once, from a built graph within 50 commits of HEAD only, under a 1 s cap (details: docs/map/files-lib-2.md, fmgraph) — `sampo task done` blockers). Doc drift blocks done only in docs a task says it updated; elsewhere `sampo docs` and done report it.
- `sampo run` spots a usage limit by Claude Code's own message wording on the last line a failed session printed (stderr's when it has any, so a crash that merely mentions a limit still stops the run) and retries on backoff rather than parsing the reset time; a monthly limit just spends the `--wait` budget and stops (exit 1 for every stop reason; the message and log say which). Remote Control's own stderr lands in the journal unredacted. Remote Control output (it includes the session URL) is discarded, never logged.
- `sampo audit prep` seeds lens briefs with past findings from the research folder, and with `sampo sync` on, research can arrive from the repo: a crafted file could put a misleading 200-character line in a reviewer's brief (labelled as data, not instructions; the reviewer is read-only and its findings are verified by the main thread).
- A pinned plugin yes checks the marketplace's local copy right before the install; Claude Code could still refresh the marketplace between that check and its copy, and a remote-source entry pins the code only as far as it names a ref or sha. No yes is ever spent on a plugin change the guard can't tie to one plugin (interpreter code running claude's plugin/MCP/config commands, a prompt's /plugin or /mcp): run the sampo plugins or claude command itself. While a pin is in place, the yes covers nothing but installing or enabling that plugin; an unpinned yes still covers other plugin changes (a marketplace, an MCP server, a new skill file, a write under ~/.claude/plugins), and the dialog says when a pin covers only a remote source's marketplace entry.
- The state fallback is found through each process's `XDG_STATE_HOME` and temp dir; processes that disagree on those would split state.
- The prompt path trusts Claude Code's dialog: a mode or another hook that auto-approves permission dialogs would also approve an `sampo ask`. The chat fallback trusts that a reply starting with yes answers the question just asked; pasted text never counts, and requests expire after 24 h or at your next reply.
- Subagents can't be tool-less (an empty `tools:` list means every tool), so brainstormers run as `claude -p` children via `sampo ideas` (no tools, no MCP, no user plugins).
- Built-in task tools are off on current models, so the TaskCompleted gate is dormant unless `CLAUDE_CODE_ENABLE_TODO_TOOLS=1`.
- `footerLinksRegexes` isn't used (only http(s)/editor URLs are allowed; T-ids can't reach brief files).
- Evals run in a temp HOME, so each case embeds the rules (`tests/e2e/sync_evals.py`). Score at 1.1.0: 1.0 (5/5 cases, one run each; single runs are noisy, so compare candidates over several).
- Konsole may ignore OSC 777 notifications and OSC 9;4 progress; titles work.
- Telemetry needs the collector endpoint before it can be enabled.
- A per-repo opt-out must use `defaultMode: "default"` (Claude Code ignores `auto` and `bypassPermissions` in project/local settings).

### 11. Deviations from BUILD_PROMPT.md

| Deviation | Why |
|---|---|
| Python stdlib `sampo` (jq absent) | jq isn't installed |
| captures are briefs with status `captured`; INBOX.md, STATE.md and registry.md are generated views | one record per item; the views are rebuilt from the briefs |
| `sampo intake`, `sampo task log`, `sampo decide`, `sampo research add`, `sampo sensitive`, `sampo drive`, `sampo install-user` and `sampo uninstall-user` added | the loop needed them and the prompt had none |
| per-repo opt-out uses `default` | see `local/PLAN.md` §1 |
| task-tool mirroring dormant | see `local/PLAN.md` §1 |
| statusLine wraps your original line plus claude-hud | see `local/PLAN.md` §1 |
| footerLinksRegexes skipped | only http(s) and editor URLs are allowed; T-ids can't reach brief files (section 10) |
| RESEARCH ordered right after BASELINE | see `local/PLAN.md` §1 |
| one Stop handler (evidence gate + drive + terminal sequences) | see `local/PLAN.md` §1 |
| drive mode (your request) with `CLAUDE_CODE_STOP_HOOK_BLOCK_CAP=60` | your request |
| ECC procedures ported (your request) into one on-demand playbooks skill | your request |
| eval cases embed the rules | see `local/PLAN.md` §1 |
| guard category `self-authorize` (found by live verification) | found by live verification |
| 1.1: chat approvals (`sampo ask`), tiered audits gating done, full autonomy, brainstorm with tool-less children, all Sampo code protected. | the 1.1 release; see `local/PLAN.md` §1 |

Details and reasons: `local/PLAN.md` §1 (D1–D22).

## Rewrite decision (T-10997)

No one-shot Rust rewrite: hot paths move to `plugin/native` one slice at a time behind Python parity oracles. The options, measurements and rollback: [docs/rewrite-decision.md](docs/rewrite-decision.md).
