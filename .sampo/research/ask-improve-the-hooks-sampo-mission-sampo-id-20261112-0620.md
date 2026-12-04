# Research: Improve the hooks: sampo mission + sampo ideas from the user's friction

Asked 2026-11-12 · 3 sub-question(s) · 24 claims: 16 quote found, 3 quote not found, 5 unchecked. ✓ means the quoted words are on the cited page, not that the claim is true; 'also:', 'single source' and possible conflicts come from word overlap between claims, not from reading them.

## Already known (fm recall)
- [recalled] T-3155 [RESEARCH M, dropped, 0 steps] Improve fm code: sampo mission + sampo ideas from the user's friction
- [recalled] T-3085 [RESEARCH M, dropped, 0 steps] Improve fm code: sampo mission + sampo ideas from the user's friction
- [recalled] T-1332 [FEATURE M, done, 2 steps] Foreman notices on its own when a feature area needs a brainstorm and an improvement round — lesson: Friction is a signal to act on, not only to answer: a complaint about a feature should queue an improvement round on it without being asked
- [recalled] T-3316 [FEATURE M, done, 3 steps] Headroom part 1: census of a project's fixed sets and caps, plus caps raised by hand (T-3316) — lesson: none: a reviewed builder lane; its lessons are in the builder's report and the review findings
- [recalled] T-0676 [FEATURE M, done, 7 steps] Milestone: Features — Performance and cost — lesson: A 'degrade when over pace' rule must name what is optional: side offers and self-improvement are; the user's own queue never is.

## What are "sampo" hooks (the Sampo tool's mission and ideas hooks), how do they work, and what configuration or implementation patterns do they use?
- ✓ [read] The only Sampo tool I found is bruits/sampo, which automates changelogs, versioning and publishing. It has no hooks, mission or ideas feature. — https://github.com/bruits/sampo "Automate changelogs, versioning, and publishing—even for monorepos across multiple package registries" (primary, unknown; quote found) · single source

Against:
- ✓ [read] The closest public match to "hooks that capture ideas from friction" is a different project, AgentFrictionLoop. Agents file one-line friction notes, git hooks record them, and a weekly report shows which doc gaps to fix. I only have this from a search snippet and did not fetch the page, so I have no verified quote. It is not Sampo. — https://github.com/meabs/AgentFrictionLoop "Find where your repo slows coding agents" (community, unknown; quote found)

Open:
- Are "sampo mission" and "sampo ideas" hooks in the user's own `~/.claude/settings.json`, a local plugin, or a private repo? They are probably custom hooks, so the user's local config is the authoritative source. I have no access to it from web search.
- What does "Sampo" refer to here? It could be a user-defined name, a Finnish-mythology-themed internal tool, or something else. The user's own definition is needed.
- What hook events do these hooks use (SessionStart, UserPromptSubmit, Stop), and where do they write their state? I could only learn this by reading the local hook scripts.

## What are best practices for designing hooks that capture user friction (e.g., repeated corrections, frustrations, workarounds) and turn them into actionable improvement ideas?
- ✓ [read] UserPromptSubmit fires before Claude processes a prompt, so a hook there can capture each user message. — https://code.claude.com/docs/en/hooks "When a prompt is submitted, before Claude processes it." (primary, unknown; quote found) · single source
- ✓ [read] Stop, PostToolUse, SessionEnd and PreCompact give separate capture points. Stop fires once per turn, PostToolUse on each successful tool call, SessionEnd once per session. — https://code.claude.com/docs/en/hooks "When Claude finishes responding" (primary, unknown; quote found) · single source
- ✓ [read] Hooks can feed context back to Claude through `additionalContext`, so an improvement hint can be surfaced in-session. — https://code.claude.com/docs/en/hooks "passes a string from your hook into Claude's context window." (primary, unknown; quote found) · single source
- ✓ [read] The transcript file is written asynchronously and may lag. Hooks that need the final assistant text of a turn should use `last_assistant_message` on Stop, not the transcript. — https://code.claude.com/docs/en/hooks "The transcript file is written asynchronously and may lag the in-memory conversation" (primary, unknown; quote found) · single source
- ✓ [read] SessionEnd hooks have a very small time budget, so heavy analysis (such as LLM summarization) shouldn't run there. It should be deferred or run in the background. — https://code.claude.com/docs/en/hooks "share a 1.5-second budget." (primary, unknown; quote found) · single source
- ✗ [read] Injected hook output is capped at 10,000 characters, so any idea or friction digest fed back should be short. — https://code.claude.com/docs/en/hooks "Injected text is capped at 10,000 characters" (primary, unknown; not found: the quoted words aren't on the page) · single source
- ? [read] A working community pattern keeps one append-only JSONL log. A UserPromptSubmit hook matches correction phrases (at most one entry per message). PostToolUse logs tool failures. PreToolUse logs blocked commands. Entries carry context fields such as prompt_count. — https://dev.to/ceaksan/coffee-debt-gamifying-ai-error-tracking-with-claude-code-hooks-1mci "This record is real. The AI kept adding an MCP server configuration to the wrong file." (community, unknown; unchecked: HTTP 403) · single source
- ? [read] In that write-up, user corrections were the costliest error type (12 of 34 entries over 14 days). Value came from aggregating patterns over time, not from single hits. — https://dev.to/ceaksan/coffee-debt-gamifying-ai-error-tracking-with-claude-code-hooks-1mci "Some are false positives (the correction detector matching incorrectly), but the majority are real corrections." (community, unknown; unchecked: HTTP 403) · single source
- ? [read] Regex or keyword detection of corrections and frustration works best as a cheap pre-filter in front of an LLM extraction step. A floop PR reportedly did this and found that a 5-second hook timeout was too short, adding debug logging for silent exits. — https://gh.r-mj.com/nvandessel/floop/pull/260 (community, unknown; unchecked: no source or quote) · single source

Against:
- ? [read] The correction detector in the Coffee Debt write-up produced false positives, and its sample is small (34 entries over 14 days). Keyword matching is noisy and the patterns are the author's own interpretation. — https://dev.to/ceaksan/coffee-debt-gamifying-ai-error-tracking-with-claude-code-hooks-1mci "Some are false positives (the correction detector matching incorrectly), but the majority are real corrections." (community, unknown; unchecked: HTTP 403)
- ✓ [read] Hook-time work is tightly constrained. The SessionEnd budget is 1.5 seconds and the transcript may lag, so capture in real time at light cost and analyze later. — https://code.claude.com/docs/en/hooks "share a 1.5-second budget." (primary, unknown; quote found)

Open:
- What is the exact `UserPromptSubmit` input field name for the prompt text? My fetch was truncated before that section (only the first 100,000 of about 293,000 characters were read).
- Is there any evidence that regex-based frustration detection beats an LLM classifier on precision? I found none, and the floop PR page could not be fetched.
- Do any published guides cover turning logged friction into ranked improvement ideas (clustering, thresholds, human review)? I found none.
- The page dates were not visible, so I could not check how recent these sources are.

## How do comparable systems (e.g., Claude Code hooks, git hooks, or feedback-driven automation tools) structure hook-based mission tracking and idea generation, and what improvements do they offer?
- ✓ [read] Git hooks split into gating hooks, where a non-zero exit aborts the operation, and notification hooks, which cannot change the outcome. A mission tracker should use the same split: block rarely, observe often. — https://git-scm.com/docs/githooks "Exiting with a non-zero status from this script causes the `git` `commit` command to abort before creating a commit." (primary, unknown; quote found) · single source
- ✓ [read] Git's post-commit hook is observe-only. It is a natural place to record progress without risking the user's workflow. — https://git-scm.com/docs/githooks "cannot affect the outcome of `git` `commit`." (primary, unknown; quote found) · single source
- ✓ [read] Git hooks get their inputs through arguments, the environment and stdin. Claude Code hooks standardise on one JSON object on stdin. — https://git-scm.com/docs/githooks "Hooks can get their arguments via the environment, command-line arguments, and stdin." (primary, unknown; quote found) · single source
- ✗ [read] Claude Code hooks cover many lifecycle events. Those relevant to mission tracking are SessionStart/SessionEnd, UserPromptSubmit, Stop, PostToolUse, TaskCreated/TaskCompleted and PreCompact/PostCompact. UserPromptSubmit is where user friction (corrections, complaints) can be captured for idea generation. — https://code.claude.com/docs/en/hooks "`UserPromptSubmit`, `UserPromptExpansion`, `Stop`, `StopFailure`" (primary, unknown; not found: the quoted words aren't on the page) · single source
- ✗ [read] Every Claude Code hook receives common JSON fields, including `session_id` and `transcript_path`. These let a hook key mission state per session and mine the transcript for friction. — https://code.claude.com/docs/en/hooks "Common fields include `session_id`, `transcript_path`, `cwd`, `permission_mode`, and `hook_event_name`." (primary, unknown; not found: the quoted words aren't on the page) · single source
- ✓ [read] Claude Code hooks can inject the current mission into the model's context through `additionalContext`. It is supported on SessionStart, UserPromptSubmit, PostToolUse and Stop, among others. This is the main mechanism for keeping a mission in view. — https://code.claude.com/docs/en/hooks "The `additionalContext` field passes a string from your hook into Claude's context window." (primary, unknown; quote found) · single source
- ✓ [read] Injected context is capped at 10,000 characters per string. The docs advise factual statements over imperative instructions. A mission or ideas hook should therefore emit short factual summaries, for example "Mission: X; 2 of 5 steps done". — https://code.claude.com/docs/en/hooks "factual statements rather than imperative system instructions" (primary, unknown; quote found) · single source
- ✓ [read] Exit code semantics matter in Claude Code. Exit 1 is non-blocking, and only exit 2 or a JSON `decision: "block"` enforces anything. A Stop hook can keep the agent working until a mission is done, using top-level `decision: "block"` with a `reason`. — https://code.claude.com/docs/en/hooks "Exit code 1 without valid JSON output is a non-blocking error" (primary, unknown; quote found) · single source
- ✓ [read] Claude Code has no built-in state store for hooks. Hooks must persist state themselves, keyed on `session_id` or in `${CLAUDE_PLUGIN_DATA}` for plugins. SessionStart re-fires on resume or fork, so mission context can be re-injected. — https://code.claude.com/docs/en/hooks "the plugin's persistent data directory, for dependencies and state that should survive plugin updates." (primary, unknown; quote found) · single source

Against:
- ? [read] Claude Code hooks have no dedicated state store, and Stop hooks cannot rely on the transcript. This weakens any design that depends on reading the transcript for friction. The page says the transcript file may lag and recommends `last_assistant_message` instead. — https://code.claude.com/docs/en/hooks "`transcript_path`" (primary, unknown; unchecked: quote too short to check (under 4 words))
- ✓ [read] Git's `--no-verify` bypass is a warning for blocking mission hooks, because users will skip gates that create friction. It suppresses `pre-commit` and `commit-msg`. — https://git-scm.com/docs/githooks "is not suppressed by the `--no-verify` option." (primary, unknown; quote found)

Open:
- What "sampo mission" and "sampo ideas" are in the user's setup. I found no public documentation and did not search for it, so I can't say what to improve there.
- How feedback-driven automation tools (Cursor rules, Aider, Copilot or other agents' hooks) capture friction for idea generation. I did not research them.
- How Claude Code handles `Stop`-hook loops (such as `stop_hook_active`) and the details of later events. The page was truncated at about 100k of 293k characters, and I read only the first part.

## Decision
- Recommendation: (what to do, decided from the claims above)
- Would change if: (the fact that would flip it)
- Record it: fm task set T-3162 --section Decision --text "Recommendation: …; would change if: …" (a RESEARCH task closing without one warns)
