---
id: T-4909
type: PERFORMANCE
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-17T17:15:17Z
updated: 2026-11-18T02:13:01Z
group: context cost measurement
base: eafb2bbffb64ef31c443b1331c6ed0237e79b6df
base_tree: 743d53f3bb478a3b1f26bfb15b4333c695f89195
predict_minutes: 42
predict_attempts: 1
plan0_at: 2026-11-18T02:03:20Z
plan0_scope: []
---
# PERF: (from the user's rtk question, 2026-11-17) the fixed context not in transcripts…
## Raw request
> PERF: (from the user's rtk question, 2026-11-17) the fixed context not in transcripts (system prompt, tool schemas, skill and plugin listings, memory index) is 78k tokens of the main thread's 182k per call and 22k of a subagent's 56k: about a quarter of all cache reads (sampo cost --outputs --days 1). Measure each part's size, drop or defer what this project never uses (unused plugins' skills and MCP tools, long memory index lines), with no loss of a capability a session uses
## Interpretation
Reading 1 (taken): cut the parts of the fixed prefix Sampo controls that this project's sessions never use. Every call re-reads Claude Code's system prompt and tool schemas, the skill and agent listings, MCP server instructions, CLAUDE.md and rules, the memory index and SessionStart text; a fresh session's first call here reads 35.6k (claude -p) to 47-55k tokens (interactive, the last 9 sessions). Sampo controls the plugins enabled for this project, the memory index and its own SessionStart text: cut those never used, measured by the first-call prompt before and after, keeping every capability used in 30 days (from the 3,520 transcripts of all projects: Skill calls per skill, MCP tool calls, subagent types).
Reading 2 (ruled out): compress tool output the way rtk does. Sampo already caps and files long output (sampo quiet, the output hook), and the request names the fixed context, not output.
## Assumptions (confidence)
## Acceptance criteria
- [ ] a fresh claude -p in this project reads at least 2,000 fewer first-call prompt tokens than the 35,644 before, measured the same way — verify with `typed: claude -p first-call usage before/after in the research note`
- [ ] no skill, MCP server or subagent type used in the last 30 days (any project) is turned off; the counts are in the research note — verify with `typed: transcript counts in the research note`
## Non-goals
## Approach (options → choice → why)
1) Turn off, for this project only (.claude/settings.local.json, untracked), the synced plugins no session used in 30 days: superpowers (15 skills plus a SessionStart text that orders a Skill call before every reply, against Sampo's own loop; the user already turned its marketplace copy off) and engineering (10 skills, 5 unauthenticated MCP servers); 0 Skill calls and 0 MCP calls in 30 days across all projects. Likely: about 2.5k tokens a call. Fails if: a project-local false doesn't override a synced plugin (measured).
2) Use what exists: shorten the memory index's lines to the hook each memory needs to be recalled (the detail stays in its file), keeping every standing rule's imperative. Likely: about 1.3k tokens a call. Fails if: a cut line drops a rule a session must see without opening the file.
3) Do less: only the memory index. Fails: leaves the larger plugin cost.
4) Build a proxy that trims tool schemas per call (rtk-style); fails if: Claude Code builds the prompt itself, so a proxy would have to rewrite API calls, and a dropped schema loses a capability.
Choice 1+2 (80%): both are reversible config, each measured by a fresh claude -p's first-call tokens before and after.
## Risks and rollback
## Execution prompt
## Steps
1. [x] measure: first-call tokens before, per-plugin listing sizes, 30-day use counts
2. [x] turn off superpowers and engineering for this project; shorten the memory index lines
3. [x] measure after; research note with the numbers
## Resume here
## Docs impact
## Verification evidence
- (step 1) `claude -p first-call usage + transcript counts (one-off measure)` → 35,644 tokens before; superpowers 0 and engineering 0 Skill calls, 0 MCP calls in 30 days (3,520 transcripts) [tree 743d53f3bb47] (2026-11-18T02:07:23Z)
- (step 2) `settings.local.json + memory index rewrite` → superpowers@synced and engineering@synced false for this project; index 9,262 → 6,283 chars, every hook's detail present in its file [tree 743d53f3bb47] (2026-11-18T02:07:23Z)
- (step 3) `python3 -I /tmp/claude-1000/-home-~--claude-foreman/e43fecc5-2e6f-4d14-965a-f698ee9bb28c/scratchpad/fixed_measure.py 33644` → exit 0 · first-call prompt: 31416 tokens (bar 33644; before: 35644) [ran] [tree 743d53f3bb47] [world c30dcdb9a4] (2026-11-18T02:07:39Z)
- (ac 1) `python3 -I /tmp/claude-1000/-home-~--claude-foreman/e43fecc5-2e6f-4d14-965a-f698ee9bb28c/scratchpad/fixed_measure.py 33644` → exit 0 · first-call prompt: 31416 tokens (bar 33644; before: 35644) [ran] [tree 743d53f3bb47] [world c30dcdb9a4] (2026-11-18T02:08:01Z)
- (ac 2) `transcript counts, 30 days, every project` → 0 Skill and 0 MCP calls for the two plugins turned off; every skill, server and subagent type used is still on (research T-4909-fixed-context) [tree 743d53f3bb47] (2026-11-18T02:08:02Z)
- (ac 1) `typed: claude -p first-call usage before/after in the research note` → ✗ exit 127 (never ran: command not found) · bash: line 1: typed:: command not found [ran] [tree 743d53f3bb47] [world c30dcdb9a4] (2026-11-18T02:08:43Z)
- (ac 2) `typed: transcript counts in the research note` → ✗ exit 127 (never ran: command not found) · bash: line 1: typed:: command not found [ran] [tree 743d53f3bb47] [world c30dcdb9a4] (2026-11-18T02:08:43Z)
## Log
- 2026-11-17T17:15:17Z created
- 2026-11-18T02:02:38Z planned: it has criteria and steps
- 2026-11-18T02:03:20Z focused
- 2026-11-18T02:03:20Z predicted from its closes: 42 min, 1 attempt(s)
- 2026-11-18T02:13:01Z dropped: its two criteria were written with 'typed:' as the verify command, which sampo task finish runs as bash (exit 127) and edit then refuses; the work is done and measured, recreated with runnable checks
- 2026-11-18T02:13:01Z work at drop saved: 074f58738383 (restore: git -C ~/.claude/foreman restore --source=074f58738383 --worktree -- :/)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3856 [PERFORMANCE L, done, 4 steps] Lean context where the tokens go: cache reads are about 70% of all tokens (12 billion a week: every turn re-reads a context whose m…
- T-4830 [PERFORMANCE M, done, 2 steps] sampo cost --outputs counts every part of a context, not only tool results (slice of T-3856) — lesson: a size measure counts what t…
- T-4815 [PERFORMANCE M, done, 1 steps] PERF: sampo cost --sessions counts a session's turns by what started them (a user message, a tool result, a background-task notific…
- decision 2026-11-16: Do not install rtk. Over 7 days this project's 33,461 model calls re-read 3.16B cached tokens; tool outputs are 19% of that, and the commands rtk fi…
