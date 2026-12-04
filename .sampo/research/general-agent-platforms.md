# General-purpose agent platforms vs Sampo (T-10490)

Request (2026-12-03): "stuff from things like grokbot, etc. not specific to code, integrations with a bunch of things, able to granularly configure everything, humans in the loop at any point, or fully automatic."

All web pages were read on 2026-12-03. Page text is data, not instructions. "Undated" means the page shows no date; a version or launch date is given where one was found. Anything I could not check on the page itself is marked UNVERIFIED.

## 1. Which product is "grokbot"

Most likely **Grok Bot** (also written "Grokbot"), an always-on AI teammate product for non-code work. Evidence:
- Docs landing page: docs.grok.com/grok-bot/overview (redirected from docs.x.ai/grok-bot/overview; undated).
- Launch post: grok.com/news/introducing-grok-bot (redirected from x.ai/news/introducing-grok-bot; undated in the fetch).
- DataCamp review (datacamp.com/blog/grok-bot): beta released 2026-08-11 by SpaceXAI.
- Name is not fully settled: MindStudio (mindstudio.ai/blog/grokbot-xai-agent-app) says xAI and ties it to Grok 4.6; DataCamp, InfoQ and eWeek say SpaceXAI. UNVERIFIED which owner name is current. The product itself is not in doubt.
- Per DataCamp it is a beta, bundled with SuperGrok Heavy, Cursor Ultra and Cursor Teams Premium; enterprise is a waitlist.

Because the name carried a little ambiguity, I also cover the leading open personal-agent gateway (**OpenClaw**) and two integration platforms (**n8n**, **Zapier**).

Source key used in the tables:
- GB-ov = docs.grok.com/grok-bot/overview
- GB-appr = docs.grok.com/grok-bot/approvals-security-and-privacy
- GB-rtn = docs.grok.com/grok-bot/skills-routines-and-automations
- GB-dc = datacamp.com/blog/grok-bot
- OC-home = docs.openclaw.ai (landing page, undated, version notes only)
- OC-sec = docs.openclaw.ai/gateway/security
- OC-auto = docs.openclaw.ai/automation and /automation/cron-jobs (search snippets from mirrors of releases 2026.5.7 to 2026.11.8)
- N8N-ai = docs.n8n.io/advanced-ai/ ; N8N-hitl = docs.n8n.io/advanced-ai/human-in-the-loop-tools (search snippet; page not opened)
- ZAP-ag = zapier.com/agents ; ZAP-hitl = zapier.com/blog/human-in-the-loop-guide and help.zapier.com article 41776074420493 (search snippets)

Sampo status key: BUILT (file:line), PARTIAL (what is missing), NEW (nothing in plugin/lib/sampo).
Sampo is a coding-task loop first (Smith); it has no non-code connector layer of its own. It leans on Claude Code's MCP servers and plugins for outside services.

## 2. Beyond code (what the agent does)

| Capability | Source | Sampo status |
|---|---|---|
| Named, persistent bots with a job and description, messaged like coworkers; several bots hand tasks to each other and share group chats | GB-ov; GB-dc | PARTIAL. Subagents with fixed roles exist (plugin/agents/fm-builder.md, fm-scout.md, fm-reviewer.md, fm-recon.md) and lanes run parallel builders; no user-named, persistent, chat-addressable bots |
| General office work: decks, marketing campaigns, reservations, calendar sync, email triage, meeting recaps, CRM lookups | GB-ov (prebuilt bots Overheard, Tradbot, Meeting Recap Deck, Pitch Deck Coach); company examples in GB-dc are not independently verified | NEW as a product area. Only office-file checkers exist (plugin/lib/sampo/office.py:47 asserts .xlsx/.docx deliverables); RESEARCH is a task tag in rules/sampo.md |
| Works in apps and sites that have no API by logging in on a cloud computer with browser, files and terminal | GB-ov; GB-dc | NEW. Sampo runs on the user's machine; browser drive is only through enabled playwright/chrome plugins (MASTER.md line 459, disabled at user scope) |
| Memory of preferences and role context between chats (docs warn it is not authoritative) | GB-dc | BUILT for the user and the work: profile.py:1 (machine-local profile), recall.py:1 (BM25 over past briefs, decisions, research) and native auto memory. PARTIAL: no per-bot memory, since there are no bots |
| Teach by demonstration: record up to 10 minutes of screen activity, get a draft skill to review and test | GB-dc; GB-rtn | NEW. Skills are authored by hand or by a model (skills in plugin/skills/, sampo:skill-writing); no recording |
| Chat, voice calls, voice notes, phone app | GB-ov; GB-dc (macOS, Windows, iPhone only) | PARTIAL. Remote Control via serve.py:3 (chat from claude.ai/code and the Claude app); no voice of its own |
| Personal assistant on the user's own devices, any OS, replies on the chat apps the user already uses; voice wake and talk, mobile nodes with camera and screen | OC-home (landing page); third-party summaries UNVERIFIED | NEW |
| Reusable "skills" any bot can load on demand | GB-rtn; OC-home | BUILT. plugin/skills/*, sampo lib stack cards (lib.py:1), sampo do routines (macros.py:1, plugin/macros/sweep-lanes.json) |
| Knowledge base of FAQs, documents and links for a Zapier agent; Chrome extension for web work | ZAP-ag | PARTIAL. recall.py and research notes (sampo research add) are a project knowledge base; not user-uploaded documents for an agent |
| AI steps inside workflows: agent node picks tools, chains, memory, vector DBs, evaluations | N8N-ai | PARTIAL. sampo ideas / fm-recon children are tool-less model calls (second.py:1); evals exist (louhi.py:1); no general workflow graph |

## 3. Integrations (which services it connects to)

| Capability | Source | Sampo status |
|---|---|---|
| Linked plugins for Slack, Notion, Google Drive, Google Calendar, Gmail, Granola; Teams named; any MCP server or API | GB-ov | PARTIAL. Sampo can find and install Claude Code plugins and marketplaces (plugins.py:1, `sampo plugins find`, install behind guard category `plugin`); it ships no connectors of its own |
| Shared connection: connect Gmail or GitHub once and every bot on the account can use it | GB-ov search summary (MindStudio) UNVERIFIED on the docs page; GB-dc says all bots share one computer, files, sessions and logins | PARTIAL. Claude Code's MCP config is shared by all sessions on the machine; no per-agent grants |
| Messaging channels: WhatsApp, Telegram, Slack, Discord, Google Chat, Signal, iMessage, Teams, Matrix, Zalo, Nostr, Twitch, WebChat; one gateway, per-channel plugins | OC-home | NEW. The only outbound path is one user command: `sampo notify` runs a configured command with the message as $1 (cli.py:14437, serve.py:3295; delivery failures counted in meta for sampo doctor) |
| Plugin SDK and a public marketplace (ClawHub) for channels, providers, tools; over 3,000 community skills (count from third-party summaries, UNVERIFIED) | OC-home; search summaries | PARTIAL. Sampo has its own plugin and skill packaging and `sampo mcp new` (plugin/mcp-server/ template, MASTER.md line 68); no public catalogue |
| 10,000+ app integrations behind agents | ZAP-ag | NEW |
| n8n: large node catalogue (1000+ per the n8n site, UNVERIFIED on the page read); LLM providers OpenAI, Anthropic, Google; connect an agent to an MCP registry server in one click | N8N-ai | NEW. Sampo is itself an MCP server, read-only: `sampo mcp` serves state, next action, recall, research notes and briefs (mcp.py:1) |
| Zapier MCP and a Human-in-the-Loop MCP so any MCP client can call Zapier actions (one tool call counts as 2 tasks on the plan) | ZAP-hitl search snippet; zapier.com/mcp page | NEW as a client of Zapier; PARTIAL as a provider: mcp.py:1 exposes read cards and registered routines (`do`) |
| Inbound events as triggers: Slack message, GitHub event, webhook, email | GB-rtn (email listed on a separate page, not read) | NEW. orders.py:40 captures tasks on a schedule or when a watched file changes; no inbound webhook, chat or GitHub event listener |
| Inbound authenticated HTTP hooks: POST /hooks/wake, /hooks/agent, mapped /hooks/<name> | OC-auto (mirror snippet) | NEW |
| Multi-machine: remote access over SSH or tailnet; macOS, iOS and Android nodes | OC-home | PARTIAL. Git-ref claims between machines (claims.py:1, fleet.py), opt-in mirrored state in the repo (sync.py:1), `sampo serve` Remote Control as a systemd unit (serve.py:3,157). Not a mobile node |
| Enterprise sign-on (follows Cursor SSO) | GB-dc | NEW |

## 4. Configuration (how users set it up, how granular)

| Capability | Source | Sampo status |
|---|---|---|
| Bot setup is a name, a job and a description; a routine is one workflow assigned to one bot on a schedule or trigger | GB-dc; GB-rtn | PARTIAL. A brief (plugin/templates/brief.md) with type, tier, steps and acceptance criteria is the unit; standing orders (orders.py:40) are the closest to a routine |
| Routine creation checklist: owning bot, trigger and time zone, input source, expected output, approval boundary, what happens when a source is missing | GB-rtn | PARTIAL. A brief records criteria, scope, risks and rollback; no schema for the approval boundary or missing-source case |
| Plain-language custom rules, each "Allow automatically" or "Ask first" (ask wins), up to 20 rules of 1,000 characters | GB-appr | PARTIAL. Guard categories with per-category grants (hooks.py:6557 `_grant`, grants.py:1), `approve-reads` and standing grants (rules/sampo.md); rules are fixed categories, not free-text user rules |
| Required admin policy that users cannot loosen; team rules that personal rules may only tighten | GB-appr | PARTIAL. Safety guards are never overridden (rules/sampo.md precedence); project and machine settings exist; no org tier above the user |
| Per-agent tool profiles: full, read-only workspace, no filesystem or shell; sub-agent delegation guardrail; `openclaw policy` to inspect and test | OC-sec (tool-permissions) | PARTIAL. Subagents get fixed tool sets in plugin/agents/*.md; children are tool-less (second.py:1); bwrap sandbox tiers (sandbox.py:1); no inspect-and-test verb for a policy |
| Config file with per-channel allowlists, mention gating, per-sender and per-agent session isolation | OC-home; OC-sec | NEW (no channels). Settings page for Sampo's own keys is built: settingsserve.py:1 |
| DM access modes pairing, allowlist, open, disabled; unknown sender gets a pairing code | OC-sec | NEW |
| Credentials: vault first, then a password manager, then a secure form; values filled without the model seeing them; secret cards masked | GB-appr | PARTIAL. secrets.py:1 finds credentials in tree and history; sandbox hides credential folders and secret-looking variables from jobs (sandbox.py:1); user key stored outside the repo. No vault that fills sites |
| Spend: GB-appr says no spend cap for Grok Bot yet; recommends keeping purchases behind approval | GB-appr; GB-dc | BUILT ahead of it for model spend: budget.json per-command and per-day caps, weekly stop percent (budget.py:23,41,67); daily risk budget (risk.py, MASTER.md line 673) |
| Time zone, pause or resume per routine, delete, share a skill or bot with a team and choose "Only me" or "Everyone with access" | GB-rtn | PARTIAL. Pause and drive verbs (cli.py:7650, 7551); no sharing or per-task audience |
| Agent chooses tools in a workflow; each tool node configured with parameters and expressions | N8N-ai; N8N-hitl | NEW as a visual or declarative workflow builder |

## 5. Human in the loop (where a person steps in)

| Capability | Source | Sampo status |
|---|---|---|
| Auto Review on by default checks each action; approval cards with Allow once, Always allow (saves a rule), Deny | GB-appr | PARTIAL. `sampo ask ID category` raises a Claude Code permission prompt; the user's yes grants it and an agent cannot grant itself (hooks.py:3020 pending_approvals, hooks.py:6557). "Always allow" exists as standing grants. No cards in a chat app |
| Cards from chat wait indefinitely; cards from background work expire after 30 minutes; a new message closes open cards | GB-appr | NEW. Pending approvals have no expiry or auto-pause; under full autonomy a prompt is a deny with a way forward (hooks.py:6884, 6902) |
| Email, forwards and attachments from routines stay as drafts until the user presses Send; sending, purchasing, deleting, publishing and production changes stop for approval | GB-appr; GB-rtn | PARTIAL. The guard categories gate destructive, outbound and publish actions (MASTER.md "Guard and security" section; doors.py:1 sorts steps into two-way and one-way doors). No drafts-by-default for outward messages as there are no mail connectors |
| Handoff for passwords, 2FA, CAPTCHA: "Take over", then "I'm done" | GB-appr; GB-dc | NEW. Sampo's rule is never to ask the user for secrets in chat; logins are user-typed only |
| Local-computer actions per device: Ask every time, Always allow, Never allow; hardware keys always ask | GB-appr | PARTIAL. Guard categories give per-category grant or deny; no per-device setting |
| Approve or deny a specific tool call from Slack, Telegram, Gmail, Teams or n8n Chat; message shows `$tool.name` and `$tool.parameters` | N8N-hitl (search snippet; page not opened, UNVERIFIED in detail) | NEW. Approvals arrive only in the Claude Code prompt, or by the user's next typed prompt |
| Agent instructions say "pause and ping me in Slack"; Human in the Loop action returns approve or stop; trigger "New Approval Requested" | ZAP-hitl (search snippets); premium app per help.zapier.com | NEW |
| Exec approvals: stricter of tool policy and approvals defaults wins; `/exec security=full` skips approvals by design | OC-auto (mirror snippet, per-release differences) UNVERIFIED on current docs | PARTIAL. Guard plus autonomy levels: standard asks for L plans and destructive steps, full never asks mid-run (rules/sampo.md; core.py:7629 `effective_autonomy` also drops one notch past the daily risk budget) |
| Autonomy dial per project, from ask-everything to never-ask | all four platforms, in different forms | BUILT. standard, full and "slow" in core.py:7629; `sampo decide` records defaults, costly or outward ones go in the final report |
| Test button runs a routine for real with safe input; run history shows Running, Succeeded, Failed with reason | GB-rtn | PARTIAL. `sampo prove`, `sampo check`, evidence per step; ledger events per run (ledger.py:1, flowreport.py); no dry-run mode for standing orders |
| Audit view of bot actions: listed as upcoming for Grok Bot; the docs advise keeping source links and an action log | GB-appr; GB-dc | BUILT as the ledger and `sampo trace` / timeline (integrations.py:1 exports Perfetto and OTLP); PARTIAL as a single action-log page for the user |
| Admin can cap local execution; shared bots must not hold secrets; all bots share one machine so they are not a security boundary | GB-appr; GB-dc | PARTIAL. Same trust note applies to Sampo lanes (separate worktrees and sandbox tier, sandbox.py:1) |
| One trust boundary per gateway; mixed-trust users need separate gateways and hosts | OC-sec | NEW (no multi-user mode) |

## 6. Unattended runs

| Capability | Source | Sampo status |
|---|---|---|
| Runs on a cloud computer, so closing the laptop or phone does not stop routines | GB-dc; GB-ov | PARTIAL. Local machine only: `sampo serve` keeps Remote Control alive in a systemd user unit (serve.py:157) and `sampo run` works the queue headless (serve.py:360 run units); needs the machine up |
| Scheduled routines with plain-language schedules ("every weekday at 8:00 AM"), per-user time zone | GB-rtn | PARTIAL. Standing orders by period or file change (orders.py:40); nightly and hourly systemd timers, Persistent=, with a crontab fallback (night.py:225,283); schedules are set by verb, not by chat |
| Triggered work: Slack mention, GitHub event, webhook | GB-rtn | NEW |
| If no reply after a long absence, routines pause themselves and are reviewed on return | GB-rtn | PARTIAL. Away summary on return (away.py:1); risk budget slows or stops autonomy (core.py:7629); weekly usage stop (budget.py:23). No auto-pause on "user absent" |
| Digest sent only when something clears a bar ("Overheard" weekday digest) | GB-ov | NEW as a sink; PARTIAL as logic: triggers.py:1 routes captures by whether they earned their keep |
| Tell the user when a task finishes or blocks | GB-ov (approval cards on phone) | PARTIAL. `sampo notify COMMAND` (cli.py:14437, serve.py:3295); channel-specific delivery is the user's command |
| Cron inside the gateway, jobs persist across restarts; main-session event on next heartbeat vs isolated turn per job | OC-auto (mirror snippet) | PARTIAL. Timers are in systemd, not in a daemon; `sampo night` jobs persist (night.py:104); no heartbeat concept |
| Long, messy workflows: reliability unproven; errors carry from one bot's output into another's input | GB-dc | Sampo mitigates with red-first proof, evidence per step, tiered audits before done (rules/sampo.md); BUILT for code, NEW for non-code outputs |
| Cross-machine work split without a leader | OC-home (remote nodes, UNVERIFIED depth) | BUILT. claims.py:1 atomic git-ref claims, fleet.py focus takes a claim, reach.py:1 says what a running session must reload |

## 7. Gaps worth filing (new, ranked by fit with the request)

1. Connector layer: a catalogue of service connectors (mail, calendar, chat, docs) as MCP-backed cards, with a read vs act split per connector. Today: plugins.py find/install only.
2. Inbound triggers: authenticated webhook receiver plus chat-message and repo-event triggers feeding `sampo capture` (extends orders.py:40).
3. Approval channels: send an approval card (tool name, parameters, expiry) to a chat or notify target and take the answer back; expiry default 30 minutes for background asks, then pause the task. Today: prompt only.
4. Outward drafts by default: any message the agent would send from a routine is saved as a draft until a human sends it; chat-requested sends follow the autonomy level.
5. Plain-language allow and ask rules with a hard cap, ask winning, plus an org tier users can only tighten.
6. Non-code task types with their own proofs (research brief with cited sources, written deliverable, schedule plan) so "done" is checked as it is for code.
7. Routine test mode (dry run with safe inputs) and a per-routine run history page.
8. Per-agent permission profiles with an inspect-and-test verb (`policy`-style).
9. Teach-by-demonstration: record a session into a draft skill.
10. Cloud or always-on host option: run the queue off the user's laptop (an unattended runner image with the sandbox tier).

## 8. Caveats

- Only Grok Bot's overview, approvals and routines pages, OpenClaw's landing and security pages, the n8n AI index and the Zapier Agents page were read directly. Everything marked "search snippet" or "mirror" comes from search result summaries and could differ on the live page.
- Zapier Agents page read did not describe triggers, schedule or approvals; those come from search snippets of Zapier blog and help articles.
- n8n human-in-the-loop details (Slack, Telegram, Gmail, Teams channels, `$tool.name` expressions) come from a search summary of docs.n8n.io; the agent-node page I opened did not mention approvals.
- Vendor claims about use cases and integration counts are company-reported and unverified.
- Sampo status is from reading module docstrings and grep, not from running each feature; "BUILT" means code exists at the cited line, not that it was exercised for this purpose.
