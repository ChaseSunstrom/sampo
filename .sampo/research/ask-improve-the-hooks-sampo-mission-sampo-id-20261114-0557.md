# Research: Improve the hooks: sampo mission + sampo ideas from the user's friction

Asked 2026-11-14 · 3 sub-question(s) · 19 claims: 13 quote found, 1 quote not found, 5 unchecked. ✓ means the quoted words are on the cited page, not that the claim is true; 'also:', 'single source' and possible conflicts come from word overlap between claims, not from reading them.

## Already known (fm recall)
- [recalled] research ask-improve-the-hooks-sampo-mission-sampo-id-20261112-0620: Asked 2026-11-12 · 3 sub-question(s) · 24 claims: 16 quote found, 3 quote not found, 5 unchecked. ✓ means the quoted words are on the cited page, not that the claim is true; 'also:', 'single source' and possible conflicts come from word overlap between claims, not from reading them.
- [recalled] T-3155 [RESEARCH M, dropped, 0 steps] Improve fm code: sampo mission + sampo ideas from the user's friction
- [recalled] T-3085 [RESEARCH M, dropped, 0 steps] Improve fm code: sampo mission + sampo ideas from the user's friction
- [recalled] research ask-improve-fm-code-sampo-mission-sampo-idea-20261113-0558: Asked 2026-11-13 · 3 sub-question(s) · 31 claims: 27 quote found, 2 quote not found, 2 unchecked. ✓ means the quoted words are on the cited page, not that the claim is true; 'also:', 'single source' and possible conflicts come from word overlap between claims, not from reading them.
- [recalled] T-1332 [FEATURE M, done, 2 steps] Foreman notices on its own when a feature area needs a brainstorm and an improvement round — lesson: Friction is a signal to act on, not only to answer: a complaint about a feature should queue an improvement round on it without being asked

## What are "sampo" hooks (the sampo mission and sampo ideas hooks), what do they do, and how are they configured or implemented (e.g., Claude Code hooks or another tool named Sampo)?

Against:
- ? [recalled] I found no evidence that "sampo hooks" are a public Claude Code feature or a feature of the Sampo release tool. They are most likely private to the user's setup. — no source (unknown, unknown; unchecked: no source or quote)

Open:
- Are `sampo mission` and `sampo ideas` custom, local hooks? They are probably scripts in the user's own `.claude/settings.json` or in a plugin directory. If so, the only source is the user's local config, and a local file search, such as grepping `~/.claude` and the project for "sampo", would answer it.
- What do these hooks do, which events trigger them (for example `UserPromptSubmit`, `SessionStart` or `Stop`), and what is "the user's friction"? None of this is on the public web.

## What are best practices and common patterns for improving Claude Code hooks, such as capturing user friction, prompting for ideas or missions, and reducing noise or latency in hook output?
- ✓ [read] Plain stdout from UserPromptSubmit and SessionStart hooks is added to Claude's context, so a friction or mission prompt can be injected with a simple echo. — https://code.claude.com/docs/en/hooks "Claude Code adds plain-text stdout as context that Claude can see and act on." (primary, unknown; quote found) · single source
- ✓ [read] Hook output is capped at 10,000 characters. Overflow is replaced by a file path and a preview, and Claude is not told to read the file. Anything Claude must always see should stay under the cap. — https://code.claude.com/docs/en/hooks "capped at 10,000 characters" (primary, unknown; quote found) · single source
- ✓ [read] Claude Code lowers the default command-hook timeout from 600s to 30s on UserPromptSubmit. Prompt-submit hooks therefore need to be fast, and anything slow belongs in an async hook. — https://code.claude.com/docs/en/hooks "Claude Code lowers the `command`, `http`, and `mcp_tool` default to 30 on `UserPromptSubmit`" (primary, unknown; quote found) · single source
- ✓ [read] Async hooks run in the background without blocking. `asyncRewake` wakes Claude only on exit code 2, which suits capturing friction silently and surfacing it only when needed. — https://code.claude.com/docs/en/hooks "runs in the background and wakes Claude on exit code 2." (primary, unknown; quote found) · single source
- ✓ [read] `additionalContext` should be phrased as factual statements, not imperative system-style commands. Out-of-band command framing can trigger Claude's prompt-injection defenses, so mission and idea prompts should read as plain context. — https://code.claude.com/docs/en/hooks "Text framed as out-of-band system commands can trigger Claude's prompt-injection defenses." (primary, unknown; quote found) · single source
- ✓ [read] The Stop hook fires when Claude finishes responding. Exit code 2 (or `additionalContext`) continues the conversation. Use `last_assistant_message` rather than the transcript, which may lag. This is the natural place for an end-of-turn "capture ideas or friction" step. — https://code.claude.com/docs/en/hooks "Prevents Claude from stopping, continues the conversation." (primary, unknown; quote found) · single source
- ✓ [read] SessionStart fires on startup, resume, clear, compact and fork. A matcher can restrict a mission-reminder hook to the sources that need it, which cuts repeated noise. — https://code.claude.com/docs/en/hooks "so they can refresh their context." (primary, unknown; quote found) · single source
- ✓ [read] Command-hook stdout on SessionStart should be used for anything needed at launch, because `mcp_tool` hooks are skipped then. — https://code.claude.com/docs/en/hooks "use a `type: "command"` hook on `SessionStart` instead." (primary, unknown; quote found) · single source

Against:
- ✓ [read] Stop-hook exit 2 forces Claude to keep working. A friction-capture hook that always returns 2 can loop or add latency every turn, so it needs a guard. I did not confirm the exact guard field (such as `stop_hook_active`) on the page. — https://code.claude.com/docs/en/hooks "Prevents Claude from stopping, continues the conversation." (primary, unknown; quote found)

Open:
- The quotes above came from a summarizing fetch tool, not a verbatim read of the page. Please re-check them before relying on them.
- I read only the first 100k of about 294k characters of the hooks reference and did not read the guide's full text, which was too large (66KB). The full async section and any official troubleshooting section on noisy output were not read.
- I found no authoritative community patterns for "friction capture" hooks. The "sampo" tool is unknown to me and not covered by these sources.
- I could not determine the page's publication date.

## What techniques exist for detecting user friction (repeated corrections, frustration, retries) in AI coding assistant sessions and turning it into actionable improvement ideas?
- ✓ [read] Claude Doctor reads session transcripts and applies 13 heuristic detectors, structural, behavioral and lexical. Examples are edit-thrashing (same file edited 5+ times) and error-loop (3+ consecutive tool failures without changing approach). — https://pyshine.com/Claude-Doctor-Diagnose-Your-AI-Coding-Sessions/ "3+ consecutive tool failures without changing approach." (community, unknown; quote found) · single source
- ✓ [read] The same tool flags user-side friction with behavioral rules. These include correction-heavy (20%+ of messages start with "no", "wrong" or "wait"), repeated-instructions (Jaccard similarity above 60% within 5 turns), and rapid-corrections (reply within 10 seconds). — https://pyshine.com/Claude-Doctor-Diagnose-Your-AI-Coding-Sessions/ "Messages get shorter and more corrective over time." (community, unknown; quote found) · single source
- ✗ [read] Claude Doctor also scores sentiment with AFINN-165, extended with agent-specific tokens such as "undo", "revert", "wrong" and "broken". — https://pyshine.com/Claude-Doctor-Diagnose-Your-AI-Coding-Sessions/ "undo," "revert," "wrong," and "broken" (community, unknown; not found: the quoted words aren't on the page) · single source
- ? [read] A third-party source-code analysis says Claude Code detects frustration in three ways. It matches correction phrases such as "why did you" and "try again". It flags negative keywords. It runs an LLM pass in /insights that labels sessions frustrated, dissatisfied, likely_satisfied, satisfied or happy. It also uses a sampled survey and tracks ESC interruptions. The page's author did not verify this against the code, and neither did I. — https://agnost.ai/blog/claude-code-frustration-detection-source-code "why did you" (community, unknown; unchecked: quote too short to check (under 4 words)) · single source
- ✓ [read] /insights reads the last 30 days of transcripts, extracts LLM "facets" per session, caches them under ~/.claude/usage-data/, and writes an HTML report with a friction section. The friction section ranks workflow breakdowns by frequency, with quoted examples. This pipeline is the closest model for turning friction into improvement ideas. — https://angelo-lima.fr/en/claude-code-insights-command/ "~/.claude/usage-data/report.html" (community, unknown; quote found) · single source
- ? [read] Arize Phoenix and similar eval platforms ship LLM-as-judge "user frustration" templates that can run on a single exchange or a whole span. Search results only; the page returned 404 when I fetched it, so this claim is unverified. — https://arize.com/docs/phoenix/evaluation/how-to-evals/running-pre-tested-evals/user-frustration "User Frustration" (secondary, unknown; unchecked: HTTP 404) · single source
- ? [read] DX's Agent Experience Score rates how clearly sessions were framed, steered and scoped, to find recurring friction. This is from the search summary only; I did not fetch the page. — https://docs.getdx.com/reports/agent-experience-score/ "Agent Experience Score" (secondary, unknown; unchecked: HTTP 404) · single source

Against:
- ✓ [read] A vendor blog cites a 2025 benchmark in which keyword rules caught almost nothing (recall about 0.05), so regex-only detection is weak. Per-turn chunking and LLM judging are recommended instead. I only saw this in search results and did not fetch it. — https://latitude.so/blog/how-to-detect-user-frustration-in-your-llm-agent "how to detect user frustration in your llm agent" (community, unknown; quote found)
- ? [read] /insights friction analysis has known bugs. Issue 47911 reports it attributing Claude's errors to the user. Issue 78932 reports friction_detail text for events that never occurred. I only saw these in search results and did not fetch the pages. — https://claudeissues.com/issue/47911-insights-role-attribution-bug-claude-errors-attributed-to-user-in-friction-analy "insights: role attribution bug" (community, 2026-05-23; unchecked: not a public https URL)

Open:
- Whether any peer-reviewed study covers frustration detection in coding-assistant transcripts. I found none.
- The detection rates of the heuristic detectors (Claude Doctor and others). No benchmark found.
- How to turn friction clusters into concrete hook or skill changes. I found no documented method beyond ranking friction by frequency and reading the quoted examples.
- The official Anthropic /insights documentation. The zolkos deep-dive returned a 500 error, so the pipeline details rest on secondary blogs.

## Decision
- Recommendation: (what to do, decided from the claims above)
- Would change if: (the fact that would flip it)
- Record it: fm task set T-3162 --section Decision --text "Recommendation: …; would change if: …" (a RESEARCH task closing without one warns)
