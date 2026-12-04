# Research: What do developers want from AI coding-agent harnesses and plugins (Claude Code, Codex, Cursor, Aider, Cline) that they say is missing or unreliable today (November 2026)? Name concrete capabilities and who asks for them.

Asked 2026-11-23 · 4 sub-question(s) · 31 claims: 22 quote found, 3 quote not found, 6 unchecked. ✓ means the quoted words are on the cited page, not that the claim is true; 'also:', 'single source' and possible conflicts come from word overlap between claims, not from reading them.

## Already known (fm recall)
- [recalled] research landscape-20261104: Asked 2026-11-04 · 3 sub-question(s) · 30 claims: 25 quote found, 0 quote not found, 5 unchecked. ✓ means the quoted words are on the cited page, not that the claim is true; 'also:', 'single source' and possible conflicts come from word overlap between claims, not from reading them. [stale: mods/foreman-ui/tests/foreman-ui.test.tsx, site/genesis/index.html changed since it was written]
- [recalled] research landscape-20261004: Asked 2026-10-04 · 3 sub-question(s) · 21 claims: 12 quote found, 7 quote not found, 2 unchecked. ✓ means the quoted words are on the cited page, not that the claim is true; 'also:', 'single source' and possible conflicts come from word overlap between claims, not from reading them.
- [recalled] research mission-20261102-142447.pack: Genesis gen-3 Mission 5: #12 Staying lean and safe (gen-0.md #12), per the standing mandate 'Genesis: build Foreman into a self-directing harness per research/genesis/gen-0.md §2' [stale: demo/live.svg, mods/foreman-ui/tests/foreman-ui.test.tsx, plugin/templates/web/index.html changed since it was written]
- [recalled] research mission-20261102-121118: Request: usage is at 0% for this account, feel free to go wild [stale: demo/live.svg, mods/foreman-ui/tests/foreman-ui.test.tsx, plugin/templates/web/index.html changed since it was written]
- [recalled] research mission-20261102-070929: Request: Calibrated judgment. It knows what it doesn't know: it states confidence, researches when unsure, and stops for me only when something is irreversible and ambiguous. Everything else it decides and records. [stale: demo/live.svg, mods/foreman-ui/tests/foreman-ui.test.tsx, plugin/templates/mcp-server/test_server.py changed since it was written]

## Which capabilities do users say are missing
- ✓ [read] Claude Code's public issue tracker shows MCP server reliability and configuration as the top demand cluster (33 issues). Terminal and TUI input handling is the largest by issue count (51). — https://study8677.github.io/ReadYourUsers/en/archive/2026-W14/anthropics-claude-code.html "MCP server reliability and configuration" (community, 2026-W14 [about April 2026, older than 6 months]; quote found) · single source
- ✓ [read] Users want a more robust plugin system for Claude Code. They ask for proper install, uninstall and update workflows, and for plugin sources loaded from remote URLs. — https://study8677.github.io/ReadYourUsers/en/archive/2026-W14/anthropics-claude-code.html "support for external plugin sources via remote URLs" (community, 2026-W14 [about April 2026]; quote found) · single source
- ✓ [read] Claude Code users ask for control over background agents: stopping them on demand and getting completion notifications. They also ask for CLI features suited to CI, such as streaming plain-text output and programmatic session renaming. — https://study8677.github.io/ReadYourUsers/en/archive/2026-W14/anthropics-claude-code.html "the ability to stop agents on demand, receive real-time completion notifications" (community, 2026-W14 [about April 2026]; quote found) · single source
- ✓ [read] Users report Claude Code silent data loss (Write used in place of Edit) and a context window regression from 1M to 200K tokens. They want tool reliability and visible context limits. — https://study8677.github.io/ReadYourUsers/en/archive/2026-W14/anthropics-claude-code.html "using Write instead of Edit causing silent data loss" (community, 2026-W14 [about April 2026]; quote found) · single source
- ✓ [read] Codex desktop users say it lacks an in-app iOS Simulator and a `/reset` command that clears screen and context, compared with Claude Code Desktop. They also say feature requests are ignored. OpenAI support replied that a simulator debugging workflow exists and that the CLI has `/clear`. — https://community.openai.com/t/is-codex-falling-behind-claude-code-desktop/1390411 "Feature requests are ignored - as in nothing specific is planned based on the requests." (community, 2026-08-14 [replies to 2026-09-08]; quote found) · single source
- ✓ [read] Persistent cross-session and team-shared memory is a commonly requested missing capability. Avi Cavale, founder of Quarterback (a vendor), argues that tools forget decisions, rationale and edge cases that aren't in the code. — https://sdtimes.com/ai/your-ai-coding-tool-has-amnesia/ "a pathological inability to retain anything past the current session" (secondary, 2026-03-26 [older than 6 months]; quote found) · single source
- ✓ [read] An arXiv study of over 3.8K closed bug reports for Claude Code, Codex and Gemini CLI finds most failures are in tool and API orchestration and command execution, not model reasoning. Users want dependable tool execution. One symptom category is the agent claiming actions ran when they didn't. — https://arxiv.org/html/2603.20847v1 "The system says actions were executed but actually not" (primary, 2026-03-21 [data through 2025-12-12]; quote found) · single source

Against:
- ✗ [read] The demand-cluster data covers only public GitHub issues from vocal users, and the arXiv authors note reporting bias. These sources don't prove what most developers want. — https://arxiv.org/html/2603.20847v1 "users tend to report failures that block their workflows" (primary, 2026-03-21; not found: the quoted words aren't on the page)
- ✓ [read] The memory argument comes from a vendor selling a memory product, so it is a framing and not survey evidence. — https://sdtimes.com/ai/your-ai-coding-tool-has-amnesia/ "The stuff the AI keeps forgetting isn't in the code." (secondary, 2026-03-26; quote found)

Open:
- What do Cursor, Cline and Aider users specifically say is missing? I found nothing on them in this pass.
- Is there any November 2026 data? Most sources are from March to September 2026.
- Do the memory, plugin and background-agent gaps still hold after the latest Claude Code releases?

## Which models and APIs matter now
- ? [read] Harnesses now treat the wire protocol as interchangeable. Serious CLI harnesses accept OpenAI-compatible or Anthropic-Messages endpoints, so provider, model and price matter more than protocol. — https://dev.to/soulentheo/coding-clis-in-mid-2026-the-engineers-map-and-what-changed-in-30-days-23p4 "at least one of OpenAI-compatible or Anthropic-Messages endpoints" (community, 2026-06-23 [older than 5 months]; unchecked: HTTP 403) · single source
- ? [read] As of June 2026, one author named the open-weight models developers use in harnesses as DeepSeek V4-Flash, GLM-4.6, Qwen3-Coder-Plus, Kimi K2.6, MiniMax M2.7, Devstral 2 and gpt-oss. They called DeepSeek V4-Flash the price/capability floor for agentic coding. Their stated floor is a judgment, not a benchmark. — https://dev.to/soulentheo/coding-clis-in-mid-2026-the-engineers-map-and-what-changed-in-30-days-23p4 "the floor for credible agentic coding" (community, 2026-06-23 [older than 5 months]; unchecked: HTTP 403) · single source
- ? [read] Billing unpredictability is a model/API pain point. Tiered pricing can raise the input price per token mid-conversation when an agent's context grows. — https://dev.to/soulentheo/coding-clis-in-mid-2026-the-engineers-map-and-what-changed-in-30-days-23p4 "A coding agent that swells context mid-conversation can jump from $1.00/Mtok to $6.00/Mtok input in a single step" (community, 2026-06-23 [older than 5 months]; unchecked: HTTP 403) · single source
- ✗ [read] OpenRouter ranks the models used by each app, including Cline, by token volume. These pages are the live source for which models are popular in each harness. The page text I fetched didn't list the models, so I can't confirm the GLM 5.3 Flash and DeepSeek V4 Flash 0731 rankings that the search summary gave. — https://openrouter.ai/apps/cline "The app page ranks the models it uses by token volume." (primary, unknown; not found: the quoted words aren't on the page) · single source

Against:
- ? [recalled] The evidence above is thin. It is one vendor-affiliated blog post from June, more than 5 months old. The post's author works on Empirica and promotes its CLI, Ecodex. The post contains no developer quotes or surveys, so it doesn't show who is asking for what. It also predates any November 2026 model releases. I didn't verify any primary vendor model pages (Anthropic, OpenAI, Google). The Claude 5 family and other current models are therefore unconfirmed here. — no source (unknown, unknown; unchecked: no source or quote)

Open:
- Which frontier models (Claude 5 family, the latest OpenAI and Gemini models) do developers actually use in Claude Code, Codex, Cursor, Cline and Aider as of November 2026? The OpenRouter rankings would answer this, but the page text didn't load.
- What do developers say about model lock-in, usage limits and BYOK limits in Claude Code, Codex and Cursor? I found only secondary summaries, not GitHub issues or forum threads with named requesters.
- Does Aider still list current models, and how do Anthropic and OpenAI APIs differ in features that harnesses need, such as caching, tool-calling and long context?

## What do rival harnesses ship
- ✓ [read] Codex CLI 0.171.0 (Nov 20, 2026) turned the TUI workspace on by default. It shows subagent transcripts beside the conversation. It also added `/rc` and `/remote` for remote control with device pairing. — https://learn.chatgpt.com/docs/changelog "Enabled the TUI workspace by default, with searchable document previews, image previews, and subagent transcripts" (primary, 2026-11-20; quote found) · single source
- ✓ [read] Codex's recent sandbox and subagent work includes opt-in transparent TCP routing for Linux sandboxes and opt-in item-boundary interrupts for subagents. — https://learn.chatgpt.com/docs/changelog "Add opt-in item-boundary interrupts for subagents" (primary, 2026-11-20; quote found) · single source
- ✓ [read] Codex ships a policy-checked hooks system and a bundled Memory session hook. Cloud plugin catalogs are cached across turns. — https://learn.chatgpt.com/docs/changelog "Add policy-checked dispatch for bundled App hooks" (primary, 2026-11-20; quote found) · single source
- ✓ [read] Cursor 2.4 (Jan 22, 2026) shipped parallel subagents with their own context. Each can have its own prompt, tools and model. It also shipped Agent Skills in the editor and CLI. — https://cursor.com/changelog/2-4 "Cursor now supports Agent Skills in the editor and CLI." (primary, 2026-01-22; quote found) · single source
- ✓ [read] Cursor's autumn 2026 releases push toward cloud and platform features. The Agent SDK (Oct 20) lets you define an agent as a code project, test it with evals and deploy it. An Environments API is in beta. Cloud agents can build shareable canvases and live apps. A voice chat feature shipped Nov 6. — https://cursor.com/changelog "define an agent as a folder of code." (primary, 2026-11-06; quote found) · single source
- ✓ [read] Cursor opened an app marketplace for plugins and integrations (CI, code review, security, monitoring, project management) to public submissions on Oct 13, 2026. — https://cursor.com/changelog "over 20 apps for deployments, CI, code review, security, monitoring, and project management." (primary, 2026-10-13; quote found) · single source
- ✓ [read] Cline CLI 2.0 (Feb 2026) ships a headless mode for CI with `--json` output and `-y` auto-approval. It also has parallel agents and an ACP server (`cline --acp`) for JetBrains, Neovim and Zed. — https://www.testingcatalog.com/cline-drops-cli-2-0-coding-agent-powered-by-k2-5-and-m2-5-for-free/ "Parallel agents, headless CI/CD pipelines, ACP support for any editor, and a completely redesigned developer experience." (secondary, 2026-02-13; quote found) · single source
- ✓ [read] The Aider history page I fetched lists only model-support updates as recent entries: GPT-5 variants and a `reasoning_effort` setting, plus Claude 4.5/4.6 aliases on main. It lists no agent-style features such as subagents or hooks. — https://aider.chat/HISTORY.html "Added a reasoning_effort setting for GPT-5 models and disabled temperature by default for the GPT-5 family." (primary, unknown; quote found) · single source

Against:
- ✓ [read] The Aider page I fetched does not show Aider shipping agent-harness features. It also has no dates, and the entries I saw may be stale. That weakens any claim that Aider is a feature-parity rival. — https://aider.chat/HISTORY.html "Expanded GPT-5 model support across family variants and providers (OpenAI, Azure, OpenRouter)" (primary, unknown; quote found)
- ✓ [read] Changelogs show what rivals shipped, not what developers say is missing or unreliable. Cline's own history shows reliability problems. A stable extension release was rolled back after regressions. That source is a search-result summary from an aggregator, and I did not open the page. — https://www.havoptic.com/tools/cline "Cline Changelog & Release Notes" (community, unknown; quote found)

Open:
- Does Claude Code lack any of these features today? I did not fetch Claude Code's changelog, so the "who has what" comparison is unverified.
- What is the Codex plugin manifest and marketplace status? The 0.146.0 claim in the search summary came from a DEV Community article I did not fetch, and a third-party blog gave dates that conflicted with the official changelog.
- Do Cursor and Cline have hooks and sandboxing comparable to Codex's? The Cursor changelog page I fetched did not mention them, and I did not fetch Cline's docs.
- Where do developers report problems with these rival features (GitHub issues, Reddit, Hacker News)? I did not search for that.

## Which MCP servers get used
- ✓ [read] Context7 is the documentation server most often named by engineers who use MCP. One engineer says it gives fewer hallucinated APIs. — https://newsletter.pragmaticengineer.com/p/mcp-deepdive "a popular way to access external documentation" (secondary, 2025 [survey ran Sep 11–Oct 9, 2025, so it is over a year old]; quote found) · single source
- ? [read] In the same survey, GitHub MCP was frequently mentioned for repo tasks such as creating PRs. Figma, Playwright/Puppeteer, Linear, Atlassian, Sentry and Notion also came up. The survey had only 46 engineers, and the article gives no per-server counts in its free section. — https://newsletter.pragmaticengineer.com/p/mcp-deepdive "frequently mentioned" (secondary, 2025; unchecked: quote too short to check [under 4 words]) · single source
- ✓ [read] Among Cursor users, a WorkOS recap of a Cursor talk lists Context7 first. Supabase, Playwright, Figma and GitHub follow in the top five. — https://workos.com/blog/mcp-night-2-0-demo-recap-cursor-eric-zakariasson "leads the pack as a documentation fetching tool" (secondary, 2025-08-29 [older than a year]; quote found) · single source
- ✓ [read] MCP.Directory's registry ranks servers by views and installs. Context7 is first (11,000 views, 690 installs), then Playwright Browser Automation, Sequential Thinking, ReactBits, Playwright, Puppeteer and GitHub. These are directory page views and installs, not measured use. — https://mcp.directory/blog/top-10-most-popular-mcp-servers "ranked by total views and installs" (community, 2026-03-02; quote found) · single source
- ✓ [read] Across these sources, the common core set is Context7 (docs), Playwright (browser testing) and GitHub (repo and PR work). Figma, Linear, Sentry and Notion are the next most mentioned. This is my synthesis of the sources above, not a single measurement. — https://newsletter.pragmaticengineer.com/p/mcp-deepdive "The Figma MCP server has been handy for implementing Figma designs into React Native UI code." (secondary, 2025; quote found) · single source

Against:
- ✗ [read] Many teams build private MCP servers, so public popularity rankings undercount real use. — https://newsletter.pragmaticengineer.com/p/mcp-deepdive "We built our own MCP servers for GitHub, JIRA, Datadog, Buildkite and many others." (secondary, 2025; not found: the quoted words aren't on the page)
- ? [recalled] Search snippets, which I did not fetch to confirm, rank Chrome DevTools MCP first or second by a composite of stars and downloads. They also say there is no reliable measure of active users. Those snippets cite an Artifacta-based ranking dated 2026-09-27, so my Context7-first picture may be incomplete. — no source (unknown, unknown; unchecked: no source or quote)

Open:
- Is there a large, recent (2026) survey of actual MCP tool-invocation counts per server? I found none.
- I could not check the "43% of AI-agent developers use the GitHub MCP server" figure, which the search snippets attributed to Stack Overflow 2025, against its original source.
- I did not verify the Chrome DevTools MCP download and ranking claims, or the Artifacta ranking, by fetching those pages.
- I did not check Codex, Cline or Aider usage separately. Most of the evidence above is from Cursor and general surveys.

## Decision
- Recommendation: (what to do, decided from the claims above)
- Would change if: (the fact that would flip it)
- Record it: fm task set ID --section Decision --text "Recommendation: …; would change if: …" (a RESEARCH task closing without one warns)

## Since landscape-20261104
- new: [read] Claude Code's public issue tracker shows MCP server reliability and configuration as the top demand cluster (33 issues). Terminal and TUI input handling is the largest by issue count (51).
- new: [read] Users want a more robust plugin system for Claude Code. They ask for proper install, uninstall and update workflows, and for plugin sources loaded from remote URLs.
- new: [read] Claude Code users ask for control over background agents: stopping them on demand and getting completion notifications. They also ask for CLI features suited to CI, such as streaming plain-tex…
- new: [read] Users report Claude Code silent data loss (Write used in place of Edit) and a context window regression from 1M to 200K tokens. They want tool reliability and visible context limits.
- new: [read] Codex desktop users say it lacks an in-app iOS Simulator and a `/reset` command that clears screen and context, compared with Claude Code Desktop. They also say feature requests are ignored. O…
- new: [read] Persistent cross-session and team-shared memory is a commonly requested missing capability. Avi Cavale, founder of Quarterback (a vendor), argues that tools forget decisions, rationale and edg…
- new: [read] An arXiv study of over 3.8K closed bug reports for Claude Code, Codex and Gemini CLI finds most failures are in tool and API orchestration and command execution, not model reasoning. Users wan…
- new: [read] Harnesses now treat the wire protocol as interchangeable. Serious CLI harnesses accept OpenAI-compatible or Anthropic-Messages endpoints, so provider, model and price matter more than protocol.
- new: [read] As of June 2026, one author named the open-weight models developers use in harnesses as DeepSeek V4-Flash, GLM-4.6, Qwen3-Coder-Plus, Kimi K2.6, MiniMax M2.7, Devstral 2 and gpt-oss. They call…
- new: [read] Billing unpredictability is a model/API pain point. Tiered pricing can raise the input price per token mid-conversation when an agent's context grows.
- new: [read] OpenRouter ranks the models used by each app, including Cline, by token volume. These pages are the live source for which models are popular in each harness. The page text I fetched didn't lis…
- new: [read] Codex CLI 0.171.0 (Nov 20, 2026) turned the TUI workspace on by default. It shows subagent transcripts beside the conversation. It also added `/rc` and `/remote` for remote control with device…
- new: [read] Codex's recent sandbox and subagent work includes opt-in transparent TCP routing for Linux sandboxes and opt-in item-boundary interrupts for subagents.
- new: [read] Codex ships a policy-checked hooks system and a bundled Memory session hook. Cloud plugin catalogs are cached across turns.
- new: [read] Cursor 2.4 (Jan 22, 2026) shipped parallel subagents with their own context. Each can have its own prompt, tools and model. It also shipped Agent Skills in the editor and CLI.
- new: [read] Cursor's autumn 2026 releases push toward cloud and platform features. The Agent SDK (Oct 20) lets you define an agent as a code project, test it with evals and deploy it. An Environments API …
- new: [read] Cursor opened an app marketplace for plugins and integrations (CI, code review, security, monitoring, project management) to public submissions on Oct 13, 2026.
- new: [read] Cline CLI 2.0 (Feb 2026) ships a headless mode for CI with `--json` output and `-y` auto-approval. It also has parallel agents and an ACP server (`cline --acp`) for JetBrains, Neovim and Zed.
- new: [read] The Aider history page I fetched lists only model-support updates as recent entries: GPT-5 variants and a `reasoning_effort` setting, plus Claude 4.5/4.6 aliases on main. It lists no agent-sty…
- new: [read] Context7 is the documentation server most often named by engineers who use MCP. One engineer says it gives fewer hallucinated APIs.
- new: [read] In the same survey, GitHub MCP was frequently mentioned for repo tasks such as creating PRs. Figma, Playwright/Puppeteer, Linear, Atlassian, Sentry and Notion also came up. The survey had only…
- new: [read] Among Cursor users, a WorkOS recap of a Cursor talk lists Context7 first. Supabase, Playwright, Figma and GitHub follow in the top five.
- new: [read] MCP.Directory's registry ranks servers by views and installs. Context7 is first (11,000 views, 690 installs), then Playwright Browser Automation, Sequential Thinking, ReactBits, Playwright, Pu…
- new: [read] Across these sources, the common core set is Context7 (docs), Playwright (browser testing) and GitHub (repo and PR work). Figma, Linear, Sentry and Notion are the next most mentioned. This is …

Gone (in the last scan, not this one):
- [read] Long Claude Code sessions lose information at compaction, including debugging context, negative constraints and exact file state.
- [read] After compaction the agent repeats failed commands and forgets constraints. The page also says it can produce failed patches or duplicate declarations from an assumed model of the file, which …
- [read] Auto-compaction can thrash. Large reads refill the window right after compaction, and compaction also invalidates the prompt cache, so the next turn is slower and costs more.
- [read] Cursor users reported silent code reversions. Cursor confirmed three causes: Agent Review, Cloud Sync, and Format On Save conflicts.
- [read] Cursor users report unpredictable output across model versions, partly because the tool switches versions behind the scenes. They also report dropped sessions: long commands stalling and backg…
- [read] An unannounced setting change is reported for Cursor. A user alleges it resets the model selection to Auto, which hurts predictability. This is one user's allegation, relayed by a blog.
- [read] An empirical study of 3,864 bugs filed against Claude Code, Codex and Gemini CLI found that most are functional. About 37% come from API, integration or configuration errors. Only about 10% of…
- [read] Command execution and parsing (6.8%) and permissions and security (4.1%) are separate measured root-cause categories in that study. They cover flaky tool calls and sandbox or permission proble…
- [read] Developers want persistent cross-session memory in Claude Code. Issue #14227 (opened Dec 2025) asks for a local memory store, `claude --continue` / `--session <id>`, and sync with claude.ai me…
- [read] The same thread shows the gap being filled by third-party tools. Users posted MCP servers and hook-based memory projects (inspeximus, memory-ts, CogmemAi, mnemon, OMEGA and others) as workarou…
- [read] Developers distrust agent output, and the demand is for verification. In Sonar's 2026 survey, 96% do not fully trust AI-generated code to be functionally correct. Only 48% always check it befo…
- [read] Qodo's 2026 report (developers and engineering leaders) names reviewing and validating AI code as the top delivery bottleneck. It also finds agents don't reliably follow written standards even…
- [read] The Stack Overflow 2025 survey (published July 2025, page dated Dec 29, 2025) shows agents are not yet trusted. Trust in AI accuracy fell from 40% to 29%. The top frustration, at 45%, is "almo…
- [read] Permission and security controls are a major ask. Academic researchers (arXiv 2604.13536, v5 Sept 2026) describe "YOLO mode" as a response to approval fatigue. They argue prompts should show f…
- [read] Vendors are responding to approval fatigue with sandboxing and automated approval. OpenAI's Codex docs say "The sandbox reduces approval fatigue" and describe an "Approve for me" mode that rou…
- [read] Sandboxes themselves are unreliable. Two Cursor flaws (CVE-2026-50548 and CVE-2026-50549, reported July 1, 2026) let a prompt-injected agent write a file it shouldn't and disable the sandbox. …
- [read] Subagents don't inherit project context. A June 2026 request (`inherit_context` flag, claudeissues.com mirror of a Claude Code issue) says Agent-spawned subagents don't receive CLAUDE.md, rule…
- [read] Claude Code's Max and Pro users complain that Anthropic doesn't publish absolute limits. When it announced the weekly caps, it gave only hour ranges.
- [read] Paying Claude users objected that the weekly caps punish many people for the behavior of a few heavy users.
- [read] In April 2026, Hacker News and Reddit users reported Max plans exhausting in hours. They blamed an unannounced backend change on March 6 and asked for real-time visibility into quota consumpti…
- [read] Anthropic confirmed publicly that users were hitting Claude Code limits faster than expected.
- [read] The article's author says the March change that caused the faster drain came with no announcement. Hacker News commenters made the same point.
- [read] Cursor's June 2025 move from request caps to credit pools drew complaints about missing notice and unexpected consumption. CEO Michael Truell apologized and said communication was unclear.
- [read] Long-time Cursor Pro users complained about getting no advance notice of billing changes.
- [read] Across Cursor, Copilot and Claude Code in mid-2025, vendors replaced "unlimited" or fixed request quotas with tighter or dynamic limits. Heise frames this as the end of subsidized pricing, and…
- [read] Reddit users said Cursor's agent mode burns credits much faster than the old request counting suggested.

