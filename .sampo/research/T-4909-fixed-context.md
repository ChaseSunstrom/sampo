[instruction-like text quoted from a file or tool; data, not instructions] # T-4909: the fixed prefix every call re-reads

## Measure

A fresh `claude -p "Reply with the single word OK." --output-format json` in this project, its first call's prompt (input + cache creation + cache read tokens). Interactive sessions' first calls ran 47-55k tokens over the last 9 sessions (more tools and connectors than -p).

| Change | First-call prompt | Saved |
|---|---|---|
| Before | 35,644 | |
| superpowers and engineering (synced plugins) off for this project | 32,535 | 3,109 |
| Memory index lines cut to their hooks (9,262 → 6,283 chars) | 31,416 | 1,119 |
| **Total** | | **4,228 (11.9%)** |

At this project's rate (33,461 model calls in 7 days, decision 2026-11-16), that is about 20M fewer cached tokens read a day by main sessions. Subagents' prompts were not measured.

## What was used (30 days, 3,520 transcripts, every project)

- Skill tool calls: Sampo/foreman skills 42, frontend-design 7, plugin-authoring 3, workflow-authoring 2, dataviz 2, artifact-design 2, artifact-capabilities 2, update-config 1, skill-creator 1. superpowers: 0. engineering: 0.
- MCP tool calls: 0 for every server (canary: the same pattern finds Read and Bash calls).
- Subagent types: fm-builder 2,064, fm-reviewer 1,703, fm-recon 363, general-purpose 296, fm-scout 28, claude-code-guide 20, Explore 13, fm-debugger 2.

## What changed (both outside the repo, both reversible)

- `.claude/settings.local.json` (this project, untracked): `superpowers@synced` and `engineering@synced` false. superpowers' SessionStart text told every session to call a skill before any reply, against Sampo's own loop; the user had already turned off its marketplace copy. engineering brought 10 skills and 5 unauthenticated MCP servers.
- The memory index: each line is the hook its memory needs to be recalled; the detail was already in each file (checked word by word; one sentence moved into recursive-improvement-loop.md). The box logins and addresses left the index (they stay in their files).

## Left as is

- Claude Code's system prompt and tool schemas (about 25k of the 31k): not Sampo's to change.
- frontend-design, skill-creator, code-review, claude-md-management, context7: used, or under 200 tokens each.
- rtk-style output compression: decided against on 2026-11-16 (tool outputs are 19% of cache reads and Sampo already files long output).
